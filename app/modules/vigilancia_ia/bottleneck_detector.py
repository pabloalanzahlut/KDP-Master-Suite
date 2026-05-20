"""
KDP_MASTER - Vigilancia IA: Bottleneck Detector
==============================================
Identifica si el límite es red, disco, CPU o memoria.
Usa Ollama local para análisis de métricas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class BottleneckType(Enum):
    NETWORK = "network"
    DISK = "disk"
    CPU = "cpu"
    MEMORY = "memory"
    NONE = "none"


class Severity(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class BottleneckResult:
    bottleneck_type: BottleneckType
    severity: Severity
    confidence: float
    metric_details: Dict[str, float]
    recommendations: List[str]
    timestamp: datetime


@dataclass
class BottleneckConfig:
    network_threshold_kbps: float = 100.0
    disk_threshold_mbps: float = 50.0
    cpu_threshold_percent: float = 85.0
    memory_threshold_percent: float = 90.0


class BottleneckDetector:
    """
    Detecta cuellos de botella en el sistema.
    """

    def __init__(self, config: Optional[BottleneckConfig] = None):
        self.config = config or BottleneckConfig()
        self._history: List[BottleneckResult] = []

    def analyze(self, metrics: Dict[str, float]) -> BottleneckResult:
        """Analiza métricas y detecta bottleneck."""
        network_speed = metrics.get('network_speed_kbps', 1000)
        disk_speed = metrics.get('disk_speed_mbps', 100)
        cpu_usage = metrics.get('cpu_usage_percent', 20)
        memory_usage = metrics.get('memory_usage_percent', 50)

        metric_details = {
            'network_speed_kbps': network_speed,
            'disk_speed_mbps': disk_speed,
            'cpu_usage_percent': cpu_usage,
            'memory_usage_percent': memory_usage
        }

        bottlenecks = []
        severity = Severity.LOW

        if network_speed < self.config.network_threshold_kbps:
            bottlenecks.append(BottleneckType.NETWORK)
            severity = max(severity, Severity.HIGH if network_speed < 50 else Severity.MEDIUM)

        if disk_speed < self.config.disk_threshold_mbps:
            bottlenecks.append(BottleneckType.DISK)
            severity = max(severity, Severity.HIGH if disk_speed < 25 else Severity.MEDIUM)

        if cpu_usage > self.config.cpu_threshold_percent:
            bottlenecks.append(BottleneckType.CPU)
            severity = max(severity, Severity.HIGH if cpu_usage > 95 else Severity.MEDIUM)

        if memory_usage > self.config.memory_threshold_percent:
            bottlenecks.append(BottleneckType.MEMORY)
            severity = max(severity, Severity.HIGH if memory_usage > 95 else Severity.MEDIUM)

        bottleneck_type = bottlenecks[0] if bottlenecks else BottleneckType.NONE
        confidence = self._calculate_confidence(metrics, bottleneck_type)

        recommendations = self._get_recommendations(bottleneck_type, metrics)

        result = BottleneckResult(
            bottleneck_type=bottleneck_type,
            severity=severity,
            confidence=confidence,
            metric_details=metric_details,
            recommendations=recommendations,
            timestamp=datetime.now()
        )

        self._history.append(result)
        return result

    def _calculate_confidence(self, metrics: Dict[str, float], bottleneck: BottleneckType) -> float:
        """Calcula confianza de la detección."""
        if bottleneck == BottleneckType.NONE:
            return 0.95

        base_confidence = 0.7
        metrics_count = len(metrics)

        if metrics_count >= 4:
            base_confidence += 0.15

        severity_score = sum(1 for v in metrics.values() if v > 80 or v < 20)
        base_confidence += severity_score * 0.05

        return min(0.99, base_confidence)

    def _get_recommendations(self, bottleneck: BottleneckType, metrics: Dict[str, float]) -> List[str]:
        """Genera recomendaciones basadas en bottleneck."""
        recommendations = []

        if bottleneck == BottleneckType.NETWORK:
            recommendations.append("Consider using a different DNS server")
            recommendations.append("Check for ISP throttling")
            recommendations.append("Use a CDN for static content")

        elif bottleneck == BottleneckType.DISK:
            recommendations.append("Defragment or switch to SSD")
            recommendations.append("Move temp files to RAM disk")
            recommendations.append("Reduce log rotation interval")

        elif bottleneck == BottleneckType.CPU:
            recommendations.append("Reduce concurrent connections")
            recommendations.append("Disable unnecessary background processes")
            recommendations.append("Consider CPU upgrade")

        elif bottleneck == BottleneckType.MEMORY:
            recommendations.append("Clear caches more frequently")
            recommendations.append("Reduce worker threads")
            recommendations.append("Add more RAM or enable swap")

        return recommendations

    def get_trends(self) -> Dict[str, List[BottleneckType]]:
        """Obtiene tendencias de los últimos análisis."""
        recent = self._history[-10:] if len(self._history) > 10 else self._history

        return {
            'recent_bottlenecks': [r.bottleneck_type for r in recent],
            'most_common': self._most_common_bottleneck(recent) if recent else None
        }

    def _most_common_bottleneck(self, results: List[BottleneckResult]) -> BottleneckType:
        """Encuentra el bottleneck más común."""
        from collections import Counter
        types = [r.bottleneck_type for r in results]
        return Counter(types).most_common(1)[0][0] if types else BottleneckType.NONE