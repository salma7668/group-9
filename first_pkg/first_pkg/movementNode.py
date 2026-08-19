#! /usr/bin/env python3
import rclpy 
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_srvs.srv import SetBool
import time
import math

class actionServer(Node):
    def __init__(self):
        super().__init__("actionServer")
        self.publisher_ = self.create_publisher(Twist,'/cmd_vel' ,10)
        self.subscrib_odom = self.create_subscription(Odometry,'/odom',self.current_pose,10)
        self.Pose = None
        self.current_yaw = 0.0
        self.get_logger().info("started")


    def moveX(self,x):
        #implement action not just a function
        pass

    def moveYaw(self,Yaw):
        rclpy.spin_once(self)
        start_angle = self.current_yaw

        

        twist = Twist()
        speed = 0.8
        twist.angular.z = speed if Yaw > 0 else -speed #set the rotation direction (positive = left, negative = right)

        
        while rclpy.ok(): #spin until the robot reaches the angle we want 
            rclpy.spin_once(self)

            # measure how much the robot has turned so far
            angle_turned = self.current_yaw - start_angle

            # handle passing the 180-degree boundary (-pi / +pi)
            if angle_turned > math.pi:
                angle_turned -= 2 * math.pi
            elif angle_turned < -math.pi:
                angle_turned += 2 * math.pi

            # stop condition: reached or exceeded target angle
            if abs(angle_turned) >= abs(Yaw):
                break

            self.publisher_.publish(twist)

        #stop the rotation
        twist.angular.z = 0.0 
        self.publisher_.publish(twist)
        self.get_logger().info("Yaw rotation finished!")

    def current_pose(self,msg:Odometry):
        self.Pose = (msg.pose.pose.position.x , msg.pose.pose.position.y )
        self.current_yaw = math.pi*msg.pose.pose.orientation.z
        self.get_logger().info(f"yaw: {self.current_yaw}")


    def gate_toggle_service(self):
        cleint = self.create_client(SetBool,"/toggle_walls_1_2")
        while not cleint.wait_for_service(1.0):
            self.get_logger().warn("waiting for gate service....")
        request = SetBool.Request()
        request.data = request.data == False  #toggle

        future = cleint.call_async(request)
        self.get_logger().info("gate service toggled")
        


def main(args = None):
    rclpy.init(args=args)
    node = actionServer()
    node.moveYaw((math.pi + 0.5) / 2)
    node.gate_toggle_service()
    time.sleep(1)
    #moveX(1)  ......
    #node.gate_toggle_service()
    #moveX(1)  ......
    node.moveYaw(-(math.pi + 0.9) / 2)
    #moveX(3) .....
    rclpy.shutdown()    

if __name__ == "__main__":
    main()