from improvednsga2.utils import NSGA2Utils
from improvednsga2.population import Population
import time
from networkx import algorithms as algos
import random

class Evolution:

    def __init__(self, problem, g, Nodes, core_number, dic, k_range, weights, algorithm , num_of_generations=1000, num_of_individuals=100, num_of_tour_participants=2, tournament_prob=0.9, mutaterate = 0.6):
        self.utils = NSGA2Utils(problem, g, Nodes, core_number, dic, k_range, weights, num_of_individuals, num_of_tour_participants, tournament_prob, mutaterate)
        self.population = None
        self.num_of_generations = num_of_generations
        self.num_of_individuals = num_of_individuals
        self.Nodes = Nodes
        self.g = g
        self.muterate = mutaterate
        self.Algorithms = ["NSGAII", "VariableCross", "VariableMutate", "Rank_Crossover", "Degree_rank_crossover"]
        self.algorithm = algorithm
        self.num_of_tour_particips = 2
        self.tournament_prob = 0.9

    def __choose_with_prob(self, prob):
        if random.random() <= prob:
            return True
        return False

    def __tournament(self, population):
        participants = random.sample(population.population, self.num_of_tour_particips)
        best = None
        max_influence = float('inf')
        for participant in participants:
            if best is None or (participant.objectives[0] < max_influence and self.__choose_with_prob(self.tournament_prob)):
                best = participant
                max_influence = participant.objectives[0]

        return best

    def evolve(self):
        if self.algorithm == 0:
            v = False
        else:
            v = True
        self.population = self.utils.create_initial_population(v)
        self.utils.fast_nondominated_sort(self.population)
        for front in self.population.fronts:
            self.utils.calculate_crowding_distance(front)

        children = self.utils.create_children(self.population, self.Algorithms[self.algorithm])
        # children2 = self.utils.create_children(self.population, self.Algorithms[2])

        #returned_population = None
        f = open(self.Algorithms[self.algorithm]+str(self.Nodes)+"nodes"+str(self.muterate)+"rate"+"each1generation.txt", "a")
        for i in range(self.num_of_generations):
            #start = time.time()
            self.population.extend(children)

            new_population = Population()
            front_num = 0
            self.utils.fast_nondominated_sort(self.population)
            while len(new_population) + len(self.population.fronts[front_num]) < self.num_of_individuals:
                self.utils.calculate_crowding_distance(self.population.fronts[front_num])
                new_population.extend(self.population.fronts[front_num])
                front_num += 1
            self.utils.calculate_crowding_distance(self.population.fronts[front_num])
            self.population.fronts[front_num].sort(key=lambda individual: individual.crowding_distance, reverse=True)
            new_population.extend(self.population.fronts[front_num][0:self.num_of_individuals-len(new_population)])
            # while len(new_population) < self.num_of_individuals:
            #     new_child = self.__tournament(self.population)
            #     if new_child not in new_population:
            #         new_population.append(new_child)


            #returned_population = self.population
            self.population = new_population
            self.utils.fast_nondominated_sort(self.population)
            for front in self.population.fronts:
                self.utils.calculate_crowding_distance(front)
            children = self.utils.create_children(self.population, self.Algorithms[self.algorithm])
            print("generation", i)
            print(len(self.population.fronts[0]))
            func = [i.objectives for i in self.population.fronts[0]]
            Spread = [1 / i[0] for i in func]
            Cost = [i[1] for i in func]
            Time = [i[2] for i in func]
            print("Spread of seed =", Spread)
            print("Cost =", Cost)
            print("Time =", Time)

            f.write("---------------------\n")
            f.write(str(i) + "\n")
            f.write(str(len(Spread))+'\n')

            f.write("Spread of seed = " + str(Spread) + "\n")
            f.write("Cost = " + str(Cost) + "\n")
            f.write("Time = " + str(Time) + "\n")

        self.utils.fast_nondominated_sort(self.population)
        # func = [i.objectives for i in self.population.population]
        # Spread = [1 / i[0] for i in func]
        # max_index = max(enumerate(Spread),key=lambda x:x[1])[0]

        # return [self.population.population[max_index]]

        return self.population.fronts[0]
