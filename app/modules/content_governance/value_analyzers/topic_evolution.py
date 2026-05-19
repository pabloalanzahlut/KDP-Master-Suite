"""
Topic Evolution Detector - Módulo 16
====================================
Detector de evolución de tema.
Identifica si nuevo video es actualización/evolución del tema existente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any, List
from . import ValueDecision, ValueAnalysisResult, _load_ai_client

logger = logging.getLogger(__name__)


class TopicEvolutionDetector:
    """
    Detector de evolución de tema.
    Identifica si el nuevo contenido es una actualización del existente.
    """

    def __init__(self):
        self.ai_client = _load_ai_client()

    def detect(
        self,
        new_content: str,
        existing_content: str,
        new_date: Optional[str] = None,
        existing_date: Optional[str] = None
    ) -> ValueAnalysisResult:
        """
        Detecta evolución del tema entre contenidos.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente
            new_date: Fecha del contenido nuevo
            existing_date: Fecha del contenido existente

        Returns:
            ValueAnalysisResult con detección de evolución
        """
        if not new_content or not existing_content:
            return ValueAnalysisResult(
                decision=ValueDecision.REVIEW,
                confidence=0.5,
                similarity_score=0.5,
                incremental_value=0.5,
                message="Contenido vacío - revisión requerida",
                details={}
            )

        if self.ai_client and self.ai_client.is_available():
            return self._detect_with_ai(new_content, existing_content, new_date, existing_date)

        return self._detect_local(new_content, existing_content, new_date, existing_date)

    def _detect_with_ai(
        self,
        new_content: str,
        existing_content: str,
        new_date: Optional[str],
        existing_date: Optional[str]
    ) -> ValueAnalysisResult:
        """Detección usando Ollama."""
        prompt = f"""Analiza si el nuevo contenido es una ACTUALIZACIÓN o EVOLUCIÓN del tema existente.
Responde SOLO con JSON: {{"is_evolution": true/false, "evolution_type": "update/expansion/contradiction/new_version", "confidence": 0-1}}

Contenido existente:
{existing_content[:1500]}

Nuevo contenido:
{new_content[:1500]}"""

        try:
            result = self.ai_client.analyze(
                prompt,
                analysis_type="custom",
                custom_prompt="Eres un detector de evolución de tema. Determina si el nuevo contenido actualiza el tema del existente."
            )

            if result.success and result.metadata:
                is_evo = result.metadata.get('is_evolution', False)
                evo_type = result.metadata.get('evolution_type', 'new_version')
                conf = result.metadata.get('confidence', 0.8)
                return self._create_result(is_evo, evo_type, conf)

        except Exception as e:
            logger.warning(f"TopicEvolution: Error IA: {e}")

        return self._detect_local(new_content, existing_content, new_date, existing_date)

    def _detect_local(
        self,
        new_content: str,
        existing_content: str,
        new_date: Optional[str],
        existing_date: Optional[str]
    ) -> ValueAnalysisResult:
        """Detección usando heurísticas."""
        new_keywords = set(self._extract_keywords(new_content))
        existing_keywords = set(self._extract_keywords(existing_content))

        common = len(new_keywords & existing_keywords)
        unique_new = len(new_keywords - existing_keywords)

        if common > 0 and unique_new > 0:
            is_evolution = True
            evo_type = 'expansion'
            confidence = min(0.8, (common + unique_new) / (common + unique_new + 10))
        elif unique_new > common * 2:
            is_evolution = True
            evo_type = 'new_version'
            confidence = 0.7
        else:
            is_evolution = False
            evo_type = 'new_version'
            confidence = 0.6

        return self._create_result(is_evolution, evo_type, confidence)

    def _extract_keywords(self, content: str) -> List[str]:
        """Extrae keywords del contenido."""
        import re
        keywords = re.findall(r'\b(amazon|kdp|ads|marketing|seo|ventas|productos|precio|comisión|income|revenue|trends?|2024|2025|2026)\b', content.lower())
        return list(set(keywords))

    def _create_result(
        self,
        is_evolution: bool,
        evolution_type: str,
        confidence: float
    ) -> ValueAnalysisResult:
        """Crea resultado de detección."""
        if is_evolution:
            if evolution_type in ['update', 'new_version']:
                return ValueAnalysisResult(
                    decision=ValueDecision.OVERWRITE,
                    confidence=confidence,
                    similarity_score=0.7,
                    incremental_value=0.8,
                    message=f"Nueva versión del tema detectada",
                    details={
                        'is_evolution': True,
                        'evolution_type': evolution_type,
                        'action': 'create_new_version'
                    },
                    reasoning=f"Evolución: {evolution_type}"
                )
            else:
                return ValueAnalysisResult(
                    decision=ValueDecision.FUSE,
                    confidence=confidence,
                    similarity_score=0.5,
                    incremental_value=0.6,
                    message=f"Expansión del tema detectada",
                    details={
                        'is_evolution': True,
                        'evolution_type': evolution_type,
                        'action': 'fuse_as_new_version'
                    },
                    reasoning=f"Expansión: {evolution_type}"
                )
        else:
            return ValueAnalysisResult(
                decision=ValueDecision.KEEP_BOTH,
                confidence=confidence,
                similarity_score=0.3,
                incremental_value=0.9,
                message="Tema diferente - mantener ambos",
                details={
                    'is_evolution': False,
                    'evolution_type': 'different_topic',
                    'action': 'keep_both'
                },
                reasoning="Temas diferentes"
            )


def create_topic_evolution_detector() -> TopicEvolutionDetector:
    """Factory function."""
    return TopicEvolutionDetector()


__all__ = ['TopicEvolutionDetector', 'create_topic_evolution_detector']
__module_id__ = 16