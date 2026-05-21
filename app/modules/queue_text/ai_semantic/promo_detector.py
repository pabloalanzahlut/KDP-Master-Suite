"""
Hidden Promo Detector - IA Módulo 24
====================================
Identifica contenido promocional encubierto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import re
from typing import Dict

logger = logging.getLogger(__name__)


class HiddenPromoDetector:
    """Detecta transcripciones que parecen tutoriales pero son ventas."""

    PROMO_PATTERNS = [
        r'liga de afiliado',
        r'Código de descuento',
        r'comprar ahora',
        r'visita mi web',
        r'mi curso',
        r' únete a',
        r' promo ',
        r'descuento especial'
    ]

    def detect_promo(self, text: str) -> Dict:
        """Detecta contenido promocional encubierto."""
        text_lower = text.lower()

        matches = sum(1 for p in self.PROMO_PATTERNS if re.search(p, text_lower))

        return {
            'is_promo': matches >= 1,
            'promo_count': matches,
            'confidence': min(1.0, matches / 2),
            'recommendation': 'review' if matches >= 1 else 'safe'
        }