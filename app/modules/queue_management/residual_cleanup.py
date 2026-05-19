"""
ResidualCleanup - Módulo 24
===========================
Limpieza de archivos residuales (.part, temporales).

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import os
import shutil
import time
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class ResidualCleanup:
    """
    Gestor de limpieza de archivos residuales.
    Limpia archivos .part y temporales asociados a videos eliminados.
    """

    RESIDUAL_EXTENSIONS = {".part", ".tmp", ".ytdl", ".temp", ".crdownload"}
    DEFAULT_RESIDUAL_PATH = None

    def __init__(self, download_dir: Optional[str] = None):
        self.download_dir = download_dir or self.DEFAULT_RESIDUAL_PATH
        self._stats = {
            "files_scanned": 0,
            "files_cleaned": 0,
            "bytes_reclaimed": 0
        }

    def scan_residuals(self, video_id: str) -> List[str]:
        """
        Escanea archivos residuales para un video.

        Args:
            video_id: ID del video

        Returns:
            Lista de paths de archivos residuales encontrados
        """
        if not self.download_dir:
            logger.warning("No download directory configured")
            return []

        residuals = []
        video_base = video_id.replace(":", "_").replace("|", "_")

        for root, dirs, files in os.walk(self.download_dir):
            for file in files:
                if any(file.endswith(ext) for ext in self.RESIDUAL_EXTENSIONS):
                    if video_base in file or video_id in file:
                        full_path = os.path.join(root, file)
                        residuals.append(full_path)
                        self._stats["files_scanned"] += 1

        logger.info(f"Found {len(residuals)} residual files for {video_id}")
        return residuals

    def clean_residuals(self, video_id: str, dry_run: bool = False) -> Dict[str, Any]:
        """
        Limpia archivos residuales para un video.

        Args:
            video_id: ID del video
            dry_run: Si True, solo reporta sin borrar

        Returns:
            Dict con resultado de la limpieza
        """
        residuals = self.scan_residuals(video_id)

        if not residuals:
            return {
                "success": True,
                "files_found": 0,
                "files_cleaned": 0,
                "bytes_reclaimed": 0
            }

        files_cleaned = 0
        bytes_reclaimed = 0

        for path in residuals:
            try:
                if dry_run:
                    size = os.path.getsize(path)
                    files_cleaned += 1
                    bytes_reclaimed += size
                else:
                    size = os.path.getsize(path)
                    os.remove(path)
                    files_cleaned += 1
                    bytes_reclaimed += size
                    logger.info(f"Removed residual: {path}")
            except Exception as e:
                logger.error(f"Failed to remove {path}: {e}")

        self._stats["files_cleaned"] += files_cleaned
        self._stats["bytes_reclaimed"] += bytes_reclaimed

        return {
            "success": True,
            "files_found": len(residuals),
            "files_cleaned": files_cleaned,
            "bytes_reclaimed": bytes_reclaimed,
            "dry_run": dry_run
        }

    def clean_old_residuals(self, hours: int = 24) -> Dict[str, Any]:
        """
        Limpia todos los archivos residuales antiguos.

        Args:
            hours: Antigüedad mínima en horas

        Returns:
            Dict con resultado
        """
        if not self.download_dir:
            return {"success": False, "error": "No download directory"}

        cutoff = time.time() - (hours * 3600)
        files_cleaned = 0
        bytes_reclaimed = 0

        for root, dirs, files in os.walk(self.download_dir):
            for file in files:
                if any(file.endswith(ext) for ext in self.RESIDUAL_EXTENSIONS):
                    full_path = os.path.join(root, file)
                    try:
                        mtime = os.path.getmtime(full_path)
                        if mtime < cutoff:
                            size = os.path.getsize(full_path)
                            os.remove(full_path)
                            files_cleaned += 1
                            bytes_reclaimed += size
                    except Exception as e:
                        logger.error(f"Failed to clean {full_path}: {e}")

        return {
            "success": True,
            "files_cleaned": files_cleaned,
            "bytes_reclaimed": bytes_reclaimed,
            "hours_older_than": hours
        }

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estadísticas de limpieza."""
        return self._stats.copy()

    def reset_stats(self):
        """Resetea estadísticas."""
        self._stats = {
            "files_scanned": 0,
            "files_cleaned": 0,
            "bytes_reclaimed": 0
        }


_singleton: Optional[ResidualCleanup] = None


def get_residual_cleanup() -> ResidualCleanup:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = ResidualCleanup()
    return _singleton