"""Simulation du vehicule et du module de controle (ROLE P2).

Ce noeud joue le role du vrai module de controle :
  - il publie vitesse, batterie, mode actif et alertes ;
  - il est le SEUL a decider du mode actif : il valide ou refuse les demandes
    recues sur /hmi/mode_request.

A faire (P2) : rendre la simulation plus realiste (profils de vitesse,
consommation, nouvelles regles de refus, scenarios d'alerte).
"""
import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool, Float32, String

MODES = ("MANUAL", "ASSISTED", "AUTONOMOUS")
MIN_BATTERY_FOR_AUTONOMOUS = 0.15  # 15 %
LOW_BATTERY_WARNING = 0.20


class VehicleSim(Node):
    def __init__(self):
        super().__init__("vehicle_sim")
        self.mode = "MANUAL"
        self.speed = 0.0          # km/h
        # Niveau initial en %, modifiable pour les tests : -p battery:=10.0
        start = self.declare_parameter("battery", 100.0).value
        self.battery = max(0.0, min(100.0, start)) / 100.0  # 0.0 - 1.0
        self.t = 0.0
        self.emergency = False
        self._low_battery_warned = False
        self._empty_battery_warned = False

        self.pub_speed = self.create_publisher(Float32, "/vehicle/speed", 10)
        self.pub_battery = self.create_publisher(BatteryState, "/vehicle/battery", 10)
        self.pub_mode = self.create_publisher(String, "/vehicle/mode", 10)
        self.pub_alert = self.create_publisher(String, "/vehicle/alert", 10)

        self.create_subscription(String, "/hmi/mode_request", self.on_mode_request, 10)
        self.create_subscription(Bool, "/hmi/emergency_stop", self.on_emergency_stop, 10)

        self.dt = 0.05
        self.create_timer(self.dt, self.step)            # 20 Hz
        self.create_timer(1.0, self.publish_battery)     # 1 Hz
        self.create_timer(0.2, self.publish_mode)        # 5 Hz
        self.get_logger().info("vehicle_sim demarre (mode MANUAL)")

    # ---------- utilitaires ----------
    def alert(self, level, text):
        self.pub_alert.publish(String(data=f"{level}|{text}"))
        self.get_logger().info(f"[{level}] {text}")

    def publish_mode(self):
        self.pub_mode.publish(String(data=self.mode))

    def publish_battery(self):
        msg = BatteryState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.percentage = float(self.battery)
        msg.voltage = float(40.0 + 8.0 * self.battery)
        msg.temperature = float(25.0 + 0.1 * self.speed)
        msg.present = True
        self.pub_battery.publish(msg)

    # ---------- simulation ----------
    def step(self):
        self.t += self.dt
        if self.emergency or self.battery <= 0.0:
            self.speed = 0.0
            target = 0.0
        elif self.mode == "AUTONOMOUS":
            target = 40.0
        elif self.mode == "ASSISTED":
            target = 30.0 + 5.0 * math.sin(0.2 * self.t)
        else:
            target = 30.0 + 20.0 * math.sin(0.2 * self.t)
        self.speed += (target - self.speed) * min(1.0, 2.0 * self.dt)
        self.speed = max(0.0, self.speed)

        self.battery = max(0.0, self.battery - self.dt * (0.0004 + 0.00001 * self.speed))

        if self.battery <= 0.0:
            self.speed = 0.0
            if self.mode != "MANUAL":
                self.mode = "MANUAL"
                self.publish_mode()
            if not self._empty_battery_warned:
                self._empty_battery_warned = True
                self.alert("CRITICAL", "Batterie vide : vehicule immobilise")

        self.pub_speed.publish(Float32(data=float(self.speed)))

        if self.battery < LOW_BATTERY_WARNING and not self._low_battery_warned:
            self._low_battery_warned = True
            self.alert("WARNING", "Batterie faible")
        if self.mode == "AUTONOMOUS" and self.battery < MIN_BATTERY_FOR_AUTONOMOUS:
            self.mode = "ASSISTED"
            self.publish_mode()
            self.alert("CRITICAL", "Batterie critique : retour au mode ASSISTED")

    # ---------- commandes ----------
    def on_mode_request(self, msg):
        requested = msg.data.strip().upper()
        if requested not in MODES:
            self.alert("WARNING", f"Mode inconnu refuse : {msg.data!r}")
            return
        if self.emergency:
            self.alert("WARNING", "Demande refusee : arret d'urgence actif")
            return
        if self.battery <= 0.0:
            self.alert("WARNING", "Demande refusee : batterie vide")
            return
        if requested == "AUTONOMOUS" and self.battery < MIN_BATTERY_FOR_AUTONOMOUS:
            self.alert("WARNING", "Mode autonome refuse : batterie insuffisante")
            return
        if requested == self.mode:
            return
        self.mode = requested
        self.publish_mode()  # publication immediate (mesure de latence)
        self.alert("INFO", f"Mode actif : {requested}")

    def on_emergency_stop(self, msg):
        if msg.data and not self.emergency:
            self.emergency = True
            self.speed = 0.0
            self.pub_speed.publish(Float32(data=0.0))
            self.mode = "MANUAL"
            self.publish_mode()
            self.alert("CRITICAL", "ARRET D'URGENCE active")
        elif not msg.data and self.emergency:
            self.emergency = False
            self.alert("INFO", "Arret d'urgence rearme")


def main(args=None):
    rclpy.init(args=args)
    node = VehicleSim()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
