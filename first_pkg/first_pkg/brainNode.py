#! /usr/bin/env python3
import rclpy 
from rclpy.node import Node
from rclpy.action import ActionClient
from first_pkg.action import MoveX ,MoveYaw
from std_srvs.srv import SetBool
import math
import time
class actionClient(Node):
    def __init__(self):
        super().__init__("actionClient")
        self._action_client = ActionClient(self, MoveX, "/move_robot")
        self._walls_toggle_state = False
        self.get_logger().info("started")

    def feedback_callback(self, feedback):
        self.get_logger().info(
            f"Current distance: {feedback.feedback.current_distance:.2f} m"
        )

    def call_move_action(self, distance):
        self._action_client.wait_for_server()

        goal = MoveX.Goal()
        goal.distance = distance
        goal_future = self._action_client.send_goal_async(
            goal, feedback_callback=self.feedback_callback
        )
        rclpy.spin_until_future_complete(self, goal_future)
        goal_handle = goal_future.result()

        if not goal_handle.accepted:
            self.get_logger().error("MoveX goal was rejected")
            return

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        self.get_logger().info(
            f"MoveX completed: success = {result_future.result().result.success}"
        )

    def call_yaw_action(self, angle):
        yaw_client = ActionClient(self, MoveYaw, "/rotate_robot")
        yaw_client.wait_for_server()

        goal = MoveYaw.Goal()
        goal.angle = angle
        goal_future = yaw_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, goal_future)
        goal_handle = goal_future.result()

        if not goal_handle.accepted:
            self.get_logger().error("MoveYaw goal was rejected")
            return

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        self.get_logger().info(
            f"MoveYaw completed: success = {result_future.result().result.success}"
        )


    def solve_maze(self):
        self.call_yaw_action((math.pi / 2))
        time.sleep(0.5)
        self.gate_toggle_service()
        time.sleep(0.5)
        self.call_move_action(1.0)
        time.sleep(0.5)
        self.gate_toggle_service()
        time.sleep(0.5)
        self.call_move_action(1.0)
        time.sleep(0.5)
        self.call_yaw_action((-math.pi / 2))
        time.sleep(0.5)
        self.call_move_action(6.0)
        

    def gate_toggle_service(self):
        client = self.create_client(SetBool, "/toggle_walls_1_2")
        while not client.wait_for_service(1.0):
            self.get_logger().warn("waiting for gate service....")

        request = SetBool.Request()
        request.data = not self._walls_toggle_state
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        self.gate_toggle_callback(future)

    def gate_toggle_callback(self, future):
        try:
            response = future.result()
        except Exception as error:
            self.get_logger().error(f"Gate toggle service failed: {error}")
            return

        if response.success:
            self._walls_toggle_state = not self._walls_toggle_state
            self.get_logger().info(response.message)
        else:
            self.get_logger().error(response.message)
        
        


def main(args = None):
    rclpy.init(args=args)
    node = actionClient()
    node.solve_maze()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()    

if __name__ == "__main__":
    main()