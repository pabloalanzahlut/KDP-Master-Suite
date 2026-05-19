"""
KDP_MASTER - Surveillance Module 7: Timeout Manager
===================================================
Gestor de timeouts configurables por tipo de fuente.
Permite definir tiempos máximos de espera según el tipo de operación.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import time
import logging
import threading
from typing import Optional, Dict, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class OperationType(Enum):
    DOWNLOAD = "download"
    UPLOAD = "upload"
    API_CALL = "api_call"
    WEBSOCKET = "websocket"
    STREAM = "stream"
    GENERIC = "generic"


@dataclass
class TimeoutConfig:
    default_timeout: float = 30.0
    download_timeout: float = 120.0
    upload_timeout: float = 60.0
    api_call_timeout: float = 30.0
    websocket_timeout: float = 10.0
    stream_timeout: float = 300.0
    connect_timeout: float = 10.0
    read_timeout: float = 30.0
    retry_on_timeout: bool = True


@dataclass
class TimeoutResult:
    success: bool
    operation: str
    timeout_used: float
    elapsed_time: float
    error: Optional[str] = None
    attempts: int = 1


class TimeoutManager:
    """
    Gestor de Timeouts Configurables
    Administra timeouts por tipo de operación.
    """

    DEFAULT_CONFIG = TimeoutConfig()

    def __init__(self, config: Optional[TimeoutConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.Lock()
        self._custom_timeouts: Dict[str, float] = {}
        self._stats = {
            'total_operations': 0,
            'timeout_operations': 0,
            'successful_operations': 0,
            'by_type': {}
        }

    def get_timeout(self, operation_type: OperationType = OperationType.GENERIC,
                    custom_key: Optional[str] = None) -> float:
        """
        Obtiene el timeout para un tipo de operación.

        Args:
            operation_type: Tipo de operación
            custom_key: Clave custom para timeout específico

        Returns:
            Timeout en segundos
        """
        if custom_key and custom_key in self._custom_timeouts:
            return self._custom_timeouts[custom_key]

        timeout_map = {
            OperationType.DOWNLOAD: self.config.download_timeout,
            OperationType.UPLOAD: self.config.upload_timeout,
            OperationType.API_CALL: self.config.api_call_timeout,
            OperationType.WEBSOCKET: self.config.websocket_timeout,
            OperationType.STREAM: self.config.stream_timeout,
            OperationType.GENERIC: self.config.default_timeout
        }

        return timeout_map.get(operation_type, self.config.default_timeout)

    def set_custom_timeout(self, key: str, timeout: float) -> None:
        """
        Define un timeout custom para una clave específica.

        Args:
            key: Identificador único
            timeout: Timeout en segundos
        """
        with self._lock:
            self._custom_timeouts[key] = timeout
            logger.info(f"Set custom timeout for '{key}': {timeout}s")

    def remove_custom_timeout(self, key: str) -> bool:
        """Remueve un timeout custom."""
        with self._lock:
            if key in self._custom_timeouts:
                del self._custom_timeouts[key]
                return True
        return False

    def execute_with_timeout(self, func: Callable, operation_type: OperationType = OperationType.GENERIC,
                             custom_key: Optional[str] = None,
                             *args, **kwargs) -> tuple:
        """
        Ejecuta función con timeout.

        Args:
            func: Función a ejecutar
            operation_type: Tipo de operación
            custom_key: Clave custom
            *args: Argumentos posicionales
            **kwargs: Argumentos nombrados

        Returns:
            (result, TimeoutResult)
        """
        timeout = self.get_timeout(operation_type, custom_key)
        operation_name = custom_key or operation_type.value

        with self._lock:
            self._stats['total_operations'] += 1
            type_key = operation_type.value
            self._stats['by_type'][type_key] = self._stats['by_type'].get(type_key, 0) + 1

        start_time = time.time()

        try:
            result = func(*args, **kwargs)
            elapsed = time.time() - start_time

            with self._lock:
                self._stats['successful_operations'] += 1

            return result, TimeoutResult(
                success=True,
                operation=operation_name,
                timeout_used=timeout,
                elapsed_time=elapsed,
                error=None,
                attempts=1
            )

        except TimeoutError:
            elapsed = time.time() - start_time

            with self._lock:
                self._stats['timeout_operations'] += 1

            logger.warning(f"Operation '{operation_name}' timed out after {elapsed:.2f}s (timeout: {timeout}s)")

            return None, TimeoutResult(
                success=False,
                operation=operation_name,
                timeout_used=timeout,
                elapsed_time=elapsed,
                error=f"Operation timed out after {timeout}s",
                attempts=1
            )

        except Exception as e:
            elapsed = time.time() - start_time

            return None, TimeoutResult(
                success=False,
                operation=operation_name,
                timeout_used=timeout,
                elapsed_time=elapsed,
                error=str(e),
                attempts=1
            )

    def create_timer(self, operation_type: OperationType = OperationType.GENERIC,
                     custom_key: Optional[str] = None) -> float:
        """Crea un timer para medir tiempo."""
        timeout = self.get_timeout(operation_type, custom_key)
        return time.time() + timeout

    def check_timer(self, timer: float, operation_name: str = "operation") -> bool:
        """Verifica si un timer ha expirado."""
        remaining = timer - time.time()
        if remaining <= 0:
            logger.warning(f"Timer expired for {operation_name}")
            return False
        return True

    def get_stats(self) -> Dict:
        """Retorna estadísticas."""
        with self._lock:
            total = self._stats['total_operations']
            return {
                **self._stats,
                'success_rate': self._stats['successful_operations'] / total if total > 0 else 0,
                'timeout_rate': self._stats['timeout_operations'] / total if total > 0 else 0
            }

    def reset_stats(self) -> None:
        """Resetea las estadísticas."""
        with self._lock:
            self._stats = {
                'total_operations': 0,
                'timeout_operations': 0,
                'successful_operations': 0,
                'by_type': {}
            }


def create_timeout_manager(config: Optional[TimeoutConfig] = None) -> TimeoutManager:
    """Factory function para crear TimeoutManager."""
    return TimeoutManager(config=config)