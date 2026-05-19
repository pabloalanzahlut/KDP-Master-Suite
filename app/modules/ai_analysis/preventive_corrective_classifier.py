"""
Módulo 85: Preventive Corrective Classifier
==========================================
Determina si el contenido es preventivo (evitar problemas) o correctivo (solucionar problemas).
Usa Ollama cuando está disponible, fallback local.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class PreventiveCorrectiveResult:
    primary_type: str
    preventive_score: float
    corrective_score: float
    summary: str
    is_ai_generated: bool = False


class PreventiveCorrectiveClassifier:
    PREVENTIVE_KEYWORDS = ['prevenir', 'prevent', 'evitar', 'avoid', 'antes', 'before', 'proactivo', 'proactive', 'precaución', 'precaution', 'mantener', 'mantain']
    CORRECTIVE_KEYWORDS = ['solucionar', 'solve', 'corregir', 'fix', 'resolver', 'resolve', 'arreglar', 'repair', 'after', 'después', 'problema', 'issue', 'error']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> PreventiveCorrectiveResult:
        self._classification_count += 1
        text_lower = text.lower()
        
        preventive_count = sum(1 for kw in self.PREVENTIVE_KEYWORDS if kw in text_lower)
        corrective_count = sum(1 for kw in self.CORRECTIVE_KEYWORDS if kw in text_lower)
        
        preventive_score = min(preventive_count / 4, 1.0)
        corrective_score = min(corrective_count / 4, 1.0)
        
        if preventive_score > corrective_score:
            primary = 'preventivo'
        elif corrective_score > preventive_score:
            primary = 'correctivo'
        else:
            primary = 'mixto'
        
        return PreventiveCorrectiveResult(
            primary_type=primary,
            preventive_score=preventive_score,
            corrective_score=corrective_score,
            summary=f"Tipo: {primary}. Preventivo: {int(preventive_score*100)}%, Correctivo: {int(corrective_score*100)}%",
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> PreventiveCorrectiveResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)
        prompt = "Clasifica el contenido como preventivo (evitar problemas) o correctivo (solucionar problemas). Responde SOLO con JSON: {\"primary_type\": \"preventivo/correctivo/mixto\", \"preventive_score\": 0.0-1.0, \"corrective_score\": 0.0-1.0}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return PreventiveCorrectiveResult(data.get('primary_type','mixto'), data.get('preventive_score',0.5), data.get('corrective_score',0.5), f"Tipo: {data.get('primary_type','mixto')}", True)
        except: pass
        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {"total_classifications": self._classification_count, "model": "PreventiveCorrectiveClassifier v1.0"}


def create_preventive_corrective_classifier(ai_client=None) -> PreventiveCorrectiveClassifier:
    return PreventiveCorrectiveClassifier(ai_client=ai_client)


def get_preventive_corrective_classifier():
    return create_preventive_corrective_classifier()