"""
Módulo 77: Strategic Tactical Classifier
=========================================
Determina si el contenido es estratégico (conceptos) o táctico (acciones concretas).
Usa Ollama cuando está disponible, con fallback local.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class StrategicTacticalResult:
    strategic_score: float
    tactical_score: float
    primary_type: str
    balance: str
    summary: str
    is_ai_generated: bool = False


class StrategicTacticalClassifier:
    STRATEGIC_KEYWORDS = ['estrategia', 'estrategico', 'plan', 'visión', 'vision', 'objetivo', 'meta', 'filosofía', 'concepto', 'principio', 'framework', 'metodología', 'modelo', 'proceso']
    TACTICAL_KEYWORDS = ['hacer', 'crear', 'configurar', '步骤', 'step', 'action', 'implementar', 'ejecutar', 'click', 'botón', 'button', 'config', 'setup', 'optimizar']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> StrategicTacticalResult:
        self._classification_count += 1
        text_lower = text.lower()
        
        strategic_count = sum(1 for kw in self.STRATEGIC_KEYWORDS if kw in text_lower)
        tactical_count = sum(1 for kw in self.TACTICAL_KEYWORDS if kw in text_lower)
        
        strategic_score = min(strategic_count / 5, 1.0)
        tactical_score = min(tactical_count / 5, 1.0)
        
        if strategic_score > tactical_score:
            primary_type = 'estratégico'
            balance = f'{int(strategic_score*100)}% estratégico / {int(tactical_score*100)}% táctico'
        elif tactical_score > strategic_score:
            primary_type = 'táctico'
            balance = f'{int(tactical_score*100)}% táctico / {int(strategic_score*100)}% estratégico'
        else:
            primary_type = 'mixto'
            balance = '50% / 50%'
        
        return StrategicTacticalResult(
            strategic_score=strategic_score,
            tactical_score=tactical_score,
            primary_type=primary_type,
            balance=balance,
            summary=f"Tipo: {primary_type}. {balance}",
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> StrategicTacticalResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)
        prompt = """Clasifica el contenido como estratégico (conceptos/planes) o táctico (acciones/concretos).
Responde SOLO con JSON: {"strategic_score": 0.0-1.0, "tactical_score": 0.0-1.0, "primary_type": "estratégico/táctico/mixto"}"""
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return StrategicTacticalResult(
                    strategic_score=data.get('strategic_score', 0.5),
                    tactical_score=data.get('tactical_score', 0.5),
                    primary_type=data.get('primary_type', 'mixto'),
                    balance="Según IA",
                    summary=f"Tipo: {data.get('primary_type', 'mixto')}",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI classification failed: {e}")
        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {"total_classifications": self._classification_count, "model": "StrategicTacticalClassifier v1.0"}


def create_strategic_tactical_classifier(ai_client=None) -> StrategicTacticalClassifier:
    return StrategicTacticalClassifier(ai_client=ai_client)


def get_strategic_tactical_classifier():
    return create_strategic_tactical_classifier()