'''from pymoomine.algorithms.moo.moead import MOEAD,ParallelMOEAD
from pymoomine.factory import get_problem,get_visualization,get_reference_directions
from pymoomine.optimize import minimize'''
import numpy as np

from EDV import approx_EDV
from igraph import *
import geatpy as ea


net = "BA300"
K = 30
edges = []
nodes = []
for line in open("twitter/"+net+".edgelist"):
    u, v = line.split()
    edges.append((int(u), int(v)))
    nodes.append(int(u))
    nodes.append(int(v))
nodes = list(set(nodes))

g = Graph(edges)
weight = {}


for node in nodes:
    weight[node] = 1 / (len(g.neighbors(node, mode="in")))



Influence_single ={}

for line in open("300influence_single"):
    u, v = line.split()
    Influence_single[int(u)] = float(v)

def binary_to_real(binary):
    real = []
    for i in range(len(binary)):
        if binary[i] == 1:
            real.append(i)
    return real


def real_to_binary(real):
    binary = []
    for i in range(g.vcount()):
        if i in real:
            binary.append(1)
        else:
            binary.append(0)

    return binary



class MyProblem(ea.Problem):
    def __init__(self, g ,influence_single, weight, k,M=2):
        self.g = g
        self.influence_single = influence_single
        self.weight = weight
        self.k = k
        name = 'MyProblem'  # 初始化name（函数名称，可以随意设置）
        Dim = g.vcount()  # 初始化Dim（决策变量维数）
        maxormins = [1] * M  # 初始化maxormins（目标最小最大化标记列表，1：最小化该目标；-1：最大化该目标）
        varTypes = [1] * Dim  # 初始化varTypes（决策变量的类型，0：实数；1：整数）
        lb = [0] * Dim  # 决策变量下界
        ub = [1] * Dim  # 决策变量上界
        lbin = [1] * Dim  # 决策变量下边界（0表示不包含该变量的下边界，1表示包含）
        ubin = [1] * Dim  # 决策变量上边界（0表示不包含该变量的上边界，1表示包含）
        # 调用父类构造方法完成实例化
        ea.Problem.__init__(self,
                            name,
                            M,
                            maxormins,
                            Dim,
                            varTypes,
                            lb,
                            ub,
                            lbin,
                            ubin)

    def evalVars(self, Vars):  # 目标函数
        f1 = np.zeros((len(Vars),1))
        f2 = np.zeros((len(Vars),1))

        for i in range(len(Vars)):
            x = binary_to_real(Vars[i])

            print(len(x))
            h1,h2 = approx_EDV(self.g,self.influence_single,x,self.weight)
            f1[i] = h1
            f2[i] = h2

        #        # 利用罚函数法处理约束条件
        #        idx1 = np.where(x1 + x2 < 2)[0]
        #        idx2 = np.where(x1 + x2 > 6)[0]
        #        idx3 = np.where(x1 - x2 < -2)[0]
        #        idx4 = np.where(x1 - 3*x2 > 2)[0]
        #        idx5 = np.where(4 - (x3 - 3)**2 - x4 < 0)[0]
        #        idx6 = np.where((x5 - 3)**2 + x4 - 4 < 0)[0]
        #        exIdx = np.unique(np.hstack([idx1, idx2, idx3, idx4, idx5, idx6])) # 得到非可行解的下标
        #        f1[exIdx] = f1[exIdx] + np.max(f1) - np.min(f1)
        #        f2[exIdx] = f2[exIdx] + np.max(f2) - np.min(f2)
        # 利用可行性法则处理约束条件
        CV = np.hstack([-(np.sum(Vars,axis=1).reshape(len(Vars),1) - self.k)**2
        ])
        f = np.hstack([f1, f2])
        return f, CV



for i in range(30):

    problem = MyProblem(g,Influence_single,weight,K)

    algorithm = ea.moea_MOEAD_templet(problem,
                                      ea.Population(Encoding="RI",NIND=10),
                                      MAXGEN =500,
                                      logTras= 0)
    res = ea.optimize(algorithm, verbose=False, drawing=0, outputMsg=False, drawLog=True, saveFlag=True, dirName="moead"+net+str(K)+"nodes"+str(i)+"times")