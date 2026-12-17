"""Lightweight process supervisor: restarts with backoff, graceful SIGTERM."""

from __future__ import annotations

import subprocess
import time


class ProcessSupervisor:
    def __init__(
        self, command, max_restarts=3, base_backoff=0.1, max_backoff=2.0, stable_seconds=1.0
    ):
        self.command = [str(c) for c in command]
        self.max_restarts = int(max_restarts)
        self.base_backoff = float(base_backoff)
        self.max_backoff = float(max_backoff)
        self.stable_seconds = float(stable_seconds)
        self.process = None
        self.restarts = 0
        self.started_at = None
        self.events = []

    def start(self):
        if self.process is not None and self.process.poll() is None:
            return self.process
        self.process = subprocess.Popen(self.command)
        self.started_at = time.monotonic()
        self.events.append({"event": "start", "pid": self.process.pid})
        return self.process

    def poll(self):
        if self.process is None:
            return None
        return self.process.poll()

    def should_restart(self):
        return self.poll() is not None

    def backoff_delay(self):
        return min(self.max_backoff, self.base_backoff * (2**self.restarts))

    def ensure_running(self):
        """Restart a dead child with exponential backoff; returns status dict."""
        if self.process is None:
            self.start()
            return {"status": "started", "restarts": self.restarts}
        code = self.process.poll()
        if code is None:
            return {"status": "running", "restarts": self.restarts}
        ran_for = time.monotonic() - (self.started_at or time.monotonic())
        self.events.append({"event": "exit", "code": code, "ran_seconds": round(ran_for, 3)})
        if ran_for >= self.stable_seconds:
            self.restarts = 0
        if self.restarts >= self.max_restarts:
            return {"status": "exhausted", "restarts": self.restarts, "exit_code": code}
        delay = self.backoff_delay()
        time.sleep(delay)
        self.restarts += 1
        self.start()
        return {"status": "restarted", "restarts": self.restarts, "delay": delay}

    def stop(self, timeout=5.0):
        if self.process is None or self.process.poll() is not None:
            return {"status": "not-running"}
        self.process.terminate()
        try:
            code = self.process.wait(timeout=timeout)
            status = "terminated"
        except subprocess.TimeoutExpired:
            self.process.kill()
            code = self.process.wait(timeout=timeout)
            status = "killed"
        self.events.append({"event": "stop", "code": code})
        return {"status": status, "exit_code": code}
