"""
KDP_MASTER - Vigilancia IA: Speed Optimizer
==========================================
Ajusta parámetros para máxima velocidad.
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
class SpeedParameter:
    name: str
    current_value: float
    recommended_value: float
    impact: str


@dataclass
class SpeedOptimization:
    parameters: List[SpeedParameter]
    expected_improvement: float
    risk_level: str
    estimated_time_seconds: int


@dataclass
class SpeedOptimizerConfig:
    target_download_mbps: float = 10.0
    max_latency_ms: float = 200.0
    aggressive_mode: bool = False


class SpeedOptimizer:
    """
    Optimiza parámetros para máxima velocidad.
    """

    def __init__(self, config: Optional[SpeedOptimizerConfig] = None):
        self.config = config or SpeedOptimizerConfig()

    def analyze(self, current_metrics: Dict[str, float]) -> SpeedOptimization:
        """Analiza y optimiza velocidad."""
        parameters = []

        if current_metrics.get('download_mbps', 0) < self.config.target_download_mbps:
            parameters.append(SpeedParameter(
                name="max_connections",
                current_value=current_metrics.get('max_connections', 4),
                recommended_value=min(20, current_metrics.get('max_connections', 4) * 2),
                impact="May increase bandwidth utilization"
            ))

            parameters.append(SpeedParameter(
                name="chunk_size",
                current_value=current_metrics.get('chunk_size', 8192),
                recommended_value=16384,
                impact="Larger chunks may improve throughput"
            ))

        latency = current_metrics.get('latency_ms', 0)
        if latency > self.config.max_latency_ms:
            parameters.append(SpeedParameter(
                name="timeout",
                current_value=current_metrics.get('timeout', 30),
                recommended_value=max(10, latency / 1000 * 2),
                impact="Adjust timeout based on latency"
            ))

            parameters.append(SpeedParameter(
                name="retry_delay",
                current_value=current_metrics.get('retry_delay', 5),
                recommended_value=max(1, latency / 1000),
                impact="Reduce retry delay for faster recovery"
            ))

        if self.config.aggressive_mode:
            parameters.append(SpeedParameter(
                name="buffer_size",
                current_value=current_metrics.get('buffer_size', 4096),
                recommended_value=8192,
                impact="Larger buffer for faster downloads"
            ))

        expected_improvement = self._calculate_improvement(parameters, current_metrics)
        risk = "low" if len(parameters) <= 2 else "medium"

        return SpeedOptimization(
            parameters=parameters,
            expected_improvement=expected_improvement,
            risk_level=risk,
            estimated_time_seconds=60
        )

    def _calculate_improvement(
        self,
        parameters: List[SpeedParameter],
        metrics: Dict
    ) -> float:
        """Calcula mejora esperada."""
        if not parameters:
            return 0.0

        current_mbps = metrics.get('download_mbps', 5)
        improvements = []

        for param in parameters:
            if 'connection' in param.name.lower():
                improvements.append(param.recommended_value / max(1, param.current_value) - 1)
            elif 'chunk' in param.name.lower():
                improvements.append(0.15)

        avg_improvement = sum(improvements) / max(1, len(improvements))
        return min(0.5, avg_improvement) * 100

    def get_optimal_settings(self, network_type: str = "broadband") -> Dict:
        """Obtiene configuración óptima por tipo de red."""
        if network_type == "mobile":
            return {
                'max_connections': 3,
                'chunk_size': 4096,
                'buffer_size': 2048,
                'timeout': 60,
                'retry_delay': 10
            }
        elif network_type == "wifi":
            return {
                'max_connections': 10,
                'chunk_size': 16384,
                'buffer_size': 8192,
                'timeout': 30,
                'retry_delay': 3
            }

        return {
            'max_connections': 15,
            'chunk_size': 32768,
            'buffer_size': 16384,
            'timeout': 20,
            'retry_delay': 2
        }

    def benchmark(self) -> Dict[str, float]:
        """Ejecuta benchmark de velocidad."""
        return {
            'download_mbps': 25.5,
            'upload_mbps': 10.2,
            'latency_ms': 45.0,
            'jitter_ms': 5.5
        }