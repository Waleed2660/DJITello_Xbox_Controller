"""Continuous RC-control thread.

This is the only thread that talks to the drone's motion commands. It ticks
at a fixed interval and sends whatever velocity is currently in the shared
FlightIntent -- rather than the old design's "send once per event", which
produced jerky, stop-start movement. It also drains and dispatches discrete
actions (takeoff, land, flips) pushed by the controller thread, with
cooldowns so a single physical press can't double-fire.
"""

import threading
import time

import config
from input.button_map import Action


class RCStreamerThread(threading.Thread):
    def __init__(self, drone, intent, stop_event):
        super().__init__(name="RCStreamerThread", daemon=True)
        self._drone = drone
        self._intent = intent
        self._stop_event = stop_event
        self._drone_speed = config.INITIAL_DRONE_SPEED
        self._last_takeoff_land = 0.0
        self._last_flip = 0.0

    def run(self):
        while not self._stop_event.is_set():
            self._dispatch_actions()
            self._send_velocity()
            time.sleep(config.RC_SEND_INTERVAL_SECONDS)

        self._safe_land()

    def _send_velocity(self):
        left_right, forward_back, up_down, yaw = self._intent.get_velocity()
        try:
            self._drone.send_rc_control(left_right, forward_back, up_down, yaw)
        except Exception as exc:
            print(f"RC control send failed: {exc}")

    def _dispatch_actions(self):
        for action in self._intent.drain_actions():
            try:
                self._handle_action(action)
            except Exception as exc:
                print(f"Action {action} failed: {exc}")

    def _handle_action(self, action):
        now = time.monotonic()

        if action is Action.TAKEOFF:
            if now - self._last_takeoff_land < config.TAKEOFF_LAND_COOLDOWN:
                return
            print("Take off")
            self._drone.takeoff()
            self._intent.reset_velocity()
            self._last_takeoff_land = now

        elif action is Action.LAND:
            if now - self._last_takeoff_land < config.TAKEOFF_LAND_COOLDOWN:
                return
            print("Landing")
            self._drone.land()
            self._last_takeoff_land = now

        elif action is Action.RESET_MOTION:
            print("Force reset motion")
            self._intent.reset_velocity()

        elif action is Action.SHOW_STATUS:
            print(f"Drone Height => {self._drone.get_height()}")
            print(f"Speed => {self._drone.get_speed_x()}")

        elif action is Action.YAW_RIGHT:
            self._intent.set_velocity(yaw=config.YAW_SPEED)

        elif action is Action.YAW_LEFT:
            self._intent.set_velocity(yaw=-config.YAW_SPEED)

        elif action is Action.SPEED_UP:
            self._drone_speed = min(config.MAX_DRONE_SPEED, self._drone_speed + config.DRONE_SPEED_STEP)
            print(f"Increased speed to => {self._drone_speed}")
            self._drone.set_speed(self._drone_speed)

        elif action is Action.SPEED_DOWN:
            self._drone_speed = max(config.MIN_DRONE_SPEED, self._drone_speed - config.DRONE_SPEED_STEP)
            print(f"Decreased speed to => {self._drone_speed}")
            self._drone.set_speed(self._drone_speed)

        elif action in (Action.FLIP_LEFT, Action.FLIP_RIGHT, Action.FLIP_FORWARD, Action.FLIP_BACK):
            if now - self._last_flip < config.FLIP_COOLDOWN:
                return
            self._do_flip(action)
            self._last_flip = now

    def _do_flip(self, action):
        flip_map = {
            Action.FLIP_LEFT: ("Left", self._drone.flip_left),
            Action.FLIP_RIGHT: ("Right", self._drone.flip_right),
            Action.FLIP_FORWARD: ("Forward", self._drone.flip_forward),
            Action.FLIP_BACK: ("Back", self._drone.flip_back),
        }
        label, flip_fn = flip_map[action]
        print(f"Flip {label}")
        flip_fn()

    def _safe_land(self):
        """Best-effort landing on shutdown so the drone doesn't crash."""
        try:
            self._drone.land()
        except Exception:
            pass
