#!/usr/bin/env python3
import math
from typing import Optional

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry


def normalize_angle(angle: float) -> float:
    """Normalize angle to [-pi, pi]."""
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle


def yaw_from_quaternion(q) -> float:
    """Convert quaternion to yaw angle."""
    siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
    cosy_cosp = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
    return math.atan2(siny_cosp, cosy_cosp)


class GoToGoalNode(Node):
    def __init__(self):
        super().__init__('go_to_goal_node')

        # 目标点参数，可在 ros2 run 时通过 --ros-args -p 修改
        self.declare_parameter('goal_x', 2.0)
        self.declare_parameter('goal_y', 0.0)

        # 控制参数
        self.declare_parameter('xy_tolerance', 0.15)
        self.declare_parameter('angle_threshold', 0.35)

        self.declare_parameter('k_linear', 0.5)
        self.declare_parameter('k_angular', 1.5)

        self.declare_parameter('max_linear_speed', 0.4)
        self.declare_parameter('max_angular_speed', 1.0)

        self.goal_x = float(self.get_parameter('goal_x').value)
        self.goal_y = float(self.get_parameter('goal_y').value)

        self.xy_tolerance = float(self.get_parameter('xy_tolerance').value)
        self.angle_threshold = float(self.get_parameter('angle_threshold').value)

        self.k_linear = float(self.get_parameter('k_linear').value)
        self.k_angular = float(self.get_parameter('k_angular').value)

        self.max_linear_speed = float(self.get_parameter('max_linear_speed').value)
        self.max_angular_speed = float(self.get_parameter('max_angular_speed').value)

        self.current_x: Optional[float] = None
        self.current_y: Optional[float] = None
        self.current_yaw: Optional[float] = None

        self.reached_goal = False

        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        self.cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        self.timer = self.create_timer(0.05, self.control_loop)

        self.get_logger().info(
            f'GoToGoal started. Goal = ({self.goal_x:.2f}, {self.goal_y:.2f})'
        )

    def odom_callback(self, msg: Odometry):
        self.current_x = msg.pose.pose.position.x
        self.current_y = msg.pose.pose.position.y
        self.current_yaw = yaw_from_quaternion(msg.pose.pose.orientation)

    def clamp(self, value: float, min_value: float, max_value: float) -> float:
        return max(min_value, min(value, max_value))

    def publish_stop(self):
        cmd = Twist()
        cmd.linear.x = 0.0
        cmd.linear.y = 0.0
        cmd.linear.z = 0.0
        cmd.angular.x = 0.0
        cmd.angular.y = 0.0
        cmd.angular.z = 0.0
        self.cmd_pub.publish(cmd)

    def control_loop(self):
        
        if self.current_x is None or self.current_y is None or self.current_yaw is None:
            self.get_logger().warn('Waiting for /odom...', throttle_duration_sec=2.0)
            return

        # 已经到达目标后，锁定停车，不再重新计算控制量
        if self.reached_goal:
           self.publish_stop()
           return

        dx = self.goal_x - self.current_x
        dy = self.goal_y - self.current_y
        distance = math.sqrt(dx * dx + dy * dy)

        target_yaw = math.atan2(dy, dx)
        yaw_error = normalize_angle(target_yaw - self.current_yaw)

        if distance < self.xy_tolerance:
            if not self.reached_goal:
                self.get_logger().info(
                    f'Reached goal. Current = ({self.current_x:.2f}, {self.current_y:.2f})'
                )
                self.reached_goal = True
                
                # 连续发布几次 0 速度，确保 Isaac Sim 收到停车命令
                for _ in range(5):
                   self.publish_stop()

            self.publish_stop()
            return

        cmd = Twist()

        # 如果朝向误差较大，先原地/低速转向，避免一边前进一边偏航太大
        if abs(yaw_error) > self.angle_threshold:
            cmd.linear.x = 0.0
        else:
            linear_speed = self.k_linear * distance
            cmd.linear.x = self.clamp(
                linear_speed,
                -self.max_linear_speed,
                self.max_linear_speed
            )

        angular_speed = self.k_angular * yaw_error
        cmd.angular.z = self.clamp(
            angular_speed,
            -self.max_angular_speed,
            self.max_angular_speed
        )

        self.cmd_pub.publish(cmd)

        self.get_logger().info(
            f'x={self.current_x:.2f}, y={self.current_y:.2f}, '
            f'yaw={self.current_yaw:.2f}, dist={distance:.2f}, '
            f'yaw_err={yaw_error:.2f}, '
            f'cmd_v={cmd.linear.x:.2f}, cmd_w={cmd.angular.z:.2f}',
            throttle_duration_sec=0.5
        )


def main(args=None):
    rclpy.init(args=args)
    node = GoToGoalNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Keyboard interrupt. Stop robot.')
    finally:
        node.publish_stop()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()