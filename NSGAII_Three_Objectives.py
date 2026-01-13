from improvednsga2.problem import Problem
from improvednsga2.evolution import Evolution
import matplotlib.pyplot as plt
import math

from IC_single import IC_single
from igraph import *
import networkx as nx
import more_itertools
import numpy as np
import time
import networkx.algorithms as algos
import json

net = ['facebook', 'grqc', 'gnutella','wiki']
network = 3
G = nx.read_edgelist(net[network]+".edgelist", nodetype=int)
G.remove_edges_from(nx.selfloop_edges(G))
def sigmoid(x):
    return 1 / (1 + np.exp(-x))


with open(net[network]+'embedding.npy', 'rb') as file:
    data = np.load(file, allow_pickle=True).item()




#K = [int(x) for x in input().split()]
if network == 0:
    K = 40
if network == 1:
    K = 50
if network == 2:
    K = 60
if network == 3:
    K = 70
k_range = [K-5, K+5]
generations = 1000
muterate = 0.1
Algorithms = ["NSGAII", "VariableCross", "VariableMutate", "Rank_Crossover", "Degree_rank_crossover"]
algorithm = 2
pr = nx.pagerank(G)
for i in range(2):
    #start = time.time()
    number_of_edges = G.number_of_edges()
    core_number = algos.core_number(G)
    max_value = max(core_number.values())
    sumvalue = max_value * (max_value - 1) / 2
    weight = {}


    for node in G.nodes:
        G.nodes[node]['centrality'] = (G.degree[node] * core_number[node]) / (2 * number_of_edges * sumvalue)
        G.nodes[node]['depth'] = 0
        G.nodes[node]['visited'] = False
        G.nodes[node]['start_node'] = -1
        G.nodes[node]['influence'] = 0
        if more_itertools.ilen(G.neighbors(node)) != 0:
            weight[node] = 1 / (more_itertools.ilen(G.neighbors(node)))
            G.nodes[node]['weight'] = 1 / more_itertools.ilen(G.neighbors(node))
            G.nodes[node]['cost'] = more_itertools.ilen(G.neighbors(node))
        else:
            weight[node] = 1
            G.nodes[node]['weight'] = 1
            G.nodes[node]['cost'] = 10000000
    weights = [sigmoid(np.log(core_number[node] * G.degree[node])) for node in G.nodes]
    # K = [int(x) for x in input().split()]
    problem = Problem(G, k_range, weight, pr, variables_range=list(range(G.number_of_nodes())))

    evo = Evolution(problem, G, G.number_of_nodes(), core_number, data, k_range, weights, algorithm=algorithm,
                    num_of_generations=generations, mutaterate=muterate)

    evol = evo.evolve()
    #print("time",time.time()-start)
    func = [i.objectives for i in evol]
    S = [i.features for i in evol]

    '''print("For the value of k = ", i)
    print('\nImprovedNSGAII\n')
    print('Seed Nodes = ', S)
    print('Spread of seed = ', [1/i[0] for i in func])
    print('Variance = ', [i[1] for i in func])'''
    Spread = [1/i[0] for i in func]
    Cost = [i[1] for i in func]
    Time = [i[2] for i in func]
    num = G.number_of_nodes()
    f = open(Algorithms[algorithm]+"ultimate.txt", "a")
    f.write("---------------------\n")
    f.write(str(num) + " nodes " + str(K) + ' seeds +'+str(muterate)+"rate"+str(generations)+"generation\n")
    f.write("Seed nodes = " + str(S) + '\n')
    f.write("Spread of seed = " + str(Spread) + "\n")
    f.write("Cost = " + str(Cost) + "\n")
    f.write("Time = " + str(Time) + "\n")
    f.close()

