"""
Módulo 96: Reading Difficulty Classifier
=========================================
Clasifica la dificultad de lectura del contenido.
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
class ReadingDifficultyResult:
    difficulty: str
    score: float
    indicators: List[str]
    summary: str
    is_ai_generated: bool = False


class ReadingDifficultyClassifier:
    EASY_INDICATORS = ['simple', 'fácil', 'easy', 'básico', 'basic', 'sencillo', 'clear', 'claro']
    MEDIUM_INDICATORS = ['intermedio', 'medium', 'moderate', 'moderado', 'profesional']
    HARD_INDICATORS = ['avanzado', 'advanced', 'complejo', 'complex', 'técnico', 'technical', 'experto', 'expert', 'profundo', 'deep']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> ReadingDifficultyResult:
        self._classification_count += 1
        text_lower = text.lower()
        
        easy_count = sum(1 for kw in self.EASY_INDICATORS if kw in text_lower)
        medium_count = sum(1 for kw in self.MEDIUM_INDICATORS if kw in text_lower)
        hard_count = sum(1 for kw in self.HARD_INDICATORS if kw in text_lower)
        
        indicators = []
        if easy_count > 0: indicators.append('fácil')
        if medium_count > 0: indicators.append('intermedio')
        if hard_count > 0: indicators.append('avanzado')
        
        avg_word_length = sum(len(w) for w in text.split()) / max(len(text.split()), 1)
        
        if hard_count > easy_count and hard_count > medium_count:
            difficulty = 'avanzado'
            score = min(0.7 + hard_count * 0.1, 1.0)
        elif medium_count > easy_count:
            difficulty = 'intermedio'
            score = min(0.4 + medium_count * 0.15, 0.7)
        else:
            difficulty = 'básico'
            score = min(0.3 + easy_count * 0.1, 0.5)
        
        return ReadingDifficultyResult(
            difficulty=difficulty,
            score=score,
            indicators=indicators,
            summary=f"Dificultad: {difficulty} ({int(score*100)}%). Indicadores: {', '.join(indicators) if indicators else 'Neutro'}",
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> ReadingDifficultyResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)
        prompt = "Clasifica la dificultad de lectura (básico/intermedio/avanzado). Responde SOLO con JSON: {\"difficulty\": \"básico/intermedio/avanzado\", \"score\": 0.0-1.0, \"indicators\": [...]}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return ReadingDifficultyResult(data.get('difficulty','básico'), data.get('score',0.5), data.get('indicators',[]), f"Dificultad: {data.get('difficulty','básico')}", True)
        except: pass
        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {"total_classifications": self._classification_count, "model": "ReadingDifficultyClassifier v1.0"}


def create_reading_difficulty_classifier(ai_client=None) -> ReadingDifficultyClassifier:
    return ReadingDifficultyClassifier(ai_client=ai_client)


def get_reading_difficulty_classifier():
    return create_reading_difficulty_classifier()