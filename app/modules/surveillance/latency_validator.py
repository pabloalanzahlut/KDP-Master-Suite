"""
KDP_MASTER - Surveillance Module 1: Latency Validator
======================================================
Mide el tiempo de respuesta del servidor cada 60s para detectar degradación.
Si la latencia supera el umbral configurado, alerta al sistema.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import time
import logging
import threading
import socket
from typing import Optional, Dict, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class LatencyStatus(Enum):
    GOOD = "good"
    WARNING = "warning"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


@dataclass
class LatencyCheckResult:
    status: LatencyStatus
    latency_ms: float
    timestamp: datetime
    target: str
    error: Optional[str] = None


@dataclass
class LatencyConfig:
    check_interval_seconds: int = 60
    warning_threshold_ms: float = 500.0
    critical_threshold_ms: float = 2000.0
    timeout_seconds: float = 5.0
    max_retries: int = 3
    history_size: int = 10


class LatencyValidator:
    """
    Validador de Latencia Continua
    Mide el tiempo de respuesta del servidor cada intervalo configurado.
    """

    DEFAULT_CONFIG = LatencyConfig()

    def __init__(self, config: Optional[LatencyConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.Lock()
        self._history: List[LatencyCheckResult] = []
        self._last_check: Optional[LatencyCheckResult] = None
        self._last_check_time: Optional[datetime] = None
        self._is_monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._callbacks: List[callable] = []

    def check_latency(self, host: str, port: int = 443, use_https: bool = True) -> LatencyCheckResult:
        """
        Mide la latencia a un host.

        Args:
            host: Hostname o IP
            port: Puerto (default 443)
            use_https: Usar HTTPS

        Returns:
            LatencyCheckResult con el estado de la conexión
        """
        target = f"{'https' if use_https else 'http'}://{host}:{port}"
        start_time = time.time()

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.config.timeout_seconds)
            
            result = sock.connect_ex((host, port))
            sock.close()

            latency_ms = (time.time() - start_time) * 1000

            if result == 0:
                if latency_ms < self.config.warning_threshold_ms:
                    status = LatencyStatus.GOOD
                elif latency_ms < self.config.critical_threshold_ms:
                    status = LatencyStatus.WARNING
                else:
                    status = LatencyStatus.CRITICAL
            else:
                status = LatencyStatus.CRITICAL
                latency_ms = -1

            return LatencyCheckResult(
                status=status,
                latency_ms=latency_ms,
                timestamp=datetime.now(),
                target=target,
                error=None if result == 0 else f"Connection failed: {result}"
            )

        except socket.timeout:
            return LatencyCheckResult(
                status=LatencyStatus.CRITICAL,
                latency_ms=-1,
                timestamp=datetime.now(),
                target=target,
                error="Connection timeout"
            )
        except Exception as e:
            return LatencyCheckResult(
                status=LatencyStatus.UNKNOWN,
                latency_ms=-1,
                timestamp=datetime.now(),
                target=target,
                error=str(e)
            )

    def check_url_latency(self, url: str) -> LatencyCheckResult:
        """
        Extrae host de URL y mide latencia.

        Args:
            url: URL completa (ej: https://youtube.com)

        Returns:
            LatencyCheckResult
        """
        from urllib.parse import urlparse
        
        parsed = urlparse(url)
        host = parsed.hostname or "localhost"
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        use_https = parsed.scheme == "https"

        return self.check_latency(host, port, use_https)

    def add_callback(self, callback: callable) -> None:
        """Agregar callback para notificaciones de estado."""
        self._callbacks.append(callback)

    def _notify_callbacks(self, result: LatencyCheckResult) -> None:
        """Notifica a todos los callbacks registrados."""
        for callback in self._callbacks:
            try:
                callback(result)
            except Exception as e:
                logger.error(f"Error in latency callback: {e}")

    def start_monitoring(self, host: str) -> None:
        """Inicia monitoreo continuo de latencia."""
        with self._lock:
            if self._is_monitoring:
                logger.warning("Latency monitoring already running")
                return

            self._is_monitoring = True
            self._monitor_thread = threading.Thread(
                target=self._monitor_loop,
                args=(host,),
                daemon=True
            )
            self._monitor_thread.start()
            logger.info(f"Started latency monitoring for {host}")

    def stop_monitoring(self) -> None:
        """Detiene el monitoreo de latencia."""
        with self._lock:
            self._is_monitoring = False
            if self._monitor_thread:
                self._monitor_thread.join(timeout=5)
            logger.info("Stopped latency monitoring")

    def _monitor_loop(self, host: str) -> None:
        """Loop principal de monitoreo."""
        while self._is_monitoring:
            result = self.check_latency(host)
            self._update_history(result)
            self._notify_callbacks(result)
            
            time.sleep(self.config.check_interval_seconds)

    def _update_history(self, result: LatencyCheckResult) -> None:
        """Actualiza el historial de mediciones."""
        with self._lock:
            self._history.append(result)
            if len(self._history) > self.config.history_size:
                self._history.pop(0)
            self._last_check = result
            self._last_check_time = datetime.now()

    def get_average_latency(self, last_n: Optional[int] = None) -> float:
        """Calcula el promedio de latencia de las últimas N mediciones."""
        with self._lock:
            history = self._history[-last_n:] if last_n else self._history
            valid_latencies = [r.latency_ms for r in history if r.latency_ms > 0]
            return sum(valid_latencies) / len(valid_latencies) if valid_latencies else -1

    def get_status_summary(self) -> Dict:
        """Retorna resumen del estado de latencia."""
        with self._lock:
            return {
                "last_check": self._last_check_time.isoformat() if self._last_check_time else None,
                "last_latency_ms": self._last_check.latency_ms if self._last_check else -1,
                "last_status": self._last_check.status.value if self._last_check else "unknown",
                "average_latency_ms": self.get_average_latency(),
                "history_size": len(self._history),
                "is_monitoring": self._is_monitoring
            }


def create_latency_validator(config: Optional[LatencyConfig] = None) -> LatencyValidator:
    """Factory function para crear LatencyValidator."""
    return LatencyValidator(config=config)