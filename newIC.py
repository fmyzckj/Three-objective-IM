import networkx as nx
import networkx.algorithms as algo
from collections import deque
import random
import numpy as np
import more_itertools


# G = nx.read_edgelist("gnutella.edgelist", nodetype=int)
#
#
# for node in G.nodes:
#     G.nodes[node]['cost'] = 0
#     G.nodes[node]['depth'] = 0
#     G.nodes[node]['visited'] = False
#     G.nodes[node]['start_node'] = -1
#     G.nodes[node]['weight'] = 0
#     G.nodes[node]['influence'] = 0


def bfs(start_node, graph, weight, depth, start_id):
    queue = deque([(start_node, weight, depth, start_id)])  # 初始化队列，放入起始节点
    np.random.seed(0)

    while queue:
        node, weight, depth, start_id = queue.popleft()  # 从队列中取出一个节点

        if not graph.nodes[node]['visited']:
            p = random.uniform(0, 1)
            if p <= weight:
                graph.nodes[node]['visited'] = True
                graph.nodes[node]['depth'] = depth + 1
                graph.nodes[node]['start_node'] = start_id

                for neighbor in graph.neighbors(node):
                    queue.append((neighbor, graph.nodes[node]['weight'], graph.nodes[node]['depth'],
                                  start_id))


# for node in G.nodes:
#     #print(more_itertools.ilen(G.neighbors(node)))
#     G.nodes[node]['weight'] = 1 / more_itertools.ilen(G.neighbors(node))
#     G.nodes[node]['cost'] = more_itertools.ilen(G.neighbors(node))
#     #print(algo.core_number(G)[node])  #调用节点的core number

def IC(graph, seeds, repeat, pr):
    influence_all = []
    time_all = []
    cost = []
    for i in range(repeat):
        for node in graph.nodes:
            # if more_itertools.ilen(graph.neighbors(node)) != 0:
            #     graph.nodes[node]['weight'] = 1 / more_itertools.ilen(graph.neighbors(node))
            #     graph.nodes[node]['cost'] = more_itertools.ilen(graph.neighbors(node))
            # else:
            #     graph.nodes[node]['weight'] = 1
            #     graph.nodes[node]['cost'] = 10000000
            # K = [int(x) for x in input().split()]
            graph.nodes[node]['depth'] = 0
            graph.nodes[node]['visited'] = False
            graph.nodes[node]['start_node'] = -1
            graph.nodes[node]['influence'] = 0

        for seed in seeds:
            graph.nodes[seed]['visited'] = True

        for seed in seeds:
            for neighbor in graph.neighbors(seed):
                bfs(neighbor, graph, graph.nodes[seed]['weight'], graph.nodes[seed]['depth'], seed)

        influence = {}
        time = 0

        for seed in seeds:
            influence[seed] = 1

        for node in graph.nodes:
            if graph.nodes[node]['visited'] and graph.nodes[node]['start_node'] != -1:
                influence[graph.nodes[node]['start_node']] += 1
                if graph.nodes[node]['depth'] > time:
                    time = graph.nodes[node]['depth']
        influence_all.append(1/sum(influence.values()))
        cost.append(sum([pr[seed] for seed in seeds]))
        time_all.append(time)


    #
    # for seed in seeds:
    #     print(influence[seed])
    # print(sum(influence.values()))
    # print(sum([graph.nodes[seed]['cost'] for seed in seeds]))
    # print(time)
    return (sum(influence_all)/repeat), (sum(cost)/repeat), (sum(time_all)/repeat)




