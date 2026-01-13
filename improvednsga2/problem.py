from improvednsga2.individual import Individual
import random
#from IC_single import IC_single_para
from IC_single import IC_single
from EDV import approx_EDV
#import time
from newIC import IC


class Problem:
    def __init__(self, g, k_range, weight, pr, variables_range):
        self.k_range = k_range
        self.variables_range = variables_range
        self.g = g
        self.weight = weight
        self.pr = pr


    def generate_individual(self, variable = True):
        individual = Individual()
        if variable:
            individual.k = random.randint(self.k_range[0], self.k_range[1])
        else:
            individual.k = int((self.k_range[0] + self.k_range[1]) /2)

        individual.features = random.sample(self.variables_range, individual.k)
        return individual

    def calculate_objectives(self, individual):
        # individual.objectives = approx_EDV(self.g, self.influence_single, individual.features, self.weight,)
        #individual.objectives = IC_single(self.g, individual.features, self.weight)
        # influence = approx_EDV(self.g, individual.features, self.weight)
        # _, cost, time = IC(self.g, individual.features, 2)
        # individual.objectives = influence, cost, time
        individual.objectives = IC(self.g, individual.features, 2, self.pr)




