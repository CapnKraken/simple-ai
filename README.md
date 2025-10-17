## Simple Perceptron
This was an assignment for an introductory AI class at KSU.  
  
The task was to make a perceptron (single-layer neural net) to solve a problem of our choosing.  
I chose to make a rudimentary image classifier. The program generates a random set of circles or lines, and then trains the perceptron to distinguish the two.  

| Item | Purpose |
| ---- | ------- |
| gui_driver.py | The entry point for the program. Controls the user interface. |
| circle_or_line.py | Generates the training and testing data for the image classifier. |
| perceptron.py | Contains the neural network programming. |