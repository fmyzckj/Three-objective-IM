from improvednsga2.population import Population
import random
import copy
import networkx as nx
import networkx.algorithms as algos
from collections import defaultdict
import time
import numpy as np

def sigmoid(x):
    return 1 / (1 + np.exp(-x))
def roulette_wheel_selection(elements, weights, total_weight):
    rand_num = random.uniform(0, total_weight)
    partial_sum = 0

    for element, weight in zip(elements, weights):
        partial_sum += weight

        if partial_sum >= rand_num:
            return element
def pairing(list1, list2,dic):
    pairings = {}

    for i in list1:
        min_distance = float('inf')
        closest_indices = 0
        temp_key = 0
        for j in list2:
            distance = np.linalg.norm(dic[i] - dic[j])
            if distance < min_distance:
                min_distance = distance
                temp_key = j
            pairings[i] = temp_key


    reverse_dict = defaultdict(list)

    # 将原始字典的键值对颠倒存储到 reverse_dict 中
    for key, value in pairings.items():
        reverse_dict[value].append(key)

    pair = []

    for key, value in reverse_dict.items():
        if len(value) > 1:
            min_distance = float('inf')
            for i in value:
                distance = np.linalg.norm(dic[i] - dic[key])
                if distance < min_distance:
                    min_distance = distance
                    min_index = i
            pair.append((min_index, key))
        else:
            pair.append((value[0], key))

    for node in list1:
        if node not in [x[0] for x in pair]:
            pair.append((node, None))
    for node in list2:
        if node not in [x[1] for x in pair]:
            pair.append((None, node))

    # keys_list = list(set(list1 + list2))
    # founded_index = []
    # sortedpair = []
    # zero = keys_list[0]
    # keys_list = sorted(keys_list, key=lambda x: np.linalg.norm(dic[keys_list.index(x)] - dic[keys_list.index(zero)]))
    #
    #
    # for number_to_find in keys_list:
    #     repeat = False
    #     find_index = None
    #     for index, item in enumerate(pair):
    #         if number_to_find in item:
    #             find_index = index
    #             if find_index not in founded_index:
    #                 founded_index.append(find_index)
    #             else:
    #                 repeat = True
    #             break
    #     if not repeat:
    #         sortedpair.append(pair[find_index])

    return pair

