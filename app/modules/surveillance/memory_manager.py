"""
Memory Manager - Releases cache if RAM > limit
CRÍTICO - Módulo de gestión de recursos

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import gc
import logging
import os
from typing import Dict, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class MemoryStatus:
    current_mb: float
    percent_used: float
    action_taken: str


class MemoryManager:
    """
    Gestiona uso de memoria y libera cache cuando es necesario.
    """

    DEFAULT_THRESHOLD_PERCENT = 85

    def __init__(self, threshold_percent: int = DEFAULT_THRESHOLD_PERCENT):
        self.threshold_percent = threshold_percent

    def get_memory_usage(self) -> Dict:
        try:
            import psutil
            mem = psutil.virtual_memory()
            return {
                'total_mb': mem.total / (1024 * 1024),
                'available_mb': mem.available / (1024 * 1024),
                'percent': mem.percent
            }
        except ImportError:
            return {'total_mb': 0, 'available_mb': 0, 'percent': 0}

    def check_and_cleanup(self) -> MemoryStatus:
        mem_info = self.get_memory_usage()
        percent = mem_info.get('percent', 0)

        if percent > self.threshold_percent:
            logger.warning(f"Memory high: {percent:.1f}%, triggering cleanup")
            gc.collect()
            
            # Clear Python's garbage
            collected = gc.collect()
            
            logger.info(f"Memory cleanup done: {collected} objects collected")
            
            # Re-check after cleanup
            mem_info = self.get_memory_usage()
            
            return MemoryStatus(
                current_mb=mem_info.get('available_mb', 0),
                percent_used=mem_info.get('percent', 0),
                action_taken=f"GC: {collected} objects"
            )

        return MemoryStatus(
            current_mb=mem_info.get('available_mb', 0),
            percent_used=percent,
            action_taken="OK"
        )


def get_memory_manager(threshold_percent: int = 85) -> MemoryManager:
    return MemoryManager(threshold_percent)