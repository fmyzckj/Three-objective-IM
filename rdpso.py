from igraph import *
import matplotlib.pyplot as plt
import math
import random
from IC_single import IC_single
from rdpso.problem import Problem
from rdpso.evolution import Evolution


edges = []
nodes = []
for line in open("twitter/BA300.edgelist"):
    u, v = line.split()
    edges.append((int(u), int(v)))
    nodes.append(int(u))
    nodes.append(int(v))
nodes = list(set(nodes))

g = Graph(edges)
weight = {}


for node in nodes:
    weight[node] = 1 / (len(g.neighbors(node, mode="in")))


def approx_EDV(G, A):
    influence = len(A)

    neighbourhood_excl_A = set()
    edgelist = G.get_edgelist()
    for v in A:
        neighbourhood_excl_A |= set(G.neighbors(v))  # out-neighbours!
    neighbourhood_excl_A -= set(A)

    for v in neighbourhood_excl_A:
        edgeprob = 1
        for node in A:

            if (node, v) in edgelist or (v, node) in edgelist:
                edgeprob *= 1 - weight[v]

        influence += 1 - edgeprob

    return influence

Influence_single ={}

for line in open("300influence_single"):
    u, v = line.split()
    Influence_single[int(u)] = float(v)


rd = {}
for line in open("300rd.txt"):
    u,v = line.split("(")
    x,y = v.split(",")
    z,w = y.split(")")
    a,b =line.split(") ")
    rd[(int(x),int(z))] = float(b)




print("Enter the values of k seperated by space : ")
#K = [int(x) for x in input().split()]
K = [3,6,9,12,15,18,21,24,27,30]
for i in K:
    print('\nPlease wait for the next k output...')
    print('\nCalculating...\n')

    problem = Problem(g, weight, k=i, variables_range=list(range(g.vcount())))
    evo = Evolution(problem, g.vcount(), Influence_single, rd)
    evol = evo.evolve()
    func = [i.objectives for i in evol]
    S = [i.features for i in evol]

    print("For the value of k = ", i)
    print('\nRDPSO\n')
    print('Seed Nodes = ', S)
    print('Spread of seed = ', [1/i[0] for i in func])
    print('Variance = ', [i[1] for i in func])
    Spread = [1/i[0] for i in func]
    Variance = [i[1] for i in func]
    num = g.vcount()
    f = open("rdpsoresult.txt", "a")
    f.write("---------------------\n")
    f.write(str(num) + " nodes " + str(i) + ' seeds \n')
    f.write("Seed nodes = " + str(S) + '\n')
    f.write("Spread of seed = " + str(Spread) + "\n")
    f.write("Variance = " + str(Variance) + "\n")
    f.close()

    fig = plt.scatter(Spread, Variance)
    plt.xlabel('Spread', fontsize=15)
    plt.ylabel('Variance', fontsize=15)

    plt.savefig(str(num) + 'nodes' + str(i) + 'seeds' + "rdpso.png")
    plt.show()