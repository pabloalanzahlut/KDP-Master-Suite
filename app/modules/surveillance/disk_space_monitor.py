"""
Disk Space Monitor - Pauses if disk is full
CRÍTICO - Módulo de monitoreo de recursos

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import logging
from typing import Dict, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class DiskSpaceAlert:
    can_proceed: bool
    free_mb: float
    threshold_mb: float
    action_taken: str


class DiskSpaceMonitor:
    """
    Monitorea espacio en disco y pausa operaciones si está lleno.
    """

    DEFAULT_THRESHOLD_MB = 500
    CRITICAL_THRESHOLD_MB = 100

    def __init__(self, threshold_mb: int = DEFAULT_THRESHOLD_MB):
        self.threshold_mb = threshold_mb
        self._pause_callback: Optional[callable] = None

    def check_and_pause_if_needed(self, target_path: str = ".") -> DiskSpaceAlert:
        try:
            stat = os.statvfs(target_path)
            free_mb = (stat.f_bavail * stat.f_frsize) / (1024 * 1024)
            
            if free_mb < self.CRITICAL_THRESHOLD_MB:
                logger.critical(f"ESPACIO CRÍTICO: {free_mb:.1f}MB disponibles")
                if self._pause_callback:
                    self._pause_callback()
                return DiskSpaceAlert(
                    can_proceed=False,
                    free_mb=free_mb,
                    threshold_mb=self.threshold_mb,
                    action_taken="PAUSA_EMERGENCIA"
                )
            elif free_mb < self.threshold_mb:
                logger.warning(f"Espacio bajo: {free_mb:.1f}MB (umbral: {self.threshold_mb}MB)")
                return DiskSpaceAlert(
                    can_proceed=True,
                    free_mb=free_mb,
                    threshold_mb=self.threshold_mb,
                    action_taken="ADVERTENCIA"
                )
            
            return DiskSpaceAlert(
                can_proceed=True,
                free_mb=free_mb,
                threshold_mb=self.threshold_mb,
                action_taken="OK"
            )
        except Exception as e:
            logger.error(f"Error verificando espacio: {e}")
            return DiskSpaceAlert(can_proceed=True, free_mb=0, threshold_mb=self.threshold_mb, action_taken="ERROR")

    def set_pause_callback(self, callback: callable):
        self._pause_callback = callback


def get_disk_space_monitor(threshold_mb: int = 500) -> DiskSpaceMonitor:
    return DiskSpaceMonitor(threshold_mb)