"""
KDP_MASTER - Surveillance Module 3: Backoff Manager
====================================================
Gestor de reintentos con backoff exponencial para evitar baneos.
Intervalos: 1s, 2s, 4s, 8s, 16s, 32s (configurable).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import time
import logging
import threading
import random
from typing import Optional, Dict, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class BackoffStrategy(Enum):
    EXPONENTIAL = "exponential"
    LINEAR = "linear"
    FIBONACCI = "fibonacci"
    CONSTANT = "constant"


class BackoffTrigger(Enum):
    RATE_LIMIT = "rate_limit"
    TIMEOUT = "timeout"
    CONNECTION_ERROR = "connection_error"
    HTTP_ERROR = "http_error"
    MANUAL = "manual"


@dataclass
class BackoffResult:
    success: bool
    attempts: int
    total_time: float
    error: Optional[str]
    last_trigger: Optional[BackoffTrigger]


@dataclass
class BackoffConfig:
    max_attempts: int = 6
    base_delay_seconds: float = 1.0
    max_delay_seconds: float = 60.0
    exponential_base: float = 2.0
    jitter_range: float = 0.2
    strategy: BackoffStrategy = BackoffStrategy.EXPONENTIAL
    retry_on: list = field(default_factory=lambda: [
        BackoffTrigger.RATE_LIMIT,
        BackoffTrigger.TIMEOUT,
        BackoffTrigger.CONNECTION_ERROR
    ])


class BackoffManager:
    """
    Gestor de Reintentos con Backoff Exponencial
    Reintenta operaciones fallidas con intervalos crecientes.
    """

    DEFAULT_CONFIG = BackoffConfig()

    def __init__(self, config: Optional[BackoffConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.Lock()
        self._stats = {
            'total_retries': 0,
            'successful_retries': 0,
            'failed_retries': 0,
            'total_attempts': 0,
            'by_trigger': {}
        }

    def _calculate_delay(self, attempt: int) -> float:
        """Calcula el delay basado en la estrategia configurada."""
        if self.config.strategy == BackoffStrategy.EXPONENTIAL:
            delay = self.config.base_delay_seconds * (self.config.exponential_base ** attempt)
        elif self.config.strategy == BackoffStrategy.LINEAR:
            delay = self.config.base_delay_seconds * (attempt + 1)
        elif self.config.strategy == BackoffStrategy.FIBONACCI:
            a, b = 1, 1
            for _ in range(attempt):
                a, b = b, a + b
            delay = self.config.base_delay_seconds * a
        else:
            delay = self.config.base_delay_seconds

        delay = min(delay, self.config.max_delay_seconds)

        jitter = random.uniform(-self.config.jitter_range, self.config.jitter_range) * delay
        delay += jitter

        return max(0, delay)

    def execute(self, func: Callable, *args, trigger: BackoffTrigger = BackoffTrigger.MANUAL,
                **kwargs) -> tuple:
        """
        Ejecuta función con reintentos y backoff.

        Args:
            func: Función a ejecutar
            *args: Argumentos posicionales
            trigger: Tipo de trigger que inició el backoff
            **kwargs: Argumentos nombrados

        Returns:
            (result, BackoffResult)
        """
        if trigger not in self.config.retry_on:
            try:
                result = func(*args, **kwargs)
                return result, BackoffResult(
                    success=True,
                    attempts=1,
                    total_time=0,
                    error=None,
                    last_trigger=trigger
                )
            except Exception as e:
                return None, BackoffResult(
                    success=False,
                    attempts=1,
                    total_time=0,
                    error=str(e),
                    last_trigger=trigger
                )

        start_time = time.time()
        attempts = 0
        last_error = None

        while attempts < self.config.max_attempts:
            attempts += 1

            try:
                with self._lock:
                    self._stats['total_attempts'] += 1

                result = func(*args, **kwargs)

                with self._lock:
                    self._stats['successful_retries'] += 1
                    if attempts > 1:
                        self._stats['total_retries'] += 1

                return result, BackoffResult(
                    success=True,
                    attempts=attempts,
                    total_time=time.time() - start_time,
                    error=None,
                    last_trigger=trigger
                )

            except Exception as e:
                last_error = str(e)
                logger.warning(f"Attempt {attempts}/{self.config.max_attempts} failed: {last_error}")

                if attempts < self.config.max_attempts:
                    delay = self._calculate_delay(attempt=attempts - 1)
                    logger.info(f"Waiting {delay:.2f}s before retry...")
                    time.sleep(delay)

        with self._lock:
            self._stats['failed_retries'] += 1
            self._stats['total_retries'] += 1
            trigger_counts = self._stats['by_trigger']
            trigger_counts[trigger.value] = trigger_counts.get(trigger.value, 0) + 1

        return None, BackoffResult(
            success=False,
            attempts=attempts,
            total_time=time.time() - start_time,
            error=last_error,
            last_trigger=trigger
        )

    def wait_only(self, trigger: BackoffTrigger = BackoffTrigger.MANUAL, 
                  custom_attempts: Optional[int] = None) -> None:
        """
        Solo espera sin ejecutar función (para usar con otros managers).

        Args:
            trigger: Tipo de trigger
            custom_attempts: Número custom de intentos
        """
        attempts = custom_attempts or self.config.max_attempts
        
        for attempt in range(attempts):
            delay = self._calculate_delay(attempt)
            logger.info(f"Backoff wait: {delay:.2f}s (attempt {attempt + 1}/{attempts})")
            time.sleep(delay)

    def get_stats(self) -> Dict:
        """Retorna estadísticas del manager."""
        with self._lock:
            return {
                **self._stats,
                'success_rate': (
                    self._stats['successful_retries'] / self._stats['total_retries']
                    if self._stats['total_retries'] > 0 else 0
                )
            }

    def reset_stats(self) -> None:
        """Resetea las estadísticas."""
        with self._lock:
            self._stats = {
                'total_retries': 0,
                'successful_retries': 0,
                'failed_retries': 0,
                'total_attempts': 0,
                'by_trigger': {}
            }
        logger.info("Backoff stats reset")


def create_backoff_manager(config: Optional[BackoffConfig] = None) -> BackoffManager:
    """Factory function para crear BackoffManager."""
    return BackoffManager(config=config)