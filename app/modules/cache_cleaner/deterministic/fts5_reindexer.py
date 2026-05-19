"""
MÃ³dulo 7: Fts5Reindexer
=======================
Reconstructor de Ã­ndices FTS5.
Reconstruye Ã­ndices de bÃºsqueda full-text.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
import sqlite3
from typing import Optional
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


class Fts5Reindexer:
    """
    Reconstructor de Ã­ndices FTS5.
    Ejecuta REINDEX en tablas FTS.
    """

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or self._get_default_db_path()

    def _get_default_db_path(self) -> str:
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        return os.path.join(project_root, 'data', 'knowledge_base.db')

    def get_fts_tables(self, db_path: str) -> list:
        """Obtiene tablas FTS en la base de datos."""
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%fts%'")
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()
            return tables
        except Exception as e:
            logger.error(f"Error obteniendo tablas FTS: {e}")
            return []

    def clean(self) -> CleanResult:
        """Ejecuta reindexaciÃ³n de tablas FTS."""
        if not os.path.exists(self.db_path):
            return CleanResult(False, 'Fts5Reindexer', CleanCategory.DATABASE, error="DB no encontrada")

        fts_tables = self.get_fts_tables(self.db_path)

        if not fts_tables:
            return CleanResult(True, 'Fts5Reindexer', CleanCategory.DATABASE, metadata={'tables_reindexed': 0})

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            for table in fts_tables:
                cursor.execute(f"REINDEX {table}")
                logger.info(f"[+] Reindexado: {table}")

            conn.commit()
            conn.close()

            return CleanResult(True, 'Fts5Reindexer', CleanCategory.DATABASE, bytes_freed=0, files_affected=len(fts_tables), metadata={'tables': fts_tables})
        except Exception as e:
            return CleanResult(False, 'Fts5Reindexer', CleanCategory.DATABASE, error=str(e))


def create_reindexer(db_path: Optional[str] = None) -> Fts5Reindexer:
    return Fts5Reindexer(db_path=db_path)
