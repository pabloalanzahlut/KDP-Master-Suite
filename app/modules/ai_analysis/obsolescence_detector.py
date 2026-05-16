"""
Módulos IA P1-5: Detección de Contenido Obsoleto
Identifica fechas o versiones antiguas en título.
"""
import re
import logging
from typing import Dict, List
from datetime import datetime
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ObsolescenceAnalysis:
    """Análisis de obsolescencia."""
    is_obsolete: bool
    year_detected: Optional[int]
    age_years: int
    confidence: float
    recommendation: str


class ObsolescenceDetector:
    """Detector de contenido obsoleto."""

    YEAR_PATTERNS = [
        r'\b(20\d{2})\b',
        r'\b(201\d)\b',
        r'\b(202\d)\b',
        r'(2020|2021|2022|2023|2024|2025)'
    ]

    OUTDATED_KEYWORDS = [
        'obsoleto', 'outdated', 'deprecated', 'old version',
        'versión antigua', 'old version', '2019', '2018', '2017'
    ]

    def __init__(self):
        self._detection_count = 0

    def detect_obsolescence(
        self,
        title: str,
        upload_date: Optional[str] = None
    ) -> ObsolescenceAnalysis:
        """
        P1-5: Detecta si el contenido es obsoleto.
        Args:
            title: Título del video
            upload_date: Fecha de publicación
        Returns:
            ObsolescenceAnalysis
        """
        self._detection_count += 1

        title_lower = title.lower()

        year_detected = None
        for pattern in self.YEAR_PATTERNS:
            match = re.search(pattern, title_lower)
            if match:
                year_detected = int(match.group(1))
                break

        is_obsolete = False
        confidence = 0.5

        if year_detected:
            current_year = datetime.now().year
            age_years = current_year - year_detected

            if age_years >= 2:
                is_obsolete = True
                confidence = min(0.5 + (age_years * 0.15), 1.0)

        if any(kw in title_lower for kw in self.OUTDATED_KEYWORDS):
            is_obsolete = True
            confidence = max(confidence, 0.8)

        if upload_date:
            try:
                dt = datetime.fromisoformat(upload_date.replace('Z', '+00:00'))
                upload_age = (datetime.now() - dt).days / 365

                if upload_age >= 3:
                    is_obsolete = True
                    confidence = max(confidence, 0.7)
            except:
                pass

        if is_obsolete:
            recommendation = "Contenido antiguo - verificar vigencia de la información"
        else:
            recommendation = "Contenido aparentemente vigente"

        year_detected = year_detected or datetime.now().year

        return ObsolescenceAnalysis(
            is_obsolete=is_obsolete,
            year_detected=year_detected,
            age_years=datetime.now().year - (year_detected or datetime.now().year),
            confidence=round(confidence, 2),
            recommendation=recommendation
        )

    def get_statistics(self) -> Dict:
        return {
            "total_detected": self._detection_count,
            "model": "ObsolescenceDetector v1.0"
        }


def create_obsolescence_detector() -> ObsolescenceDetector:
    return ObsolescenceDetector()


_global_detector: Optional[ObsolescenceDetector] = None


def get_obsolescence_detector() -> ObsolescenceDetector:
    global _global_detector
    if _global_detector is None:
        _global_detector = create_obsolescence_detector()
    return _global_detector