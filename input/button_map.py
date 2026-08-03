"""Maps raw Xbox controller button/axis indices to named actions.

Kept free of any pygame or drone dependency so it can be unit tested in
isolation and reused if the physical mapping ever changes.
"""

from enum import Enum


class Button(Enum):
    A = 0
    B = 1
    X = 2
    Y = 3
    LB = 4
    RB = 5
    MID_LEFT = 6
    MID_RIGHT = 7
    LEFT_JOY_BUTTON = 8
    RIGHT_JOY_BUTTON = 9


class Axis(Enum):
    LEFT_STICK_X = 0
    LEFT_STICK_Y = 1
    RIGHT_STICK_X = 2
    RIGHT_STICK_Y = 3
    LEFT_TRIGGER = 4
    RIGHT_TRIGGER = 5


class Action(Enum):
    """High-level actions the flight logic cares about."""
    TAKEOFF = "takeoff"
    LAND = "land"
    RESET_MOTION = "reset_motion"
    SHOW_STATUS = "show_status"
    YAW_LEFT = "yaw_left"
    YAW_RIGHT = "yaw_right"
    SPEED_UP = "speed_up"
    SPEED_DOWN = "speed_down"
    FLIP_LEFT = "flip_left"
    FLIP_RIGHT = "flip_right"
    FLIP_FORWARD = "flip_forward"
    FLIP_BACK = "flip_back"


# Discrete button presses -> one-shot actions.
BUTTON_ACTIONS = {
    Button.Y: Action.TAKEOFF,
    Button.A: Action.LAND,
    Button.X: Action.RESET_MOTION,
    Button.B: Action.SHOW_STATUS,
    Button.RB: Action.YAW_RIGHT,
    Button.LB: Action.YAW_LEFT,
    Button.MID_RIGHT: Action.SPEED_UP,
    Button.MID_LEFT: Action.SPEED_DOWN,
}

# D-pad (hat) direction -> flip action.
HAT_ACTIONS = {
    (1, 0): Action.FLIP_RIGHT,
    (-1, 0): Action.FLIP_LEFT,
    (0, 1): Action.FLIP_FORWARD,
    (0, -1): Action.FLIP_BACK,
}
