"""
Video ID Checker - Módulo 2
==========================
Sistema de verificación por Video ID.
Previene duplicados aunque el URL tenga parámetros diferentes.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import re
import logging
import json
from typing import Optional, Dict, Any, List
from datetime import datetime
from . import extract_video_id, ValidationResult, ComparisonResult

logger = logging.getLogger(__name__)


class VideoIDChecker:
    """
    Verificador por Video ID de YouTube.
    Asegura que cada video se procese una sola vez.
    """

    def __init__(self, db_path: str = "data/video_registry.json"):
        self.db_path = db_path
        self.registry = self._load_registry()

    def _load_registry(self) -> Dict[str, Any]:
        """Carga registro de videos procesados."""
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Error cargando registry: {e}")
        return {}

    def _save_registry(self) -> bool:
        """Guarda registro de videos procesados."""
        try:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(self.registry, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Error guardando registry: {e}")
            return False

    def check(self, url: str, metadata: Optional[Dict] = None) -> ValidationResult:
        """
        Verifica si video ya fue procesado.

        Args:
            url: URL del video de YouTube
            metadata: Metadata adicional del video

        Returns:
            ValidationResult con resultado de verificación
        """
        video_id = extract_video_id(url)
        if not video_id:
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="No se pudo extraer Video ID de URL",
                details={'url': url}
            )

        if video_id in self.registry:
            entry = self.registry[video_id]
            logger.info(f"VideoIDChecker: Video ya procesado: {video_id}")
            return ValidationResult(
                status=ComparisonResult.IDENTICAL,
                confidence=1.0,
                message="Video ya existe en base de datos",
                details={
                    'video_id': video_id,
                    'original_url': entry.get('url'),
                    'processed_at': entry.get('processed_at'),
                    'output_file': entry.get('output_file'),
                    'action': 'use_existing'
                }
            )

        logger.info(f"VideoIDChecker: Nuevo video: {video_id}")
        return ValidationResult(
            status=ComparisonResult.NEW,
            confidence=1.0,
            message="Video no existe en base de datos",
            details={
                'video_id': video_id,
                'url': url,
                'action': 'proceed_download'
            }
        )

    def register_video(
        self,
        video_id: str,
        url: str,
        output_file: str,
        metadata: Optional[Dict] = None
    ) -> bool:
        """Registra video como procesado."""
        self.registry[video_id] = {
            'url': url,
            'output_file': output_file,
            'processed_at': datetime.now().isoformat(),
            'metadata': metadata or {}
        }
        return self._save_registry()

    def unregister_video(self, video_id: str) -> bool:
        """Elimina video del registro."""
        if video_id in self.registry:
            del self.registry[video_id]
            return self._save_registry()
        return True

    def get_registered_ids(self) -> List[str]:
        """Retorna lista de todos los video IDs registrados."""
        return list(self.registry.keys())

    def get_video_info(self, video_id: str) -> Optional[Dict]:
        """Retorna información de un video registrado."""
        return self.registry.get(video_id)


def create_video_id_checker(db_path: str = "data/video_registry.json") -> VideoIDChecker:
    """Factory function."""
    return VideoIDChecker(db_path)


__all__ = ['VideoIDChecker', 'create_video_id_checker']
__module_id__ = 2