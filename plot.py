import matplotlib.pyplot as plt

def plot(k,timeSet_G,influenceSet_G,timeSet_C,influenceSet_C):
    figure, axis = plt.scatter(2)
    figure.tight_layout(pad=3)
    
    axis[0].plot(k,timeSet_G,label='greedy')
    axis[0].plot(k,timeSet_C,label='celf')
    axis[0].set_xlabel("No. of seeds")
    axis[0].set_ylabel("Time")

    axis[1].plot(k,influenceSet_G,label='greedy')
    axis[1].plot(k,influenceSet_C,label='celf')
    axis[1].set_xlabel("No. of seeds")
    axis[1].set_ylabel("Influence Count")

    plt.legend()
    plt.show()
    