"""
Módulo 56: Sentiment Classifier
=============================
Clasifica el sentimiento del contenido: Positivo, Negativo, Neutral o Alarmista.
Usa Ollama cuando está disponible, con fallback local por análisis de patrones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SentimentResult:
    sentiment: str
    confidence: float
    intensity: float
    key_indicators: List[str]
    warnings: List[str]
    is_ai_generated: bool = False


class SentimentClassifier:
    POSITIVE_PATTERNS = [
        r'\b(excelente|genial|increíble|maravilloso|fantástico|perfecto|ideal)\b',
        r'\b(mejor|óptimo|óptimo|superior|excepcional)\b',
        r'\b(éxito|logro|resultado positivo|ganancia|beneficio)\b',
        r'\b(recomiendo|sugiero|aconsejo|apruebo)\b',
        r'\b(fácil|sencillo|simple|rápido|práctico)\b',
        r'\b(gracias|agradecido|appreciado)\b'
    ]

    NEGATIVE_PATTERNS = [
        r'\b(malo|terrible|horrible|pésimo|desastroso|inaceptable)\b',
        r'\b(peor|inferior|defectuoso|incorrecto)\b',
        r'\b(fallo|fracaso|error|pérdida|perdida|problema)\b',
        r'\b(advertencia|alerta|precaución|cuidado|atención)\b',
        r'\b(difícil|complicado|complejo|frustrante)\b',
        r'\b(evitar|desconfía|desconfiar|desconfía)\b'
    ]

    ALARMIST_PATTERNS = [
        r'\b(urgente|critical|CRÍTICO|inmediato|inmediata)\b',
        r'\b(atención|alerta|warning|peligro)\b',
        r'\b(nunca|jamás|absolutamente)\b',
        r'\b(millones|miles|cantidades masivas)\b',
        r'\b(garantizado|100%|sin riesgo|zero risk)\b',
        r'\b(espérate|wait|mira esto|esto va a cambiar)\b',
        r'\b(secreto|oculto|invisible|unknown)\b'
    ]

    NEUTRAL_INDICATORS = [
        'información', 'datos', 'hechos', 'investigación', 'análisis',
        'explicar', 'describir', 'detallar', 'documentar',
        'tutorial', 'guía', 'instrucción', 'cómo', 'paso a paso'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> SentimentResult:
        self._classification_count += 1

        text_lower = text.lower()

        positive_score = 0
        negative_score = 0
        alarmist_score = 0

        for pattern in self.POSITIVE_PATTERNS:
            matches = re.findall(pattern, text_lower)
            positive_score += len(matches)

        for pattern in self.NEGATIVE_PATTERNS:
            matches = re.findall(pattern, text_lower)
            negative_score += len(matches)

        for pattern in self.ALARMIST_PATTERNS:
            matches = re.findall(pattern, text_lower)
            alarmist_score += len(matches)

        key_indicators = []
        warnings = []

        if positive_score > negative_score and positive_score > alarmist_score:
            sentiment = 'positivo'
            confidence = min(positive_score / 5, 1.0)
            intensity = positive_score / 10
        elif alarmist_score > 0 and alarmist_score >= negative_score:
            sentiment = 'alarmista'
            confidence = min(alarmist_score / 3, 1.0)
            intensity = alarmist_score / 8
            warnings.append("Contenido con tono alarmista detectado")
        elif negative_score > 0:
            sentiment = 'negativo'
            confidence = min(negative_score / 4, 1.0)
            intensity = negative_score / 8
            warnings.append("Contenido con tono negativo detectado")
        else:
            sentiment = 'neutral'
            confidence = 0.5
            intensity = 0.1
            key_indicators.append("Contenido informativo/educativo")

        if positive_score > 0:
            key_indicators.append(f"{positive_score} indicadores positivos")
        if negative_score > 0:
            key_indicators.append(f"{negative_score} indicadores negativos")
        if alarmist_score > 0:
            key_indicators.append(f"{alarmist_score} indicadores alarmistas")

        return SentimentResult(
            sentiment=sentiment,
            confidence=confidence,
            intensity=intensity,
            key_indicators=key_indicators[:5],
            warnings=warnings,
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> SentimentResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)

        prompt = """Eres un clasificador de sentimiento. Analiza el siguiente texto y determina:
- sentimiento: positivo, negativo, neutral o alarmista
- confidence: 0.0-1.0
- intensity: 0.0-1.0
- warnings: cualquier alerta relevante

Responde SOLO con JSON: {"sentiment": "...", "confidence": 0.0-1.0, "intensity": 0.0-1.0, "warnings": ["..."]}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                return SentimentResult(
                    sentiment=data.get('sentiment', 'neutral'),
                    confidence=data.get('confidence', 0.5),
                    intensity=data.get('intensity', 0.1),
                    key_indicators=["AI Analysis"],
                    warnings=data.get('warnings', []),
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI sentiment classification failed, using fallback: {e}")

        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {
            "total_classifications": self._classification_count,
            "model": "SentimentClassifier v1.0"
        }


def create_sentiment_classifier(ai_client=None) -> SentimentClassifier:
    return SentimentClassifier(ai_client=ai_client)


_global_classifier: Optional[SentimentClassifier] = None


def get_sentiment_classifier() -> SentimentClassifier:
    global _global_classifier
    if _global_classifier is None:
        _global_classifier = create_sentiment_classifier()
    return _global_classifier