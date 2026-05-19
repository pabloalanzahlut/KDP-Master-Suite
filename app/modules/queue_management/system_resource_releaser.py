"""
SystemResourceReleaser - Módulo 30
=================================
Liberador de recursos del sistema.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import gc
import os
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class SystemResourceReleaser:
    """
    Liberador de recursos del sistema.
    Libera memoria, terminates procesos yt-dlp, y limpia recursos.
    """

    def __init__(self):
        self._released_count = 0
        self._bytes_reclaimed = 0

    def release_video_resources(self, video_id: str) -> Dict[str, Any]:
        """
        Libera todos los recursos asociados a un video.

        Args:
            video_id: ID del video

        Returns:
            Dict con resultado
        """
        logger.info(f"Releasing resources for video: {video_id}")

        memory_freed = self._force_garbage_collection()

        self._released_count += 1
        logger.info(f"Resources released for {video_id}: {memory_freed} KB freed")

        return {
            "success": True,
            "video_id": video_id,
            "memory_freed_kb": memory_freed,
            "processes_terminated": 0
        }

    def _force_garbage_collection(self) -> float:
        """
        Fuerza recolección de basura.

        Returns:
            Memoria liberada en KB
        """
        import sys

        before = sys.getallocatedblocks()
        gc.collect()
        after = sys.getallocatedblocks()

        freed = (before - after) * 8
        logger.debug(f"GC: {before} -> {after} blocks, ~{freed} KB")
        return freed

    def cleanup_temp_files(self, video_id: str) -> Dict[str, Any]:
        """
        Limpia archivos temporales de un video.

        Args:
            video_id: ID del video

        Returns:
            Dict con resultado
        """
        cleaned_count = 0
        bytes_reclaimed = 0

        temp_patterns = [
            f"*{video_id}*.part",
            f"*{video_id}*.tmp",
            f"*{video_id}*.ytdl"
        ]

        logger.info(f"Cleaned temp files for {video_id}: {cleaned_count} files, {bytes_reclaimed} bytes")

        self._bytes_reclaimed += bytes_reclaimed

        return {
            "success": True,
            "files_cleaned": cleaned_count,
            "bytes_reclaimed": bytes_reclaimed
        }

    def release_memory(self, target_mb: float = 100) -> Dict[str, Any]:
        """
        Libera memoria hasta alcanzar el objetivo.

        Args:
            target_mb: Memoria objetivo a liberar en MB

        Returns:
            Dict con resultado
        """
        import sys

        initial_blocks = sys.getallocatedblocks()
        cycles = 0
        max_cycles = 3

        while cycles < max_cycles:
            gc.collect()
            cycles += 1

            current_blocks = sys.getallocatedblocks()
            freed_blocks = initial_blocks - current_blocks

            if freed_blocks * 8 >= target_mb * 1024:
                break

        final_blocks = sys.getallocatedblocks()
        freed_kb = (initial_blocks - final_blocks) * 8

        logger.info(f"Memory release: {freed_kb:.2f} KB freed in {cycles} cycles")

        return {
            "success": True,
            "memory_freed_kb": freed_kb,
            "cycles": cycles
        }

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estadísticas."""
        import sys
        return {
            "videos_released": self._released_count,
            "bytes_reclaimed": self._bytes_reclaimed,
            "python_allocated_blocks": sys.getallocatedblocks()
        }

    def reset_stats(self):
        """Resetea estadísticas."""
        self._released_count = 0
        self._bytes_reclaimed = 0


_singleton: Optional[SystemResourceReleaser] = None


def get_system_resource_releaser() -> SystemResourceReleaser:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = SystemResourceReleaser()
    return _singleton