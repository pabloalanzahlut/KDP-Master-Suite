"""
KnowledgeLossPreventer - Módulo 36
==================================
Advierte si eliminar un video causará pérdida de conocimiento crítico.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
from typing import List, Dict, Any, Optional
from app.modules.ai_analysis.ai_client import OllamaAIClient, AIAnalysisResult

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """Advierte si eliminar un video causará pérdida de conocimiento crítico.
Analiza la cola actual y detecta si el video es la única fuente de información sobre algún tema.
Responde SOLO con JSON:
{"will_lose_knowledge": true/false, "lost_topics": ["..."], "severity": "critical/high/medium/low", "alternatives": ["..."], "recommendation": "block/warn/proceed"}"""


class KnowledgeLossPreventer:
    """
    Previene pérdida de conocimiento crítico.
    Detecta cuando un video es la única fuente de un tema.
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._client = ai_client or OllamaAIClient()

    def analyze(
        self,
        video_data: Dict[str, Any],
        queue_items: List[Dict[str, Any]],
        kb_indexed_topics: Optional[List[str]] = None
    ) -> AIAnalysisResult:
        """
        Analiza riesgo de pérdida de conocimiento.

        Args:
            video_data: Datos del video a eliminar
            queue_items: Items en cola actual
            kb_indexed_topics: Temas ya indexados en KB

        Returns:
            Análisis de riesgo
        """
        if not self._client.is_available():
            return self._heuristic_check(video_data, queue_items, kb_indexed_topics)

        context = self._build_context(video_data, queue_items, kb_indexed_topics)

        result = self._client.analyze(
            text=context,
            analysis_type="knowledge_loss",
            custom_prompt=SYSTEM_PROMPT
        )

        if result.success:
            try:
                parsed = json.loads(result.content)
                result.metadata.update(parsed)
            except json.JSONDecodeError:
                return self._heuristic_check(video_data, queue_items, kb_indexed_topics)
        else:
            return self._heuristic_check(video_data, queue_items, kb_indexed_topics)

        return result

    def _build_context(self, video: Dict, queue: List[Dict], kb_topics: Optional[List]) -> str:
        """Construye contexto."""
        title = video.get("title", "")
        category = video.get("category", "unknown")

        context = f"""Video to remove: {title}
Category: {category}

Queue has {len(queue)} items
"""

        if kb_topics:
            context += f"KB indexed topics: {len(kb_topics)} topics\n"

        return context

    def _heuristic_check(
        self,
        video: Dict,
        queue: List[Dict],
        kb_topics: Optional[List]
    ) -> AIAnalysisResult:
        """Check heurístico."""
        will_lose = False
        lost_topics = []
        severity = "low"
        alternatives = []
        recommendation = "proceed"

        category = video.get("category", "").lower()

        category_in_queue = sum(1 for item in queue if item.get("category", "").lower() == category)

        if category_in_queue == 0:
            will_lose = True
            lost_topics.append(f"Only source for category: {category}")
            severity = "high"
            recommendation = "warn"

        if kb_topics and category not in kb_topics:
            will_lose = True
            lost_topics.append(f"Not indexed in KB - no backup")
            severity = "critical"
            recommendation = "block"

        if category in ["legal", "formula", "matrix"]:
            if category_in_queue <= 2:
                will_lose = True
                lost_topics.append(f"Critical category {category} has few sources")
                severity = "critical"
                recommendation = "block"

        return AIAnalysisResult(
            success=True,
            content=json.dumps({"will_lose_knowledge": will_lose}),
            score=1.0 if not will_lose else 0.3,
            metadata={
                "will_lose_knowledge": will_lose,
                "lost_topics": lost_topics,
                "severity": severity,
                "alternatives": alternatives,
                "recommendation": recommendation,
                "fallback": True
            }
        )


_singleton: Optional[KnowledgeLossPreventer] = None


def get_knowledge_loss_preventer() -> KnowledgeLossPreventer:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = KnowledgeLossPreventer()
    return _singleton