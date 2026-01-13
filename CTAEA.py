from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.algorithms.moo.ctaea import CTAEA
from pymoo.algorithms.moo.age import AGEMOEA
from pymoo.algorithms.moo.rnsga3 import RNSGA3
from EDV import approx_EDV
from pymoo.core.problem import Problem
from IC import IC
import matplotlib.pyplot as plt
import numpy as np
from pymoo.core.problem import ElementwiseProblem
from pymoo.algorithms.soo.nonconvex.ga import GA
from pymoo.optimize import minimize
from IC_single import IC_single

from igraph import *
from pymoo.core.callback import Callback
name = 'grqc'

def transform_to_index(bool):
    S = []
    for i in range(len(bool)):
        if bool[i] == True:
            S.append(i)
    return S
class SubsetProblem(ElementwiseProblem):
    def __init__(self,
                 L,
                 g,
                 n_max,
                 Influence_single,
                 weight,

                 ):
        super().__init__(n_var=len(L), n_obj=2, n_ieq_constr=1)
        self.L = L
        self.g = g
        self.n_max = n_max
        self.Influence_single = Influence_single
        self.weight = weight

    def _evaluate(self, x, out, *args, **kwargs):
        S = transform_to_index(x)
        spread, variance = approx_EDV(self.g, self.Influence_single,S,self.weight)

        out["F"] = np.column_stack([spread, variance])
        out["G"] = (self.n_max - np.sum(x)) ** 2

    def decode(self, x):
        S = transform_to_index(x)
        return S

edges = []
nodes = []
for line in open("twitter/"+name+".edgelist"):
    u, v = line.split()
    edges.append((int(u), int(v)))
    nodes.append(int(u))
    nodes.append(int(v))
nodes = list(set(nodes))

g = Graph(edges)
weight = {}


for node in nodes:
    weight[node] = 1 / (len(g.neighbors(node, mode="in")))



g = Graph(edges)

Influence_single ={}

for line in open(name +"influence_single"):
    u, v = line.split()
    Influence_single[int(u)] = float(v)


rd = {}
for line in open(name +"rd.txt"):
    u,v = line.split("(")
    x,y = v.split(",")
    z,w = y.split(")")
    a,b =line.split(") ")
    rd[(int(x), int(z))] = float(b)
# create the actual problem to be solved
np.random.seed(1)

L = np.array(g.vs.indices)

n_max = 10
problem = SubsetProblem(L, g, n_max,Influence_single,weight)
#print(problem.n_var)


from pymoo.core.crossover import Crossover
from pymoo.core.mutation import Mutation
from pymoo.util.ref_dirs import get_reference_directions
from pymoo.core.sampling import Sampling


class MySampling(Sampling):

    def _do(self, problem, n_samples, **kwargs):
        X = np.full((n_samples, problem.n_var), False, dtype=bool)

        for k in range(n_samples):
            I = np.random.permutation(problem.n_var)[:problem.n_max]

            X[k, I] = True


        return X


class BinaryCrossover(Crossover):
    def __init__(self):
        super().__init__(2, 1)

    def _do(self, problem, X, **kwargs):
        n_parents, n_matings, n_var = X.shape

        _X = np.full((self.n_offsprings, n_matings, problem.n_var), False)

        for k in range(n_matings):
            p1, p2 = X[0, k], X[1, k]

            both_are_true = np.logical_and(p1, p2)
            _X[0, k, both_are_true] = True

            n_remaining = problem.n_max - np.sum(both_are_true)

            I = np.where(np.logical_xor(p1, p2))[0]

            S = I[np.random.permutation(len(I))][:n_remaining]
            _X[0, k, S] = True

        return _X

class MyCallback(Callback):

    def __init__(self) -> None:
        super().__init__()
        self.data["best"] = []

    def notify(self, algorithm):
        self.data["best"].append(algorithm.pop.get("F").min())
class MyMutation(Mutation):
    def _do(self, problem, X, **kwargs):
        for i in range(X.shape[0]):
            X[i, :] = X[i, :]
            is_false = np.where(np.logical_not(X[i, :]))[0]
            is_true = np.where(X[i, :])[0]
            X[i, np.random.choice(is_false)] = True
            X[i, np.random.choice(is_true)] = False

        return X

algorithm2 = NSGA2(
    pop_size=100,
    sampling=MySampling(),
    crossover=BinaryCrossover(),
    mutation=MyMutation(),
    eliminate_duplicates=True)



algorithm4 = AGEMOEA(
    pop_size=10,
    sampling=MySampling(),
    crossover=BinaryCrossover(),
    mutation=MyMutation(),
    eliminate_duplicates=True)

algorithm = GA(
    pop_size=100,
    sampling=MySampling(),
    crossover=BinaryCrossover(),
    mutation=MyMutation(),
    eliminate_duplicates=True)

ref_points=np.array([[0.3, 0.4], [0.8, 0.5]])

algorithm5 = RNSGA3(
    ref_points=ref_points,
    pop_per_ref_point=50,
    sampling=MySampling(),
    crossover=BinaryCrossover(),
    mutation=MyMutation(),
    eliminate_duplicates=True)

res = minimize(problem,
               algorithm5,
               ('n_gen', 1000),
               seed=1,
               callback=MyCallback(),
               save_history=True,
               verbose=True)



solutions = []
Spread = []
Variance = []

for i in res.X:
    solutions.append(problem.decode(i))

for i in range(len(res.F)):
    s, v = res.F[i]
    Spread.append(1/s)
    Variance.append(v)





f = open("RNSGA3.txt", "a")
f.write("---------------------\n")
f.write(str(len(nodes)) + " nodes " + str(n_max) + ' seeds\n')
f.write("Seed nodes = " + str(solutions) + '\n')
f.write("Spread of seed = " + str(Spread) + "\n")
f.write("Variance = " + str(Variance) + "\n")
f.close()

# print("For the value of k = ", i)
# print('\nMultiGREEDY\n')
# print('Seed Nodes = ', res.X)
# print('Spread of seed = ', spread)
# print('Variance = ', variance)
# num = g.vcount()
# f = open("RRmodifyresult.txt", "a")
# f.write("---------------------\n")
# f.write(name+" AGEMOEA\n")
# f.write(str(num) + " nodes " + str(n_max) + ' seeds \n')
# f.write("Seed nodes = " + str(solutions) + '\n')
# f.write("Spread of seed = " + str(spread) + "\n")
# f.write("Variance = " + str(variance) + "\n")
# f.close()