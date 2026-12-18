import matplotlib.pyplot as plt






        
#appends score to Scores.txt
def storer(n):
    with open('Scores.txt', 'a') as file:
        file.write(str(n) + '\n')

#retrieves highscore from Scores.txt
def get_highscore():
    with open('Scores.txt', 'r') as file:
        lines = file.readlines()
        if not lines:
            return 0
        scores = [int(line.strip()) for line in lines]
        quicksort(scores, 0, len(scores) - 1)
        return scores[-1]


#the two part recursive quicksort algorithm directly from the book
def partition(numbers, i, k):

    #finding the middle
    midpoint = i + (k - i) // 2
    pivot = numbers[midpoint]


    done = False
    l = i
    h = k
    while not done:
        
        #moving left and right until we find something out of place
        while numbers[l] < pivot:
            l = l + 1

        while pivot < numbers[h]:
            h = h - 1

        if l >= h:
            done = True
        else:
            
            #swapping places
            temp = numbers[l]
            numbers[l] = numbers[h]
            numbers[h] = temp
            l = l + 1
            h = h - 1
    return h



def quicksort(numbers, i, k):


    j = 0

    #base case
    if i >= k:
        return

    #partition the list
    j = partition(numbers, i, k)

    #recursion 
    #sort the left
    quicksort(numbers, i, j)
    #sort the right
    quicksort(numbers, j + 1, k)


#score plotter
def plot_scores():
    #read the scores
    with open('Scores.txt', 'r') as file:
        lines = file.readlines()
        #make the scores ints
        scores = [int(line.strip()) for line in lines]
    #plot the scores   
    plt.plot(scores, marker='o')
    plt.title('Score history')
    plt.xlabel('Attempt Number')
    plt.ylabel('Score')
    plt.grid(True)
    plt.show()