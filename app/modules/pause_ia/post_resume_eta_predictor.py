"""
Pause IA - Post-Resume ETA Predictor
====================================
Módulo PA17: IA recalcula ETA dinámicamente al reanudar considerando contexto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ETAPrediction:
    new_eta_minutes: float
    confidence: float
    factors: List[str]
    adjustment_reason: str


class PostResumeETAPredictor:
    """Predictor de ETA post-reanudación."""

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._baseline_eta = 0

    def set_baseline(self, eta_minutes: float):
        self._baseline_eta = eta_minutes

    def predict(self, resume_context: Dict) -> ETAPrediction:
        if self.ai_client and self.ai_client.is_available():
            return self._predict_with_ai(resume_context)
        return self._predict_fallback(resume_context)

    def _predict_with_ai(self, context: Dict) -> ETAPrediction:
        prompt = f"""Calcula nuevo ETA post-reanudación:

Baseline: {self._baseline_eta} min
Contexto: {context}

Responde SOLO con JSON:
{{"eta_min": X.X, "confidence": X.X, "factors": ["...", "..."], "reason": "..."}}"""

        try:
            result = self.ai_client.analyze(prompt, "eta_predictor")
            if result.success:
                data = result.metadata
                return ETAPrediction(
                    new_eta_minutes=data.get('eta_min', self._baseline_eta),
                    confidence=data.get('confidence', 0.5),
                    factors=data.get('factors', []),
                    adjustment_reason=data.get('reason', '')
                )
        except Exception as e:
            logger.warning(f"IA prediction failed: {e}")

        return self._predict_fallback(context)

    def _predict_fallback(self, context: Dict) -> ETAPrediction:
        pause_duration = context.get('pause_duration_minutes', 0)
        new_eta = self._baseline_eta + pause_duration * 0.1  # Añadir 10% del tiempo de pausa

        return ETAPrediction(
            new_eta_minutes=new_eta,
            confidence=0.7,
            factors=["Tiempo de pausa", "Re-conexión"],
            adjustment_reason=f"Ajustado por pausa de {pause_duration} min"
        )


def get_post_resume_eta_predictor(ai_client=None) -> PostResumeETAPredictor:
    return PostResumeETAPredictor(ai_client)