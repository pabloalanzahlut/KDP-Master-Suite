"""
KDP_MASTER - Surveillance Module: API Latency Monitor
======================================================
Mide tiempos de respuesta de APIs externas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import time
import logging
import statistics
from enum import Enum
from typing import Optional, List, Dict
from dataclasses import dataclass, field
from datetime import datetime


logger = logging.getLogger(__name__)


class LatencyLevel(Enum):
    FAST = "fast"
    MODERATE = "moderate"
    SLOW = "slow"
    TIMEOUT = "timeout"
    ERROR = "error"


@dataclass
class LatencySample:
    endpoint: str
    latency_ms: float
    level: LatencyLevel
    timestamp: datetime
    error: Optional[str] = None


@dataclass
class EndpointStats:
    endpoint: str
    avg_latency: float
    min_latency: float
    max_latency: float
    median_latency: float
    sample_count: int
    last_level: LatencyLevel


@dataclass
class APILatencyConfig:
    slow_threshold_ms: float = 1000.0
    timeout_ms: float = 5000.0
    max_samples: int = 100
    warn_on_slow: bool = True


class APILatencyMonitor:
    """Monitorea latencia de endpoints API."""

    def __init__(self, config: Optional[APILatencyConfig] = None):
        self.config = config or APILatencyConfig()
        self._samples: Dict[str, List[LatencySample]] = {}

    def measure(self, endpoint: str, measure_func: callable) -> LatencySample:
        """Mide latencia ejecutando una función."""
        start = time.perf_counter()
        try:
            measure_func()
            elapsed_ms = (time.perf_counter() - start) * 1000
        except Exception as e:
            elapsed_ms = (time.perf_counter() - start) * 1000
            sample = LatencySample(
                endpoint=endpoint,
                latency_ms=elapsed_ms,
                level=LatencyLevel.ERROR,
                timestamp=datetime.now(),
                error=str(e),
            )
            self._add_sample(endpoint, sample)
            return sample

        if elapsed_ms >= self.config.timeout_ms:
            level = LatencyLevel.TIMEOUT
        elif elapsed_ms >= self.config.slow_threshold_ms:
            level = LatencyLevel.SLOW
        elif elapsed_ms >= self.config.slow_threshold_ms / 2:
            level = LatencyLevel.MODERATE
        else:
            level = LatencyLevel.FAST

        sample = LatencySample(
            endpoint=endpoint,
            latency_ms=elapsed_ms,
            level=level,
            timestamp=datetime.now(),
        )
        self._add_sample(endpoint, sample)
        return sample

    def _add_sample(self, endpoint: str, sample: LatencySample) -> None:
        if endpoint not in self._samples:
            self._samples[endpoint] = []
        self._samples[endpoint].append(sample)
        if len(self._samples[endpoint]) > self.config.max_samples:
            self._samples[endpoint].pop(0)

    def get_stats(self, endpoint: Optional[str] = None) -> List[EndpointStats]:
        """Retorna estadísticas por endpoint."""
        endpoints = [endpoint] if endpoint else list(self._samples.keys())
        stats = []

        for ep in endpoints:
            samples = self._samples.get(ep, [])
            if not samples:
                continue

            latencies = [s.latency_ms for s in samples]
            stats.append(EndpointStats(
                endpoint=ep,
                avg_latency=statistics.mean(latencies),
                min_latency=min(latencies),
                max_latency=max(latencies),
                median_latency=statistics.median(latencies),
                sample_count=len(samples),
                last_level=samples[-1].level,
            ))

        return stats

    def get_slow_endpoints(self, threshold_ms: Optional[float] = None) -> List[str]:
        """Retorna endpoints con latencia alta."""
        threshold = threshold_ms or self.config.slow_threshold_ms
        slow = []
        for ep, samples in self._samples.items():
            if samples and samples[-1].latency_ms >= threshold:
                slow.append(ep)
        return slow


def create_latency_monitor(**kwargs) -> APILatencyMonitor:
    return APILatencyMonitor(APILatencyConfig(**kwargs))
