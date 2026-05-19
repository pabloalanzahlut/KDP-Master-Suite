"""
Semantic Similarity Analyzer - Módulo 11
========================================
Analista de similitud semántica de contenido.
Compara contenido textual para detectar redundancia.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from typing import Optional, Dict, Any
from . import (
    ValueDecision, SimilarityLevel, ValueAnalysisResult,
    _load_ai_client, cosine_similarity
)

logger = logging.getLogger(__name__)


class SemanticSimilarityAnalyzer:
    """
    Analizador de similitud semántica.
    Detecta contenido redundante usando IA o heurísticas.
    """

    def __init__(self):
        self.ai_client = _load_ai_client()
        self.threshold_high = 0.85
        self.threshold_moderate = 0.60

    def analyze(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """
        Analiza similitud semántica entre contenidos.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            ValueAnalysisResult con análisis
        """
        if not new_content or not existing_content:
            return ValueAnalysisResult(
                decision=ValueDecision.REVIEW,
                confidence=0.5,
                similarity_score=0.0,
                incremental_value=1.0,
                message="Contenido vacío - requiere revisión",
                details={'new_content': bool(new_content), 'existing_content': bool(existing_content)}
            )

        if self.ai_client and self.ai_client.is_available():
            return self._analyze_with_ai(new_content, existing_content)
        else:
            return self._analyze_local(new_content, existing_content)

    def _analyze_with_ai(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """Análisis usando Ollama."""
        prompt = f"""Compara los siguientes dos textos y determina su similitud semántica.
Responde SOLO con JSON: {{"similarity": 0.0-1.0, "reason": "breve explicación"}}

Texto 1 (existente):
{existing_content[:2000]}

Texto 2 (nuevo):
{new_content[:2000]}"""

        try:
            result = self.ai_client.analyze(
                prompt,
                analysis_type="custom",
                custom_prompt="Eres un analizador de similitud semántica. Compara dos textos y retorna JSON con similarity (0-1) y reason."
            )

            if result.success and result.metadata:
                sim = float(result.metadata.get('similarity', 0.5))
                return self._create_result(sim, result.metadata.get('reason', ''))

        except Exception as e:
            logger.warning(f"SemanticSimilarity: Error IA: {e}")

        return self._analyze_local(new_content, existing_content)

    def _analyze_local(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """Análisis usando heurísticas locales."""
        sim = cosine_similarity(new_content, existing_content)
        return self._create_result(sim, "Análisis local (fallback)")

    def _create_result(self, similarity: float, reason: str) -> ValueAnalysisResult:
        """Crea resultado según nivel de similitud."""
        if similarity >= self.threshold_high:
            return ValueAnalysisResult(
                decision=ValueDecision.OVERWRITE,
                confidence=0.95,
                similarity_score=similarity,
                incremental_value=1.0 - similarity,
                message="Contenido muy similar - sobrescribir",
                details={'similarity': similarity, 'reason': reason},
                reasoning=f"Similitud {similarity:.0%} - alto riesgo de duplicado"
            )
        elif similarity >= self.threshold_moderate:
            return ValueAnalysisResult(
                decision=ValueDecision.FUSE,
                confidence=0.80,
                similarity_score=similarity,
                incremental_value=0.5,
                message="Similitud moderada - fusionar recomendado",
                details={'similarity': similarity, 'reason': reason},
                reasoning=f"Similitud {similarity:.0%} - evaluar fusión"
            )
        else:
            return ValueAnalysisResult(
                decision=ValueDecision.KEEP_BOTH,
                confidence=0.90,
                similarity_score=similarity,
                incremental_value=1.0,
                message="Contenido diferente - mantener ambos",
                details={'similarity': similarity, 'reason': reason},
                reasoning=f"Similitud {similarity:.0%} - bajo riesgo de duplicado"
            )

    def get_similarity_level(self, score: float) -> SimilarityLevel:
        """Retorna nivel de similitud."""
        if score >= self.threshold_high:
            return SimilarityLevel.HIGH
        elif score >= self.threshold_moderate:
            return SimilarityLevel.MODERATE
        elif score > 0.1:
            return SimilarityLevel.LOW
        elif score > 0:
            return SimilarityLevel.LOW
        return SimilarityLevel.NONE


def create_semantic_similarity_analyzer() -> SemanticSimilarityAnalyzer:
    """Factory function."""
    return SemanticSimilarityAnalyzer()


__all__ = ['SemanticSimilarityAnalyzer', 'create_semantic_similarity_analyzer']
__module_id__ = 11