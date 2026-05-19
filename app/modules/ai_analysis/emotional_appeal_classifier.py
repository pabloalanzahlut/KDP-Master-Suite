"""
Módulo 101: Emotional Appeal Classifier
========================================
Clasifica los apelados emocionales del contenido.
Usa Ollama cuando está disponible.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class EmotionalAppealResult:
    primary_appeal: str
    intensity: float
    emotions_detected: List[str]
    summary: str
    is_ai_generated: bool = False


class EmotionalAppealClassifier:
    EMOTION_KEYWORDS = {
        'urgency': ['urgente', 'urgent', 'ahora', 'now', 'inmediato', 'immediate', 'no esperes', "don't wait"],
        'fear': ['miedo', 'fear', 'peligro', 'danger', 'riesgo', 'risk', 'perder', 'lose', 'problema', 'problem'],
        'hope': ['esperanza', 'hope', 'sueño', 'dream', 'logro', 'achievement', 'éxito', 'success', 'mejorar', 'improve'],
        'trust': ['confianza', 'trust', 'seguro', 'sure', 'garantizado', 'guaranteed', 'confiable', 'reliable', 'certificado'],
        'excitement': ['increíble', 'incredible', 'asombroso', 'amazing', 'fantástico', 'fantastic', 'extraordinario', 'extraordinary', 'revolucionario']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> EmotionalAppealResult:
        self._classification_count += 1
        text_lower = text.lower()
        
        emotions = []
        for emotion, keywords in self.EMOTION_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                emotions.append(emotion)
        
        intensity = min(0.3 + len(emotions) * 0.2, 1.0)
        
        if not emotions:
            primary = 'neutral'
        elif len(emotions) == 1:
            primary = emotions[0]
        else:
            primary = emotions[0]
        
        return EmotionalAppealResult(
            primary_appeal=primary,
            intensity=intensity,
            emotions_detected=emotions,
            summary=f"Apelo: {primary} (intensidad: {int(intensity*100)}%). Emociones: {', '.join(emotions) if emotions else 'Ninguna'}",
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> EmotionalAppealResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)
        prompt = "Clasifica los apelados emocionales del contenido (urgency/fear/hope/trust/excitement). Responde SOLO con JSON: {\"primary_appeal\": \"...\", \"intensity\": 0.0-1.0, \"emotions_detected\": [...]}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return EmotionalAppealResult(data.get('primary_appeal','neutral'), data.get('intensity',0.5), data.get('emotions_detected',[]), f"Apelo: {data.get('primary_appeal','neutral')}", True)
        except: pass
        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {"total_classifications": self._classification_count, "model": "EmotionalAppealClassifier v1.0"}


def create_emotional_appeal_classifier(ai_client=None) -> EmotionalAppealClassifier:
    return EmotionalAppealClassifier(ai_client=ai_client)


def get_emotional_appeal_classifier():
    return create_emotional_appeal_classifier()