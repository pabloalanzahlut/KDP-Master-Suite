"""
KDP_MASTER - Vigilancia IA: Log Sentiment Analyzer
================================================
Analiza sentimientos en logs para detectar frustración.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class SentimentLevel(Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    FRUSTRATED = "frustrated"


@dataclass
class SentimentAnalysis:
    level: SentimentLevel
    confidence: float
    keywords_found: List[str]
    score: float
    timestamp: datetime


@dataclass
class LogSentimentConfig:
    frustration_threshold: float = -0.7
    negative_threshold: float = -0.3
    positive_threshold: float = 0.3


class LogSentimentAnalyzer:
    """
    Analiza sentimientos en logs de vigilancia.
    Detecta frustración y problemas recurrentes.
    """

    FRUSTRATION_PATTERNS = [
        r"\b(error|fail|exception|crash|timeout|denied|refused)\b.*\b(again|still|never|always)\b",
        r"\b(useless|broken|garbage|terrible|worst|horrible|stupid|idiot)\b",
        r"\b(can'?t|cannot|won'?t|impossible|nothing works)\b",
        r"\b(angry|frustrated|annoyed|irritated)\b",
        r"\b(this (is )?(sucks|broken|failing))\b",
    ]

    NEGATIVE_PATTERNS = [
        r"\b(failed|error|exception|timeout|refused|denied|unavailable)\b",
        r"\b(invalid|incorrect|wrong|bad|poor|low)\b",
        r"\b(issue|problem|bug|defect|malfunction)\b",
        r"\b(slow|delay|degraded|unstable)\b",
    ]

    POSITIVE_PATTERNS = [
        r"\b(success|successful|completed|finished|done)\b",
        r"\b(working|functional|operational|healthy|stable)\b",
        r"\b(improved|better|faster|optimized|efficient)\b",
        r"\b(ready|available|connected|authenticated)\b",
    ]

    def __init__(self, config: Optional[LogSentimentConfig] = None):
        self.config = config or LogSentimentConfig()
        self._frustration_patterns = [re.compile(p, re.I) for p in self.FRUSTRATION_PATTERNS]
        self._negative_patterns = [re.compile(p, re.I) for p in self.NEGATIVE_PATTERNS]
        self._positive_patterns = [re.compile(p, re.I) for p in self.POSITIVE_PATTERNS]
        self._history: List[SentimentAnalysis] = []

    def analyze(self, text: str) -> SentimentAnalysis:
        """Analiza sentimiento de un texto."""
        text_lower = text.lower()
        
        frustration_keywords = []
        negative_keywords = []
        positive_keywords = []
        
        for pattern in self._frustration_patterns:
            if pattern.search(text):
                frustration_keywords.append(pattern.pattern)
        
        for pattern in self._negative_patterns:
            matches = pattern.findall(text)
            negative_keywords.extend(matches)
        
        for pattern in self._positive_patterns:
            matches = pattern.findall(text)
            positive_keywords.extend(matches)
        
        neg_count = len(negative_keywords) + len(frustration_keywords) * 2
        pos_count = len(positive_keywords)
        total = neg_count + pos_count
        
        if total == 0:
            score = 0.0
        else:
            score = (pos_count - neg_count) / total
        
        confidence = min(1.0, total / 3)
        
        if len(frustration_keywords) > 0 or score <= self.config.frustration_threshold:
            level = SentimentLevel.FRUSTRATED
        elif score <= self.config.negative_threshold:
            level = SentimentLevel.NEGATIVE
        elif score >= self.config.positive_threshold:
            level = SentimentLevel.POSITIVE
        else:
            level = SentimentLevel.NEUTRAL
        
        analysis = SentimentAnalysis(
            level=level,
            confidence=confidence,
            keywords_found=frustration_keywords + negative_keywords + positive_keywords,
            score=score,
            timestamp=datetime.now()
        )
        
        self._history.append(analysis)
        return analysis

    def analyze_batch(self, texts: List[str]) -> List[SentimentAnalysis]:
        """Analiza múltiples textos."""
        return [self.analyze(t) for t in texts]

    def detect_frustration_trend(self, recent_count: int = 10) -> Tuple[bool, float]:
        """Detecta tendencia de frustración."""
        if len(self._history) < recent_count:
            return False, 0.0
        
        recent = self._history[-recent_count:]
        frustrated = sum(1 for a in recent if a.level == SentimentLevel.FRUSTRATED)
        
        ratio = frustrated / len(recent)
        is_trending = ratio > 0.3
        
        return is_trending, ratio

    def get_summary(self) -> Dict:
        """Obtiene resumen de análisis."""
        if not self._history:
            return {"total_analyzed": 0}
        
        by_level = {}
        for a in self._history:
            level = a.level.value
            by_level[level] = by_level.get(level, 0) + 1
        
        avg_score = sum(a.score for a in self._history) / len(self._history)
        is_frustrated, frustration_ratio = self.detect_frustration_trend()
        
        return {
            "total_analyzed": len(self._history),
            "by_sentiment": by_level,
            "average_score": round(avg_score, 3),
            "frustration_trending": is_frustrated,
            "frustration_ratio": round(frustration_ratio, 3)
        }


def create_sentiment_analyzer(**kwargs) -> LogSentimentAnalyzer:
    return LogSentimentAnalyzer(LogSentimentConfig(**kwargs))