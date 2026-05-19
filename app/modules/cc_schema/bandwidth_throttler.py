"""
Bandwidth Throttler - Módulo 35 de URL Intelligence
==================================================
Controla el ancho de banda utilizado para requests HTTP.
Limita velocidad de descarga para evitar saturación de red.
"http://ejemplo.com" → {"rate_limited": true, "delay_ms": 50}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import time
from typing import Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ThrottleRate(Enum):
    """Tasas de throttling predefinidas."""
    UNLIMITED = "unlimited"     # Sin límite
    VERY_SLOW = "very_slow"     # 10 KB/s
    SLOW = "slow"               # 50 KB/s
    MODERATE = "moderate"       # 100 KB/s
    FAST = "fast"               # 500 KB/s
    VERY_FAST = "very_fast"     # 1 MB/s
    CUSTOM = "custom"           # Valor personalizado


@dataclass
class BandwidthResult:
    rate_limit_bps: int
    delay_ms: float
    bytes_transferred: int
    is_rate_limited: bool
    throttle_applied: bool


class BandwidthThrottler:
    """
    Throttler de ancho de banda para requests HTTP.
    Limita la velocidad de transferencia para evitar saturación de red.
    """

    # Tasas en bytes por segundo
    DEFAULT_RATES = {
        ThrottleRate.UNLIMITED: 0,  # 0 = ilimitado
        ThrottleRate.VERY_SLOW: 10 * 1024,      # 10 KB/s
        ThrottleRate.SLOW: 50 * 1024,           # 50 KB/s
        ThrottleRate.MODERATE: 100 * 1024,      # 100 KB/s
        ThrottleRate.FAST: 500 * 1024,          # 500 KB/s
        ThrottleRate.VERY_FAST: 1 * 1024 * 1024, # 1 MB/s
    }

    def __init__(self, initial_rate: ThrottleRate = ThrottleRate.MODERATE):
        """
        Inicializa el throttler de ancho de banda.

        Args:
            initial_rate: Tasa inicial de throttling
        """
        self._current_rate_bps = self.DEFAULT_RATES.get(initial_rate, 100 * 1024)
        self._last_request_time = 0.0
        self._bytes_in_current_window = 0
        self._window_start_time = time.time()
        self._window_size_seconds = 1.0  # Ventana de 1 segundo para cálculo

    def set_rate(self, rate_bps: int) -> bool:
        """
        Establece la tasa de throttling en bytes por segundo.

        Args:
            rate_bps: Tasa en bytes por segundo (0 = ilimitado)

        Returns:
            True si se estableció correctamente
        """
        if rate_bps < 0:
            logger.warning(f"Tasa negativa no permitida: {rate_bps}")
            return False
            
        self._current_rate_bps = rate_bps
        logger.info(f"Tasa de throttling establecida: {rate_bps} bps ({rate_bps/1024:.1f} KB/s)")
        return True

    def set_rate_by_enum(self, rate: ThrottleRate, custom_bps: Optional[int] = None) -> bool:
        """
        Establece la tasa usando un enum predefinido.

        Args:
            rate: Enum de tasa de throttling
            custom_bps: Tasa personalizada si rate es CUSTOM

        Returns:
            True si se estableció correctamente
        """
        if rate == ThrottleRate.CUSTOM:
            if custom_bps is None:
                logger.error("Se requiere custom_bps para tasa CUSTOM")
                return False
            return self.set_rate(custom_bps)
        else:
            rate_bps = self.DEFAULT_RATES.get(rate)
            if rate_bps is None:
                logger.error(f"Tasa desconocida: {rate}")
                return False
            return self.set_rate(rate_bps)

    def get_current_rate(self) -> int:
        """Obtiene la tasa actual en bytes por segundo."""
        return self._current_rate_bps

    def get_current_rate_kbps(self) -> float:
        """Obtiene la tasa actual en KB/s."""
        return self._current_rate_bps / 1024 if self._current_rate_bps > 0 else 0

    def should_throttle(self, bytes_to_transfer: int) -> bool:
        """
        Determina si se debe aplicar throttling basado en la tasa actual.

        Args:
            bytes_to_transfer: Número de bytes que se van a transferir

        Returns:
            True si se debe aplicar delay
        """
        if self._current_rate_bps == 0:  # Ilimitado
            return False
            
        # Calcular tiempo necesario para transferir a la tasa actual
        time_needed = bytes_to_transfer / self._current_rate_bps
        
        # Tiempo transcurrido desde último request
        time_since_last = time.time() - self._last_request_time
        
        # Si no ha pasado suficiente tiempo, aplicar throttling
        return time_since_last < time_needed

    def apply_throttle(self, bytes_transferred: int) -> BandwidthResult:
        """
        Aplica throttling y calcula el delay necesario.

        Args:
            bytes_transferred: Número de bytes transferidos

        Returns:
            BandwidthResult con información del throttling aplicado
        """
        current_time = time.time()
        time_since_last = current_time - self._last_request_time
        
        delay_ms = 0.0
        throttle_applied = False
        
        if self._current_rate_bps > 0:  # No ilimitado
            # Tiempo mínimo necesario para esta transferencia
            min_time_needed = bytes_transferred / self._current_rate_bps
            
            if time_since_last < min_time_needed:
                # Necesitamos esperar
                delay_ms = (min_time_needed - time_since_last) * 1000
                throttle_applied = True
                time.sleep(delay_ms / 1000.0)  # Aplicar el delay
        
        # Actualizar estadísticas
        self._last_request_time = time.time()
        self._bytes_in_current_window += bytes_transferred
        
        # Reset ventana si pasó más de un segundo
        if self._last_request_time - self._window_start_time >= self._window_size_seconds:
            self._bytes_in_current_window = bytes_transferred
            self._window_start_time = self._last_request_time
        
        return BandwidthResult(
            rate_limit_bps=self._current_rate_bps,
            delay_ms=delay_ms,
            bytes_transferred=bytes_transferred,
            is_rate_limited=self._current_rate_bps > 0,
            throttle_applied=throttle_applied
        )

    def get_throughput_kbps(self) -> float:
        """
        Calcula el throughput actual en KB/s basado en la ventana actual.

        Returns:
            Throughput en KB/s
        """
        window_elapsed = time.time() - self._window_start_time
        if window_elapsed > 0:
            return (self._bytes_in_current_window / window_elapsed) / 1024
        return 0.0

    def reset(self) -> None:
        """Resetea las estadísticas del throttler."""
        self._last_request_time = 0.0
        self._bytes_in_current_window = 0
        self._window_start_time = time.time()


def create_bandwidth_throttler(
    initial_rate: str = "moderate",
    custom_rate_bps: Optional[int] = None
) -> BandwidthThrottler:
    """Factory function."""
    # Convertir string a enum si es necesario
    rate_enum = ThrottleRate.MODERATE  # default
    try:
        rate_enum = ThrottleRate(initial_rate.lower())
    except ValueError:
        # Si no es un enum válido, intentar como custom
        if custom_rate_bps is not None:
            rate_enum = ThrottleRate.CUSTOM
        else:
            logger.warning(f"Tasa desconocida '{initial_rate}', usando MODERATE")
    
    throttler = BandwidthThrottler(initial_rate=rate_enum)
    
    if rate_enum == ThrottleRate.CUSTOM and custom_rate_bps is not None:
        throttler.set_rate(custom_rate_bps)
    
    return throttler