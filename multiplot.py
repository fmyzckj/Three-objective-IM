import matplotlib.pyplot as plt

def plot(spread,variance):
    '''figure, axis = plt.scatter()
    figure.tight_layout(pad=3)
    
    axis.plot(spread,variance,label='multigreedy')
    axis.set_xlabel("Spread")
    axis.set_ylabel("Variance")



    plt.legend()
    plt.show()'''
    Spread = [1/i for i in spread]
    plt.xlabel('Spread', fontsize=15)
    plt.ylabel('Variance', fontsize=15)
    plt.scatter(Spread, variance)
    plt.show()
    