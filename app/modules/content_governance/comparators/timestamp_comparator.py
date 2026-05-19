"""
Timestamp Comparator - Módulo 3
================================
Comparador de timestamps de modificación.
Detecta si archivo local es más reciente que el video.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from . import ValidationResult, ComparisonResult

logger = logging.getLogger(__name__)


class TimestampComparator:
    """
    Compara timestamps para proteger archivos más recientes.
    """

    def __init__(self):
        pass

    def compare(
        self,
        file_path: str,
        video_published_at: Optional[str] = None,
        video_published_timestamp: Optional[int] = None
    ) -> ValidationResult:
        """
        Compara timestamp de archivo local vs fecha de publicación del video.

        Args:
            file_path: Ruta del archivo local
            video_published_at: Fecha de publicación ISO del video
            video_published_timestamp: Timestamp Unix de publicación

        Returns:
            ValidationResult con resultado de comparación
        """
        if not os.path.exists(file_path):
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="Archivo local no encontrado",
                details={'file_path': file_path}
            )

        file_mtime = os.path.getmtime(file_path)
        file_datetime = datetime.fromtimestamp(file_mtime)

        if video_published_timestamp:
            video_datetime = datetime.fromtimestamp(video_published_timestamp)
        elif video_published_at:
            try:
                video_datetime = datetime.fromisoformat(video_published_at.replace('Z', '+00:00'))
            except:
                video_datetime = None
        else:
            video_datetime = None

        if video_datetime is None:
            return ValidationResult(
                status=ComparisonResult.NEW,
                confidence=0.5,
                message="No se pudo determinar fecha del video, archivo es nuevo",
                details={
                    'file_path': file_path,
                    'file_modified': file_datetime.isoformat(),
                    'action': 'proceed'
                }
            )

        time_diff = (file_datetime - video_datetime).total_seconds()
        hours_diff = time_diff / 3600

        if time_diff < 0:
            logger.warning(f"TimestampComparator: Archivo más antiguo que video: {file_path}")
            return ValidationResult(
                status=ComparisonResult.DIFFERENT,
                confidence=0.9,
                message="Archivo local es más antiguo que el video",
                details={
                    'file_path': file_path,
                    'file_modified': file_datetime.isoformat(),
                    'video_published': video_datetime.isoformat(),
                    'hours_difference': round(hours_diff, 2),
                    'action': 'update_recommended'
                }
            )

        logger.info(f"TimestampComparator: Archivo más reciente que video: {file_path}")
        return ValidationResult(
            status=ComparisonResult.IDENTICAL,
            confidence=0.95,
            message="Archivo local es más reciente que el video",
            details={
                'file_path': file_path,
                'file_modified': file_datetime.isoformat(),
                'video_published': video_datetime.isoformat(),
                'hours_difference': round(hours_diff, 2),
                'action': 'protect_existing'
            }
        )

    def is_recent(self, file_path: str, hours_threshold: int = 24) -> bool:
        """Verifica si archivo fue modificado en las últimas N horas."""
        if not os.path.exists(file_path):
            return False

        file_mtime = os.path.getmtime(file_path)
        age_hours = (datetime.now().timestamp() - file_mtime) / 3600
        return age_hours < hours_threshold


def create_timestamp_comparator() -> TimestampComparator:
    """Factory function."""
    return TimestampComparator()


__all__ = ['TimestampComparator', 'create_timestamp_comparator']
__module_id__ = 3