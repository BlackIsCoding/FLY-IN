*This project has been created as part of the 42 curriculum by akoudri*

# Description:

### **Fly-in** is a cool project in wich you have to deliver a number of drones from a start point to a destination point with the least number of turns, it includes many obstactles that will challnege the implemented algorithm like zone types: normal cost 1 turn , blocked shouldn't be entered, and restricted cost 2 turns and in addition the drones needs to be distributed in many paths.

                "Your task is to design a system that efficiently routes a fleet of drones from a central
                base (start) to a target location (end), while navigating this dynamic network under a set of strict constraints and optimization goals."
### it's a basically a graph problem and the maps provided in the subject are undirected weighted graphs.

# INSTRUCTION:

### In order to execute , first type the command 'make install' to install the necessary dependencies and setup the virtual environment, after that type the command 'make run' wich will run it with a default map if you are in a virtual environment else it will list 3 steps to follow inorder to run the virtual environment and execute the script diretly and as output you will see a simualtion of the drones moves in each turn with the total turns, in order to change the map just go to the map.txt file and change as you like, after executing you will be asked if you want to run the visualization for the subject's maps, choice you can do by entering the map's name but be careful , the visualization is only available for the EASY-MEDIUM maps.
### Note : for the maps with higher than 10 drones the simulation output might not be comfortable, in that case you will be asked if you want simulation 1 or 2 pick 2

# Resources:
### This project was big and there are multiple resources that helped me alot:

### -**Abdul Bari** and **Jenny's lectures** : These two youtube channels helped me alot to understand  Djikstra's algorithm wich was complicated at first but with their help it's easy, here are the links:
### Abdul Bari's channel: https://youtube.com/@abdul_bari?si=Edj4WHSN7hCtXbQv
### Jenny's lectures channel: https://youtube.com/@jennyslecturescsit?si=Qd4LTO7-Ytrgg4u_
### -GeeksforGeeks and multiple online resources: i can't memorize all the websites , but GeeksforGeeks was helpful in teaching me about new data structures as Graph , and min-heap
### GeeksforGeeeks link: https://www.geeksforgeeks.org/
### -AI was used in this project for assistancy, it helps alot in understanding the subject clearly and giving answer i don't find anywhere else


# Additional sections:

## 1 - a detailed description of the algorithm choices and implementation strategy:
### my pick was Djikstra's algorithm simply because it fits the project nature, the maps in the project are undirected weighted graphs, wich means you won't only have to find the shortest path based on the number of zones as a criteria like the BFS do , we have to find the shortest path based on the cost so Djikstra' algorithm is designed to work in these type of graphs , in addition it's implementation is easy , my implementation is simple start from a source node, check neighbors zones do the relaxation if possible and go with the cheapest zone as the next zone repeat until you find the destination, when i get a path i make it expensive so next time i get the second cheapest path and so on

## 2 - Documentation of the visual representation features and how they enhance the user experience:
### the visual representation is so helpful for the user it makes him track the drones easily , the way i did was using Canva and work here with ready vedios, i tried to do it in pixel art to make it look cozy