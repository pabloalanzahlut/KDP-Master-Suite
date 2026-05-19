"""
MÃ³dulo 3: TempFileCleaner
=========================
Limpiador de archivos temporales de transcripciÃ³n.
Elimina archivos .tmp en carpetas de procesamiento.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
import shutil
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


@dataclass
class TempFileInfo:
    path: str
    size: int
    age_hours: float
    extension: str


class TempFileCleaner:
    """
    Limpiador de archivos temporales.
    Escanea directorios de procesamiento en busca de archivos .tmp viejos.
    """

    TEMP_EXTENSIONS = ['.tmp', '.temp', '.bak', '.backup']

    def __init__(self, search_dirs: Optional[List[str]] = None, max_age_hours: int = 24):
        self.search_dirs = search_dirs or self._get_default_search_dirs()
        self.max_age_hours = max_age_hours

    def _get_default_search_dirs(self) -> List[str]:
        """Obtiene directorios de bÃºsqueda por defecto."""
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        dirs = [
            os.path.join(project_root, 'temp'),
            os.path.join(project_root, 'processing'),
            os.path.join(project_root, 'data', 'temp'),
            os.path.join(os.environ.get('TEMP', ''), 'kdp'),
        ]
        return [d for d in dirs if d and os.path.exists(os.path.dirname(d))]

    def find_temp_files(self) -> List[TempFileInfo]:
        """Encuentra archivos temporales en los directorios de bÃºsqueda."""
        temp_files = []

        for search_dir in self.search_dirs:
            if not os.path.exists(search_dir):
                continue

            try:
                for root, _, files in os.walk(search_dir):
                    for f in files:
                        ext = os.path.splitext(f)[1].lower()
                        if ext not in self.TEMP_EXTENSIONS:
                            continue

                        filepath = os.path.join(root, f)
                        try:
                            stat = os.stat(filepath)
                            age_hours = (datetime.now() - datetime.fromtimestamp(stat.st_mtime)).total_seconds() / 3600

                            temp_files.append(TempFileInfo(
                                path=filepath,
                                size=stat.st_size,
                                age_hours=age_hours,
                                extension=ext
                            ))
                        except Exception as e:
                            logger.warning(f"Error leyendo {filepath}: {e}")
            except Exception as e:
                logger.error(f"Error escaneando {search_dir}: {e}")

        return temp_files

    def clean(self) -> CleanResult:
        """Ejecuta la limpieza de archivos temporales."""
        temp_files = self.find_temp_files()

        old_files = [f for f in temp_files if f.age_hours > self.max_age_hours]

        if not old_files:
            return CleanResult(
                success=True,
                module_name='TempFileCleaner',
                category=CleanCategory.RAPIDA,
                bytes_freed=0,
                files_affected=0,
                metadata={'total_found': len(temp_files), 'cleaned': 0}
            )

        total_bytes = 0
        deleted_count = 0

        for temp in old_files:
            try:
                os.remove(temp.path)
                total_bytes += temp.size
                deleted_count += 1
                logger.debug(f"[+] Eliminado temporal: {temp.path}")
            except Exception as e:
                logger.warning(f"Error eliminando {temp.path}: {e}")

        logger.info(f"[+] {deleted_count} archivos temporales eliminados, {total_bytes} bytes liberados")

        return CleanResult(
            success=True,
            module_name='TempFileCleaner',
            category=CleanCategory.RAPIDA,
            bytes_freed=total_bytes,
            files_affected=deleted_count,
            metadata={
                'total_found': len(temp_files),
                'cleaned': deleted_count,
                'max_age_hours': self.max_age_hours
            }
        )

    def get_size_estimate(self) -> int:
        """Estima el tamaÃ±o total de archivos temporales."""
        temp_files = self.find_temp_files()
        return sum(f.size for f in temp_files)


def create_cleaner(search_dirs: Optional[List[str]] = None) -> TempFileCleaner:
    """Factory function."""
    return TempFileCleaner(search_dirs=search_dirs)
