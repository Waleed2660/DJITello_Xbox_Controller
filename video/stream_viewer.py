"""Independent video display thread.

Runs entirely on its own thread so a slow/blocked video feed can never stall
controller input or RC command sending. Uses djitellopy's built-in
background frame reader, so this thread only has to handle displaying
frames, not capturing them.
"""

import threading

import cv2

import config


class StreamViewerThread(threading.Thread):
    def __init__(self, drone, stop_event):
        super().__init__(name="StreamViewerThread", daemon=True)
        self._drone = drone
        self._stop_event = stop_event

    def run(self):
        self._drone.streamon()
        frame_reader = self._drone.get_frame_read()

        try:
            while not self._stop_event.is_set():
                frame = frame_reader.frame
                if frame is None:
                    continue

                cv2.imshow(config.VIDEO_WINDOW_NAME, frame)
                # waitKey is required for imshow to actually render, and also
                # doubles as our loop's tick/quit-key check.
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    self._stop_event.set()
                    break
        finally:
            self._drone.streamoff()
            cv2.destroyAllWindows()
