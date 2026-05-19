"""
Terminology Checker - Módulo 21
================================
Analista de consistencia terminológica.
Verifica si nueva transcripción usa terminología consistente con KB existente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any, List
from . import ConsistencyStatus, VersionManagementResult

logger = logging.getLogger(__name__)


class TerminologyChecker:
    """
    Verificador de consistencia terminológica.
    Asegura que el contenido use términos consistentes con la KB.
    """

    def __init__(self):
        self.standard_terms = {
            'kdp': 'Kindle Direct Publishing',
            'ads': 'Amazon Ads',
            'roi': 'Return on Investment',
            'ctr': 'Click-Through Rate',
            'ac': 'Advertising Cost',
        }

    def check(
        self,
        new_content: str,
        existing_content: str
    ) -> VersionManagementResult:
        """
        Verifica consistencia terminológica.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            VersionManagementResult con resultado
        """
        if not new_content or not existing_content:
            return VersionManagementResult(
                status=ConsistencyStatus.NEEDS_REVIEW,
                confidence=0.5,
                message="Contenido vacío - revisión requerida",
                details={}
            )

        new_terms = self._extract_terms(new_content)
        existing_terms = self._extract_terms(existing_content)

        inconsistencies = []
        for term, variants in new_terms.items():
            if term in existing_terms:
                existing_variants = existing_terms[term]
                if variants != existing_variants:
                    inconsistencies.append(f"'{term}': {variants} vs {existing_variants}")

        if inconsistencies:
            return VersionManagementResult(
                status=ConsistencyStatus.INCONSISTENT,
                confidence=0.85,
                message="Inconsistencias terminológicas detectadas",
                details={
                    'inconsistencies': inconsistencies,
                    'count': len(inconsistencies),
                    'action': 'review_before_fuse'
                },
                recommendations=["Revisar terminología antes de fusionar"]
            )

        return VersionManagementResult(
            status=ConsistencyStatus.CONSISTENT,
            confidence=0.90,
            message="Terminología consistente",
            details={
                'unique_terms': len(new_terms),
                'action': 'proceed'
            }
        )

    def _extract_terms(self, content: str) -> Dict[str, set]:
        """Extrae términos del contenido."""
        terms = {}

        patterns = [
            r'\b(KDP|Amazon Ads|ROI|CTR|ACOS|ROAS)\b',
            r'\b(sello|impresión|subscripción|royalty)\b',
            r'\b(matriz|categoría|nicho|producto)\b',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            key = pattern.replace(r'\b', '').replace(r'()', '').lower()[:20]
            terms[key] = set(m for m in matches if len(m) > 2)

        return terms


def create_terminology_checker() -> TerminologyChecker:
    """Factory function."""
    return TerminologyChecker()


__all__ = ['TerminologyChecker', 'create_terminology_checker']
__module_id__ = 21