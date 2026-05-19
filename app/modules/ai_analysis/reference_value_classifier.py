"""
Módulo 89: Reference Value Classifier
===================================
Evalúa el potencial del contenido como referencia futura.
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
class ReferenceValueResult:
    reference_score: float
    is_high_value: bool
    use_cases: List[str]
    summary: str
    is_ai_generated: bool = False


class ReferenceValueClassifier:
    HIGH_VALUE_KEYWORDS = ['referencia', 'reference', 'manual', 'guide', 'guía', 'documentación', 'documentation', 'completo', 'complete', 'actualizado', 'updated', ' evergreen', 'permanente']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> ReferenceValueResult:
        self._classification_count += 1
        text_lower = text.lower()
        
        value_count = sum(1 for kw in self.HIGH_VALUE_KEYWORDS if kw in text_lower)
        
        reference_score = min(0.3 + (value_count * 0.15), 1.0)
        
        use_cases = []
        if 'manual' in text_lower or 'guía' in text_lower: use_cases.append('Manual de referencia')
        if 'tutorial' in text_lower: use_cases.append('Tutorial recurrent')
        if 'actualizado' in text_lower: use_cases.append('Contenido vivo')
        
        return ReferenceValueResult(
            reference_score=reference_score,
            is_high_value=reference_score >= 0.6,
            use_cases=use_cases[:3],
            summary=f"Valor de referencia: {int(reference_score*100)}%. Usos: {', '.join(use_cases) if use_cases else 'General'}",
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> ReferenceValueResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)
        prompt = "Evalúa el potencial del contenido como referencia futura. Responde SOLO con JSON: {\"reference_score\": 0.0-1.0, \"is_high_value\": true/false, \"use_cases\": [...]}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return ReferenceValueResult(data.get('reference_score',0.5), data.get('is_high_value',True), data.get('use_cases',[]), f"Valor: {int(data.get('reference_score',0.5)*100)}%", True)
        except: pass
        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {"total_classifications": self._classification_count, "model": "ReferenceValueClassifier v1.0"}


def create_reference_value_classifier(ai_client=None) -> ReferenceValueClassifier:
    return ReferenceValueClassifier(ai_client=ai_client)


def get_reference_value_classifier():
    return create_reference_value_classifier()