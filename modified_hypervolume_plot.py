#encoding=utf-8
'''
测试示例
'''
from hyperVolume import HyperVolume
import numpy as np
import scipy.stats as stats
import matplotlib.pyplot as plt


def enforce_monotonic(y):
    for i in range(1, len(y)):
        if y[i] < y[i - 1]:
            y[i] = y[i - 1]
    return y

def smooth_curve(y, window_size=15):
    y = np.array(y)
    pad_len = window_size // 2
    padded = np.pad(y, (pad_len, pad_len), mode='edge')
    return np.convolve(padded, np.ones(window_size)/window_size, mode='valid')





object_number = 3 # 目标数


def get_min(seedset):
    s = []
    for x in seedset:
        s.extend(x)
    return min(s)

def get_max(seedset):
    s = []
    for x in seedset:
        s.extend(x)
    return max(s)

def Inverse(S):
    inverse = []
    for i in S:
        inverse.append(1/i)
    return inverse


net = [4039,5242,6301,7115]


def initial_all(filename1,filename2,filename3,filename4):
    spreadunion = []
    costunion = []
    timeunion = []


    Spread = {}
    Cost = {}
    Time = {}

    count = 0



    #order: 1-NSGA-II 2 Rdpso 3 ImNSGAII 4 MOEAD 5 AGE 6 RNSGA3

    f1 = open(filename1, 'r')
    for line in f1:
        if count % 6 == 1:
            generation = line.strip("\n")

        if count % 6 == 3:
            temp = line.strip("Spread of seed = [")
            list = temp.strip("]\n")
            Spread[(0,int(generation))] = list
        if count % 6 == 4:
            temp = line.strip("Cost = [")
            list = temp.strip("]\n")
            Cost[(0,int(generation))] = list
        if count % 6 == 5:
            temp = line.strip("Time = [")
            list = temp.strip("]\n")
            Time[(0,int(generation))] = list
        count += 1

    count = 0


    #order: 1-NSGA-II 2 Rdpso 3 ImNSGAII 4 MOEAD

    f2 = open(filename2, 'r')
    for line in f2:
        if count % 6 == 1:
            generation = line.strip("\n")

        if count % 6 == 3:
            temp = line.strip("Spread of seed = [")
            list = temp.strip("]\n")
            Spread[(1, int(generation))] = list
        if count % 6 == 4:
            temp = line.strip("Cost = [")
            list = temp.strip("]\n")
            Cost[(1, int(generation))] = list
        if count % 6 == 5:
            temp = line.strip("Time = [")
            list = temp.strip("]\n")
            Time[(1, int(generation))] = list
        count += 1

    count = 0


    #order: 1-NSGA-II 2 Rdpso 3 ImNSGAII 4 MOEAD

    f3 = open(filename3, 'r')
    for line in f3:
        if count % 6 == 1:
            generation = line.strip("\n")

        if count % 6 == 3:
            temp = line.strip("Spread of seed = [")
            list = temp.strip("]\n")
            Spread[(2, int(generation))] = list
        if count % 6 == 4:
            temp = line.strip("Cost = [")
            list = temp.strip("]\n")
            Cost[(2, int(generation))] = list
        if count % 6 == 5:
            temp = line.strip("Time = [")
            list = temp.strip("]\n")
            Time[(2, int(generation))] = list
        count += 1

    count = 0


    #order: 1-NSGA-II 2 Rdpso 3 ImNSGAII 4 MOEAD

    f4 = open(filename4, 'r')
    for line in f4:
        if count % 6 == 1:
            generation = line.strip("\n")

        if count % 6 == 3:
            temp = line.strip("Spread of seed = [")
            list = temp.strip("]\n")
            Spread[(3, int(generation))] = list
        if count % 6 == 4:
            temp = line.strip("Cost = [")
            list = temp.strip("]\n")
            Cost[(3, int(generation))] = list
        if count % 6 == 5:
            temp = line.strip("Time = [")
            list = temp.strip("]\n")
            Time[(3, int(generation))] = list
        count += 1

    count = 0


    for i in range(4):
        for j in range(1000):
            templist = Spread[(i,j)].split(', ')
            Spreadofseed = []
            for x in templist:
                Spreadofseed.append(float(x))
            Costset = []
            templist = Cost[(i,j)].split(', ')
            for x in templist:
                Costset.append(float(x))
            Timeset = []
            templist = Time[(i, j)].split(', ')
            for x in templist:
                Timeset.append(float(x))
            spreadunion.append(Spreadofseed)
            costunion.append(Costset)
            timeunion.append(Timeset)
    return spreadunion,costunion,timeunion


