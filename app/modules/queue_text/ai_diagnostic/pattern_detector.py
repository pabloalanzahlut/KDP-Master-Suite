"""
Parsing Failure Pattern Detector - IA Módulo 34
================================================
Detecta patrones de fallo en parsing de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from collections import Counter

logger = logging.getLogger(__name__)


class ParsingFailurePatternDetector:
    """Aprende qué tipos de URLs/canales fallan."""

    def __init__(self):
        self._failure_patterns: Dict[str, List] = {}

    def record_failure(self, url: str, error_type: str) -> None:
        """Registra un fallo."""
        domain = self._extract_domain(url)
        if domain not in self._failure_patterns:
            self._failure_patterns[domain] = []
        self._failure_patterns[domain].append(error_type)

    def _extract_domain(self, url: str) -> str:
        """Extrae dominio de URL."""
        parts = url.split('/')
        return parts[2] if len(parts) > 2 else 'unknown'

    def detect_patterns(self) -> Dict:
        """Detecta patrones de fallo."""
        patterns = {}
        for domain, errors in self._failure_patterns.items():
            counter = Counter(errors)
            patterns[domain] = {
                'most_common_error': counter.most_common(1)[0][0] if counter else 'unknown',
                'failure_count': len(errors),
                'unique_errors': len(counter)
            }
        return patterns

    def predict_likely_failure(self, url: str) -> Dict:
        """Predice si es probable que falle."""
        domain = self._extract_domain(url)
        patterns = self.detect_patterns()

        if domain in patterns and patterns[domain]['failure_count'] > 3:
            return {
                'likely_to_fail': True,
                'reason': patterns[domain]['most_common_error'],
                'confidence': min(1.0, patterns[domain]['failure_count'] / 10)
            }

        return {'likely_to_fail': False, 'reason': None, 'confidence': 0.1}