"""
Módulo 81: Implementation Value Classifier
==========================================
Evalúa la facilidad de implementación del contenido.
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
class ImplementationResult:
    difficulty_level: str
    implementation_score: float
    estimated_time: str
    required_resources: List[str]
    summary: str
    is_ai_generated: bool = False


class ImplementationValueClassifier:
    EASY_INDICATORS = ['fácil', 'easy', 'simple', 'sencillo', 'rápido', 'quick', 'minutes', 'minutos', '1-click', 'automático']
    MEDIUM_INDICATORS = ['moderado', 'moderate', 'media', 'horas', 'hours', 'configuración', 'setup']
    HARD_INDICATORS = ['complicado', 'complex', 'difícil', 'difficult', 'avanzado', 'advanced', 'días', 'days', 'semanas', 'weeks', 'requiere experiencia']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> ImplementationResult:
        self._classification_count += 1
        text_lower = text.lower()
        
        easy = sum(1 for i in self.EASY_INDICATORS if i in text_lower)
        medium = sum(1 for i in self.MEDIUM_INDICATORS if i in text_lower)
        hard = sum(1 for i in self.HARD_INDICATORS if i in text_lower)
        
        if easy > medium and easy > hard:
            level = 'fácil'
            score = 0.8
            time_est = 'minutos'
        elif hard > easy and hard > medium:
            level = 'difícil'
            score = 0.3
            time_est = 'días/semanas'
        else:
            level = 'medio'
            score = 0.5
            time_est = 'horas'
        
        resources = []
        if 'api' in text_lower: resources.append('API')
        if 'software' in text_lower: resources.append('Software')
        if 'cuenta' in text_lower: resources.append('Cuenta')
        
        return ImplementationResult(
            difficulty_level=level,
            implementation_score=score,
            estimated_time=time_est,
            required_resources=resources[:3],
            summary=f"Dificultad: {level}. Score: {int(score*100)}%. Tiempo estimado: {time_est}",
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> ImplementationResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)
        prompt = """Evalúa la facilidad de implementación del contenido.
Responde SOLO con JSON: {"difficulty_level": "fácil/medio/difícil", "implementation_score": 0.0-1.0, "estimated_time": "..."}"""
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return ImplementationResult(
                    difficulty_level=data.get('difficulty_level', 'medio'),
                    implementation_score=data.get('implementation_score', 0.5),
                    estimated_time=data.get('estimated_time', 'horas'),
                    required_resources=[],
                    summary=f"Dificultad: {data.get('difficulty_level','medio')}",
                    is_ai_generated=True
                )
        except: pass
        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {"total_classifications": self._classification_count, "model": "ImplementationValueClassifier v1.0"}


def create_implementation_value_classifier(ai_client=None) -> ImplementationValueClassifier:
    return ImplementationValueClassifier(ai_client=ai_client)


def get_implementation_value_classifier():
    return create_implementation_value_classifier()