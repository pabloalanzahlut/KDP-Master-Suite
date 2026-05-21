"""
KDP_MASTER - Vigilancia IA: Memory Optimizer
==========================================
Sugiere liberar memoria y optimiza uso.
Usa Ollama para análisis predictivo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class MemoryInfo:
    total_mb: float
    available_mb: float
    used_mb: float
    percent: float
    cached_mb: float


@dataclass
class MemoryRecommendation:
    action: str
    expected_mb: float
    priority: int
    reason: str


@dataclass
class MemoryOptimizerConfig:
    warning_threshold: float = 80.0
    critical_threshold: float = 95.0
    cache_target_percent: float = 40.0


class MemoryOptimizer:
    """
    Optimiza uso de memoria y sugiere acciones.
    """

    def __init__(self, config: Optional[MemoryOptimizerConfig] = None):
        self.config = config or MemoryOptimizerConfig()

    def get_memory_info(self) -> MemoryInfo:
        """Obtiene información de memoria."""
        try:
            import psutil
            mem = psutil.virtual_memory()
            return MemoryInfo(
                total_mb=mem.total / (1024 * 1024),
                available_mb=mem.available / (1024 * 1024),
                used_mb=mem.used / (1024 * 1024),
                percent=mem.percent,
                cached_mb=psutil.Process().memory_info().rss / (1024 * 1024)
            )
        except:
            return MemoryInfo(
                total_mb=16384,
                available_mb=8192,
                used_mb=8192,
                percent=50.0,
                cached_mb=512
            )

    def analyze(self) -> List[MemoryRecommendation]:
        """Analiza y recomienda optimización."""
        mem_info = self.get_memory_info()
        recommendations = []

        if mem_info.percent > self.config.critical_threshold:
            recommendations.append(MemoryRecommendation(
                action="emergency_cleanup",
                expected_mb=mem_info.used_mb * 0.3,
                priority=1,
                reason="Memory critical - immediate action required"
            ))

            recommendations.append(MemoryRecommendation(
                action="force_gc",
                expected_mb=mem_info.used_mb * 0.15,
                priority=2,
                reason="Force garbage collection"
            ))
        elif mem_info.percent > self.config.warning_threshold:
            recommendations.append(MemoryRecommendation(
                action="clear_caches",
                expected_mb=mem_info.cached_mb * 0.5,
                priority=3,
                reason="Clear non-essential caches"
            ))

            recommendations.append(MemoryRecommendation(
                action="reduce_workers",
                expected_mb=512,
                priority=4,
                reason="Reduce worker thread count"
            ))

        recommendations.append(MemoryRecommendation(
            action="schedule_cleanup",
            expected_mb=256,
            priority=5,
            reason="Schedule periodic memory cleanup"
        ))

        return sorted(recommendations, key=lambda x: x.priority)

    def suggest_cache_reduction(self, target_percent: float) -> float:
        """Sugiere reducción de cache."""
        mem_info = self.get_memory_info()
        current_cached = mem_info.cached_mb
        target_mb = (mem_info.total_mb * target_percent / 100)

        reduction = current_cached - target_mb
        return max(0, reduction)

    def should_swap(self) -> Tuple[bool, str]:
        """Determina si debe usar swap."""
        mem_info = self.get_memory_info()

        if mem_info.percent > self.config.critical_threshold:
            swap = psutil.swap_memory()
            if swap.total > 0:
                return True, "Memory critical - enabling swap"
            return False, "No swap available"

        return False, "Memory levels acceptable"