"""
Módulo 69: Platform Update Detector
====================================
Detecta menciones a cambios, actualizaciones y news de plataformas como Amazon, YouTube, etc.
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
class PlatformUpdate:
    platform: str
    update_type: str
    description: str
    date_mentioned: Optional[str]
    relevance: str


@dataclass
class PlatformUpdateDetectionResult:
    updates: List[PlatformUpdate]
    total_count: int
    platforms: List[str]
    recent_updates: int
    summary: str
    is_ai_generated: bool = False


class PlatformUpdateDetector:
    PLATFORMS = {
        'amazon': ['amazon', 'kindle', 'kdp', 'aws', 'alexa'],
        'youtube': ['youtube', 'yt', 'google video'],
        'facebook': ['facebook', 'fb', 'meta', 'instagram'],
        'apple': ['apple', 'ios', 'mac', 'ipad', 'itunes'],
        'google': ['google', 'android', 'chrome', 'gmail'],
        'openai': ['openai', 'chatgpt', 'gpt', 'dall-e'],
        'microsoft': ['microsoft', 'windows', 'office', 'azure']
    }

    UPDATE_PATTERNS = [
        r'(?:actualización|update|nuevo|new|2024|2025|2026)\s+(?:de|of|para)?\s+(amazon|kindle|youtube|facebook|apple|google)',
        r'(?:cambió|changed|modific[oó])\s+(?:el|la)?\s+(algoritmo|policy|política|regla)',
        r'(?:lanz[oó]|launch|releases)\s+(?:nuevo|new)',
        r'(?:nueva|new)\s+(?:función|feature|funcionalidad|característica)',
        r'(?:A9|A10|algorithm)\s+(?:update|actualización)',
        r'(?:policy|política)\s+(?:cambió|changed|update)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str) -> PlatformUpdateDetectionResult:
        self._detection_count += 1

        updates = []
        platforms_found = []
        recent_count = 0

        text_lower = text.lower()

        for platform, keywords in self.PLATFORMS.items():
            if any(kw in text_lower for kw in keywords):
                platforms_found.append(platform)

                for pattern in self.UPDATE_PATTERNS:
                    matches = re.finditer(pattern, text_lower)
                    for match in matches:
                        date = self._extract_date(text, match.start())
                        is_recent = bool(re.search(r'2024|2025|2026|reciente|recientísimo', text[max(0, match.start()-50):match.end()+50]))
                        if is_recent:
                            recent_count += 1

                        updates.append(PlatformUpdate(
                            platform=platform,
                            update_type='general',
                            description=match.group(0)[:80],
                            date_mentioned=date,
                            relevance='high' if is_recent else 'medium'
                        ))

        summary = f"Se detectaron {len(updates)} menciones a {len(set(platforms_found))} plataformas. {recent_count} recientes."

        return PlatformUpdateDetectionResult(
            updates=updates[:10],
            total_count=len(updates),
            platforms=list(set(platforms_found))[:5],
            recent_updates=recent_count,
            summary=summary,
            is_ai_generated=False
        )

    def _extract_date(self, text: str, position: int) -> Optional[str]:
        context = text[max(0, position-30):position+30]
        date_match = re.search(r'\d{4}|\d{2}/\d{2}/\d{2,4}', context)
        return date_match.group(0) if date_match else None

    def detect_with_ai(self, text: str) -> PlatformUpdateDetectionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text)

        prompt = """Eres un detector de actualizaciones de plataformas. Identifica menciones a cambios
y actualizaciones de Amazon, YouTube, Facebook, Apple, Google, etc.

Responde SOLO con JSON: {"updates": [{"platform": "...", "update_type": "...", "description": "..."}], "platforms": [...], "recent_updates": N}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                upds = data.get('updates', [])
                upd_items = []
                for u in upds[:10]:
                    upd_items.append(PlatformUpdate(
                        platform=u.get('platform', 'unknown'),
                        update_type=u.get('update_type', 'general'),
                        description=u.get('description', ''),
                        date_mentioned=None,
                        relevance='high'
                    ))

                return PlatformUpdateDetectionResult(
                    updates=upd_items,
                    total_count=len(upd_items),
                    platforms=data.get('platforms', [])[:5],
                    recent_updates=data.get('recent_updates', 0),
                    summary=f"Se detectaron {len(upd_items)} actualizaciones con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI platform update detection failed: {e}")

        return self.detect(text)

    def get_statistics(self) -> Dict:
        return {
            "total_detections": self._detection_count,
            "model": "PlatformUpdateDetector v1.0"
        }


def create_platform_update_detector(ai_client=None) -> PlatformUpdateDetector:
    return PlatformUpdateDetector(ai_client=ai_client)


_global_detector: Optional[PlatformUpdateDetector] = None


def get_platform_update_detector() -> PlatformUpdateDetector:
    global _global_detector
    if _global_detector is None:
        _global_detector = create_platform_update_detector()
    return _global_detector