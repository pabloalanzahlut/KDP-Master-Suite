"""
Módulo 67: Target Audience Classifier
======================================
Determina la audiencia objetivo del contenido: principiantes, intermedios, expertos, etc.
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
class AudienceResult:
    primary_audience: str
    secondary_audiences: List[str]
    confidence: float
    characteristics: List[str]
    recommendations: List[str]
    is_ai_generated: bool = False


class TargetAudienceClassifier:
    AUDIENCE_PATTERNS = {
        'principiante': [
            r'principiante', r'beginner', r'novato', r'newbie', r'desde\s+cero',
            r'para\s+quien\s+empieza', r'primera\s+vez', r'sin\s+experiencia',
            r'tutorial\s+básico', r'guía\s+inicial', r'introducción\s+a'
        ],
        'intermedio': [
            r'intermedio', r'intermediate', r'nivel\s+medio', r'con\s+experiencia',
            r'ya\s+sabes', r'conoces\s+lo\s+básico', r'mejorar\s+tus',
            r'optimizar', r'profundizar'
        ],
        'avanzado': [
            r'avanzado', r'advanced', r'experto', r'expert', r'maestro', r'master',
            r'profesional', r'sistema\s+avanzado', r'estrategia\s+compleja',
            r'automatización', r'api', r'backend', r'experimento'
        ],
        'emprendedor': [
            'emprendedor', 'entrepreneur', 'business', 'startup', 'negocio',
            r'empresa', r'pyme', r'freelance', r'autónomo', r'autonomo'
        ],
        'autor': [
            r'autor', r'writer', r'escritor', r'author', r'novelista', r'creador',
            r'publicar', r'publicación', r'libro', r'ebook', r'publicar\s+libro'
        ],
        'marketer': [
            r'marketer', r'marketing', r'publicista', r'digital\s+marketing',
            r'ads', r'publicidad', r'promoción'
        ]
    }

    CHARACTERISTICS = {
        'visual_learner': ['video', 'imagen', 'gráfico', 'visual', 'demo'],
        'hands_on': ['práctico', 'práctico', 'ejercicio', 'práctica', 'hands-on'],
        'theoretical': ['teoría', 'teoria', 'concepto', 'principio', 'fundamento'],
        'researcher': ['investigación', 'estudio', 'datos', 'research', 'análisis']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> AudienceResult:
        self._classification_count += 1

        text_lower = text.lower()
        scores = {}

        for audience, patterns in self.AUDIENCE_PATTERNS.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    score += 1
            if score > 0:
                scores[audience] = score

        if not scores:
            return AudienceResult(
                primary_audience='general',
                secondary_audiences=[],
                confidence=0.3,
                characteristics=['audiencia no identificada'],
                recommendations=['Considerar contenido general'],
                is_ai_generated=False
            )

        primary = max(scores, key=scores.get)
        confidence = min(scores[primary] / 5, 1.0)

        secondary = [a for a, s in sorted(scores.items(), key=lambda x: x[1], reverse=True) if a != primary][:2]

        characteristics = []
        for char, keywords in self.CHARACTERISTICS.items():
            if any(kw in text_lower for kw in keywords):
                characteristics.append(char)

        recommendations = []
        if primary == 'principiante':
            recommendations.append('Contenido ideal para nuevos usuarios')
        elif primary == 'avanzado':
            recommendations.append('Requiere conocimientos previos')
        elif primary == 'emprendedor':
            recommendations.append('Enfocado en desarrollo de negocio')

        return AudienceResult(
            primary_audience=primary,
            secondary_audiences=secondary,
            confidence=confidence,
            characteristics=characteristics[:3],
            recommendations=recommendations,
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> AudienceResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)

        prompt = """Eres un clasificador de audiencia objetivo. Determina quién es el público
principal y secundario del siguiente contenido.

Responde SOLO con JSON: {"primary_audience": "...", "secondary_audiences": [...], "confidence": 0.0-1.0, "characteristics": [...]}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                return AudienceResult(
                    primary_audience=data.get('primary_audience', 'general'),
                    secondary_audiences=data.get('secondary_audiences', [])[:2],
                    confidence=data.get('confidence', 0.5),
                    characteristics=data.get('characteristics', [])[:3],
                    recommendations=[],
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI audience classification failed: {e}")

        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {
            "total_classifications": self._classification_count,
            "model": "TargetAudienceClassifier v1.0"
        }


def create_target_audience_classifier(ai_client=None) -> TargetAudienceClassifier:
    return TargetAudienceClassifier(ai_client=ai_client)


_global_classifier: Optional[TargetAudienceClassifier] = None


def get_target_audience_classifier() -> TargetAudienceClassifier:
    global _global_classifier
    if _global_classifier is None:
        _global_classifier = create_target_audience_classifier()
    return _global_classifier