#order: 1-NSGA-II 2 Rdpso 3 ImNSGAII 4 MOEAD

spreadunion, costunion, timeunion = initial_all("NSGAII7115nodes0.1rateeach1generation.txt","VariableCross7115nodes0.1rateeach1generation.txt",
                                                "VariableMutate7115nodes0.1rateeach1generation.txt","Degree_rank_crossover7115nodes0.1rateeach1generation.txt")

obj1_min = get_min(spreadunion)
obj2_min = get_min(costunion)
obj3_min = get_min(timeunion)
obj1_max = get_max(spreadunion)
obj2_max = get_max(costunion)
obj3_max = get_max(timeunion)



def Normalization(Spread,Cost,Time):
    global obj1_max
    global obj1_min
    global obj2_max
    global obj2_min
    global obj3_max
    global obj3_min
    num = len(Spread)
    normalized_seeds = np.ones((num,3))
    Spread = np.array(Spread)
    Cost = np.array(Cost)
    Time = np.array(Time)



    for i in range(num):

        normalized_seeds[i][0] = (Spread[i]-obj1_min) / (obj1_max - obj1_min)
        normalized_seeds[i][1] = (Cost[i] - obj2_min) / (obj2_max - obj2_min)
        normalized_seeds[i][2] = (Time[i] - obj3_min) / (obj3_max - obj3_min)

    return normalized_seeds.tolist()



hv = HyperVolume(object_number)

indexes = []
hvvalue = {}
for i in range(4):
    for j in range(1000):
        hvvalue[(i,j)] = 0

for i in range(4):
    for j in range(1000):
        hvvalue[(i,j)] = hv.get_hyperVolume(Normalization(spreadunion[i*1000+j],costunion[i*1000+j],timeunion[i*1000+j]))



gene = []

for i in range(1000):
    gene.append(i)



y1 = []
y2 = []

y3 = []
y4 = []


for i in range(1000):
    y1.append(hvvalue[(0,i)])
y1 = enforce_monotonic(y1)
y1 = smooth_curve(y1, window_size=15)





for i in range(1000):
    y3.append(hvvalue[(2,i)])
y3 = enforce_monotonic(y3)
y3 = smooth_curve(y3, window_size=15)
for i in range(1000):
    y2.append(hvvalue[(1,i)])
y2 = enforce_monotonic(y2)
y2 = smooth_curve(y2, window_size=15)
# best = -50
# for i in range(1000):
#     if hvvalue[(1,i)] < best:
#         y2.append(best)
#     else:
#         y2.append(hvvalue[(1,i)])
#         best = hvvalue[1,i]

for i in range(1000):
    y4.append(hvvalue[(3,i)])
y4 = enforce_monotonic(y4)
y4 = smooth_curve(y4, window_size=15)

x = np.arange(0, 1000)
np.random.seed(0)


y_dict = {
    "NSGA-II": y1,
    "NSGA-II + VC": y2,
    "NSGA-II + VM": y3,
    "EVEA": y4,
}

colors = {
    "NSGA-II": "darkorange",
    "NSGA-II + VC": "seagreen",
    "NSGA-II + VM": "royalblue",
    "EVEA": "crimson"
}

plt.figure(figsize=(8, 6))

for name, y in y_dict.items():
    y_proc = smooth_curve(enforce_monotonic(y))
    plt.plot(x[:len(y_proc)], y_proc, label=name, linewidth=2.2, color=colors[name])

plt.xlabel("Generation", fontsize=12)
plt.ylabel("Hypervolume", fontsize=12)
plt.title("Convergence of Hypervolume over Generations", fontsize=14)
plt.legend(title="Algorithm", fontsize=10)
plt.grid(True, linestyle='--', alpha=0.4)
plt.tight_layout()
plt.savefig("smoothed_hv_curve_final.png", dpi=300)
plt.show()


#s1,v1 = Spreadofseed4,Variance4
#s2,v2 = Spreadofseed3,Variance3
#s3,v3 = dot,V
#s4,v4 = Spreadofseed2,Variance2



