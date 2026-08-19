#! /usr/bin/env python3
import math
import time
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.action import ActionServer
from rclpy.node import Node
from std_srvs.srv import SetBool
import rclpy

from first_pkg.action import MoveX, MoveYaw


class actionServer(Node):

  def __init__(self):
    super().__init__('actionServer')
    self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
    self.subscrib_odom = self.create_subscription(
        Odometry, '/odom', self.current_pose, 10
    )
    self.Pose = None
    self.current_yaw = 0.0
    self.get_logger().info('started')

    self._action_Server = ActionServer(
        self, MoveX, '/move_robot', self.execute_callback
    )
    self._action_yaw_server = ActionServer(
        self, MoveYaw, '/rotate_robot', self.execute_yaw_callback
    )
    self.get_logger().info('Action server started')

  def execute_callback(self, goal_handle):
    distance = goal_handle.request.distance
    self.get_logger().info('Received distance')
    self.moveX(distance, goal_handle)
    goal_handle.succeed()

    result = MoveX.Result()
    result.success = True
    return result

  def execute_yaw_callback(self, goal_handle):
    target_yaw = goal_handle.request.yaw
    self.get_logger().info('Received yaw goal')
    self.moveYaw(target_yaw, goal_handle)
    goal_handle.succeed()

    result = MoveYaw.Result()
    result.success = True
    return result

  def moveX(self, x, goal_handle):
    start_x = self.Pose[0]
    controlVel = Twist()

    controlVel.linear.x = 0.5
    controlVel.linear.y = 0.0
    controlVel.linear.z = 0.0
    while rclpy.ok():
      rclpy.spin_once(self)
      distance_moved = abs(self.Pose[0] - start_x)

      feedback_msg = MoveX.Feedback()
      feedback_msg.current_distance = distance_moved
      goal_handle.publish_feedback(feedback_msg)

      if distance_moved >= abs(x):
        break

      self.publisher_.publish(controlVel)

    controlVel.linear.x = 0.0
    controlVel.linear.y = 0.0
    controlVel.linear.z = 0.0
    self.publisher_.publish(controlVel)

    self.get_logger().info('moved forwared successfully')

  def moveYaw(self, Yaw, goal_handle):
    rclpy.spin_once(self)
    start_angle = self.current_yaw

    twist = Twist()
    speed = 0.8
    twist.angular.z = speed if Yaw > 0 else -speed

    while rclpy.ok():
      rclpy.spin_once(self)

      angle_turned = self.current_yaw - start_angle

      if angle_turned > math.pi:
        angle_turned -= 2 * math.pi
      elif angle_turned < -math.pi:
        angle_turned += 2 * math.pi

      feedback_msg = MoveYaw.Feedback()
      feedback_msg.current_yaw = angle_turned
      goal_handle.publish_feedback(feedback_msg)

      if abs(angle_turned) >= abs(Yaw):
        break

      self.publisher_.publish(twist)

    twist.angular.z = 0.0
    self.publisher_.publish(twist)
    self.get_logger().info('Yaw rotation finished!')

  def current_pose(self, msg: Odometry):
    self.Pose = (msg.pose.pose.position.x, msg.pose.pose.position.y)
    self.current_yaw = math.pi * msg.pose.pose.orientation.z
    self.get_logger().info(f'yaw: {self.current_yaw}')

  def gate_toggle_service(self):
    cleint = self.create_client(SetBool, '/toggle_walls_1_2')
    while not cleint.wait_for_service(1.0):
      self.get_logger().warn('waiting for gate service....')
    request = SetBool.Request()
    request.data = request.data == False

    future = cleint.call_async(request)
    self.get_logger().info('gate service toggled')


def main(args=None):
  rclpy.init(args=args)
  node = actionServer()
  rclpy.spin(node)
  node.destroy_node()
  rclpy.shutdown()


if __name__ == '__main__':
  main()