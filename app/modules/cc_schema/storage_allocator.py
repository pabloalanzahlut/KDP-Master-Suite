"""
CC Schema Monitor - Módulo 51: Storage Preallocator
===================================================
Monitor de pre-asignación de almacenamiento. Realiza una reserva
física de espacio en disco basada en el tamaño estimado del lote
total antes de permitir el inicio, evitando fallos catastróficos
a mitad del proceso.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import shutil
import logging
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class AllocationStatus(Enum):
    SUFFICIENT = "sufficient"
    INSUFFICIENT = "insufficient"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


@dataclass
class StorageEstimate:
    total_required_mb: float
    available_mb: float
    reserved_mb: float
    status: AllocationStatus
    can_proceed: bool
    safety_margin_percent: float = 20.0


@dataclass
class AllocationResult:
    success: bool
    path: str
    required_bytes: int
    available_bytes: int
    reserved_bytes: int = 0
    error: Optional[str] = None


class StoragePreallocator:
    """
    Monitor de Pre-asignación de Almacenamiento
    Reserva espacio en disco antes de iniciar procesos masivos.
    """

    DEFAULT_SAFETY_MARGIN = 0.20
    MIN_FREE_SPACE_MB = 500

    def __init__(self, safety_margin: float = DEFAULT_SAFETY_MARGIN):
        self.safety_margin = safety_margin

    def estimate_video_size(self, video_count: int, avg_size_mb: float = 50.0) -> float:
        """
        Estima el tamaño total de un lote de videos.

        Args:
            video_count: Número de videos
            avg_size_mb: Tamaño promedio por video en MB

        Returns:
            Tamaño estimado total en MB
        """
        return video_count * avg_size_mb

    def check_storage(self, path: str, required_mb: float) -> StorageEstimate:
        """
        Verifica si hay suficiente espacio en disco.

        Args:
            path: Ruta del directorio
            required_mb: Espacio requerido en MB

        Returns:
            StorageEstimate con el estado
        """
        try:
            total, used, free = shutil.disk_usage(path)
            available_mb = free / (1024 * 1024)
            required_with_margin = required_mb * (1 + self.safety_margin)

            if available_mb >= required_with_margin:
                status = AllocationStatus.SUFFICIENT
                can_proceed = True
            elif available_mb >= required_mb:
                status = AllocationStatus.SUFFICIENT
                can_proceed = True
            elif available_mb >= self.MIN_FREE_SPACE_MB:
                status = AllocationStatus.INSUFFICIENT
                can_proceed = False
            else:
                status = AllocationStatus.CRITICAL
                can_proceed = False

            return StorageEstimate(
                total_required_mb=required_with_margin,
                available_mb=available_mb,
                reserved_mb=0,
                status=status,
                can_proceed=can_proceed,
                safety_margin_percent=self.safety_margin * 100
            )

        except Exception as e:
            logger.error(f"Failed to check storage: {e}")
            return StorageEstimate(
                total_required_mb=required_mb,
                available_mb=0,
                reserved_mb=0,
                status=AllocationStatus.UNKNOWN,
                can_proceed=False
            )

    def preallocate(
        self,
        path: str,
        required_bytes: int,
        create_marker: bool = True
    ) -> AllocationResult:
        """
        Pre-asigna espacio creando un archivo marcador.

        Args:
            path: Ruta del directorio
            required_bytes: Bytes a reservar
            create_marker: Si crear un archivo marcador

        Returns:
            AllocationResult
        """
        try:
            total, used, free = shutil.disk_usage(path)

            if free < required_bytes:
                return AllocationResult(
                    success=False,
                    path=path,
                    required_bytes=required_bytes,
                    available_bytes=free,
                    error=f"Insufficient space: need {required_bytes / (1024*1024):.1f}MB, have {free / (1024*1024):.1f}MB"
                )

            if create_marker:
                marker_path = os.path.join(path, ".storage_reservation")
                with open(marker_path, "wb") as f:
                    f.seek(required_bytes - 1)
                    f.write(b'\0')

                return AllocationResult(
                    success=True,
                    path=path,
                    required_bytes=required_bytes,
                    available_bytes=free,
                    reserved_bytes=required_bytes
                )

            return AllocationResult(
                success=True,
                path=path,
                required_bytes=required_bytes,
                available_bytes=free
            )

        except Exception as e:
            return AllocationResult(
                success=False,
                path=path,
                required_bytes=required_bytes,
                available_bytes=0,
                error=str(e)
            )

    def release_reservation(self, path: str) -> bool:
        """Libera una reserva de espacio."""
        try:
            marker_path = os.path.join(path, ".storage_reservation")
            if os.path.exists(marker_path):
                os.remove(marker_path)
                logger.info(f"Storage reservation released: {path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to release reservation: {e}")
            return False

    def get_disk_info(self, path: str) -> Dict[str, Any]:
        """Obtiene información del disco."""
        try:
            total, used, free = shutil.disk_usage(path)
            return {
                "total_gb": round(total / (1024**3), 2),
                "used_gb": round(used / (1024**3), 2),
                "free_gb": round(free / (1024**3), 2),
                "used_percent": round(used / total * 100, 1),
                "free_mb": round(free / (1024**2), 1)
            }
        except Exception as e:
            return {"error": str(e)}

    def can_fit_batch(
        self,
        path: str,
        video_count: int,
        avg_size_mb: float = 50.0
    ) -> Tuple[bool, StorageEstimate]:
        """
        Verifica si un lote cabe en el disco.

        Args:
            path: Ruta del directorio
            video_count: Número de videos
            avg_size_mb: Tamaño promedio por video

        Returns:
            Tupla (can_proceed, estimate)
        """
        required_mb = self.estimate_video_size(video_count, avg_size_mb)
        estimate = self.check_storage(path, required_mb)
        return estimate.can_proceed, estimate


def create_storage_preallocator(safety_margin: float = 0.20) -> StoragePreallocator:
    """Factory function para crear el preasignador."""
    return StoragePreallocator(safety_margin=safety_margin)


__all__ = [
    'StoragePreallocator',
    'AllocationStatus',
    'StorageEstimate',
    'AllocationResult',
    'create_storage_preallocator'
]