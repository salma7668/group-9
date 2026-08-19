#! /usr/bin/env python3
import math
import time
import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from nav_msgs.msg import Odometry
from rclpy.action import ActionServer
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
import time
import math
from first_pkg.action import MoveX, MoveYaw

class actionServer(Node):
    def __init__(self):
        super().__init__("actionServer")
        self.callback_group = ReentrantCallbackGroup()
        self.publisher_ = self.create_publisher(Twist,'/cmd_vel' ,10)
        self.subscrib_odom = self.create_subscription(
            Odometry, '/odom', self.current_pose, 10,
            callback_group=self.callback_group
        )
        self.Pose = (0.0,0.0)
        self.current_yaw = 0.0
        self.get_logger().info("started")
        self._action_Server=ActionServer(
            self, MoveX, '/move_robot', self.execute_callback,
            callback_group=self.callback_group
        )
        self._yaw_action_server = ActionServer(
            self, MoveYaw, '/rotate_robot', self.execute_yaw_callback,
            callback_group=self.callback_group
        )
        self.get_logger().info("Action server started")

    def execute_callback(self,goal_handle):
        distance = goal_handle.request.distance
        
        self.get_logger().info("Received distance")
        while self.Pose is None and rclpy.ok():
            time.sleep(0.1)

        if self.Pose is None:
            goal_handle.abort()
            result = MoveX.Result()
            result.success = False
            return result

        self.moveX(distance,goal_handle)
        goal_handle.succeed()
        
      
        result=MoveX.Result()
        result.success=True
        return result

    def execute_yaw_callback(self, goal_handle):
        angle = goal_handle.request.angle
        self.get_logger().info("Received yaw angle")

        success = self.moveYaw(angle, goal_handle)
        if goal_handle.is_cancel_requested:
            goal_handle.canceled()
        else:
            goal_handle.succeed()

        result = MoveYaw.Result()
        result.success = success and not goal_handle.is_cancel_requested
        return result



    def moveX(self,x,goal_handle):
        #implement action not just a function 
        start_x=self.Pose[0]
        start_y=self.Pose[1]
        controlVel=Twist()
            
        controlVel.linear.x=0.5                                                                                                    
        controlVel.linear.y=0.0
        controlVel.linear.z=0.0
        while rclpy.ok():
            distance_moved=math.sqrt((self.Pose[0]-start_x)**2 + (self.Pose[1]-start_y)**2)

            feedback_msg=MoveX.Feedback()
            feedback_msg.current_distance=distance_moved
            goal_handle.publish_feedback(feedback_msg)

            if distance_moved >= abs(x):
                break

            self.publisher_.publish(controlVel)
            time.sleep(0.05)

        controlVel.linear.x=0.0                                                                                                    
        controlVel.linear.y=0.0
        controlVel.linear.z=0.0  
        self.publisher_.publish(controlVel)  

        self.get_logger().info('moved forwared successfully')
 

    def moveYaw(self, yaw, goal_handle):
        start_angle = self.current_yaw
        twist = Twist()
        speed = 0.8
        twist.angular.z = speed if yaw > 0 else -speed

        
        while rclpy.ok():
            angle_turned = self.current_yaw - start_angle

            if angle_turned > math.pi:
                angle_turned -= 2 * math.pi
            elif angle_turned < -math.pi:
                angle_turned += 2 * math.pi

            feedback_msg = MoveYaw.Feedback()
            feedback_msg.current_angle = angle_turned
            goal_handle.publish_feedback(feedback_msg)

            if goal_handle.is_cancel_requested:
                break

            if abs(angle_turned) >= abs(yaw):
                break

            self.publisher_.publish(twist)
            time.sleep(0.05)

        twist.angular.z = 0.0 
        self.publisher_.publish(twist)
        self.get_logger().info("Yaw rotation finished")
        return not goal_handle.is_cancel_requested

    def current_pose(self,msg:Odometry):
        self.Pose = (msg.pose.pose.position.x , msg.pose.pose.position.y )
        orientation = msg.pose.pose.orientation
        self.current_yaw = math.atan2(
            2.0 * (orientation.w * orientation.z),
            1.0 - 2.0 * orientation.z * orientation.z
        )
        


   
        


def main(args = None):
    rclpy.init(args=args)
    node = actionServer()
    executor = MultiThreadedExecutor(num_threads=2)
    executor.add_node(node)
    executor.spin()
    executor.shutdown()
    node.destroy_node()
    rclpy.shutdown()    

if __name__ == "__main__":
    main()
