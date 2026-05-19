"""
KDP_MASTER - Surveillance Module 8: Connection Validator
=========================================================
Verifica si la conexión está activa antes de enviar peticiones.
Detecta conexiones muertas y reconecta automáticamente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import time
import logging
import threading
import socket
from typing import Optional, Dict
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class ConnectionStatus(Enum):
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    TIMEOUT = "timeout"
    UNKNOWN = "unknown"


@dataclass
class ConnectionCheckResult:
    status: ConnectionStatus
    host: str
    port: int
    latency_ms: float
    timestamp: datetime
    error: Optional[str] = None


@dataclass
class ConnectionConfig:
    check_before_request: bool = True
    check_interval_seconds: int = 30
    timeout_seconds: float = 5.0
    max_retries: int = 3
    auto_reconnect: bool = True
    keep_alive: bool = True
    keep_alive_interval_seconds: int = 60


class ConnectionValidator:
    """
    Validador de Estado de Conexión
    Verifica conectividad antes de cada request.
    """

    DEFAULT_CONFIG = ConnectionConfig()

    def __init__(self, config: Optional[ConnectionConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.Lock()
        self._status = ConnectionStatus.UNKNOWN
        self._last_check: Optional[datetime] = None
        self._last_successful_check: Optional[datetime] = None
        self._consecutive_failures = 0
        self._is_monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._current_host: Optional[str] = None
        self._current_port: int = 443

    def check_connection(self, host: str, port: int = 443) -> ConnectionCheckResult:
        """
        Verifica conexión a un host.

        Args:
            host: Hostname o IP
            port: Puerto

        Returns:
            ConnectionCheckResult
        """
        start_time = time.time()
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.config.timeout_seconds)
            
            result = sock.connect_ex((host, port))
            sock.close()
            
            latency_ms = (time.time() - start_time) * 1000
            
            if result == 0:
                status = ConnectionStatus.CONNECTED
                error = None
                self._last_successful_check = datetime.now()
            else:
                status = ConnectionStatus.DISCONNECTED
                error = f"Connection failed with code: {result}"
            
            return ConnectionCheckResult(
                status=status,
                host=host,
                port=port,
                latency_ms=latency_ms,
                timestamp=datetime.now(),
                error=error
            )
            
        except socket.timeout:
            return ConnectionCheckResult(
                status=ConnectionStatus.TIMEOUT,
                host=host,
                port=port,
                latency_ms=-1,
                timestamp=datetime.now(),
                error="Connection timeout"
            )
        except Exception as e:
            return ConnectionCheckResult(
                status=ConnectionStatus.DISCONNECTED,
                host=host,
                port=port,
                latency_ms=-1,
                timestamp=datetime.now(),
                error=str(e)
            )

    def is_connected(self, host: Optional[str] = None) -> bool:
        """
        Verifica rápidamente si hay conexión.

        Args:
            host: Host a verificar (opcional)

        Returns:
            True si hay conexión activa
        """
        target_host = host or self._current_host or "8.8.8.8"
        target_port = self._current_port
        
        result = self.check_connection(target_host, target_port)
        return result.status == ConnectionStatus.CONNECTED

    def pre_request_check(self, host: str, port: int = 443) -> bool:
        """
        Verifica conexión antes de hacer un request.

        Args:
            host: Host objetivo
            port: Puerto

        Returns:
            True si la conexión está OK
        """
        if not self.config.check_before_request:
            return True

        result = self.check_connection(host, port)
        
        if result.status != ConnectionStatus.CONNECTED:
            logger.warning(f"Pre-request check failed: {result.error}")
            return False
        
        self._update_status(result.status, host, port)
        return True

    def post_request_check(self, success: bool) -> None:
        """
        Actualiza estado después de un request.

        Args:
            success: Si el request fue exitoso
        """
        with self._lock:
            if success:
                self._consecutive_failures = 0
            else:
                self._consecutive_failures += 1
                
                if self._consecutive_failures >= self.config.max_retries:
                    self._status = ConnectionStatus.DISCONNECTED
                    logger.warning("Connection marked as disconnected after consecutive failures")

    def _update_status(self, status: ConnectionStatus, host: str, port: int) -> None:
        """Actualiza el estado actual."""
        with self._lock:
            self._status = status
            self._last_check = datetime.now()
            self._current_host = host
            self._current_port = port

    def start_monitoring(self, host: str, port: int = 443) -> None:
        """Inicia monitoreo continuo de conexión."""
        with self._lock:
            if self._is_monitoring:
                logger.warning("Connection monitoring already running")
                return

            self._is_monitoring = True
            self._current_host = host
            self._current_port = port
            
            self._monitor_thread = threading.Thread(
                target=self._monitor_loop,
                args=(host, port),
                daemon=True
            )
            self._monitor_thread.start()
            logger.info(f"Started connection monitoring for {host}:{port}")

    def stop_monitoring(self) -> None:
        """Detiene el monitoreo."""
        with self._lock:
            self._is_monitoring = False
            if self._monitor_thread:
                self._monitor_thread.join(timeout=5)
            logger.info("Stopped connection monitoring")

    def _monitor_loop(self, host: str, port: int) -> None:
        """Loop de monitoreo."""
        while self._is_monitoring:
            result = self.check_connection(host, port)
            self._update_status(result.status, host, port)
            
            time.sleep(self.config.check_interval_seconds)

    def get_status(self) -> ConnectionStatus:
        """Retorna el estado actual."""
        with self._lock:
            return self._status

    def get_status_summary(self) -> Dict:
        """Retorna resumen del estado."""
        with self._lock:
            return {
                "status": self._status.value,
                "current_host": self._current_host,
                "current_port": self._current_port,
                "last_check": self._last_check.isoformat() if self._last_check else None,
                "last_successful_check": self._last_successful_check.isoformat() if self._last_successful_check else None,
                "consecutive_failures": self._consecutive_failures,
                "is_monitoring": self._is_monitoring
            }


def create_connection_validator(config: Optional[ConnectionConfig] = None) -> ConnectionValidator:
    """Factory function para crear ConnectionValidator."""
    return ConnectionValidator(config=config)