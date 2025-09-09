from launch_ros.actions import Node

from launch import LaunchDescription


def generate_launch_description() -> LaunchDescription:

    launch_description = LaunchDescription()

    node = Node(executable='full_diode_array_node.py', package='ir_adc_read')

    launch_description.add_action(node)

    return launch_description
