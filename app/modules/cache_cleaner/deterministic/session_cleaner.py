"""
MÃ³dulo 4: SessionCleaner
========================
Limpiador de archivos de sesiÃ³n obsoletos.
Elimina session_state.json con mÃ¡s de 7 dÃ­as.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import json
import logging
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


@dataclass
class SessionFileInfo:
    path: str
    size: int
    age_days: float
    last_access: Optional[datetime]


class SessionCleaner:
    """
    Limpiador de archivos de sesiÃ³n.
    Elimina archivos de sesiÃ³n antiguos (>7 dÃ­as).
    """

    SESSION_FILENAMES = [
        'session_state.json',
        'session.json',
        '.session',
        'session.tmp'
    ]

    def __init__(self, data_dir: Optional[str] = None, max_age_days: int = 7):
        self.data_dir = data_dir or self._get_default_data_dir()
        self.max_age_days = max_age_days

    def _get_default_data_dir(self) -> str:
        """Obtiene el directorio de datos por defecto."""
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return os.path.join(project_root, 'data')

    def find_session_files(self) -> List[SessionFileInfo]:
        """Encuentra archivos de sesiÃ³n obsoletos."""
        sessions = []

        if not os.path.exists(self.data_dir):
            return sessions

        try:
            for root, _, files in os.walk(self.data_dir):
                for f in files:
                    if f not in self.SESSION_FILENAMES and not f.startswith('session_'):
                        continue

                    filepath = os.path.join(root, f)
                    try:
                        stat = os.stat(filepath)
                        age_days = (datetime.now() - datetime.fromtimestamp(stat.st_mtime)).days

                        sessions.append(SessionFileInfo(
                            path=filepath,
                            size=stat.st_size,
                            age_days=age_days,
                            last_access=datetime.fromtimestamp(stat.st_atime)
                        ))
                    except Exception as e:
                        logger.warning(f"Error leyendo {filepath}: {e}")
        except Exception as e:
            logger.error(f"Error buscando archivos de sesiÃ³n: {e}")

        return sessions

    def clean(self) -> CleanResult:
        """Ejecuta la limpieza de sesiones."""
        sessions = self.find_session_files()

        old_sessions = [s for s in sessions if s.age_days > self.max_age_days]

        if not old_sessions:
            return CleanResult(
                success=True,
                module_name='SessionCleaner',
                category=CleanCategory.RAPIDA,
                bytes_freed=0,
                files_affected=0,
                metadata={'total_found': len(sessions), 'cleaned': 0}
            )

        total_bytes = sum(s.size for s in old_sessions)
        deleted_count = 0

        for session in old_sessions:
            try:
                os.remove(session.path)
                deleted_count += 1
                logger.info(f"[+] Eliminada sesiÃ³n antigua: {session.path}")
            except Exception as e:
                logger.warning(f"Error eliminando {session.path}: {e}")

        return CleanResult(
            success=True,
            module_name='SessionCleaner',
            category=CleanCategory.RAPIDA,
            bytes_freed=total_bytes,
            files_affected=deleted_count,
            metadata={
                'total_found': len(sessions),
                'cleaned': deleted_count,
                'max_age_days': self.max_age_days
            }
        )

    def get_active_sessions(self) -> List[SessionFileInfo]:
        """Retorna sesiones activas (menos de max_age_days)."""
        sessions = self.find_session_files()
        return [s for s in sessions if s.age_days <= self.max_age_days]


def create_cleaner(data_dir: Optional[str] = None) -> SessionCleaner:
    """Factory function."""
    return SessionCleaner(data_dir=data_dir)
