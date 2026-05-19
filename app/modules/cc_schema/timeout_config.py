"""
Timeout Configuration Manager - Módulo 34 de URL Intelligence
============================================================
Gestiona timeouts configurables según perfiles de conexión y tipo de request.
"http://ejemplo.com" → {"timeout_fast": 5.0, "timeout_slow": 30.0}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from typing import Optional, Dict
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class TimeoutProfile(Enum):
    """Perfiles de timeout predefinidos."""
    ULTRA_FAST = "ultra_fast"   # 1 segundo - para health checks
    FAST = "fast"               # 5 segundos - para requests normales
    NORMAL = "normal"           # 15 segundos - para requests estándar
    SLOW = "slow"               # 30 segundos - para requests pesados
    ULTRA_SLOW = "ultra_slow"   # 60 segundos - para descargas grandes
    CUSTOM = "custom"           # Valor personalizado


@dataclass
class TimeoutResult:
    profile: TimeoutProfile
    connect_timeout: float
    read_timeout: float
    total_timeout: float
    is_custom: bool = False


class TimeoutConfig:
    """
    Gestor de configuración de timeouts.
    Proporciona timeouts apropiados según el tipo de operación y condiciones de red.
    """

    # Configuración predeterminada de timeouts (en segundos)
    DEFAULT_TIMEOUTS = {
        TimeoutProfile.ULTRA_FAST: {
            'connect': 1.0,
            'read': 1.0,
            'total': 2.0
        },
        TimeoutProfile.FAST: {
            'connect': 3.0,
            'read': 5.0,
            'total': 10.0
        },
        TimeoutProfile.NORMAL: {
            'connect': 5.0,
            'read': 15.0,
            'total': 30.0
        },
        TimeoutProfile.SLOW: {
            'connect': 10.0,
            'read': 30.0,
            'total': 60.0
        },
        TimeoutProfile.ULTRA_SLOW: {
            'connect': 15.0,
            'read': 60.0,
            'total': 120.0
        }
    }

    def __init__(self, custom_timeouts: Optional[Dict[TimeoutProfile, Dict[str, float]]] = None):
        """
        Inicializa el gestor de timeouts.

        Args:
            custom_timeouts: Configuración personalizada de timeouts
        """
        self._timeouts = self.DEFAULT_TIMEOUTS.copy()
        if custom_timeouts:
            for profile, times in custom_timeouts.items():
                self._timeouts[profile] = times

    def get_timeout(self, profile: TimeoutProfile) -> TimeoutResult:
        """
        Obtiene configuración de timeout para un perfil.

        Args:
            profile: Perfil de timeout deseado

        Returns:
            TimeoutResult con configuración de timeouts
        """
        if profile not in self._timeouts:
            # Fallback a NORMAL si el perfil no existe
            profile = TimeoutProfile.NORMAL
            
        times = self._timeouts[profile]
        is_custom = profile == TimeoutProfile.CUSTOM or (
            custom_timeouts := getattr(self, '_custom_timeouts', None)
        ) and profile in custom_timeouts
        
        return TimeoutResult(
            profile=profile,
            connect_timeout=times['connect'],
            read_timeout=times['read'],
            total_timeout=times['total'],
            is_custom=is_custom
        )

    def get_connect_timeout(self, profile: TimeoutProfile) -> float:
        """Obtiene solo el timeout de conexión."""
        return self.get_timeout(profile).connect_timeout

    def get_read_timeout(self, profile: TimeoutProfile) -> float:
        """Obtiene solo el timeout de lectura."""
        return self.get_timeout(profile).read_timeout

    def get_total_timeout(self, profile: TimeoutProfile) -> float:
        """Obtiene solo el timeout total."""
        return self.get_timeout(profile).total_timeout

    def set_custom_timeout(
        self, 
        profile: TimeoutProfile, 
        connect: float, 
        read: float, 
        total: Optional[float] = None
    ) -> None:
        """
        Establece timeout personalizado para un perfil.

        Args:
            profile: Perfil a personalizar
            connect: Timeout de conexión en segundos
            read: Timeout de lectura en segundos
            total: Timeout total en segundos (opcional, se calcula si no se proporciona)
        """
        if total is None:
            total = max(connect, read) + 5.0  # Tiempo de seguridad
            
        self._timeouts[profile] = {
            'connect': connect,
            'read': read,
            'total': total
        }
        logger.info(f"Timeout personalizado establecido para {profile.value}: {self._timeouts[profile]}")

    def is_timeout_exceeded(self, elapsed_time: float, profile: TimeoutProfile) -> bool:
        """
        Verifica si el tiempo transcurrido excede el timeout para un perfil.

        Args:
            elapsed_time: Tiempo transcurrido en segundos
            profile: Perfil de timeout a verificar

        Returns:
            True si el tiempo excede el timeout
        """
        total_timeout = self.get_total_timeout(profile)
        return elapsed_time > total_timeout

    def get_available_profiles(self) -> list:
        """Obtiene lista de perfiles disponibles."""
        return list(self._timeouts.keys())


def create_timeout_config(
    custom_timeouts: Optional[Dict[TimeoutProfile, Dict[str, float]]] = None
) -> TimeoutConfig:
    """Factory function."""
    return TimeoutConfig(custom_timeouts=custom_timeouts)