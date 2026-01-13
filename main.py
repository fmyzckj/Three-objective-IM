import time
from igraph import *
from greedy import greedy
from celf import celf
from plot import plot

edges = []
for line in open("12831.edges"):
    u, v= line.split()
    edges.append((int(u), int(v)))

g = Graph(edges)


itr = int(input("Enter the number of iterations : "))
print("Enter the values of k seperated by space : ")
k = [int(x) for x in input().split()]
mc = int(input("Enter the value of mc : "))

timeSet_G = []
influenceSet_G = []
timeSet_C = []
influenceSet_C = []

for i in k:

    print ('\nPlease wait for the next k output...')
    print ('\nCalculating...\n')
    
    grS,grSpread,grTimelapse = greedy(g,i,0.5,mc)
    timeSet_G.append(sum(grTimelapse))
    influenceSet_G.append(sum(grSpread))
    
    celfS,celfSpread,celfTimelapse,celfLookup = celf(g,i,0.5,mc)
    timeSet_C.append(sum(celfTimelapse))
    influenceSet_C.append(sum(celfSpread))
    
    print ("For the value of k = ",i)
    print ('\nGREEDY\n')
    print ('Seed Nodes = ',grS)
    print ('Spread of each seed = ',grSpread)
    print ('Time Taken = ',grTimelapse)
    print ('\nCELF\n')
    print ('Seed Nodes = ',celfS)
    print ('Spread of each seed = ',celfSpread)
    print ('Time Taken = ',celfTimelapse)
    print ('Lookups = ',celfLookup)
    

plot(k,timeSet_G,influenceSet_G,timeSet_C,influenceSet_C)

