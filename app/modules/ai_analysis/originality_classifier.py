"""
Módulo 73: Originality Classifier
=================================
Evalúa si el contenido es original o derivado/repetido.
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
class OriginalityResult:
    originality_score: float
    is_original: bool
    originality_type: str
    common_elements: List[str]
    unique_elements: List[str]
    summary: str
    is_ai_generated: bool = False


class OriginalityClassifier:
    DERIVED_PATTERNS = [
        r'(?:todo\s+el\s+mundo|everyone)\s+sabe',
        r'(?: básica|basic)\s+de\s+siempre',
        r'(?: como\s+siempre|like\s+usual)',
        r'(?:se\s+sabe|is\s+known)\s+desde',
        r'(?:copiado|copied|plagiado|plagiarized)',
        r'(?:resumen|summary|recap|recap)',
        r'(?:otro|another)\s+(?:video|artículo|article)',
        r'(?: mismo|same)\s+(?:contenido|content|información|info)'
    ]

    ORIGINAL_INDICATORS = [
        'único', 'unico', 'exclusive', 'original', 'propio', 'personal',
        'descubrimiento', 'discovery', 'investigación', 'research',
        'experimento', 'experiment', 'resultados', 'results',
        'primera', 'first', 'nuevo', 'new', 'novedoso'
    ]

    COMMON_TOPICS = [
        'keyword', 'keywords', 'marketing', 'seo', 'amazon', 'kdp',
        'cover', 'portada', 'price', 'precio', 'reviews', 'reseñas',
        'promoción', 'promocion', 'ads', 'publicidad'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> OriginalityResult:
        self._classification_count += 1

        text_lower = text.lower()

        derived_count = 0
        for pattern in self.DERIVED_PATTERNS:
            if re.search(pattern, text_lower):
                derived_count += 1

        original_count = sum(1 for ind in self.ORIGINAL_INDICATORS if ind in text_lower)

        common_elements = []
        for topic in self.COMMON_TOPICS:
            if topic in text_lower:
                common_elements.append(topic)

        unique_elements = []
        words = set(re.findall(r'\b\w{6,}\b', text_lower))
        for word in list(words)[:10]:
            if word not in self.COMMON_TOPICS and word not in ['keywords', 'marketing', 'amazon', 'youtube']:
                if text_lower.count(word) <= 2:
                    unique_elements.append(word)

        derived_score = derived_count * 15
        original_score = original_count * 10

        common_penalty = len(common_elements) * 2

        originality = max(min(100 - derived_score + original_score - common_penalty, 100), 0)

        is_original = originality >= 55

        if derived_count > 2:
            originality_type = 'derivado'
        elif original_count > 2:
            originality_type = 'original'
        else:
            originality_type = 'mezclado'

        summary = f"Originalidad: {originalidad}%. Tipo: {originality_type}. {len(common_elements)} elementos comunes."

        return OriginalityResult(
            originality_score=originalidad / 100,
            is_original=is_original,
            originality_type=originality_type,
            common_elements=common_elements[:5],
            unique_elements=unique_elements[:5],
            summary=summary,
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> OriginalityResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)

        prompt = """Eres un clasificador de originalidad. Evalúa si el siguiente contenido es
original o derivado/repetido.

Responde SOLO con JSON: {"originality_score": 0.0-1.0, "is_original": true/false, "originality_type": "original/derivado/mezclado", "common_elements": [...], "unique_elements": [...]}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                return OriginalityResult(
                    originality_score=data.get('originality_score', 0.5),
                    is_original=data.get('is_original', True),
                    originality_type=data.get('originality_type', 'mezclado'),
                    common_elements=data.get('common_elements', [])[:5],
                    unique_elements=data.get('unique_elements', [])[:5],
                    summary=f"Originalidad: {data.get('originality_score', 0.5)*100:.0f}% según IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI originality classification failed: {e}")

        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {
            "total_classifications": self._classification_count,
            "model": "OriginalityClassifier v1.0"
        }


def create_originality_classifier(ai_client=None) -> OriginalityClassifier:
    return OriginalityClassifier(ai_client=ai_client)


_global_classifier: Optional[OriginalityClassifier] = None


def get_originality_classifier() -> OriginalityClassifier:
    global _global_classifier
    if _global_classifier is None:
        _global_classifier = create_originality_classifier()
    return _global_classifier