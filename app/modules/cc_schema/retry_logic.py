"""
Retry Logic Engine - Módulo 33 de URL Intelligence
=================================================
Reintenta peticiones fallidas con backoff exponencial.
Reintentar tras timeout de red.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import time
from typing import Callable, Any, Optional, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class RetryStrategy(Enum):
    FIXED = "fixed"
    LINEAR = "linear"
    EXPONENTIAL = "exponential"
    FIBONACCI = "fibonacci"


@dataclass
class RetryResult:
    success: bool
    attempts: int
    total_time_ms: float
    result: Any
    error: Optional[str]
    last_exception: Optional[str]


class RetryLogicEngine:
    """
    Motor de reintentos con estrategias configurables.
    Implementa backoff exponencial para recuperación de errores.
    """

    DEFAULT_MAX_ATTEMPTS = 3
    DEFAULT_BASE_DELAY = 1.0

    def __init__(
        self,
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
        base_delay: float = DEFAULT_BASE_DELAY,
        strategy: RetryStrategy = RetryStrategy.EXPONENTIAL,
        max_delay: float = 60.0
    ):
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.strategy = strategy
        self.max_delay = max_delay

    def execute(self, func: Callable, *args, **kwargs) -> RetryResult:
        """
        Ejecuta función con reintentos.

        Args:
            func: Función a ejecutar
            *args, **kwargs: Argumentos para la función

        Returns:
            RetryResult con resultado
        """
        start_time = time.time()
        last_error = None

        for attempt in range(1, self.max_attempts + 1):
            try:
                result = func(*args, **kwargs)
                elapsed = (time.time() - start_time) * 1000

                return RetryResult(
                    success=True,
                    attempts=attempt,
                    total_time_ms=elapsed,
                    result=result,
                    error=None,
                    last_exception=None
                )

            except Exception as e:
                last_error = str(e)
                logger.warning(f"Intento {attempt}/{self.max_attempts} falló: {e}")

                if attempt < self.max_attempts:
                    delay = self._calculate_delay(attempt)
                    time.sleep(delay)

        elapsed = (time.time() - start_time) * 1000

        return RetryResult(
            success=False,
            attempts=self.max_attempts,
            total_time_ms=elapsed,
            result=None,
            error=f"Falló después de {self.max_attempts} intentos",
            last_exception=last_error
        )

    def _calculate_delay(self, attempt: int) -> float:
        """Calcula delay según estrategia."""
        if self.strategy == RetryStrategy.FIXED:
            return self.base_delay

        elif self.strategy == RetryStrategy.LINEAR:
            return self.base_delay * attempt

        elif self.strategy == RetryStrategy.EXPONENTIAL:
            delay = self.base_delay * (2 ** (attempt - 1))
            return min(delay, self.max_delay)

        elif self.strategy == RetryStrategy.FIBONACCI:
            a, b = 1, 1
            for _ in range(attempt - 1):
                a, b = b, a + b
            delay = self.base_delay * a
            return min(delay, self.max_delay)

        return self.base_delay

    def execute_with_predicate(
        self,
        func: Callable,
        success_predicate: Callable[[Any], bool],
        *args,
        **kwargs
    ) -> RetryResult:
        """Ejecuta con predicado de éxito."""
        start_time = time.time()
        last_error = None

        for attempt in range(1, self.max_attempts + 1):
            try:
                result = func(*args, **kwargs)

                if success_predicate(result):
                    elapsed = (time.time() - start_time) * 1000
                    return RetryResult(
                        success=True,
                        attempts=attempt,
                        total_time_ms=elapsed,
                        result=result,
                        error=None,
                        last_exception=None
                    )

                last_error = f"Predicato falló en intento {attempt}"

            except Exception as e:
                last_error = str(e)

            if attempt < self.max_attempts:
                delay = self._calculate_delay(attempt)
                time.sleep(delay)

        elapsed = (time.time() - start_time) * 1000

        return RetryResult(
            success=False,
            attempts=self.max_attempts,
            total_time_ms=elapsed,
            result=None,
            error="Predicato nunca exitoso",
            last_exception=last_error
        )


def create_retry_logic_engine(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    strategy: RetryStrategy = RetryStrategy.EXPONENTIAL
) -> RetryLogicEngine:
    """Factory function."""
    return RetryLogicEngine(
        max_attempts=max_attempts,
        base_delay=base_delay,
        strategy=strategy
    )