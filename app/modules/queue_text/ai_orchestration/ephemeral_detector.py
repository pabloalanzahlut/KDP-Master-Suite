"""
Ephemeral Content Detector - IA Módulo 16
===========================================
Identifica contenido efímero (noticias, tendencias).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import re
from typing import Dict, List

logger = logging.getLogger(__name__)


class EphemeralContentDetector:
    """Identifica noticias o tendencias pasajeras."""

    EPHEMERAL_KEYWORDS = [
        'noticia', 'breaking', 'última hora', 'actualización',
        'trending', 'viral', 'nuevo', 'lanzamiento'
    ]

    def is_ephemeral(self, item: Dict) -> Dict:
        """Determina si el contenido es efímero."""
        title = item.get('title', '').lower()
        description = item.get('description', '').lower()
        text = f"{title} {description}"

        matches = sum(1 for kw in self.EPHEMERAL_KEYWORDS if kw in text)

        return {
            'is_ephemeral': matches >= 2,
            'confidence': min(1.0, matches / 3),
            'reason': 'Contenido de actualidad' if matches >= 2 else None
        }