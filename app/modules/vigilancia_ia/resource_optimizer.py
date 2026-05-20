"""
KDP_MASTER - Vigilancia IA: Resource Optimizer
=============================================
Ajusta recursos para no competir con otras apps.
Usa Ollama para optimización inteligente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ResourceAllocation:
    cpu_percent: float
    memory_mb: int
    threads: int
    io_priority: int


@dataclass
class OptimizationRecommendation:
    action: str
    current_value: float
    recommended_value: float
    reason: str


@dataclass
class ResourceOptimizerConfig:
    max_cpu_percent: float = 30.0
    max_memory_mb: int = 512
    min_threads: int = 2
    max_threads: int = 8


class ResourceOptimizer:
    """
    Optimiza uso de recursos para evitar competencia.
    """

    def __init__(self, config: Optional[ResourceOptimizerConfig] = None):
        self.config = config or ResourceOptimizerConfig()

    def get_current_allocation(self) -> ResourceAllocation:
        """Obtiene asignación actual."""
        try:
            import psutil
            return ResourceAllocation(
                cpu_percent=psutil.cpu_percent() / 2,
                memory_mb=int(psutil.Process().memory_info().rss / 1024 / 1024),
                threads=4,
                io_priority=4
            )
        except:
            return ResourceAllocation(
                cpu_percent=15.0,
                memory_mb=256,
                threads=4,
                io_priority=4
            )

    def analyze(self, other_processes: List[Dict]) -> List[OptimizationRecommendation]:
        """Analiza y sugiere optimización."""
        recommendations = []

        if other_processes:
            high_cpu = sum(1 for p in other_processes if p.get('cpu', 0) > 50)
            if high_cpu > 2:
                recommendations.append(OptimizationRecommendation(
                    action="reduce_cpu",
                    current_value=30.0,
                    recommended_value=20.0,
                    reason=f"{high_cpu} high-CPU processes detected"
                ))

            high_memory = sum(1 for p in other_processes if p.get('memory_mb', 0) > 500)
            if high_memory > 1:
                recommendations.append(OptimizationRecommendation(
                    action="reduce_memory",
                    current_value=512,
                    recommended_value=256,
                    reason="High memory usage by other processes"
                ))

        return recommendations

    def get_optimal_settings(self, priority: str = "balanced") -> Dict:
        """Obtiene configuración óptima."""
        if priority == "low":
            return {
                'cpu_percent': 10.0,
                'memory_mb': 128,
                'threads': 2,
                'nice_value': 10
            }
        elif priority == "high":
            return {
                'cpu_percent': 50.0,
                'memory_mb': 1024,
                'threads': 8,
                'nice_value': -5
            }

        return {
            'cpu_percent': 25.0,
            'memory_mb': 384,
            'threads': 4,
            'nice_value': 0
        }

    def should_throttle(self, system_load: float) -> Tuple[bool, str]:
        """Determina si debe limitarse."""
        if system_load > 80:
            return True, f"System load ({system_load}%) too high"
        if system_load > 60:
            return True, f"Throttling recommended at {system_load}%"
        return False, "Normal operation"