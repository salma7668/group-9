# task 7
### Our package contains two main nodes
- Brain node  (action client)
- Movement node (action server)


#### Brain node 
- solves the maze through sequence of moves
- calls the toggle wall service 
- move by calling the movement actions from the movement node


#### Movement node 
- Move by distance X action
- Rotate by Yaw action
- knows when to stop when reached the intended distance from odom
 
run both nodes after running the simulation 
bash:
(movement node)
ros2 run first_pkg move 
(brain node)
ros2 run first_pkg brain 
