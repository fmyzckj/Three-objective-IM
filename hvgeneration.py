#encoding=utf-8
'''
测试示例
'''
from hyperVolume import HyperVolume
import numpy as np
import matplotlib.pyplot as plt


object_number = 2 # 目标数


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
hv_generation = {}
gene = []

for i in range(1000):
    gene.append(i)

for x in gene:
    hv_generation[x] = []
def initial_all(filename):
    spreadunion = []
    varianceunion = []


    Spread = {}

    Variance = {}
    front_number = []
    gene = []

    for i in range(1000):
        gene.append(i)


    count = 0
    f = open(filename, 'r')
    for line in f:
        if count % 5 == 1:
            generation = line.strip("\n")

        if count % 5 == 2:
            number = line.strip("\n")
            front_number.append(int(number))
        if count % 5 == 3:
            temp = line.strip("Spreadofseed = [")
            list = temp.strip("]\n")
            Spread[(int(generation),int(count/5))] = list
        if count % 5 == 4:
            temp = line.strip("Variance = [")
            list = temp.strip("]\n")
            Variance[(int(generation),int(count/5))] = list

        count += 1

    print(count)
    for i in range(1000):
        templist = Spread[(gene[i],i)].split(', ')
        Spreadofseed = []
        for x in templist:
            Spreadofseed.append(1/float(x))
        Varianceset = []
        print(i)
        templist = Variance[(gene[i],i)].split(', ')
        for x in templist:
            Varianceset.append(float(x))
        spreadunion.append(Spreadofseed)
        varianceunion.append(Varianceset)
    return spreadunion,varianceunion,front_number,count

spreadunion, varianceunion, front_number,count= initial_all("ImprovedNSGAII5242nodes0rateeach1generation.txt")

obj1_min = get_min(spreadunion)
obj2_min = get_min(varianceunion)
obj1_max = get_max(spreadunion)
obj2_max = get_max(varianceunion)



def Normalization(Spread,Variace):
    global obj1_max
    global obj1_min
    global obj2_max
    global obj2_min
    num = len(Spread)
    normalized_seeds = np.ones((num,2))
    Spread = np.array(Spread)
    Variace = np.array(Variace)



    for i in range(num):

        normalized_seeds[i][0] = (Spread[i]-obj1_min)/(obj1_max-obj1_min)
        normalized_seeds[i][1] = (Variace[i]-obj2_min)/(obj2_max-obj2_min)

    return normalized_seeds.tolist()



hv = HyperVolume(object_number)



hvvalue = []
'''for i in range(int(count/5)):
    if (i+1) % 10 != 0:
        hv_generation[int((i+1)%10)*100].append(hv.get_hyperVolume(Normalization(spreadunion[i],varianceunion[i])))
    else:
        hv_generation[1000].append(hv.get_hyperVolume(Normalization(spreadunion[i],varianceunion[i])))
print(hv_generation)'''
for i in range(1000):
    hv_generation[i].append(hv.get_hyperVolume(Normalization(spreadunion[i],varianceunion[i])))

print(hv_generation)

#hvvalue.append(hv.get_hyperVolume(Normalization(spreadunion[i],varianceunion[i])))
#s1,v1 = Spreadofseed4,Variance4
#s2,v2 = Spreadofseed3,Variance3
#s3,v3 = dot,V
#s4,v4 = Spreadofseed2,Variance2
for i in gene:
    hvvalue.append(sum(hv_generation[i])/len(hv_generation[i]))



fig = plt.scatter(gene, hvvalue,label = "Net = facebook")


plt.xlabel('Generation', fontsize=15)
plt.ylabel('Hv value', fontsize=15)

plt.show()

'''fig2 = plt.scatter(gene, front_number, label="Networksize = 4000")


plt.xlabel('Generation', fontsize=15)
plt.ylabel('Front_numbers', fontsize=15)
plt.legend(loc = "upper left")
plt.show()'''