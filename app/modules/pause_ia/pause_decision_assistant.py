"""
Pause IA - Pause Decision Assistant
===================================
Módulo PA20: IA responde en lenguaje natural "¿Debo pausar ahora?" 
con justificación técnica.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class DecisionResponse:
    should_pause: bool
    natural_response: str
    technical_reasons: List[str]
    confidence: float


class PauseDecisionAssistant:
    """Asistente de decisión de pausa."""

    def __init__(self, ai_client=None):
        self.ai_client = ai_client

    def answer(self, question: str, context: Dict) -> DecisionResponse:
        if self.ai_client and self.ai_client.is_available():
            return self._answer_with_ai(question, context)
        return self._answer_fallback(question, context)

    def _answer_with_ai(self, question: str, context: Dict) -> DecisionResponse:
        prompt = f"""Responde la pregunta con justificación técnica:

Pregunta: {question}
Contexto: {context}

Responde SOLO en español con JSON:
{{"should_pause": true/false, "respuesta": "...", "razones": ["...", "..."], "confidence": X.X}}"""

        try:
            result = self.ai_client.analyze(prompt, "decision_assistant")
            if result.success:
                data = result.metadata
                return DecisionResponse(
                    should_pause=data.get('should_pause', False),
                    natural_response=data.get('respuesta', ''),
                    technical_reasons=data.get('razones', []),
                    confidence=data.get('confidence', 0.5)
                )
        except Exception as e:
            logger.warning(f"IA answer failed: {e}")

        return self._answer_fallback(question, context)

    def _answer_fallback(self, question: str, context: Dict) -> DecisionResponse:
        cpu = context.get('cpu_percent', 0)
        ram = context.get('ram_percent', 0)
        buffer = context.get('buffer_percent', 0)

        if cpu > 80 or ram > 85:
            return DecisionResponse(
                should_pause=True,
                natural_response="Sí, te recomiendo pausar. Los recursos del sistema están muy ocupados (CPU/RAM altos).",
                technical_reasons=[f"CPU: {cpu}%", f"RAM: {ram}%"],
                confidence=0.85
            )

        if buffer > 90:
            return DecisionResponse(
                should_pause=True,
                natural_response="El buffer está casi lleno, es buen momento para pausar.",
                technical_reasons=["Buffer: 90%+"],
                confidence=0.8
            )

        return DecisionResponse(
            should_pause=False,
            natural_response="No es necesario pausar ahora. El sistema está en buen estado.",
            technical_reasons=[f"CPU: {cpu}%", f"RAM: {ram}%"],
            confidence=0.7
        )


def get_pause_decision_assistant(ai_client=None) -> PauseDecisionAssistant:
    return PauseDecisionAssistant(ai_client)