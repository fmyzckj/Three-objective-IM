import numpy as np
import random
from collections import deque

class GraphNode:
    def __init__(self, node_id=None, neighbors=None):
        self.id = node_id
        self.neighbors = neighbors if neighbors is not None else []
        self.depth = 0
        self.visited = False
        self.cost = 0
        self.start_node = -1
        self.weight = 0
        self.influence = 0

    def add_neighbor(self, neighbor_node):
        self.neighbors.append(neighbor_node)

# BFS 函数
def bfs(start_node, weight, depth, start_id):
    queue = deque([(start_node, weight, depth, start_id)])  # 初始化队列，放入起始节点
    np.random.seed(0)

    while queue:
        node, weight, depth, start_id = queue.popleft()  # 从队列中取出一个节点

        if not node.visited:
            p = random.uniform(0, 1)
            if p <= weight:
                node.visited = True
                node.depth = depth + 1
                node.start_node = start_id

                for neighbor in node.neighbors:
                    queue.append((neighbor, node.weight, node.depth, node.start_node))

# 初始化图
n = 500
nodes = [GraphNode(node_id=i) for i in range(n)]
for line in open("twitter/BA500.edgelist"):
    u, v = map(int, line.split())
    nodes[u].add_neighbor(nodes[v])
    nodes[v].add_neighbor(nodes[u])

# 设置节点权重
for node in nodes:
    node.weight = 1 / len(node.neighbors)

print(nodes[0].neighbors)

# 随机选取 10 个节点
random_numbers = random.sample(range(n), 10)

print(random_numbers)

# 将选中的节点标记为已访问
for random_number in random_numbers:
    nodes[random_number].visited = True

# 从每个随机选择的节点开始进行 BFS
for random_number in random_numbers:
    for neighbor in nodes[random_number].neighbors:
        bfs(neighbor, nodes[random_number].weight, nodes[random_number].depth, nodes[random_number].id)

# 计算影响力
influence = [0 for i in range(n)]
time = 0

for node in nodes:
    if node.visited and node.start_node != -1:
        influence[node.start_node] += 1
        if node.depth > time:
            time = node.depth

# 输出影响力和最深的遍历时间
for random_number in random_numbers:
    print(influence[random_number])
print(time)



def IC(seeds, G):
    nodes = G.nodes
    for seed in seeds:
        nodes[seed].visited = True
    for seed in seeds:
        for neighbor in nodes[seed].neighbors:
            bfs(neighbor, nodes[seed].weight, nodes[seed].depth, nodes[seed].id)
    influence = [0 for i in range(n)]
    time = 0
    for node in nodes:
        if node.visited and node.start_node != -1:
            influence[node.start_node] += 1
            if node.depth > time:
                time = node.depth

