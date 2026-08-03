"""Thin wrapper around djitellopy.Tello.

Keeps connection/error handling in one place so the rest of the codebase
doesn't need to know djitellopy specifics, and so a real drone can be
swapped for a fake/mock in tests.
"""

from djitellopy import tello

import config


class TelloClient:
    def __init__(self):
        self._drone = tello.Tello()

    def connect(self):
        print("Connecting to Tello...")
        try:
            self._drone.connect()
        except Exception as exc:
            raise ConnectionError(
                "Could not connect to Tello. Make sure you're connected to the "
                "drone's Wi-Fi network."
            ) from exc
        self._drone.set_speed(config.INITIAL_DRONE_SPEED)
        print(f"Battery Level: {self._drone.get_battery()}%")

    @property
    def raw(self):
        """Escape hatch for the underlying djitellopy Tello instance."""
        return self._drone

    def takeoff(self):
        self._drone.takeoff()

    def land(self):
        self._drone.land()

    def send_rc_control(self, left_right, forward_back, up_down, yaw):
        self._drone.send_rc_control(left_right, forward_back, up_down, yaw)

    def set_speed(self, speed):
        self._drone.set_speed(speed)

    def get_height(self):
        return self._drone.get_height()

    def get_speed_x(self):
        return self._drone.get_speed_x()

    def flip_left(self):
        self._drone.flip_left()

    def flip_right(self):
        self._drone.flip_right()

    def flip_forward(self):
        self._drone.flip_forward()

    def flip_back(self):
        self._drone.flip_back()

    def streamon(self):
        self._drone.streamon()

    def streamoff(self):
        self._drone.streamoff()

    def get_frame_read(self):
        return self._drone.get_frame_read()
