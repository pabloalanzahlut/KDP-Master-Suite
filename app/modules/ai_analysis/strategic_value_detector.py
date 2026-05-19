"""
Módulo 48: Strategic Value Detector
==================================
Detecta y puntúa el valor estratégico del contenido para el nicho KDP.
Usa Ollama para análisis cuando está disponible, con fallback local por análisis de palabras clave.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from collections import Counter

logger = logging.getLogger(__name__)


@dataclass
class StrategicValueResult:
    score: float
    value_level: str
    key_factors: List[str]
    relevance_indicators: List[str]
    recommendations: List[str]
    is_ai_generated: bool = False


class StrategicValueDetector:
    HIGH_VALUE_KEYWORDS = {
        'estrategia': 3, 'estrategico': 3, 'marketing': 2, 'ventas': 2,
        'business': 2, 'negocio': 2, 'inversion': 2, 'roi': 3, 'profit': 2,
        'revenue': 2, 'income': 2, 'escalabilidad': 3, 'automatizacion': 2,
        'sistema': 2, 'proceso': 1, 'metodo': 2, 'framework': 3, 'modelo': 2,
        ' KPI': 3, 'metricas': 2, 'analytics': 2, 'data': 2, 'analisis': 2,
        'conversion': 2, 'funnel': 2, 'embudo': 2, 'funnel': 2, 'landing': 2,
        'seo': 2, 'keyword': 2, 'ranking': 2, 'tráfico': 2, 'traffic': 2,
        'amazon': 1, 'kdp': 2, 'kindle': 2, 'ebook': 1, 'publishing': 2,
        'author': 1, 'escritor': 1, 'writer': 1, 'book': 1, 'libro': 1,
        'copywriting': 3, 'copy': 2, 'creativo': 1, 'brand': 2, 'marca': 2,
        'posicionamiento': 3, 'lead': 2, 'cliente': 1, 'audiencia': 2,
        'nicho': 2, 'audience': 2, 'target': 2, 'segmento': 2
    }

    MEDIUM_VALUE_KEYWORDS = {
        'tutorial': 1, 'guia': 1, 'how-to': 1, 'como': 1, 'tips': 1,
        'consejos': 1, 'trucos': 1, 'advice': 1, 'recomendacion': 1,
        'opinion': 1, 'review': 1, 'analisis': 1, 'comparativa': 1,
        'opinion': 1, 'perspectiva': 1, 'enfoque': 1, 'opinion': 1
    }

    LOW_VALUE_KEYWORDS = {
        'intro': 0, 'outro': 0, 'suscribete': 0, 'like': 0,
        'comentario': 0, 'gracias': 0, 'hola': 0, 'buenos': 0,
        'dias': 0, 'video': 0, 'canal': 0, 'youtube': 0
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str, title: str = "") -> StrategicValueResult:
        self._detection_count += 1

        text_lower = (title + " " + text).lower()
        words = re.findall(r'\b\w+\b', text_lower)

        word_counts = Counter(words)
        total_words = len(words)

        high_value_score = 0
        medium_value_score = 0
        key_factors = []
        relevance_indicators = []

        for keyword, weight in self.HIGH_VALUE_KEYWORDS.items():
            if keyword in word_counts:
                count = word_counts[keyword]
                score = min(count * weight / 5, 1.0)
                high_value_score += score
                key_factors.append(keyword)

        for keyword, weight in self.MEDIUM_VALUE_KEYWORDS.items():
            if keyword in word_counts:
                count = word_counts[keyword]
                score = min(count * weight / 10, 0.5)
                medium_value_score += score

        filler_words = sum(1 for w in words if w in self.LOW_VALUE_KEYWORDS)
        filler_ratio = filler_words / max(total_words, 1)

        base_score = high_value_score + (medium_value_score * 0.5)
        filler_penalty = filler_ratio * 2

        final_score = float(min(max((base_score - filler_penalty) * 10 / 3, 1.0), 10.0))

        if final_score >= 7:
            value_level = "alto"
            recommendations = ["Alta prioridad para KB", "Considerar para manual premium", "Ideal para curso avanzado"]
        elif final_score >= 4:
            value_level = "medio"
            recommendations = ["Valor medio - revisar contenido", "Potencial para contenido complementario", "Evaluar actualización"]
        else:
            value_level = "bajo"
            recommendations = ["Bajo valor estratégico", "Considerar descartar", "Verificar si hay contenido repetido"]

        if any(kw in text_lower for kw in ['estrategia', 'estratégico', 'framework', 'sistema', 'proceso']):
            relevance_indicators.append("Contiene contenido estratégico")

        if any(kw in text_lower for kw in ['kdp', 'kindle', 'amazon', 'ebook', 'publishing']):
            relevance_indicators.append("Relevante para KDP")

        if final_score >= 7:
            relevance_indicators.append(f"Score: {final_score:.1f}/10 - Alto valor")

        return StrategicValueResult(
            score=final_score,
            value_level=value_level,
            key_factors=key_factors[:5],
            relevance_indicators=relevance_indicators,
            recommendations=recommendations,
            is_ai_generated=False
        )

    def detect_with_ai(self, text: str, title: str = "") -> StrategicValueResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text, title)

        prompt = """Eres un detector de valor estratégico para contenido KDP.
Analiza el siguiente texto y determina su valor estratégico en escala 1-10.

Considera: relevancia para nicho KDP, potencial de monetización, aplicabilidad práctica,
y valor a largo plazo.

Responde SOLO con JSON: {"score": 1-10, "value_level": "alto/medio/bajo", "key_factors": ["...", "..."], "recommendations": ["...", "..."]}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return StrategicValueResult(
                    score=data.get('score', 5.0),
                    value_level=data.get('value_level', 'medio'),
                    key_factors=data.get('key_factors', [])[:5],
                    relevance_indicators=["AI Analysis"],
                    recommendations=data.get('recommendations', [])[:3],
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI value detection failed, using fallback: {e}")

        return self.detect(text, title)

    def get_statistics(self) -> Dict:
        return {
            "total_detections": self._detection_count,
            "model": "StrategicValueDetector v1.0"
        }


def create_strategic_value_detector(ai_client=None) -> StrategicValueDetector:
    return StrategicValueDetector(ai_client=ai_client)


_global_detector: Optional[StrategicValueDetector] = None


def get_strategic_value_detector() -> StrategicValueDetector:
    global _global_detector
    if _global_detector is None:
        _global_detector = create_strategic_value_detector()
    return _global_detector