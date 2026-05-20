"""
CC Schema Monitor - Módulo 46: Network Throttler (Industrial)
==============================================================
Limitador dinámico de ancho de banda por hilo de descarga para
evitar saturar la red corporativa. Permite configurar límites
globales de subida/bajada.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import time
import threading
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict
import queue

logger = logging.getLogger(__name__)


class ThrottleMode(Enum):
    DOWNLOAD = "download"
    UPLOAD = "upload"
    BOTH = "both"


@dataclass
class ThrottleConfig:
    max_bandwidth_mbps: float = 100.0
    per_thread_limit_mbps: Optional[float] = None
    mode: ThrottleMode = ThrottleMode.DOWNLOAD
    enable_adaptive: bool = False
    min_bandwidth_mbps: float = 10.0
    smoothing_factor: float = 0.8


@dataclass
class ThrottleStats:
    bytes_transferred: int = 0
    transfer_time_ms: int = 0
    throttled_time_ms: int = 0
    requests_count: int = 0


class TokenBucket:
    """
    Implementación de Token Bucket para rate limiting.
    """

    def __init__(self, rate_mbps: float, burst_size_mb: float = 1.0):
        self.rate_mbps = rate_mbps
        self.burst_size_mb = burst_size_mb
        self.tokens = burst_size_mb * 1024 * 1024
        self.last_update = time.time()
        self._lock = threading.Lock()

    def consume(self, bytes_needed: int) -> bool:
        """
        Intenta consumir tokens.

        Args:
            bytes_needed: Bytes necesarios para la operación

        Returns:
            True si se puede proceder, False si debe esperar
        """
        with self._lock:
            now = time.time()
            elapsed = now - self.last_update
            self.last_update = now

            tokens_to_add = elapsed * self.rate_mbps * 1024 * 1024 / 8
            self.tokens = min(self.burst_size_mb * 1024 * 1024, self.tokens + tokens_to_add)

            if self.tokens >= bytes_needed:
                self.tokens -= bytes_needed
                return True
            return False

    def wait_time_ms(self, bytes_needed: int) -> int:
        """Calcula tiempo de espera en milisegundos."""
        with self._lock:
            if self.tokens >= bytes_needed:
                return 0
            bytes_missing = bytes_needed - self.tokens
            return int(bytes_missing * 8 / (self.rate_mbps * 1024))


class NetworkThrottler:
    """
    Limitador de Ancho de Banda Industrial
    Controla el tráfico de red para evitar saturación.
    """

    def __init__(self, config: Optional[ThrottleConfig] = None):
        self.config = config or ThrottleConfig()
        self._global_bucket = TokenBucket(
            rate_mbps=self.config.max_bandwidth_mbps,
            burst_size_mb=max(1.0, self.config.max_bandwidth_mbps / 10)
        )
        self._thread_buckets: Dict[int, TokenBucket] = {}
        self._stats: Dict[int, ThrottleStats] = defaultdict(ThrottleStats)
        self._lock = threading.Lock()
        self._enabled = True

    def _get_thread_bucket(self, thread_id: int) -> TokenBucket:
        """Obtiene o crea el bucket para un hilo."""
        with self._lock:
            if thread_id not in self._thread_buckets:
                per_limit = self.config.per_thread_limit_mbps or (
                    self.config.max_bandwidth_mbps / 10
                )
                self._thread_buckets[thread_id] = TokenBucket(
                    rate_mbps=per_limit,
                    burst_size_mb=max(0.5, per_limit / 10)
                )
            return self._thread_buckets[thread_id]

    def acquire(
        self,
        bytes_needed: int,
        thread_id: Optional[int] = None
    ) -> int:
        """
        Adquiere permiso para transferir datos.

        Args:
            bytes_needed: Bytes a transferir
            thread_id: ID del hilo (usa actual si no se especifica)

        Returns:
            Tiempo de espera en ms antes de proceder
        """
        if not self._enabled:
            return 0

        tid = thread_id or threading.current_thread().ident

        bucket = self._get_thread_bucket(tid)

        if bucket.consume(bytes_needed):
            self._global_bucket.consume(bytes_needed)
            with self._lock:
                self._stats[tid].bytes_transferred += bytes_needed
                self._stats[tid].requests_count += 1
            return 0

        wait_ms = bucket.wait_time_ms(bytes_needed)

        if wait_ms > 0:
            with self._lock:
                self._stats[tid].throttled_time_ms += wait_ms

        return wait_ms

    def wait_if_needed(self, bytes_needed: int, thread_id: Optional[int] = None) -> None:
        """
        Bloquea hasta que se pueda proceder con la transferencia.

        Args:
            bytes_needed: Bytes a transferir
            thread_id: ID del hilo
        """
        if not self._enabled:
            return

        wait_ms = self.acquire(bytes_needed, thread_id)
        if wait_ms > 0:
            time.sleep(wait_ms / 1000)

    def set_bandwidth(self, max_mbps: float) -> None:
        """
        Ajusta el ancho de banda máximo.

        Args:
            max_mbps: Nuevo límite en Mbps
        """
        self.config.max_bandwidth_mbps = max_mbps
        self._global_bucket = TokenBucket(
            rate_mbps=max_mbps,
            burst_size_mb=max(1.0, max_mbps / 10)
        )
        logger.info(f"Bandwidth adjusted to {max_mbps} Mbps")

    def enable(self) -> None:
        """Habilita el throttling."""
        self._enabled = True

    def disable(self) -> None:
        """Deshabilita el throttling (modo ilimitado)."""
        self._enabled = False

    def get_stats(self, thread_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Obtiene estadísticas de throttling.

        Args:
            thread_id: ID del hilo (None para global)

        Returns:
            Dict con estadísticas
        """
        with self._lock:
            if thread_id is not None and thread_id in self._stats:
                stats = self._stats[thread_id]
                return {
                    "bytes_transferred": stats.bytes_transferred,
                    "transfer_time_ms": stats.transfer_time_ms,
                    "throttled_time_ms": stats.throttled_time_ms,
                    "requests_count": stats.requests_count,
                    "effective_mbps": (
                        stats.bytes_transferred / (stats.transfer_time_ms + 1) * 8 / 1024
                    )
                }
            else:
                total_bytes = sum(s.bytes_transferred for s in self._stats.values())
                total_throttled = sum(s.throttled_time_ms for s in self._stats.values())
                return {
                    "total_bytes_transferred": total_bytes,
                    "total_throttled_time_ms": total_throttled,
                    "active_threads": len(self._stats),
                    "max_bandwidth_mbps": self.config.max_bandwidth_mbps,
                    "enabled": self._enabled
                }

    def reset_stats(self) -> None:
        """Reinicia las estadísticas."""
        with self._lock:
            self._stats.clear()

    def adaptive_adjust(self, current_speed_mbps: float) -> None:
        """
        Ajuste adaptativo basado en la velocidad actual.

        Args:
            current_speed_mbps: Velocidad actual de transferencia
        """
        if not self.config.enable_adaptive:
            return

        if current_speed_mbps < self.config.min_bandwidth_mbps:
            new_limit = min(
                self.config.max_bandwidth_mbps * 1.2,
                self.config.max_bandwidth_mbps + 20
            )
            self.set_bandwidth(new_limit)
        elif current_speed_mbps > self.config.max_bandwidth_mbps * 0.9:
            new_limit = max(
                self.config.max_bandwidth_mbps * 0.8,
                self.config.min_bandwidth_mbps
            )
            self.set_bandwidth(new_limit)


class GlobalThrottler:
    """
    Gestor global de throttling para toda la aplicación.
    Singleton para mantener configuración consistente.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, config: Optional[ThrottleConfig] = None):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self, config: Optional[ThrottleConfig] = None):
        if not self._initialized:
            self.throttler = NetworkThrottler(config)
            self._initialized = True

    def __getattr__(self, name):
        return getattr(self.throttler, name)


def create_throttler(config: Optional[ThrottleConfig] = None) -> NetworkThrottler:
    """Factory function para crear un throttler."""
    return NetworkThrottler(config=config)


def get_global_throttler(config: Optional[ThrottleConfig] = None) -> GlobalThrottler:
    """Factory function para obtener el throttler global."""
    return GlobalThrottler(config=config)


__all__ = [
    'NetworkThrottler',
    'GlobalThrottler',
    'TokenBucket',
    'ThrottleConfig',
    'ThrottleMode',
    'ThrottleStats',
    'create_throttler',
    'get_global_throttler'
]