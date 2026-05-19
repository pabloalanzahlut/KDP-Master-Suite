"""
Duplication Effort Detector - Módulo 31
========================================
Detector de duplicación de esfuerzo.
Identifica si procesar nueva transcripción es redundante.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, Any, List
from ..value_analyzers import cosine_similarity
from . import EffortDuplicationStatus, AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class DuplicationEffortDetector:
    """
    Detector de duplicación de esfuerzo.
    Evita procesamiento redundante de transcripciones similares.
    """

    def __init__(self):
        self.similarity_threshold = 0.8

    def detect(
        self,
        new_content: str,
        existing_transcripts: List[str]
    ) -> AdvancedAnalysisResult:
        """
        Detecta si el nuevo contenido es redundante.

        Args:
            new_content: Contenido nuevo
            existing_transcripts: Lista de transcripciones existentes

        Returns:
            AdvancedAnalysisResult con detección
        """
        if not existing_transcripts:
            return AdvancedAnalysisResult(
                status="no_existing",
                confidence=1.0,
                score=0.0,
                message="No hay transcripciones existentes para comparar",
                details={'action': 'proceed'}
            )

        similarities = []
        for existing in existing_transcripts:
            sim = cosine_similarity(new_content, existing)
            similarities.append(sim)

        max_similarity = max(similarities)
        avg_similarity = sum(similarities) / len(similarities)

        if max_similarity >= self.similarity_threshold:
            return AdvancedAnalysisResult(
                status="high_duplication",
                confidence=0.9,
                score=max_similarity,
                message="Alta duplicación de esfuerzo detectada",
                details={
                    'max_similarity': max_similarity,
                    'avg_similarity': avg_similarity,
                    'similar_transcripts': len([s for s in similarities if s >= 0.6]),
                    'action': 'skip_or_review'
                },
                recommendations=["Revisar si realmente necesita nueva transcripción"]
            )
        elif max_similarity >= 0.5:
            return AdvancedAnalysisResult(
                status="moderate_duplication",
                confidence=0.7,
                score=max_similarity,
                message="Duplicación moderada detectada",
                details={
                    'max_similarity': max_similarity,
                    'action': 'merge_or_keep_both'
                }
            )
        else:
            return AdvancedAnalysisResult(
                status="no_duplication",
                confidence=0.9,
                score=max_similarity,
                message="Sin duplicación significativa",
                details={'action': 'proceed'}
            )


def create_duplication_effort_detector() -> DuplicationEffortDetector:
    """Factory function."""
    return DuplicationEffortDetector()


__all__ = ['DuplicationEffortDetector', 'create_duplication_effort_detector']
__module_id__ = 31