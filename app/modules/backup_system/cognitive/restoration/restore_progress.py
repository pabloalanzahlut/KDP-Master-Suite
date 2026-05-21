"""
Restore Progress
================
Monitorea progreso de restauración.
"""

from typing import Dict


class RestoreProgress:
    def __init__(self):
        self.current = 0
        self.total = 0

    def start(self, total: int):
        self.total = total
        self.current = 0

    def update(self, count: int):
        self.current = count

    def get_progress(self) -> Dict:
        percent = (self.current / self.total * 100) if self.total > 0 else 0
        return {"current": self.current, "total": self.total, "percent": round(percent, 1)}


def get_restore_progress():
    return RestoreProgress()