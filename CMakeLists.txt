cmake_minimum_required(VERSION 3.5)

project(ir_adc_read)

find_package(ament_cmake REQUIRED)

find_package(ament_cmake_python REQUIRED)

find_package(rclpy REQUIRED)


install(PROGRAMS
    nodes/full_diode_array_node.py
    DESTINATION lib/${PROJECT_NAME}

)

install(
  DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
