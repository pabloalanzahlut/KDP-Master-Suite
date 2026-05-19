"""
Módulo 75: Timeline Extractor
=============================
Extrae plazos, tiempos y duraciones mencionadas en el contenido.
Usa Ollama cuando está disponible, con fallback local por patrones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TimelineItem:
    duration: str
    time_unit: str
    context: str
    is_estimate: bool


@dataclass
class TimelineExtractionResult:
    timelines: List[TimelineItem]
    total_count: int
    short_term: List[str]
    long_term: List[str]
    summary: str
    is_ai_generated: bool = False


class TimelineExtractor:
    TIME_PATTERNS = [
        r'(\d+)\s*(?:días|dias|days)',
        r'(\d+)\s*(?:semanas|semanas|weeks)',
        r'(\d+)\s*(?:meses|months)',
        r'(\d+)\s*(?:años|anos|years)',
        r'(\d+)\s*(?:horas|hours|horas)',
        r'(\d+)\s*(?:minutos|minutes|mins)',
        r'(\d+)\s*-\s*(\d+)\s*(?:días|dias|semanas|months)',
        r'(?:aproximadamente|around|about)\s*(\d+)',
        r'(?:entre|in)\s*(\d+)\s*y\s*(\d+)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str) -> TimelineExtractionResult:
        self._extraction_count += 1

        timelines = []
        short_term = []
        long_term = []

        for pattern in self.TIME_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                duration = match.group(0)
                time_unit = self._extract_time_unit(duration)
                is_estimate = bool(re.search(r'aproximadamente|around|about|entre', duration.lower()))

                timelines.append(TimelineItem(
                    duration=duration,
                    time_unit=time_unit,
                    context=text[max(0, match.start()-30):match.end()+30].strip(),
                    is_estimate=is_estimate
                ))

                if time_unit in ['hours', 'days', 'weeks']:
                    short_term.append(duration)
                elif time_unit in ['months', 'years']:
                    long_term.append(duration)

        summary = f"Se identificaron {len(timelines)} referencias temporales. {len(short_term)} corto plazo, {len(long_term)} largo plazo."

        return TimelineExtractionResult(
            timelines=timelines[:15],
            total_count=len(timelines),
            short_term=short_term[:5],
            long_term=long_term[:5],
            summary=summary,
            is_ai_generated=False
        )

    def _extract_time_unit(self, text: str) -> str:
        text_lower = text.lower()
        if any(w in text_lower for w in ['minuto', 'min']):
            return 'minutes'
        elif any(w in text_lower for w in ['hora', 'hour']):
            return 'hours'
        elif any(w in text_lower for w in ['día', 'dia', 'day']):
            return 'days'
        elif any(w in text_lower for w in ['semana', 'week']):
            return 'weeks'
        elif any(w in text_lower for w in ['mes', 'month']):
            return 'months'
        elif any(w in text_lower for w in ['año', 'ano', 'year']):
            return 'years'
        return 'unknown'

    def extract_with_ai(self, text: str) -> TimelineExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text)

        prompt = """Eres un extractor de timelines. Identifica todas las referencias temporales
(duraciones, plazos, tiempos) en el contenido.

Responde SOLO con JSON: {"timelines": [{"duration": "...", "time_unit": "days/weeks/months/years", "is_estimate": true/false}], "short_term": [...], "long_term": [...]}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                timelines = []
                for t in data.get('timelines', []):
                    timelines.append(TimelineItem(
                        duration=t.get('duration', ''),
                        time_unit=t.get('time_unit', 'unknown'),
                        context='',
                        is_estimate=t.get('is_estimate', False)
                    ))

                return TimelineExtractionResult(
                    timelines=timelines[:15],
                    total_count=len(timelines),
                    short_term=data.get('short_term', [])[:5],
                    long_term=data.get('long_term', [])[:5],
                    summary=f"Se identificaron {len(timelines)} timelines con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI timeline extraction failed: {e}")

        return self.extract(text)

    def get_statistics(self) -> Dict:
        return {"total_extractions": self._extraction_count, "model": "TimelineExtractor v1.0"}


def create_timeline_extractor(ai_client=None) -> TimelineExtractor:
    return TimelineExtractor(ai_client=ai_client)


_global_extractor: Optional[TimelineExtractor] = None


def get_timeline_extractor() -> TimelineExtractor:
    global _global_extractor
    if _global_extractor is None:
        _global_extractor = create_timeline_extractor()
    return _global_extractor