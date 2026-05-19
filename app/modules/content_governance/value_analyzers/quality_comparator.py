"""
Quality Comparator - Módulo 13
==============================
Clasificador de calidad relativa.
Compara calidad de transcripción existente vs nueva.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any
from . import (
    ValueDecision, ValueAnalysisResult, _load_ai_client
)

logger = logging.getLogger(__name__)


class QualityComparator:
    """
    Comparador de calidad de contenido.
    Evalúa cuál versión tiene mejor calidad general.
    """

    def __init__(self):
        self.ai_client = _load_ai_client()

    def compare(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """
        Compara calidad entre contenidos.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            ValueAnalysisResult con comparación de calidad
        """
        if not new_content or not existing_content:
            return ValueAnalysisResult(
                decision=ValueDecision.REVIEW,
                confidence=0.5,
                similarity_score=0.0,
                incremental_value=0.5,
                message="Contenido vacío - revisión requerida",
                details={}
            )

        new_quality = self._assess_quality(new_content)
        existing_quality = self._assess_quality(existing_content)

        if self.ai_client and self.ai_client.is_available():
            try:
                result = self._compare_with_ai(new_content, existing_content)
                if result.success:
                    return result
            except Exception as e:
                logger.warning(f"QualityComparator: Error IA: {e}")

        return self._create_comparison_result(new_quality, existing_quality)

    def _assess_quality(self, content: str) -> Dict[str, Any]:
        """Evalúa calidad del contenido usando heurísticas."""
        lines = [l for l in content.split('\n') if l.strip()]
        words = content.split()

        score = 0
        factors = {}

        if len(lines) >= 10:
            score += 0.2
            factors['has_structure'] = True

        if len(words) >= 100:
            score += 0.2
            factors['adequate_length'] = True

        sentences = re.split(r'[.!?]+', content)
        if len([s for s in sentences if s.strip()]) >= 5:
            score += 0.15
            factors['has_sentences'] = True

        if any(word.isupper() for word in words[:50] if len(word) > 2):
            score += 0.1
            factors['has_emphasis'] = True

        has_numbers = bool(re.search(r'\d+', content))
        if has_numbers:
            score += 0.15
            factors['has_data'] = True

        bullet_pattern = re.findall(r'^\s*[-*•]\s+', content, re.MULTILINE)
        if len(bullet_pattern) >= 3:
            score += 0.2
            factors['has_lists'] = True

        return {
            'score': min(score, 1.0),
            'lines': len(lines),
            'words': len(words),
            'factors': factors
        }

    def _compare_with_ai(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """Comparación usando Ollama."""
        prompt = f"""Compara la calidad de dos textos.
Responde SOLO con JSON: {{"new_quality": 0-10, "existing_quality": 0-10, "reason": "explicación", "recommendation": "keep_existing/keep_new/review"}}

Texto existente (resumen):
{existing_content[:1000]}

Texto nuevo (resumen):
{new_content[:1000]}"""

        result = self.ai_client.analyze(
            prompt,
            analysis_type="custom",
            custom_prompt="Eres un evaluador de calidad de contenido. Compara dos versiones y recomienda cuál mantener."
        )

        if result.success and result.metadata:
            new_q = result.metadata.get('new_quality', 5)
            existing_q = result.metadata.get('existing_quality', 5)
            rec = result.metadata.get('recommendation', 'review')

            if rec == 'keep_existing':
                decision = ValueDecision.OVERWRITE
                confidence = 0.85
            elif rec == 'keep_new':
                decision = ValueDecision.OVERWRITE
                confidence = 0.85
            else:
                decision = ValueDecision.REVIEW
                confidence = 0.7

            return ValueAnalysisResult(
                decision=decision,
                confidence=confidence,
                similarity_score=0.5,
                incremental_value=new_q / 10.0,
                message=f"Calidad nueva: {new_q}/10 vs existente: {existing_q}/10",
                details={'new_quality': new_q, 'existing_quality': existing_q}
            )

        return self._create_comparison_result(
            self._assess_quality(new_content),
            self._assess_quality(existing_content)
        )

    def _create_comparison_result(
        self,
        new_quality: Dict,
        existing_quality: Dict
    ) -> ValueAnalysisResult:
        """Crea resultado de comparación."""
        new_score = new_quality['score']
        existing_score = existing_quality['score']

        if new_score > existing_score + 0.3:
            return ValueAnalysisResult(
                decision=ValueDecision.OVERWRITE,
                confidence=0.85,
                similarity_score=0.3,
                incremental_value=new_score,
                message="Nueva versión tiene mejor calidad",
                details={
                    'new_score': new_score,
                    'existing_score': existing_score,
                    'new_factors': new_quality.get('factors', {}),
                    'existing_factors': existing_quality.get('factors', {})
                },
                reasoning=f"Calidad: {new_score:.0%} nueva vs {existing_score:.0%} existente"
            )
        elif existing_score > new_score + 0.3:
            return ValueAnalysisResult(
                decision=ValueDecision.KEEP_BOTH,
                confidence=0.80,
                similarity_score=0.7,
                incremental_value=new_score,
                message="Versión existente tiene mejor calidad",
                details={
                    'new_score': new_score,
                    'existing_score': existing_score
                },
                reasoning=f"Mejor mantener existente: {existing_score:.0%} vs {new_score:.0%}"
            )
        else:
            return ValueAnalysisResult(
                decision=ValueDecision.FUSE,
                confidence=0.70,
                similarity_score=0.5,
                incremental_value=0.5,
                message="Calidades similares - considerar fusión",
                details={
                    'new_score': new_score,
                    'existing_score': existing_score
                },
                reasoning=f"Calidades similares: {new_score:.0%} vs {existing_score:.0%}"
            )


def create_quality_comparator() -> QualityComparator:
    """Factory function."""
    return QualityComparator()


__all__ = ['QualityComparator', 'create_quality_comparator']
__module_id__ = 13