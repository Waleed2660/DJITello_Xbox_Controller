"""Thread-safe shared state between the input, RC-streaming, and video threads.

FlightIntent is the *only* object shared across threads. The controller
thread writes to it; the RC streamer thread reads/drains it. All access goes
through a lock so no explicit inter-thread synchronization is needed
elsewhere.
"""

import threading
from dataclasses import dataclass, field


@dataclass
class FlightIntent:
    """Current desired motion + queue of pending discrete actions."""

    left_right: int = 0
    forward_back: int = 0
    up_down: int = 0
    yaw: int = 0

    _actions: list = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def set_velocity(self, *, left_right=None, forward_back=None, up_down=None, yaw=None):
        with self._lock:
            if left_right is not None:
                self.left_right = left_right
            if forward_back is not None:
                self.forward_back = forward_back
            if up_down is not None:
                self.up_down = up_down
            if yaw is not None:
                self.yaw = yaw

    def get_velocity(self):
        with self._lock:
            return (self.left_right, self.forward_back, self.up_down, self.yaw)

    def push_action(self, action):
        with self._lock:
            self._actions.append(action)

    def drain_actions(self):
        """Return and clear all pending discrete actions (takeoff, flips, etc.)."""
        with self._lock:
            actions, self._actions = self._actions, []
            return actions

    def reset_velocity(self):
        with self._lock:
            self.left_right = 0
            self.forward_back = 0
            self.up_down = 0
            self.yaw = 0
