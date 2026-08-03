"""Central place for tunable constants.

Keeping these in one file means tuning flight feel (speed, sensitivity,
responsiveness) never requires touching control logic.
"""

# --- RC control loop ---
# djitellopy/Tello expects send_rc_control to be called repeatedly (not once
# per event) to keep the drone moving smoothly. This is how often we send it.
RC_SEND_INTERVAL_SECONDS = 0.03  # ~33 Hz

# --- Joystick tuning ---
# Values below this (in either direction) are treated as noise/no input.
STICK_DEADZONE = 0.15
TRIGGER_DEADZONE = 0.05

# Base speeds (cm/s), scaled by stick/trigger magnitude.
DEFAULT_SPEED = 50
YAW_SPEED = 65
UP_DOWN_SPEED = 60

# Drone forward speed setting (cm/s), adjustable in-flight via bumper-equivalent.
INITIAL_DRONE_SPEED = 70
MIN_DRONE_SPEED = 40
MAX_DRONE_SPEED = 80
DRONE_SPEED_STEP = 20

# --- Discrete action cooldowns (seconds) ---
# Prevents a single physical press from re-triggering an action multiple
# times if the event loop happens to see it more than once.
TAKEOFF_LAND_COOLDOWN = 1.0
FLIP_COOLDOWN = 1.5

# --- Video ---
VIDEO_WINDOW_NAME = "Drone Footage"
