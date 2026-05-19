"""
Módulo 103: Timestamp Extractor
================================
Extrae fechas, timestamps y referencias temporales del contenido.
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
class TimestampItem:
    timestamp: str
    type: str
    context: str


@dataclass
class TimestampExtractionResult:
    timestamps: List[TimestampItem]
    total_count: int
    past_count: int
    future_count: int
    summary: str
    is_ai_generated: bool = False


class TimestampExtractor:
    TIMESTAMP_PATTERNS = [
        r'\d{4}-\d{2}-\d{2}',
        r'\d{1,2}/\d{1,2}/\d{2,4}',
        r'(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\s+\d{4}',
        r'(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{4}',
        r'hace\s+\d+\s+(?:días|meses|años|days|months|years)',
        r'en\s+\d+\s+(?:días|meses|años|days|months|years)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str) -> TimestampExtractionResult:
        self._extraction_count += 1
        timestamps = []
        past = 0
        future = 0
        
        for pattern in self.TIMESTAMP_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                ts = match.group(0)
                ts_type = 'date'
                if 'hace' in ts.lower():
                    ts_type = 'past'
                    past += 1
                elif 'en ' in ts.lower():
                    ts_type = 'future'
                    future += 1
                timestamps.append(TimestampItem(
                    timestamp=ts[:30],
                    type=ts_type,
                    context=text[max(0, match.start()-20):match.end()+30].strip()
                ))
        
        return TimestampExtractionResult(
            timestamps=timestamps[:10],
            total_count=len(timestamps),
            past_count=past,
            future_count=future,
            summary=f"Se identificaron {len(timestamps)} marcas temporales ({past} pasadas, {future} futuras)",
            is_ai_generated=False
        )

    def extract_with_ai(self, text: str) -> TimestampExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text)
        prompt = "Extrae fechas y referencias temporales del contenido. Responde SOLO con JSON: {\"timestamps\": [{\"timestamp\": \"...\", \"type\": \"date/past/future\"}], \"past_count\": N, \"future_count\": N}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                items = [TimestampItem(t.get('timestamp',''), t.get('type','date'), '') for t in data.get('timestamps',[])]
                return TimestampExtractionResult(items, len(items), data.get('past_count',0), data.get('future_count',0), f"Extraídos: {len(items)} timestamps", True)
        except: pass
        return self.extract(text)

    def get_statistics(self) -> Dict:
        return {"total_extractions": self._extraction_count, "model": "TimestampExtractor v1.0"}


def create_timestamp_extractor(ai_client=None) -> TimestampExtractor:
    return TimestampExtractor(ai_client=ai_client)


def get_timestamp_extractor():
    return create_timestamp_extractor()