"""
Módulo 104: Keyword Density Analyzer
====================================
Analiza la densidad de palabras clave en el contenido.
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
class KeywordDensityItem:
    keyword: str
    count: int
    density: float


@dataclass
class KeywordDensityResult:
    top_keywords: List[KeywordDensityItem]
    total_unique: int
    summary: str
    is_ai_generated: bool = False


class KeywordDensityAnalyzer:
    STOP_WORDS = {'el', 'la', 'los', 'las', 'de', 'del', 'en', 'y', 'a', 'que', 'es', 'son', 'los', 'las', 'un', 'una', 'por', 'con', 'para', 'the', 'a', 'an', 'of', 'in', 'to', 'is', 'are', 'and', 'or', 'but', 'be', 'been', 'being'}

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analysis_count = 0

    def analyze(self, text: str, top_n: int = 10) -> KeywordDensityResult:
        self._analysis_count += 1
        words = re.findall(r'\b[a-zA-Záéíóúüñ]+\b', text.lower())
        
        word_freq = {}
        for word in words:
            if word not in self.STOP_WORDS and len(word) > 2:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        total_words = len(words) if words else 1
        
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:top_n]
        
        top_keywords = [KeywordDensityItem(
            keyword=word,
            count=count,
            density=round(count / total_words * 100, 2)
        ) for word, count in sorted_words]
        
        return KeywordDensityResult(
            top_keywords=top_keywords,
            total_unique=len(word_freq),
            summary=f"Análisis: {len(word_freq)} palabras únicas. Top: {top_keywords[0].keyword if top_keywords else 'N/A'} ({top_keywords[0].density if top_keywords else 0}%)",
            is_ai_generated=False
        )

    def analyze_with_ai(self, text: str) -> KeywordDensityResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.analyze(text)
        prompt = "Analiza la densidad de palabras clave en el contenido (top 10). Responde SOLO con JSON: {\"top_keywords\": [{\"keyword\": \"...\", \"count\": N, \"density\": 0.0-100.0}], \"total_unique\": N}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                items = [KeywordDensityItem(k.get('keyword',''), k.get('count',0), k.get('density',0.0)) for k in data.get('top_keywords',[])]
                return KeywordDensityResult(items, data.get('total_unique',0), f"Top: {len(items)} keywords", True)
        except: pass
        return self.analyze(text)

    def get_statistics(self) -> Dict:
        return {"total_analyses": self._analysis_count, "model": "KeywordDensityAnalyzer v1.0"}


def create_keyword_density_analyzer(ai_client=None) -> KeywordDensityAnalyzer:
    return KeywordDensityAnalyzer(ai_client=ai_client)


def get_keyword_density_analyzer():
    return create_keyword_density_analyzer()