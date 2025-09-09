#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
import smbus
import time

# Constants
I2C_ADDRS = [0x48, 0x49, 0x4A]
CONFIG_REG = 0x01
CONVERSION_REG = 0x00

# ADS1115 configs for AIN0–AIN3, single-ended, ±1.024V range, continuous mode
CONFIGS = [
    [0x46, 0xE3],  # AIN0  # b 0 | 1 0 0 | 0 1 1 | 0
    [0x56, 0xE3],  # AIN1  # b 0 | 1 0 1 | 0 1 1 | 0
    [0x66, 0xE3],  # AIN2  # b 0 | 1 1 0 | 0 1 1 | 0
    [0x76, 0xE3]   # AIN3  # b 0 | 1 1 1 | 0 1 1 | 0
]



class ADS1115Publisher(Node):
    def __init__(self):
        super().__init__('ads1115_publisher')

        self.bus = smbus.SMBus(1)

        # List of publihsers
        self.channel_publishers = [None] * 9
        pin_num = 1
        for addr in I2C_ADDRS:
            for pin in range(4):
                if addr == 0x4A and pin != 2:
                    continue  # Only AIN2 for the third ADS1115
                topic_name = f"photodiode_array/diode_{pin_num}"
                self.channel_publishers[pin_num - 1] = self.create_publisher(Float32, topic_name, 10)
                pin_num += 1
        
        self.timer = self.create_timer(0.02, self.read_and_publish_all)
        self.get_logger().info("ADS1115 node initialized.")

    def raw_to_voltage(self, raw):
        return (raw * 1.024) / 32768.0   # for ±1.024V range

    def read_and_publish_all(self):
        # hardcoded reading and writing in order 
        # so that first message received from each channel 
        # gets dropped
        data_raw = [None] * 9
        self.set_channel(adc_addr=0x4A, channel=2)
        data_raw[0] = self.read_channel(adc_addr=0x48) # channel 0
        self.set_channel(adc_addr=0x48, channel=1)
        data_raw[4] = self.read_channel(adc_addr=0x49) # channel 0
        self.set_channel(adc_addr=0x49, channel=1)
        data_raw[8] = self.read_channel(adc_addr=0x4A) # channel 2
        time.sleep(2 * 0.0012) # delay by expected read time
        data_raw[1] = self.read_channel(adc_addr=0x48) # channel 1
        self.set_channel(adc_addr=0x48, channel=2)
        data_raw[5] = self.read_channel(adc_addr=0x49) # channel 1
        self.set_channel(adc_addr=0x49, channel=2)
        time.sleep(2 * 0.0012)
        data_raw[2] = self.read_channel(adc_addr=0x48) # channel 2
        self.set_channel(adc_addr=0x48, channel=3)
        data_raw[6] = self.read_channel(adc_addr=0x49) # channel 2
        self.set_channel(adc_addr=0x49, channel=3)
        time.sleep(2 * 0.0012)
        data_raw[3] = self.read_channel(adc_addr=0x48) # channel 3
        self.set_channel(adc_addr=0x48, channel=0)
        data_raw[7] = self.read_channel(adc_addr=0x49) # channel 3
        self.set_channel(adc_addr=0x49, channel=0)

        # convert and publish
        voltage = [self.raw_to_voltage(d) for d in data_raw]
        for idx, v in enumerate(voltage):
            msg = Float32()
            msg.data = v
            self.channel_publishers[idx].publish(msg)

    def set_channel(self, adc_addr: int, channel: int):
        self.bus.write_i2c_block_data(adc_addr, CONFIG_REG, CONFIGS[channel])

    def read_channel(self, adc_addr: int):
        data = self.bus.read_i2c_block_data(adc_addr, CONVERSION_REG, 2)
        raw = (data[0] << 8) | data[1]
        return raw - 0x10000 if raw > 0x7FFF else raw
    
def main(args=None):
    rclpy.init(args=args)
    node = ADS1115Publisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Shutting down ADS1115 node...")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()

