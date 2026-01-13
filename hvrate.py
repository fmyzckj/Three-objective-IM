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



def initial_all(filename,seeds_num):
    spreadunion = []
    varianceunion = []


    Spread = {}
    Variance = {}
    front_number = []

    count = 0
    number_of_seeds =0
    number_rate= {}

    number = []
    rate = 0
    f = open(filename, 'r')
    for line in f:
        if count % 5 == 1:
            temp = line.split(" seeds +")

            x = temp[0].split("nodes ")

            y = temp[1].split("rate")

            number_of_seeds = int(x[1])
            rate = float(y[0])
            if number_of_seeds not in number:
                number.append(number_of_seeds)


            if (number_of_seeds,rate) not in number_rate.keys():
                number_rate[(number_of_seeds,rate)] = 1
            else:
                number_rate[(number_of_seeds,rate)] += 1



        if count % 5 == 3:
            temp = line.strip("Spreadofseed = [")
            list = temp.strip("]\n")
            Spread[(number_of_seeds,rate,number_rate[(number_of_seeds,rate)])] = list
        if count % 5 == 4:
            temp = line.strip("Variance = [")
            list = temp.strip("]\n")
            Variance[(number_of_seeds,rate,number_rate[(number_of_seeds,rate)])] = list

        count += 1
    print(number_rate)


    sum_all_rate = 0
    for i in [0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1]:
        sum_all_rate += number_rate[(seeds_num,i)]



    for i in [0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1]:
        for j in range(number_rate[(seeds_num,i)]):
            templist = Spread[(seeds_num, i, j+1)].split(', ')
            Spreadofseed = []
            for x in templist:
                Spreadofseed.append(1/float(x))
            Varianceset = []
            templist = Variance[(seeds_num,i,j+1)].split(', ')
            for x in templist:
                Varianceset.append(float(x))
            spreadunion.append(Spreadofseed)
            varianceunion.append(Varianceset)
    return spreadunion,varianceunion,front_number,number_rate,sum_all_rate

seeds_num = 20

spreadunion, varianceunion, front_number,number_rate,sum_all_rate = initial_all("ImprovedNSGAIIfacebook.txt",seeds_num)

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

indexes = []
hvvalue = {}
for i in [0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1]:
    hvvalue[i] = 0



for i in range(sum_all_rate):
    rate = [0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1]
    sum = number_rate[(seeds_num,0.1)]
    j = 0
    if sum > i:
        j = 0
    else:
        while sum <= i:
            j += 1
            sum += number_rate[(seeds_num,rate[j])]


    hvvalue[rate[j]] += (hv.get_hyperVolume(Normalization(spreadunion[i],varianceunion[i])))

#s1,v1 = Spreadofseed4,Variance4
#s2,v2 = Spreadofseed3,Variance3
#s3,v3 = dot,V
#s4,v4 = Spreadofseed2,Variance2
print(hvvalue)

x = []
for i in [0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1]:
    x.append(hvvalue[i]/number_rate[(seeds_num,i)])
print(x)

fig = plt.scatter([0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1], x)

plt.xlabel('Rate', fontsize=15)
plt.ylabel('Hv value', fontsize=15)
plt.show()
