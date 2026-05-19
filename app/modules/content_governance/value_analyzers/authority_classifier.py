"""
Authority Classifier - Módulo 17
=================================
Clasificador de autoridad de fuente.
Evalúa credibilidad de fuente nueva vs existente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any
from . import ValueDecision, ValueAnalysisResult, _load_ai_client

logger = logging.getLogger(__name__)


class AuthorityClassifier:
    """
    Clasificador de autoridad de fuente.
    Evalúa credibilidad y autoridad de la fuente del contenido.
    """

    def __init__(self):
        self.ai_client = _load_ai_client()
        self.high_authority_patterns = [
            r'google\.com', r'amazon\.com', r'microsoft\.com',
            r'wikipedia\.org', r'github\.com', r'doc\.amazon',
            r'aws\.amazon', r'sellercentral', r'kdp\.amazon'
        ]

    def classify(
        self,
        new_source: str,
        existing_source: Optional[str] = None
    ) -> ValueAnalysisResult:
        """
        Clasifica autoridad de la fuente.

        Args:
            new_source: Fuente del nuevo contenido (URL, nombre de canal, etc)
            existing_source: Fuente del contenido existente

        Returns:
            ValueAnalysisResult con clasificación de autoridad
        """
        new_authority = self._assess_authority(new_source)

        if existing_source:
            existing_authority = self._assess_authority(existing_source)
            return self._compare_authorities(new_authority, existing_authority)

        return ValueAnalysisResult(
            decision=ValueDecision.REVIEW,
            confidence=0.7,
            similarity_score=0.5,
            incremental_value=new_authority['score'],
            message=f"Autoridad de fuente: {new_authority['level']}",
            details=new_authority
        )

    def _assess_authority(self, source: str) -> Dict[str, Any]:
        """Evalúa autoridad de la fuente."""
        source_lower = source.lower()

        score = 0.5
        level = 'medium'
        factors = []

        for pattern in self.high_authority_patterns:
            if re.search(pattern, source_lower):
                score = 0.9
                level = 'high'
                factors.append(f'Autoridad: {pattern}')
                break

        if not factors:
            if 'blog' in source_lower or 'personal' in source_lower:
                score = 0.4
                level = 'low'
                factors.append('Fuente personal/blog')
            elif 'youtube' in source_lower or 'channel' in source_lower:
                score = 0.6
                level = 'medium'
                factors.append('Canal YouTube')

        return {
            'source': source,
            'score': score,
            'level': level,
            'factors': factors
        }

    def _compare_authorities(
        self,
        new_authority: Dict,
        existing_authority: Dict
    ) -> ValueAnalysisResult:
        """Compara autoridades de fuentes."""
        new_score = new_authority['score']
        existing_score = existing_authority['score']

        if new_score > existing_score + 0.3:
            return ValueAnalysisResult(
                decision=ValueDecision.OVERWRITE,
                confidence=0.85,
                similarity_score=0.3,
                incremental_value=new_score,
                message="Nueva fuente tiene mayor autoridad",
                details={
                    'new_authority': new_authority,
                    'existing_authority': existing_authority,
                    'action': 'prioritize_new'
                },
                reasoning=f"Autoridad: {new_authority['level']} vs {existing_authority['level']}"
            )
        elif existing_score > new_score + 0.3:
            return ValueAnalysisResult(
                decision=ValueDecision.KEEP_BOTH,
                confidence=0.80,
                similarity_score=0.7,
                incremental_value=0.5,
                message="Fuente existente tiene mayor autoridad",
                details={
                    'new_authority': new_authority,
                    'existing_authority': existing_authority,
                    'action': 'preserve_existing'
                },
                reasoning=f"Mantener: {existing_authority['level']}"
            )
        else:
            return ValueAnalysisResult(
                decision=ValueDecision.FUSE,
                confidence=0.70,
                similarity_score=0.5,
                incremental_value=0.5,
                message="Autoridades similares",
                details={
                    'new_authority': new_authority,
                    'existing_authority': existing_authority,
                    'action': 'merge_and_compare'
                },
                reasoning="Autoridades comparables"
            )


def create_authority_classifier() -> AuthorityClassifier:
    """Factory function."""
    return AuthorityClassifier()


__all__ = ['AuthorityClassifier', 'create_authority_classifier']
__module_id__ = 17