class NSGA2Utils:

    def __init__(self, problem, g, Nodes, core_numer, dic, k_range, weights, num_of_individuals=100,
                 num_of_tour_particips=2, tournament_prob=0.9, mutate_rate=0.6):

        self.problem = problem
        self.num_of_individuals = num_of_individuals
        self.num_of_tour_particips = num_of_tour_particips
        self.tournament_prob = tournament_prob
        self.weights = weights
        self.core_number = core_numer
        self.sumweights = sum(self.weights)
        self.num_of_nodes = Nodes
        self.mutate_rate = mutate_rate
        self.k_range = k_range
        self.g = g
        self.dic = dic

    def create_initial_population(self, v):
        population = Population()
        for _ in range(self.num_of_individuals):
            individual = self.problem.generate_individual(variable=v)
            self.problem.calculate_objectives(individual)
            population.append(individual)
        return population

    def fast_nondominated_sort(self, population):
        population.fronts = [[]]
        for individual in population:
            individual.domination_count = 0
            individual.dominated_solutions = []
            for other_individual in population:
                if individual.dominates(other_individual):
                    individual.dominated_solutions.append(other_individual)
                elif other_individual.dominates(individual):
                    individual.domination_count += 1
            if individual.domination_count == 0:
                individual.rank = 0
                population.fronts[0].append(individual)
        i = 0
        while len(population.fronts[i]) > 0:
            temp = []
            for individual in population.fronts[i]:
                for other_individual in individual.dominated_solutions:
                    other_individual.domination_count -= 1
                    if other_individual.domination_count == 0:
                        other_individual.rank = i + 1
                        temp.append(other_individual)
            i = i + 1
            population.fronts.append(temp)

    def calculate_crowding_distance(self, front):
        if len(front) > 0:
            solutions_num = len(front)
            for individual in front:
                individual.crowding_distance = 0

            for m in range(len(front[0].objectives)):
                front.sort(key=lambda individual: individual.objectives[m])
                front[0].crowding_distance = 10 ** 9
                front[solutions_num - 1].crowding_distance = 10 ** 9
                m_values = [individual.objectives[m] for individual in front]
                scale = max(m_values) - min(m_values)
                if scale == 0: scale = 1
                for i in range(1, solutions_num - 1):
                    front[i].crowding_distance += (front[i + 1].objectives[m] - front[i - 1].objectives[m]) / scale

    def crowding_operator(self, individual, other_individual):
        if (individual.rank < other_individual.rank) or \
                ((individual.rank == other_individual.rank) and (
                        individual.crowding_distance > other_individual.crowding_distance)):
            return 1
        else:
            return -1

    def create_children(self, population, algorithms):
        children = []
        while len(children) < len(population):
            parent1 = self.__tournament(population)
            parent2 = parent1

            while parent1 == parent2:
                parent2 = self.__tournament(population)

            if algorithms == "NSGAII":
                child1, child2 = self.__one_point_crossover(parent1, parent2,variable=False)
                self.__mutate(child1, self.mutate_rate)
                self.__mutate(child2, self.mutate_rate)
                self.problem.calculate_objectives(child1)
                self.problem.calculate_objectives(child2)
                children.append(child1)
                children.append(child2)
            if algorithms == "VariableCross":
                child1, child2 = self.__variable_crossover(parent1, parent2, self.k_range)
                self.__mutate(child1, self.mutate_rate)
                self.__mutate(child2, self.mutate_rate)
                self.problem.calculate_objectives(child1)
                self.problem.calculate_objectives(child2)
                children.append(child1)
                children.append(child2)
            if algorithms == "VariableMutate":
                child1, child2 = self.__one_point_crossover(parent1, parent2)
                self.__variable_mutate(child1, self.k_range)
                self.__variable_mutate(child2, self.k_range)
                self.problem.calculate_objectives(child1)
                self.problem.calculate_objectives(child2)
                children.append(child1)
                children.append(child2)
            if algorithms == "Rank_Crossover":
                child1, child2 = self.__rank_crossover(parent1, parent2, self.g, 0.1, self.k_range)
                self.__mutate(child1, self.mutate_rate)
                self.__mutate(child2, self.mutate_rate)
                self.problem.calculate_objectives(child1)
                self.problem.calculate_objectives(child2)
                children.append(child1)
                children.append(child2)
            if algorithms == "Degree_rank_crossover":
                child1, child2 = self.__degree_rank_crossover(parent1, parent2, self.g, 0.3, self.k_range)
                # self.__roulette_mutate(child1, self.g, self.mutate_rate)
                # self.__roulette_mutate(child2, self.g, self.mutate_rate)
                # self.__mutate(child1, self.mutate_rate)
                # self.__mutate(child2, self.mutate_rate)
                self.__variable_mutate(child1, self.k_range)
                self.__variable_mutate(child2, self.k_range)
                # print(len(child1.features))
                # degree = []
                # core = []
                # for i in child1.features:
                #     degree.append(self.g.degree(i))
                #     core.append(self.core_number[i])
                # print("---")
                # print(degree)
                # print(core)
                # print(len(child2.features))
                # degree = []
                # core = []
                # for i in child2.features:
                #     degree.append(self.g.degree(i))
                #     core.append(self.core_number[i])
                # print("---")
                # print(degree)
                # print(core)
                # self.__degree_rank_mutation(child1, self.g, self.k_range)
                # self.__degree_rank_mutation(child2, self.g, self.k_range)
                self.problem.calculate_objectives(child1)
                self.problem.calculate_objectives(child2)
                children.append(child1)
                children.append(child2)
        return children

    def __mutate(self, child, muterate):
        num_of_features = len(child.features)
        for i in range(num_of_features):
            if random.random() < muterate:
                x = copy.deepcopy(child.features)
                new_node = random.choice(x)
                while new_node in x:
                    new_node = random.choice(range(self.num_of_nodes))
                child.features[i] = new_node
        child.features = list(set(child.features))
        while len(child.features) != num_of_features:
            if len(child.features) < num_of_features:
                child.features.append(random.choice(range(self.num_of_nodes)))
                child.features = list(set(child.features))
            else:
                child.features.remove(random.choice(child.features))


    def __roulette_mutate(self, child, g, muterate):
        num_of_features = len(child.features)

        for i in range(num_of_features):
            if random.random() < muterate:
                x = copy.deepcopy(child.features)
                new_node = random.choice(x)
                while new_node in x:
                    new_node = roulette_wheel_selection(g.nodes, self.weights, self.sumweights)
                child.features[i] = new_node
        child.features = list(set(child.features))
        while len(child.features) != num_of_features:
            if len(child.features) < num_of_features:
                x = copy.deepcopy(child.features)
                new_node = random.choice(x)
                while new_node in x:
                    new_node = roulette_wheel_selection(g.nodes, self.weights, self.sumweights)
                child.features.append(new_node)
                child.features = list(set(child.features))
            else:
                min_degree_rank = float('inf')
                del_node = None
                for node in child.features:
                    if self.core_number[node] < min_degree_rank:
                        min_degree_rank = self.core_number[node]
                        del_node = node
                index = child.features.index(del_node)
                del child.features[index]


    def __one_point_crossover(self, individual1, individual2, variable=True):
        crosspoint = random.randint(1, min(individual1.k, individual2.k))
        child1 = self.problem.generate_individual()
        child2 = self.problem.generate_individual()

        x = copy.deepcopy(individual1.features)
        y = copy.deepcopy(individual2.features)

        child1_new = individual1.features[:crosspoint] + individual2.features[crosspoint:]
        child2_new = individual2.features[:crosspoint] + individual1.features[crosspoint:]

        if variable:
            if len(child1_new) == individual1.k:
                child1.features = child1_new
                child2.features = child2_new
            else:
                child1.features = child2_new
                child2.features = child1_new
        else:
            child1.features = child1_new
            child2.features = child2_new

        child1.features = list(set(child1.features))
        child2.features = list(set(child2.features))
        while len(child1.features) != individual1.k:
            if len(child1.features) < individual1.k:
                child1.features.append(random.choice(range(self.num_of_nodes)))
                child1.features = list(set(child1.features))
            else:
                child1.features.remove(random.choice(child1.features))
        while len(child2.features) != individual2.k:
            if len(child2.features) < individual2.k:
                child2.features.append(random.choice(range(self.num_of_nodes)))
                child2.features = list(set(child2.features))
            else:
                child2.features.remove(random.choice(child2.features))

        return child1, child2

    def __variable_mutate(self, child, k_range):
        strategy = ['mutate', 'add', 'delete']
        if len(child.features) <= k_range[0]:
            strategy = ['mutate', 'add']
        elif len(child.features) >= k_range[1] - 1:
            strategy = ['mutate', 'delete']

        x = random.sample(strategy, 1)
        if x[0] == 'mutate':
            mutate_node = random.sample(child.features, 1)
            index = child.features.index(mutate_node[0])
            x = copy.deepcopy(child.features)
            new_node = random.choice(x)
            while new_node in x:
                new_node = random.choice(range(self.num_of_nodes))
            child.features[index] = new_node

        elif x[0] == 'add':
            x = copy.deepcopy(child.features)
            new_node = random.choice(x)
            while new_node in x:
                new_node = random.choice(range(self.num_of_nodes))
            child.features.append(new_node)

        elif x[0] == 'delete':
            del_node = random.sample(child.features, 1)
            index = child.features.index(del_node[0])
            del child.features[index]

    def __variable_crossover(self, individual1, individual2, k_range):
        crosspoint1 = random.randint(1, individual1.k)
        crosspoint2 = random.randint(1, individual2.k)

        k1 = individual2.k - crosspoint2 + crosspoint1
        k2 = individual1.k - crosspoint1 + crosspoint2

        child1 = self.problem.generate_individual(variable=False)
        child2 = self.problem.generate_individual(variable=False)

        x = copy.deepcopy(individual1.features)
        y = copy.deepcopy(individual2.features)

        child1_new = individual1.features[:crosspoint1] + individual2.features[crosspoint2:]
        child2_new = individual2.features[:crosspoint2] + individual1.features[crosspoint1:]

        if len(child1_new) == individual1.k:
            child1.features = child1_new
            child2.features = child2_new
        else:
            child1.features = child2_new
            child2.features = child1_new

        child1.features = list(set(child1.features))
        child2.features = list(set(child2.features))
        while len(child1.features) != k1:
            if len(child1.features) < k1:
                child1.features.append(random.choice(range(self.num_of_nodes)))
                child1.features = list(set(child1.features))
            else:
                child1.features.remove(random.choice(child1.features))
        while len(child2.features) != k2:
            if len(child2.features) < k2:
                child2.features.append(random.choice(range(self.num_of_nodes)))
                child2.features = list(set(child2.features))
            else:
                child2.features.remove(random.choice(child2.features))

        if len(child1.features) < k_range[0]:
            while len(child1.features) < k_range[0]:
                child1.features.append(random.choice(range(self.num_of_nodes)))
                child1.features = list(set(child1.features))
        elif len(child1.features) > k_range[1]:
            while len(child1.features) > k_range[1]:
                del child1.features[random.randint(0, len(child1.features) - 1)]

        if len(child2.features) < k_range[0]:
            while len(child2.features) < k_range[0]:
                child2.features.append(random.choice(range(self.num_of_nodes)))
                child2.features = list(set(child2.features))
        elif len(child2.features) > k_range[1]:
            while len(child2.features) > k_range[1]:
                del child2.features[random.randint(0, len(child2.features) - 1)]

        return child1, child2

    def __rank_crossover(self, individual1, individual2, g, crossrate, k_range):
        child1 = self.problem.generate_individual()
        child2 = self.problem.generate_individual()
        child_new1 = []
        child_new2 = []
        dict1 = {}
        dict2 = {}
        core_number = algos.core_number(g)
        for node1 in individual1.features:
            key = core_number[node1]
            value = dict1.get(key)
            if value is None:
                dict1[key] = [node1]
            else:
                dict1[key].append(node1)
        for node2 in individual2.features:
            key = core_number[node2]
            value = dict2.get(key)
            if value is None:
                dict2[key] = [node2]
            else:
                dict2[key].append(node2)

        keys_list = list(set(list(dict1.keys()) + list(dict2.keys())))

        for key in keys_list:
            if key in dict1.keys() and key in dict2.keys():
                if random.random() < crossrate:
                    child_new1 += dict2[key]
                    child_new2 += dict1[key]
                else:
                    child_new1 += dict1[key]
                    child_new2 += dict2[key]
            elif key in dict1.keys() and key not in dict2.keys():
                if random.random() < crossrate:
                    child_new2 += dict1[key]
                else:
                    child_new1 += dict1[key]
            elif key not in dict1.keys() and key in dict2.keys():
                if random.random() < crossrate:
                    child_new1 += dict2[key]
                else:
                    child_new2 += dict2[key]

        child1.features = list(set(child_new1))
        child2.features = list(set(child_new2))
        #print(len(child1.features), len(child2.features))
        short1 = False
        short2 = False
        long1 = False
        long2 = False



        if len(child1.features) < k_range[0]:
            while len(child1.features) < k_range[0]:
                child1.features.append(random.choice(range(self.num_of_nodes)))
                child1.features = list(set(child1.features))
            #print('1 too short')
            short1 = True

        elif len(child1.features) > k_range[1]:
            while len(child1.features) > k_range[1]:
                del child1.features[random.randint(0, len(child1.features) - 1)]
            #print('1 too long')
            long1 = True


        if len(child2.features) < k_range[0]:
            while len(child2.features) < k_range[0]:
                child2.features.append(random.choice(range(self.num_of_nodes)))
                child2.features = list(set(child2.features))
            #print('2 too short')
            short2 = True

        elif len(child2.features) > k_range[1]:
            while len(child2.features) > k_range[1]:
                del child2.features[random.randint(0, len(child2.features) - 1)]
            #print('2 too long')
            long2 = True
        # if (short1 and long2) or (short2 and long1):
        #     print(individual1.features, individual2.features)

        return child1, child2

    '''def __get_delta(self):
        u = random.random()
        if u < 0.5:
            return u, (2*u)**(1/(self.mutation_param + 1)) - 1
        return u, 1 - (2*(1-u))**(1/(self.mutation_param + 1))'''

    def __degree_rank_crossover(self, individual1, individual2, g, crossrate, k_range):
        child1 = self.problem.generate_individual()
        child2 = self.problem.generate_individual()
        min_length = min(len(individual1.features), len(individual2.features))

        centrality1_dict = {}
        centrality2_dict = {}
        centrality1 = []
        centrality2 = []
        child_new1 = []
        child_new2 = []
        core_number = algos.core_number(g)
        # for node in individual1.features:
        #     if g.nodes[node]['centrality'] not in centrality1_dict:
        #         centrality1_dict[g.nodes[node]['centrality']] = [node]
        #     else:
        #         centrality1_dict[g.nodes[node]['centrality']].append(node)
        #     centrality1.append(g.nodes[node]['centrality'])
        # for node in individual2.features:
        #     if g.nodes[node]['centrality'] not in centrality2_dict:
        #         centrality2_dict[g.nodes[node]['centrality']] = [node]
        #     else:
        #         centrality2_dict[g.nodes[node]['centrality']].append(node)
        #     centrality2.append(g.nodes[node]['centrality'])

        all_pairs = pairing(individual1.features, individual2.features, self.dic)

        numbers = list(range(1, len(all_pairs)))
        crosspoint = random.randint(1, min(min_length, len(all_pairs))-1)

        selected_numbers = random.sample(numbers, crosspoint)
        sliced_lists = []
        start_index = 0
        for index in selected_numbers:
            end_index = index + 1
            sliced_lists.append(all_pairs[start_index:end_index])
            start_index = end_index
        # 处理最后一个部分
        sliced_lists.append(all_pairs[end_index:])
        for part in sliced_lists:
            part1 = []
            part2 = []
            for element in part:
                if element[0] is not None:
                    part1.append(element[0])
                if element[1] is not None:
                    part2.append(element[1])
            if random.random() < crossrate:
                child_new1.extend(part1)
                child_new2.extend(part2)
            else:
                child_new1.extend(part2)
                child_new2.extend(part1)

        child1.features = list(set(child_new1))
        child2.features = list(set(child_new2))


        if len(child1.features) < k_range[0]:
            while len(child1.features) < k_range[0]:
                x = copy.deepcopy(child1.features)
                new_node = random.choice(x)
                while new_node in x:
                    new_node = random.choice(range(self.num_of_nodes))
                child1.features.append(new_node)

                child1.features = list(set(child1.features))
        elif len(child1.features) > k_range[1]:
            while len(child1.features) > k_range[1]:
                del child1.features[random.randint(0, len(child1.features) - 1)]
                # min_degree_rank = float('inf')
                # del_node = None
                # for node in child1.features:
                #     if core_number[node] < min_degree_rank:
                #         min_degree_rank = core_number[node]
                #         del_node = node
                # index = child1.features.index(del_node)
                # del child1.features[index]

        if len(child2.features) < k_range[0]:
            while len(child2.features) < k_range[0]:
                x = copy.deepcopy(child2.features)
                new_node = random.choice(x)
                while new_node in x:
                    new_node = random.choice(range(self.num_of_nodes))
                child2.features.append(new_node)
                child2.features = list(set(child2.features))
        elif len(child2.features) > k_range[1]:
            while len(child2.features) > k_range[1]:
                del child2.features[random.randint(0, len(child2.features) - 1)]
                # min_degree_rank = float('inf')
                # del_node = None
                # for node in child2.features:
                #     if core_number[node] < min_degree_rank:
                #         min_degree_rank = core_number[node]
                #         del_node = node
                # index = child2.features.index(del_node)
                # del child2.features[index]
        return child1,child2

    def __degree_rank_mutation(self, child, g, k_range):
        strategy = ['mutate', 'add', 'delete']
        #strategy = ['mutate', 'add']
        #strategy = ['mutate', 'delete']
        #strategy = ['add', 'delete']
        if len(child.features) <= k_range[0]:
            strategy = ['mutate', 'add']
        elif len(child.features) >= k_range[1] - 1:
            strategy = ['mutate', 'delete']

        x = random.sample(strategy, 1)
        if x[0] == 'mutate':
            min_degree_rank = 0
            del_node = None
            for node in child.features:
                if self.core_number[node] > min_degree_rank:
                    min_degree_rank = self.core_number[node]
                    del_node = node
            index = child.features.index(del_node)
            del child.features[index]
            x = copy.deepcopy(child.features)
            new_node = random.choice(x)
            while new_node in x:
                new_node = roulette_wheel_selection(g.nodes, self.weights, self.sumweights)
            child.features.append(new_node)

        elif x[0] == 'add':

            x = copy.deepcopy(child.features)
            new_node = random.choice(x)
            while new_node in x:
                new_node = roulette_wheel_selection(g.nodes, self.weights, self.sumweights)
            child.features.append(new_node)

        elif x[0] == 'delete':
            min_degree_rank = 0
            del_node = None
            for node in child.features:
                if self.core_number[node] > min_degree_rank:
                    min_degree_rank = self.core_number[node]
                    del_node = node
            index = child.features.index(del_node)
            del child.features[index]


        # dict_long = {}
        # if len(individual1.features) == long:
        #     for node in individual1.features:
        #         dict_long[node] = []
        #     for node in individual2.features:
        #         min_range = 10
        #         temp = 0
        #         for i in range(len(individual1.features)):
        #             if abs(g.nodes[node]['centrality'] -
        #                    g.nodes[individual1.features[i]]['centrality']) < min_range:
        #                 temp = i
        #                 min_range = abs(g.nodes[node]['centrality'] - g.nodes[individual1.features[i]]['centrality'])
        #         dict_long[individual1.features[temp]].append(node)
        #
        # else:
        #     for node in individual2.features:
        #         dict_long[node] = []
        #     for node in individual1.features:
        #         min_range = 10
        #         temp = 0
        #         for i in range(len(individual2.features)):
        #             if abs(g.nodes[node]['centrality'] -
        #                    g.nodes[individual2.features[i]]['centrality']) < min_range:
        #                 temp = i
        #                 min_range = abs(g.nodes[node]['centrality'] - g.nodes[individual2.features[i]]['centrality'])
        #         dict_long[individual2.features[temp]].append(node)
        # sorted_keys = sorted(dict_long.keys())
        # for i in range(len(sorted_keys)):


    def __tournament_single(self, population):
        participants = random.sample(population.population, self.num_of_tour_particips)
        best = None
        max_influence = float('inf')
        for participant in participants:
            if best is None or (participant.objectives[0] < max_influence and self.__choose_with_prob(self.tournament_prob)):
                best = participant
                max_influence = participant.objectives[0]

        return best


    def __tournament(self, population):
        participants = random.sample(population.population, self.num_of_tour_particips)
        best = None
        for participant in participants:
            if best is None or (
                    self.crowding_operator(participant, best) == 1 and self.__choose_with_prob(self.tournament_prob)):
                best = participant

        return best

    def __choose_with_prob(self, prob):
        if random.random() <= prob:
            return True
        return False
