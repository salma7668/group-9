cmake_minimum_required(VERSION 3.8)
project(first_pkg)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

find_package(rclpy REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(nav_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "action/MoveX.action"
  
)



ament_export_dependencies(rosidl_default_runtime)

ament_package()