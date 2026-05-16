"""
Módulos IA P1-7: Identificación de Formato (Live vs Editado)
Detecta si es grabación de directo.
"""
import logging
from typing import Dict

logger = logging.getLogger(__name__)


class FormatClassifier:
    """Clasificador de formato de video."""

    LIVE_INDICATORS = [
        'live', 'directo', 'en vivo', 'streaming',
        'stream', 'emitiendo', 'broadcast'
    ]

    EDITED_INDICATORS = [
        'editado', 'edited', 'montaje', 'compiled',
        'compilación', 'compilation', 'vlog'
    ]

    def __init__(self):
        self._classification_count = 0

    def classify_format(
        self,
        title: str,
        description: str = "",
        duration_seconds: int = 0
    ) -> Dict:
        """
        P1-7: Identifica el formato del video.
        Args:
            title: Título del video
            description: Descripción
            duration_seconds: Duración
        Returns:
            Dict con formato y confianza
        """
        self._classification_count += 1

        content = f"{title.lower()} {description.lower()}"

        is_live = any(ind in content for ind in self.LIVE_INDICATORS)
        is_edited = any(ind in content for ind in self.EDITED_INDICATORS)

        if is_live and not is_edited:
            format_type = 'live'
            confidence = 0.9
        elif is_edited and not is_live:
            format_type = 'edited'
            confidence = 0.8
        elif duration_seconds > 14400:
            format_type = 'extended'
            confidence = 0.6
        else:
            format_type = 'standard'
            confidence = 0.5

        return {
            'format': format_type,
            'confidence': confidence,
            'is_live': is_live,
            'is_edited': is_edited
        }

    def get_statistics(self) -> Dict:
        return {
            "total_classified": self._classification_count,
            "model": "FormatClassifier v1.0"
        }


def create_format_classifier() -> FormatClassifier:
    return FormatClassifier()


_global_classifier = None


def get_format_classifier() -> FormatClassifier:
    global _global_classifier
    if _global_classifier is None:
        _global_classifier = create_format_classifier()
    return _global_classifier