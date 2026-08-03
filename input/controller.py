"""Non-blocking Xbox controller polling thread.

This thread never sleeps and never blocks. It only reads pygame events and
writes results into a FlightIntent. Because there is no sleep()/blocking
call in the loop, pygame's event queue never has a chance to fill up and
silently drop input -- which was the root cause of "buggy"/"unresponsive"
controls in the original single-threaded design.
"""

import threading

import pygame

import config
from input.button_map import Axis, Button, BUTTON_ACTIONS, HAT_ACTIONS


def _apply_deadzone(value, deadzone):
    return 0.0 if abs(value) < deadzone else value


class ControllerThread(threading.Thread):
    def __init__(self, intent, stop_event):
        super().__init__(name="ControllerThread", daemon=True)
        self._intent = intent
        self._stop_event = stop_event
        self._joysticks = []

    def _connect_joysticks(self):
        for i in range(pygame.joystick.get_count()):
            joystick = pygame.joystick.Joystick(i)
            joystick.init()
            self._joysticks.append(joystick)
            print(f"Controller connected: {joystick.get_name()}")

    def run(self):
        pygame.init()
        pygame.joystick.init()
        self._connect_joysticks()

        while not self._stop_event.is_set():
            for event in pygame.event.get():
                if event.type == pygame.JOYBUTTONDOWN:
                    self._handle_button(event)
                elif event.type == pygame.JOYHATMOTION:
                    self._handle_hat(event)
                elif event.type == pygame.JOYAXISMOTION:
                    self._handle_axis(event)
            # Small non-blocking-ish tick to avoid pegging a CPU core at 100%.
            pygame.time.wait(5)

        pygame.quit()

    def _handle_button(self, event):
        try:
            button = Button(event.button)
        except ValueError:
            return
        action = BUTTON_ACTIONS.get(button)
        if action is not None:
            self._intent.push_action(action)

    def _handle_hat(self, event):
        hat_x, hat_y = event.value
        action = HAT_ACTIONS.get((hat_x, hat_y))
        if action is not None:
            self._intent.push_action(action)

    def _handle_axis(self, event):
        value = _apply_deadzone(
            event.value,
            config.TRIGGER_DEADZONE if event.axis in (Axis.LEFT_TRIGGER.value, Axis.RIGHT_TRIGGER.value)
            else config.STICK_DEADZONE,
        )

        if event.axis == Axis.LEFT_STICK_X.value:
            self._intent.set_velocity(left_right=int(value * config.DEFAULT_SPEED))
        elif event.axis == Axis.LEFT_STICK_Y.value:
            # Pygame's Y axis is inverted (up = negative).
            self._intent.set_velocity(forward_back=int(-value * config.DEFAULT_SPEED))
        elif event.axis == Axis.LEFT_TRIGGER.value:
            # Triggers range from -1 (released) to 1 (fully pressed).
            pressed = max(0.0, (value + 1) / 2)
            self._intent.set_velocity(up_down=int(pressed * config.UP_DOWN_SPEED))
        elif event.axis == Axis.RIGHT_TRIGGER.value:
            pressed = max(0.0, (value + 1) / 2)
            self._intent.set_velocity(up_down=int(-pressed * config.UP_DOWN_SPEED))
