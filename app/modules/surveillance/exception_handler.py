"""
Exception Handler - Captures socket errors
CRÍTICO - Módulo de manejo de errores

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import traceback
from typing import Dict, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ExceptionRecord:
    exception_type: str
    message: str
    timestamp: float
    stack_trace: str
    source: str


class ExceptionHandler:
    """
    Manejador centralizado de excepciones de red/socket.
    """

    def __init__(self):
        self._exceptions: List[ExceptionRecord] = []
        self._handlers: Dict[str, callable] = {}

    def register_handler(self, exception_type: str, handler: callable) -> None:
        self._handlers[exception_type] = handler

    def handle(self, exception: Exception, source: str = "unknown") -> Optional[str]:
        record = ExceptionRecord(
            exception_type=type(exception).__name__,
            message=str(exception),
            timestamp=logging.time.time(),
            stack_trace=traceback.format_exc(),
            source=source
        )
        
        self._exceptions.append(record)
        
        # Log del error
        logger.error(f"Exception in {source}: {record.exception_type}: {record.message}")
        
        # Buscar handler específico
        handler = self._handlers.get(record.exception_type)
        if handler:
            return handler(exception)
        
        # Handler genérico para socket errors
        if 'socket' in record.exception_type.lower():
            return self._handle_socket_error(exception, source)
        
        return None

    def _handle_socket_error(self, exception: Exception, source: str) -> str:
        msg = str(exception).lower()
        
        if 'timeout' in msg:
            return "RETRY"
        elif 'refused' in msg:
            return "RETRY_BACKOFF"
        elif 'reset' in msg:
            return "RECONNECT"
        else:
            return "LOG_AND_CONTINUE"

    def get_recent_exceptions(self, count: int = 10) -> List[ExceptionRecord]:
        return self._exceptions[-count:]

    def get_exception_count(self) -> int:
        return len(self._exceptions)


def get_exception_handler() -> ExceptionHandler:
    return ExceptionHandler()