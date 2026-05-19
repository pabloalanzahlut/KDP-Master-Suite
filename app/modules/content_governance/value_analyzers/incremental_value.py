"""
Incremental Value Detector - Módulo 12
======================================
Detector de valor incremental.
Evalúa si nueva transcripción aporta conocimiento nuevo significativo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any, List
from . import (
    ValueDecision, ValueAnalysisResult, _load_ai_client
)

logger = logging.getLogger(__name__)


class IncrementalValueDetector:
    """
    Detector de valor incremental.
    Evalúa si el contenido nuevo aporta información significativa.
    """

    def __init__(self):
        self.ai_client = _load_ai_client()
        self.min_new_content_ratio = 0.3

    def analyze(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """
        Analiza valor incremental del nuevo contenido.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            ValueAnalysisResult con evaluación de valor
        """
        if not new_content or not existing_content:
            return ValueAnalysisResult(
                decision=ValueDecision.REVIEW,
                confidence=0.5,
                similarity_score=0.0,
                incremental_value=1.0 if new_content else 0.0,
                message="Contenido vacío - requiere revisión",
                details={'has_new': bool(new_content), 'has_existing': bool(existing_content)}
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
        prompt = f"""Analiza si el nuevo contenido aporta valor incremental significativo sobre el existente.
Responde SOLO con JSON: {{"incremental_value": 0.0-1.0, "new_points": ["punto1", "punto2"], "verdict": "high/medium/low"}}

Contenido existente:
{existing_content[:1500]}

Nuevo contenido:
{new_content[:1500]}"""

        try:
            result = self.ai_client.analyze(
                prompt,
                analysis_type="custom",
                custom_prompt="Eres un detector de valor incremental. Analiza cuánto contenido nuevo aporta el texto nuevo vs el existente."
            )

            if result.success and result.metadata:
                value = float(result.metadata.get('incremental_value', 0.5))
                new_points = result.metadata.get('new_points', [])
                return self._create_result(value, new_points)

        except Exception as e:
            logger.warning(f"IncrementalValue: Error IA: {e}")

        return self._analyze_local(new_content, existing_content)

    def _analyze_local(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """Análisis usando heurísticas locales."""
        new_lines = self._extract_unique_lines(new_content, existing_content)
        total_new_lines = len([l for l in new_content.split('\n') if l.strip()])
        ratio = len(new_lines) / total_new_lines if total_new_lines > 0 else 0

        value = min(ratio * 1.5, 1.0)

        return self._create_result(value, new_lines[:5])

    def _extract_unique_lines(self, new: str, existing: str) -> List[str]:
        """Extrae líneas únicas del nuevo contenido."""
        existing_set = set(existing.lower().split('\n'))
        return [line for line in new.split('\n') if line.strip() and line.lower().strip() not in existing_set]

    def _create_result(self, value: float, new_points: List[str]) -> ValueAnalysisResult:
        """Crea resultado según valor incremental."""
        if value >= 0.7:
            return ValueAnalysisResult(
                decision=ValueDecision.KEEP_BOTH,
                confidence=0.90,
                similarity_score=1.0 - value,
                incremental_value=value,
                message="Alto valor incremental - mantener ambos",
                details={'new_points': new_points, 'value_score': value},
                reasoning=f"Valor incremental: {value:.0%}"
            )
        elif value >= 0.4:
            return ValueAnalysisResult(
                decision=ValueDecision.FUSE,
                confidence=0.75,
                similarity_score=1.0 - value,
                incremental_value=value,
                message="Valor moderado - fusionar contenido",
                details={'new_points': new_points, 'value_score': value},
                reasoning=f"Valor incremental: {value:.0%}"
            )
        else:
            return ValueAnalysisResult(
                decision=ValueDecision.OVERWRITE,
                confidence=0.85,
                similarity_score=1.0 - value,
                incremental_value=value,
                message="Bajo valor incremental - sobrescribir",
                details={'new_points': new_points, 'value_score': value},
                reasoning=f"Solo {value:.0%} contenido nuevo"
            )


def create_incremental_value_detector() -> IncrementalValueDetector:
    """Factory function."""
    return IncrementalValueDetector()


__all__ = ['IncrementalValueDetector', 'create_incremental_value_detector']
__module_id__ = 12