"""
Pause IA - Predictive Pause
============================
Módulo PA11: IA detecta patrones de fallos y pausa preventivamente 
antes de errores críticos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class PredictivePauseDecision:
    should_pause_preemptively: bool
    risk_level: str
    failure_pattern: str
    reason: str
    confidence: float


class PredictivePause:
    """
    Pausa predictiva inteligente.
    Detecta patrones de fallos y pausa antes de errores críticos.
    """

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._error_history: List[Dict] = []

    def record_error(self, error_data: Dict):
        """Registra un error para análisis de patrones."""
        self._error_history.append({
            'type': error_data.get('type'),
            'timestamp': error_data.get('timestamp'),
            'severity': error_data.get('severity', 'medium')
        })
        # Mantener solo últimos 100 errores
        self._error_history = self._error_history[-100:]

    def predict_and_decide(self, current_stats: Dict) -> PredictivePauseDecision:
        """Predice fallos inminentes y decide si pausar."""
        if self.ai_client and self.ai_client.is_available():
            return self._predict_with_ai(current_stats)
        return self._predict_fallback(current_stats)

    def _predict_with_ai(self, stats: Dict) -> PredictivePauseDecision:
        prompt = f"""Analiza estos datos y determina si se debe pausar preventivamente:

Errores recientes: {len(self._error_history)} en historial
Stats actuales: {stats}

Responde SOLO con JSON:
{{"should_pause": true/false, "risk_level": "low/medium/high/critical", "pattern": "...", "reason": "...", "confidence": X.X}}"""

        try:
            result = self.ai_client.analyze(prompt, "predictive_pause")
            if result.success:
                data = result.metadata
                return PredictivePauseDecision(
                    should_pause_preemptively=data.get('should_pause', False),
                    risk_level=data.get('risk_level', 'low'),
                    failure_pattern=data.get('pattern', ''),
                    reason=data.get('reason', ''),
                    confidence=data.get('confidence', 0.5)
                )
        except Exception as e:
            logger.warning(f"IA prediction failed: {e}")

        return self._predict_fallback(stats)

    def _predict_fallback(self, stats: Dict) -> PredictivePauseDecision:
        recent_errors = sum(1 for e in self._error_history[-10:] if e.get('severity') == 'high')

        if recent_errors >= 3:
            return PredictivePauseDecision(
                should_pause_preemptively=True,
                risk_level="high",
                failure_pattern="multiples_errores_recientes",
                reason="Múltiples errores de alta severidad detectados",
                confidence=0.8
            )

        if stats.get('consecutive_failures', 0) >= 5:
            return PredictivePauseDecision(
                should_pause_preemptively=True,
                risk_level="critical",
                failure_pattern="fallos_consecutivos",
                reason="5+ fallos consecutivos, pausar antes de más errores",
                confidence=0.9
            )

        return PredictivePauseDecision(
            should_pause_preemptively=False,
            risk_level="low",
            failure_pattern="ninguno",
            reason="No se detectaron patrones de fallo",
            confidence=0.7
        )


def get_predictive_pause(ai_client=None) -> PredictivePause:
    return PredictivePause(ai_client)