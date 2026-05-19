"""
Obsolescence Predictor - Módulo 14
=================================
Predictor de obsolescencia de contenido.
Analiza fechas y contexto para predecir si contenido está desactualizado.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from . import ValueDecision, ValueAnalysisResult, _load_ai_client

logger = logging.getLogger(__name__)


class ObsolescencePredictor:
    """
    Predictor de obsolescencia de contenido.
    Identifica contenido que puede estar desactualizado.
    """

    def __init__(self):
        self.ai_client = _load_ai_client()
        self.obsolescence_threshold_days = 365

    def predict(
        self,
        content: str,
        content_date: Optional[str] = None,
        current_date: Optional[str] = None
    ) -> ValueAnalysisResult:
        """
        Predice obsolescencia del contenido.

        Args:
            content: Contenido a analizar
            content_date: Fecha del contenido (ISO format)
            current_date: Fecha actual (ISO format)

        Returns:
            ValueAnalysisResult con predicción de obsolescencia
        """
        age_days = self._calculate_age(content_date, current_date)

        if self.ai_client and self.ai_client.is_available():
            return self._predict_with_ai(content, age_days)

        return self._predict_local(content, age_days)

    def _calculate_age(
        self,
        content_date: Optional[str],
        current_date: Optional[str]
    ) -> int:
        """Calcula edad del contenido en días."""
        if current_date:
            current = datetime.fromisoformat(current_date.replace('Z', '+00:00'))
        else:
            current = datetime.now()

        if content_date:
            try:
                content_dt = datetime.fromisoformat(content_date.replace('Z', '+00:00'))
                return (current - content_dt).days
            except:
                pass

        return 0

    def _predict_with_ai(
        self,
        content: str,
        age_days: int
    ) -> ValueAnalysisResult:
        """Predicción usando Ollama."""
        prompt = f"""Analiza si este contenido está obsoleto o desactualizado.
Responde SOLO con JSON: {{"obsolete": true/false, "confidence": 0-1, "reasons": ["razón1", "razón2"], "update_urgency": "high/medium/low"}}

Contenido:
{content[:2000]}

Edad aproximada: {age_days} días"""

        try:
            result = self.ai_client.analyze(
                prompt,
                analysis_type="custom",
                custom_prompt="Eres un predictor de obsolescencia. Determina si el contenido está desactualizado."
            )

            if result.success and result.metadata:
                is_obsolete = result.metadata.get('obsolete', False)
                confidence = result.metadata.get('confidence', 0.7)
                urgency = result.metadata.get('update_urgency', 'low')
                reasons = result.metadata.get('reasons', [])

                return self._create_result(is_obsolete, confidence, reasons, urgency, age_days)

        except Exception as e:
            logger.warning(f"ObsolescencePredictor: Error IA: {e}")

        return self._predict_local(content, age_days)

    def _predict_local(
        self,
        content: str,
        age_days: int
    ) -> ValueAnalysisResult:
        """Predicción usando heurísticas locales."""
        is_obsolete = False
        reasons = []

        if age_days > self.obsolescence_threshold_days:
            is_obsolete = True
            reasons.append(f"Contenido tiene más de {age_days} días")

        outdated_keywords = [
            '2020', '2021', '2022', '2023',
            'año pasado', 'recientemente',
            'antiguo', 'obsoleto', 'deprecated'
        ]

        content_lower = content.lower()
        for keyword in outdated_keywords:
            if keyword in content_lower:
                reasons.append(f"Contiene indicador de fecha: {keyword}")
                is_obsolete = True
                break

        return self._create_result(
            is_obsolete,
            0.8 if is_obsolete else 0.6,
            reasons,
            'high' if is_obsolete else 'low',
            age_days
        )

    def _create_result(
        self,
        is_obsolete: bool,
        confidence: float,
        reasons: List[str],
        urgency: str,
        age_days: int
    ) -> ValueAnalysisResult:
        """Crea resultado de predicción."""
        if is_obsolete:
            return ValueAnalysisResult(
                decision=ValueDecision.REVIEW,
                confidence=confidence,
                similarity_score=0.5,
                incremental_value=0.5,
                message="Contenido puede estar obsoleto",
                details={
                    'obsolete': True,
                    'age_days': age_days,
                    'reasons': reasons,
                    'urgency': urgency,
                    'action': 'update_or_archive'
                },
                reasoning=f"Obsolescencia detectada: {'; '.join(reasons[:2])}"
            )
        else:
            return ValueAnalysisResult(
                decision=ValueDecision.KEEP_BOTH,
                confidence=confidence,
                similarity_score=0.5,
                incremental_value=1.0,
                message="Contenido parece actualizado",
                details={
                    'obsolete': False,
                    'age_days': age_days,
                    'reasons': reasons,
                    'urgency': urgency,
                    'action': 'proceed'
                },
                reasoning=f"Contenido vigente ( {age_days} días)"
            )


def create_obsolescence_predictor() -> ObsolescencePredictor:
    """Factory function."""
    return ObsolescencePredictor()


__all__ = ['ObsolescencePredictor', 'create_obsolescence_predictor']
__module_id__ = 14