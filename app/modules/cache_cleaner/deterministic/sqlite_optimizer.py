"""
MÃ³dulo 6: SqliteOptimizer
=========================
Optimizador de Base de Datos SQLite.
Ejecuta VACUUM en las bases de datos del proyecto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
import sqlite3
from typing import List, Optional
from dataclasses import dataclass
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


@dataclass
class DatabaseInfo:
    path: str
    size_before: int
    size_after: int
    success: bool


class SqliteOptimizer:
    """
    Optimizador de bases de datos SQLite.
    Ejecuta VACUUM para recuperar espacio y mejorar rendimiento.
    """

    def __init__(self, db_paths: Optional[List[str]] = None):
        self.db_paths = db_paths or self._get_default_db_paths()

    def _get_default_db_paths(self) -> List[str]:
        """Obtiene las rutas de las bases de datos por defecto."""
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return [
            os.path.join(project_root, 'data', 'kdp_master.db'),
            os.path.join(project_root, 'data', 'knowledge_base.db'),
            os.path.join(project_root, 'data', 'videos.db'),
        ]

    def optimize_db(self, db_path: str) -> DatabaseInfo:
        """Optimiza una base de datos individual."""
        if not os.path.exists(db_path):
            return DatabaseInfo(db_path, 0, 0, False)

        size_before = os.path.getsize(db_path)

        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("VACUUM")
            conn.commit()
            conn.close()

            size_after = os.path.getsize(db_path) if os.path.exists(db_path) else 0

            return DatabaseInfo(
                path=db_path,
                size_before=size_before,
                size_after=size_after,
                success=True
            )
        except Exception as e:
            logger.error(f"Error optimizando {db_path}: {e}")
            return DatabaseInfo(db_path, size_before, size_before, False)

    def clean(self) -> CleanResult:
        """Ejecuta la optimizaciÃ³n de todas las bases de datos."""
        results = []
        total_saved = 0

        for db_path in self.db_paths:
            if not os.path.exists(db_path):
                continue

            db_info = self.optimize_db(db_path)
            results.append(db_info)

            if db_info.success:
                saved = db_info.size_before - db_info.size_after
                total_saved += saved
                logger.info(f"[+] {os.path.basename(db_path)}: {db_info.size_before} -> {db_info.size_after} bytes (ahorrado: {saved})")

        return CleanResult(
            success=True,
            module_name='SqliteOptimizer',
            category=CleanCategory.DATABASE,
            bytes_freed=total_saved,
            files_affected=len([r for r in results if r.success]),
            metadata={'databases': [(r.path, r.success) for r in results]}
        )


def create_optimizer(db_paths: Optional[List[str]] = None) -> SqliteOptimizer:
    """Factory function."""
    return SqliteOptimizer(db_paths=db_paths)
