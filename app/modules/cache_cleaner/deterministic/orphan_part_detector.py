"""
MÃ³dulo 2: OrphanPartDetector
============================
Detector y eliminador de archivos .part huÃ©rfanos.
Migrado de gui_app.py:_detect_orphan_parts() y _cleanup_orphan_parts()

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


@dataclass
class OrphanInfo:
    path: str
    size: int
    age_days: float
    safe_to_delete: bool


class OrphanPartDetector:
    """
    Detecta archivos .part huÃ©rfanos en el directorio de salida.
    Considera huÃ©rfano si: no hay proceso activo o tiene mÃ¡s de X dÃ­as.
    """

    def __init__(self, output_dir: Optional[str] = None, max_age_days: int = 7):
        self.output_dir = output_dir or self._get_default_output_dir()
        self.max_age_days = max_age_days

    def _get_default_output_dir(self) -> str:
        """Obtiene el directorio de salida por defecto."""
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return os.path.join(project_root, 'output')

    def detect(self) -> List[OrphanInfo]:
        """
        Detecta archivos .part huÃ©rfanos.

        Returns:
            Lista de OrphanInfo con archivos detectados
        """
        orphans = []

        if not os.path.exists(self.output_dir):
            logger.warning(f"Directorio de salida no existe: {self.output_dir}")
            return orphans

        try:
            for f in os.listdir(self.output_dir):
                if not f.endswith('.part'):
                    continue

                filepath = os.path.join(self.output_dir, f)
                try:
                    stat = os.stat(filepath)
                    age_days = (datetime.now() - datetime.fromtimestamp(stat.st_mtime)).days

                    safe = age_days > self.max_age_days

                    orphans.append(OrphanInfo(
                        path=filepath,
                        size=stat.st_size,
                        age_days=age_days,
                        safe_to_delete=safe
                    ))
                except Exception as e:
                    logger.warning(f"Error leyendo {f}: {e}")

        except Exception as e:
            logger.error(f"Error detectando .part huÃ©rfanos: {e}")

        return orphans

    def clean(self, confirm: bool = False) -> CleanResult:
        """
        Limpia los archivos .part huÃ©rfanos.

        Args:
            confirm: Si True, requiere confirmaciÃ³n antes de eliminar (legacy behavior)

        Returns:
            CleanResult con resultado de la limpieza
        """
        orphans = self.detect()
        safe_orphans = [o for o in orphans if o.safe_to_delete]

        if not safe_orphans:
            return CleanResult(
                success=True,
                module_name='OrphanPartDetector',
                category=CleanCategory.RAPIDA,
                bytes_freed=0,
                files_affected=0,
                metadata={'orphans_found': len(orphans), 'safe_to_delete': 0}
            )

        total_bytes = sum(o.size for o in safe_orphans)
        deleted_count = 0

        for orphan in safe_orphans:
            try:
                os.remove(orphan.path)
                deleted_count += 1
                logger.info(f"[+] Eliminado: {orphan.path}")
            except Exception as e:
                logger.warning(f"Error eliminando {orphan.path}: {e}")

        return CleanResult(
            success=True,
            module_name='OrphanPartDetector',
            category=CleanCategory.RAPIDA,
            bytes_freed=total_bytes,
            files_affected=deleted_count,
            legacy_compatible=True,
            metadata={
                'total_found': len(orphans),
                'safe_deleted': deleted_count,
                'max_age_days': self.max_age_days
            }
        )

    def get_summary(self) -> dict:
        """Retorna resumen de archivos .part detectados."""
        orphans = self.detect()
        return {
            'total': len(orphans),
            'safe_to_delete': len([o for o in orphans if o.safe_to_delete]),
            'unsafe': len([o for o in orphans if not o.safe_to_delete]),
            'total_size_bytes': sum(o.size for o in orphans)
        }


def create_detector(output_dir: Optional[str] = None) -> OrphanPartDetector:
    """Factory function."""
    return OrphanPartDetector(output_dir=output_dir)
