# utils/distraction_monitor.py
"""
Monitors user inactivity in Study Mode and triggers recovery events
(E.g. math puzzle mini-game) if idle for too long.
"""

import time
import threading

class DistractionMonitor:
    def __init__(self, idle_limit_seconds=60):
        """
        idle_limit_seconds: how long before we consider the user 'distracted'
        """
        self.idle_limit_seconds = idle_limit_seconds
        self.last_activity_time = time.time()
        self.running = False
        self.on_distraction_callback = None

    def start(self):
        self.running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):
        self.running = False

    def reset_timer(self):
        """Call this whenever user interacts with UI (keypress, click, etc.)"""
        self.last_activity_time = time.time()

    def _loop(self):
        while self.running:
            if (time.time() - self.last_activity_time) > self.idle_limit_seconds:
                if self.on_distraction_callback:
                    self.on_distraction_callback()
                self.reset_timer()
            time.sleep(2)

    def set_distraction_callback(self, func):
        """
        Set a function to call when distraction is detected.
        """
        self.on_distraction_callback = func