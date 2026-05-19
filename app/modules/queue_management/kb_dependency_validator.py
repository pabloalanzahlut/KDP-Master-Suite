"""
KBDependencyValidator - Módulo 26
==================================
Validador de dependencias con la Base de Conocimiento.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class DependencyInfo:
    video_id: str
    kb_entries: int
    categories: List[str]
    last_indexed: Optional[str]
    is_primary_source: bool


class KBDependencyValidator:
    """
    Validador de dependencias con la KB.
    Advierte si un video tiene datos indexados o relaciones en KB.
    """

    def __init__(self):
        self._dependency_cache: Dict[str, DependencyInfo] = {}
        self._indexed_videos: Set[str] = set()

    def register_indexed_video(
        self,
        video_id: str,
        kb_entries: int = 0,
        categories: Optional[List[str]] = None,
        last_indexed: Optional[str] = None,
        is_primary_source: bool = False
    ):
        """
        Registra un video indexado en KB.

        Args:
            video_id: ID del video
            kb_entries: Número de entradas en KB
            categories: Categorías relacionadas
            last_indexed: Timestamp de última indexación
            is_primary_source: Si es fuente primaria de información
        """
        self._indexed_videos.add(video_id)
        self._dependency_cache[video_id] = DependencyInfo(
            video_id=video_id,
            kb_entries=kb_entries,
            categories=categories or [],
            last_indexed=last_indexed,
            is_primary_source=is_primary_source
        )
        logger.info(f"Registered KB dependency: {video_id} - {kb_entries} entries")

    def has_kb_dependencies(self, video_id: str) -> bool:
        """
        Verifica si un video tiene dependencias en KB.

        Args:
            video_id: ID del video

        Returns:
            True si tiene dependencias
        """
        return video_id in self._indexed_videos

    def get_dependency_info(self, video_id: str) -> Optional[DependencyInfo]:
        """
        Obtiene información de dependencias de un video.

        Args:
            video_id: ID del video

        Returns:
            DependencyInfo o None
        """
        return self._dependency_cache.get(video_id)

    def validate_removal(self, video_id: str) -> Dict[str, Any]:
        """
        Valida si un video puede ser eliminado.

        Args:
            video_id: ID del video

        Returns:
            Dict con resultado de validación
        """
        if video_id not in self._indexed_videos:
            return {
                "safe_to_remove": True,
                "has_dependencies": False,
                "warnings": [],
                "info": "No KB dependencies found"
            }

        dep_info = self._dependency_cache[video_id]

        warnings = []
        if dep_info.kb_entries > 10:
            warnings.append(f"High KB usage: {dep_info.kb_entries} entries will be orphaned")
        if dep_info.is_primary_source:
            warnings.append("This video is marked as primary source - removal may affect KB integrity")
        if dep_info.categories:
            warnings.append(f"Linked categories: {', '.join(dep_info.categories)}")

        return {
            "safe_to_remove": len(warnings) == 0,
            "has_dependencies": True,
            "warnings": warnings,
            "kb_entries": dep_info.kb_entries,
            "categories": dep_info.categories,
            "is_primary_source": dep_info.is_primary_source,
            "last_indexed": dep_info.last_indexed
        }

    def get_all_indexed_videos(self) -> List[str]:
        """Retorna lista de todos los videos indexados."""
        return list(self._indexed_videos)

    def get_dependent_videos(self, category: str) -> List[str]:
        """
        Obtiene videos indexados en una categoría específica.

        Args:
            category: Categoría a buscar

        Returns:
            Lista de videos en esa categoría
        """
        return [
            vid for vid, info in self._dependency_cache.items()
            if category in info.categories
        ]

    def remove_dependency(self, video_id: str) -> bool:
        """
        Elimina las dependencias de un video (al eliminar el video).

        Args:
            video_id: ID del video

        Returns:
            True si se eliminó
        """
        if video_id in self._indexed_videos:
            self._indexed_videos.discard(video_id)
            self._dependency_cache.pop(video_id, None)
            logger.info(f"Removed KB dependencies: {video_id}")
            return True
        return False

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estadísticas."""
        return {
            "total_indexed": len(self._indexed_videos),
            "primary_sources": sum(
                1 for i in self._dependency_cache.values() if i.is_primary_source
            ),
            "total_kb_entries": sum(i.kb_entries for i in self._dependency_cache.values())
        }


_singleton: Optional[KBDependencyValidator] = None


def get_kb_dependency_validator() -> KBDependencyValidator:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = KBDependencyValidator()
    return _singleton