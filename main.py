"""Entry point: control a DJI Tello with an Xbox controller, with an optional
live video feed.

Wires together three independent threads:
  - ControllerThread:   polls the Xbox controller, updates shared state
  - RCStreamerThread:   sends continuous RC control to the drone from state
  - StreamViewerThread: displays the drone's video feed (optional)

None of these threads block each other -- they only communicate through the
FlightIntent shared state, which is what fixes the dropped-input and
stuck-video issues present in the original single-threaded design.
"""

import argparse
import sys
import threading
import time

from drone.rc_streamer import RCStreamerThread
from drone.tello_client import TelloClient
from input.controller import ControllerThread
from input.state import FlightIntent
from video.stream_viewer import StreamViewerThread


def main():
    parser = argparse.ArgumentParser(description="Xbox controller for DJI Tello")
    parser.add_argument(
        "--video", action="store_true", help="Also show the drone's live video feed"
    )
    args = parser.parse_args()

    drone = TelloClient()
    try:
        drone.connect()
    except ConnectionError as exc:
        print(exc)
        sys.exit(1)

    intent = FlightIntent()
    stop_event = threading.Event()

    threads = [
        ControllerThread(intent, stop_event),
        RCStreamerThread(drone, intent, stop_event),
    ]
    if args.video:
        threads.append(StreamViewerThread(drone.raw, stop_event))

    for thread in threads:
        thread.start()

    try:
        while not stop_event.is_set():
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("Shutting down...")
    finally:
        stop_event.set()
        for thread in threads:
            thread.join(timeout=3)


if __name__ == "__main__":
    main()
