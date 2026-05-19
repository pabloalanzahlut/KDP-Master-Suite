"""
MÃ³dulo 1: YtDlpCacheCleaner
============================
Wrapper para `yt-dlp --rm-cache-dir`. Limpia la cachÃ© de yt-dlp.
Migrado de gui_app.py:_auto_clean_cache() y clear_ytdlp_cache()

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import sys
import subprocess
import logging
from typing import Optional
from dataclasses import dataclass
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


@dataclass
class YtDlpCleanResult:
    success: bool
    bytes_freed: int = 0
    cache_path: Optional[str] = None
    error: Optional[str] = None


class YtDlpCacheCleaner:
    """
    Limpiador de cachÃ© de yt-dlp.
    Compatible con las funciones legacy: _auto_clean_cache() y clear_ytdlp_cache()
    """

    CACHE_DIR = os.path.expandvars('%LOCALAPPDATA%\\yt-dlp')

    def __init__(self):
        self.last_result: Optional[YtDlpCleanResult] = None

    def clean(self, silent: bool = False) -> CleanResult:
        """
        Ejecuta la limpieza de cachÃ© yt-dlp.

        Args:
            silent: Si True, suprime logs (comportamiento legacy de _auto_clean_cache)

        Returns:
            CleanResult con resultado de la limpieza
        """
        try:
            result = subprocess.run(
                [sys.executable, "-m", "yt_dlp", "--rm-cache-dir"],
                capture_output=True,
                timeout=30
            )

            bytes_freed = 0
            if os.path.exists(self.CACHE_DIR):
                bytes_freed = self._calculate_cache_size()

            self.last_result = YtDlpCleanResult(
                success=result.returncode == 0,
                bytes_freed=bytes_freed,
                cache_path=self.CACHE_DIR
            )

            if not silent:
                if result.returncode == 0:
                    logger.info(f"[+] CachÃ© de yt-dlp limpiada: {bytes_freed} bytes liberados")
                else:
                    logger.warning(f"[-] Limpieza yt-dlp completÃ³ con cÃ³digo: {result.returncode}")

            return CleanResult(
                success=result.returncode == 0,
                module_name='YtDlpCacheCleaner',
                category=CleanCategory.RAPIDA,
                bytes_freed=bytes_freed,
                files_affected=1,
                legacy_compatible=True
            )

        except subprocess.TimeoutExpired:
            logger.error("Timeout limpiando cachÃ© yt-dlp")
            return CleanResult(
                success=False,
                module_name='YtDlpCacheCleaner',
                category=CleanCategory.RAPIDA,
                error="Timeout de 30 segundos"
            )
        except Exception as e:
            logger.error(f"Error limpiando cachÃ© yt-dlp: {e}")
            if not silent:
                logger.error(f"[-] Error limpiando cachÃ©: {e}")
            return CleanResult(
                success=False,
                module_name='YtDlpCacheCleaner',
                category=CleanCategory.RAPIDA,
                error=str(e)
            )

    def _calculate_cache_size(self) -> int:
        """Calcula el tamaÃ±o de la cachÃ© antes de eliminar."""
        total = 0
        try:
            if os.path.exists(self.CACHE_DIR):
                for dirpath, _, filenames in os.walk(self.CACHE_DIR):
                    for f in filenames:
                        fp = os.path.join(dirpath, f)
                        try:
                            total += os.path.getsize(fp)
                        except:
                            pass
        except:
            pass
        return total

    def get_cache_path(self) -> str:
        """Retorna la ruta de la cachÃ©."""
        return self.CACHE_DIR

    def is_cache_exists(self) -> bool:
        """Verifica si existe la cachÃ© de yt-dlp."""
        return os.path.exists(self.CACHE_DIR)


def create_cleaner() -> YtDlpCacheCleaner:
    """Factory function."""
    return YtDlpCacheCleaner()
