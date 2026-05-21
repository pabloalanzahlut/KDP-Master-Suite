"""
Restore Notifier
================
Notifica estado de restauración.
"""

from typing import Dict, List


class RestoreNotifier:
    def __init__(self):
        self.notifications: List[Dict] = []

    def notify(self, message: str, level: str = "info"):
        self.notifications.append({"message": message, "level": level})

    def get_notifications(self) -> List[Dict]:
        return self.notifications


def get_restore_notifier():
    return RestoreNotifier()