"""Szkic węzła ROS 2 owijającego domenowy BatteryMonitor.

Ten plik jest przeznaczony do uruchomienia w środowisku Linux z ROS 2 (rclpy).
Nie jest importowany przez testy jednostkowe na Windowsie.

Docelowy przepływ:
    /uav/battery_telemetry (sensor_msgs/BatteryState)
        -> BatteryMonitor.evaluate()
        -> /uav/battery_status (std_msgs/String)
"""

from __future__ import annotations

from battery_monitor import BatteryMonitor, BatteryTelemetry

try:
    import rclpy
    from rclpy.node import Node
    from sensor_msgs.msg import BatteryState
    from std_msgs.msg import String
except ImportError as exc:
    raise RuntimeError(
        "Moduł ros2_battery_node.py wymaga środowiska ROS 2 z zainstalowanym rclpy."
    ) from exc


class BatteryStatusNode(Node):
    def __init__(self, cell_count: int = 3) -> None:
        super().__init__("battery_status_node")
        self.monitor = BatteryMonitor(cell_count=cell_count)

        self.publisher = self.create_publisher(String, "/uav/battery_status", 10)
        self.subscription = self.create_subscription(
            BatteryState,
            "/uav/battery_telemetry",
            self.on_telemetry,
            10,
        )
        self.get_logger().info(
            f"BatteryStatusNode uruchomiony (cell_count={cell_count})."
        )

    def on_telemetry(self, msg: BatteryState) -> None:
        # sensor_msgs/BatteryState.percentage bywa w zakresie 0.0–1.0
        percent = msg.percentage * 100.0 if 0.0 <= msg.percentage <= 1.0 else msg.percentage
        reading = BatteryTelemetry(
            percent=percent,
            voltage=msg.voltage,
            temperature_c=msg.temperature,
        )
        assessment = self.monitor.evaluate(reading)

        out = String()
        out.data = (
            f"status={assessment.status};"
            f"healthy={assessment.is_healthy};"
            f"requires_landing={assessment.requires_landing}"
        )
        self.publisher.publish(out)

        if assessment.requires_landing:
            self.get_logger().warning(f"ALERT BATERII: {out.data}")


def main(args: list[str] | None = None) -> None:
    rclpy.init(args=args)
    node = BatteryStatusNode(cell_count=3)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()