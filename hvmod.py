import os
gene = []

for i in range(1000):
    gene.append(i)

print(gene)
count = 0
f1 = open("rdpso7115each1generation.txt", 'r')
f2 = open("rdpso7115each2generation.txt", 'a')

for line in f1:
    if count % 5 == 1:
        x = count / 5
        if x > 999:
            x = x % 1000
        line = line.replace("0.0",str(int(x)))
    f2.write(line)
    count += 1