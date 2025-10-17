import pygame
import random
import circle_or_line
from math import sqrt
from time import time_ns

shared:dict = {}
surfaces:list = []

# Load a training set from a file.
# The files are organized one training example per row. Each input value (and the expected output) is separated by a space.
def load_training_data(filename:str, input_count:int):
    training_set = []
    with open(filename, mode="r") as file:
        for line in file:
            if line[0] == '#':
                continue
            inputs = [1] # Bias neuron is always the first input.
            # Add the rest of the inputs.
            for i in range(input_count):
                inputs.append(float(line.split()[i]))
            expected_output = float(line.split()[-1])

            training_set.append((inputs, expected_output))
    return training_set  

# The 'meat' of the program is here, in the perceptron class.
# It operates by using a list of weights and an output to simulate nodes.
# (since we only need two layers and layer 2 only has one node, this works.)
class perceptron:
    def __init__(self, input_count:int, weights=None):
        self.inputs = [1]*(input_count+1) # Adding 1 for the bias neuron.

        # Randomize initial weights.
        if not weights:
            self.weights = []
            for _ in range(input_count + 1):
                self.weights.append(round(random.random()*2-1,1))
        else:
            self.weights = weights

        self.output = 0
    
    # See if the perceptron classifies a given training datum correctly.
    def test(self, inputs:list[float], expected_output:float):
        # Set the inputs
        for i in range(0, len(self.weights)):
            self.inputs[i] = inputs[i] * self.weights[i]

        # Sum and apply threshold
        self.output = sum(self.inputs)
        self.output = -(self.output <= 0) + (self.output > 0)

        # Get the error for the test
        return expected_output - self.output

    # Train the perceptron using a single training example (set of inputs and expected output)
    def train_single(self, inputs:list[float], expected_output:float, learning_rate:float):
        error = self.test(inputs, expected_output)
        for i, weight in enumerate(self.weights):
            delta_i = learning_rate * error * inputs[i]
            self.weights[i] += delta_i
        return error

    # Train all the way through the given training set, and return the number of incorrect responses.
    def train_epoch(self, training_set:list[tuple[list[float],float]], learning_rate:float):
        epoch_error = 0
        for training_example in training_set:
            epoch_error += (self.train_single(training_example[0], training_example[1], learning_rate) != 0)
        return epoch_error
    
    # Attempt to classify entries in a test set, and return the number of incorrect responses.
    def test_set(self, testing_set:list[tuple[list[float],float]]):
        test_errors = 0
        for test_example in testing_set:
            error = self.test(test_example[0], test_example[1])
            if error != 0:
                test_errors += 1
        return test_errors


# Used to generate surfaces for the gui display.
# I.E. get visual representations of the training data from the training files.
def training_set_to_surfaces(train_set:list[tuple[list[float],float]]):
    display_surface_list = []
    size = round(sqrt(len(train_set[0][0])))

    for item in train_set:
        if len(display_surface_list) >= 16:
            break

        # Basically just creates a blank image, then copies in black or white pixels
        #   depending on the file data.
        current_surf = pygame.Surface((size, size))
        pix_arr = pygame.PixelArray(current_surf)
        counter = 1
        for x in range(size):
            for y in range(size):
                if item[0][counter] == -1:
                    pix_arr[x][y] = 0
                else:
                    pix_arr[x][y] = 0xFFFFFF
                counter += 1
        display_surface_list.append(pix_arr.make_surface())

    return display_surface_list

# THREAD METHODS ------------------------------------------------------- #
# These methods are invoked by the driver module during thread creation.

def thread_generate_training_set(problem:str, test_count:int, train_count:int):
    global shared
    shared = {
        "surface":[],
        "training set":[],
        "testing set":[],
        "test count":test_count,
        "training count":train_count,
        "kill flag":False,
        "finished": False,
        "result string":"",
        }
    if problem == "brightness":
        # 4-block brightness
        shared["perceptron"] = perceptron(4)
        shared["problem"] = "brightness"
    else:
        # Shape classifier
        shared["perceptron"] = perceptron(256)
        shared["problem"] = "shapes"

    if shared["problem"] == "brightness":
        full_set = load_training_data("bright_trainer.txt", 4)

        # Since there are only ever 16 training samples, we want to shuffle them 
        #   so we don't get the same result every time.
        random.shuffle(full_set)
    else:
        circle_or_line.init_col(train_count + test_count, 16)
        full_set = load_training_data("col_trainer.txt", 256)
    
    shared["surface"] = training_set_to_surfaces(full_set)
    
    shared["training set"] = full_set[test_count:]
    shared["testing set"] = full_set[:test_count]
    shared["result string"] =  f"Generated {train_count} training examples and {test_count} testing examples."
    shared["finished"] = True


def thread_train_perceptron():
    shared["finished"] = False
    shared["kill flag"] = False

    start_time = time_ns()
    convergence = False
    epoch_count = 0

    # Run until the perceptron classifies everything in the training set correctly.
    while not convergence:
        if shared["kill flag"]:
            break
        convergence = shared["perceptron"].train_epoch(shared["training set"], 0.1) == 0
        epoch_count+= 1
    
    end_time = time_ns()
    total_time = end_time - start_time
    
    # break the time into minutes, seconds, milliseconds, and nanoseconds
    nanoseconds = total_time % 1_000_000
    total_time //= 1_000_000

    millis_portion = total_time % 1_000
    total_time //= 1_000

    seconds_portion = total_time % 60

    shared["result string"] = f"Converged in {epoch_count} epochs. Time: {seconds_portion}s, {millis_portion}ms, and {nanoseconds}ns"

    shared["finished"] = True

def thread_test_perceptron():
    shared["finished"] = False
    shared["kill flag"] = False

    test_errors = shared["perceptron"].test_set(shared["testing set"])
    shared["result string"] = f"Classified {len(shared['testing set'])} items with {test_errors} errors."

    shared["finished"] = True