"""
Problematic URL Detector - IA Módulo 33
=======================================
Predice fallos antes de descargar.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import re
from typing import Dict

logger = logging.getLogger(__name__)


class ProblematicURLDetector:
    """Predice si una URL será problemática."""

    PROBLEMATIC_PATTERNS = [
        r'private',
        r'unlisted',
        r'stream\?',
        r'live/',
        r'playlist\?',
        r'channel/',
    ]

    def predict_issues(self, url: str) -> Dict:
        """Predice problemas potenciales."""
        url_lower = url.lower()

        issues = []
        for pattern in self.PROBLEMATIC_PATTERNS:
            if re.search(pattern, url_lower):
                issues.append(pattern)

        has_subtitle = not any(p in url_lower for p in ['channel', 'playlist', 'live'])

        return {
            'will_fail': len(issues) > 0 or not has_subtitle,
            'issues': issues,
            'has_subtitles': has_subtitle,
            'confidence': min(1.0, len(issues) / 3 + (0 if has_subtitle else 0.3))
        }