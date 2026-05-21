"""
CC Schema Monitor - Módulo 47: CPU Affinity Setter
=================================================
Control técnico para limitar el número de núcleos que utiliza
el proceso de descarga y extracción, asegurando que el resto
de la suite y el sistema operativo no se bloqueen durante
procesos masivos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import sys
import time
import logging
import platform
import psutil
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class CPUAffinityMode(Enum):
    AUTO = "auto"
    MANUAL = "manual"
    PERFORMANCE = "performance"
    ECO = "eco"


@dataclass
class CPUAffinityConfig:
    mode: CPUAffinityMode = CPUAffinityMode.AUTO
    max_cores: Optional[int] = None
    exclude_cores: List[int] = field(default_factory=list)
    reserved_cores: int = 2
    auto_adjust: bool = True


class CPUAffinitySetter:
    """
    Asignador de Afinidad de CPU
    Limita núcleos usados por procesos de descarga.
    """

    def __init__(self, config: Optional[CPUAffinityConfig] = None):
        self.config = config or CPUAffinityConfig()
        self._original_affinity = None
        self._process = psutil.Process()
        self._platform = platform.system()
        self._enabled = False

    def _get_available_cores(self) -> int:
        """Obtiene el número de núcleos disponibles."""
        return psutil.cpu_count(logical=True)

    def _get_physical_cores(self) -> int:
        """Obtiene el número de núcleos físicos."""
        return psutil.cpu_count(logical=False)

    def _calculate_cores_to_use(self) -> List[int]:
        """Calcula qué núcleos usar según la configuración."""
        total_cores = self._get_available_cores()

        if self.config.mode == CPUAffinityMode.AUTO:
            if self.config.max_cores:
                max_cores = min(self.config.max_cores, total_cores - self.config.reserved_cores)
            else:
                max_cores = max(1, total_cores - self.config.reserved_cores)
        elif self.config.mode == CPUAffinityMode.PERFORMANCE:
            max_cores = max(1, total_cores - 1)
        elif self.config.mode == CPUAffinityMode.ECO:
            max_cores = min(2, total_cores // 2)
        elif self.config.mode == CPUAffinityMode.MANUAL:
            max_cores = self.config.max_cores or max(1, total_cores // 2)
        else:
            max_cores = total_cores

        available_cores = list(range(total_cores))

        for core in self.config.exclude_cores:
            if core in available_cores:
                available_cores.remove(core)

        cores_to_use = available_cores[:max_cores]
        logger.info(f"Affinity: using {len(cores_to_use)} cores out of {total_cores}")
        return cores_to_use

    def set_affinity(self, cores: Optional[List[int]] = None) -> bool:
        """
        Establece la afinidad de CPU para el proceso actual.

        Args:
            cores: Lista de núcleos a usar (None para auto)

        Returns:
            True si se estableció correctamente
        """
        if self._platform == "Windows":
            return self._set_affinity_windows(cores)
        elif self._platform in ["Linux", "Darwin"]:
            return self._set_affinity_unix(cores)
        else:
            logger.warning(f"Platform {self._platform} not supported for CPU affinity")
            return False

    def _set_affinity_windows(self, cores: Optional[List[int]] = None) -> bool:
        """Establece afinidad en Windows."""
        try:
            if cores is None:
                cores = self._calculate_cores_to_use()

            if not cores:
                logger.warning("No cores available for affinity")
                return False

            mask = 0
            for core in cores:
                mask |= (1 << core)

            self._process.cpu_affinity([core for core in cores])
            self._enabled = True
            logger.info(f"CPU affinity set to cores: {cores}")
            return True

        except Exception as e:
            logger.error(f"Failed to set CPU affinity on Windows: {e}")
            return False

    def _set_affinity_unix(self, cores: Optional[List[int]] = None) -> bool:
        """Establece afinidad en Linux/Mac."""
        try:
            if cores is None:
                cores = self._calculate_cores_to_use()

            import ctypes
            libc = ctypes.CDLL("libc.so.6")
            mask = 0
            for core in cores:
                mask |= (1 << core)

            pid = os.getpid()
            result = libc.sched_setaffinity(pid, 8, ctypes.cast(ctypes.byref(ctypes.c_ulong(mask)), ctypes.c_void_p))

            if result == 0:
                self._enabled = True
                logger.info(f"CPU affinity set to cores: {cores}")
                return True
            else:
                logger.warning("Failed to set CPU affinity (may need root)")
                return False

        except Exception as e:
            logger.error(f"Failed to set CPU affinity on Unix: {e}")
            return False

    def get_current_affinity(self) -> Optional[List[int]]:
        """Obtiene la afinidad de CPU actual."""
        try:
            if self._platform == "Windows":
                return self._process.cpu_affinity()
            return None
        except Exception as e:
            logger.error(f"Failed to get CPU affinity: {e}")
            return None

    def reset_affinity(self) -> bool:
        """Restablece la afinidad original."""
        if self._platform == "Windows":
            try:
                self._process.cpu_affinity(None)
                logger.info("CPU affinity reset to system default")
                return True
            except Exception as e:
                logger.error(f"Failed to reset CPU affinity: {e}")
                return False
        return False

    def get_cpu_usage_per_core(self) -> List[Dict[str, Any]]:
        """Obtiene el uso de CPU por núcleo."""
        try:
            per_cpu = psutil.cpu_percent(interval=0.1, percpu=True)
            cores = []
            for i, usage in enumerate(per_cpu):
                cores.append({
                    "core": i,
                    "usage_percent": usage
                })
            return cores
        except Exception as e:
            logger.error(f"Failed to get per-core CPU usage: {e}")
            return []

    def get_system_load(self) -> Dict[str, Any]:
        """Obtiene información de carga del sistema."""
        try:
            load_avg = os.getloadavg() if hasattr(os, 'getloadavg') else (0, 0, 0)
            cpu_percent = psutil.cpu_percent(interval=0.1)
            return {
                "cpu_percent": cpu_percent,
                "load_average": load_avg,
                "available_cores": self._get_available_cores(),
                "physical_cores": self._get_physical_cores(),
                "affinity_enabled": self._enabled
            }
        except Exception as e:
            logger.error(f"Failed to get system load: {e}")
            return {"error": str(e)}

    def auto_adjust_based_on_system_load(self) -> bool:
        """
        Ajusta automáticamente la afinidad según la carga del sistema.
        """
        if not self.config.auto_adjust:
            return False

        load = self.get_system_load()
        cpu_percent = load.get("cpu_percent", 0)

        if cpu_percent > 80:
            self.config.mode = CPUAffinityMode.ECO
            cores = self._calculate_cores_to_use()
            self.set_affinity(cores)
            logger.info(f"System load high ({cpu_percent}%), switching to ECO mode")
            return True
        elif cpu_percent < 40:
            self.config.mode = CPUAffinityMode.PERFORMANCE
            cores = self._calculate_cores_to_use()
            self.set_affinity(cores)
            logger.info(f"System load low ({cpu_percent}%), switching to PERFORMANCE mode")
            return True

        return False


class ThreadPoolLimiter:
    """
    Limita el número de threads en un ThreadPoolExecutor.
    """

    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers

    def calculate_optimal_workers(self) -> int:
        """Calcula el número óptimo de workers basado en CPU."""
        available_cores = psutil.cpu_count(logical=True)
        memory = psutil.virtual_memory()

        if memory.percent > 80:
            return min(2, available_cores // 4)
        elif memory.percent > 60:
            return min(4, available_cores // 2)

        return min(self.max_workers, max(1, available_cores - 2))

    def get_recommended_workers(self, task_type: str = "download") -> int:
        """
        Obtiene workers recomendados según tipo de tarea.

        Args:
            task_type: Tipo de tarea (download, extraction, processing)

        Returns:
            Número recomendado de workers
        """
        if task_type == "download":
            return min(8, self.calculate_optimal_workers())
        elif task_type == "extraction":
            return min(4, self.calculate_optimal_workers())
        elif task_type == "processing":
            return min(2, self.calculate_optimal_workers())
        else:
            return self.calculate_optimal_workers()


def create_cpu_affinity(config: Optional[CPUAffinityConfig] = None) -> CPUAffinitySetter:
    """Factory function para crear el asignador de CPU."""
    return CPUAffinitySetter(config=config)


def get_thread_limiter(max_workers: int = 4) -> ThreadPoolLimiter:
    """Factory function para obtener el limitador de threads."""
    return ThreadPoolLimiter(max_workers=max_workers)


__all__ = [
    'CPUAffinitySetter',
    'ThreadPoolLimiter',
    'CPUAffinityConfig',
    'CPUAffinityMode',
    'create_cpu_affinity',
    'get_thread_limiter'
]