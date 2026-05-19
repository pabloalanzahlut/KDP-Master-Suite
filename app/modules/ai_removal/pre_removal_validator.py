"""
PreRemovalValidator - Módulo 32
================================
Valida el impacto de eliminar un video antes de la eliminación.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
from typing import Dict, Any, Optional
from app.modules.ai_analysis.ai_client import OllamaAIClient, AIAnalysisResult

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """Valida el impacto de eliminar un video de la cola KDP.
Analiza sus metadatos, categoría, y relaciones en KB.
Responde SOLO con JSON:
{"safe_to_remove": true/false, "impact_score": 0-10, "warnings": ["..."], "affected_modules": ["..."], "reversible": true/false}"""


class PreRemovalValidator:
    """
    Valida el impacto antes de eliminar un elemento.
    Usa IA para análisis de consecuencias.
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._client = ai_client or OllamaAIClient()

    def validate(
        self,
        video_data: Dict[str, Any],
        queue_context: Optional[list] = None
    ) -> AIAnalysisResult:
        """
        Valida si un video puede ser eliminado.

        Args:
            video_data: Datos del video
            queue_context: Contexto de la cola (opcional)

        Returns:
            Resultado de validación
        """
        if not self._client.is_available():
            return self._fallback_validation(video_data)

        context = self._build_context(video_data, queue_context)

        result = self._client.analyze(
            text=context,
            analysis_type="pre_validate",
            custom_prompt=SYSTEM_PROMPT
        )

        if result.success:
            try:
                parsed = json.loads(result.content)
                result.metadata.update(parsed)
            except json.JSONDecodeError:
                return self._fallback_validation(video_data)
        else:
            return self._fallback_validation(video_data)

        return result

    def _build_context(self, video: Dict, context: Optional[list]) -> str:
        """Construye contexto para análisis."""
        title = video.get("title", "")
        category = video.get("category", "unknown")
        status = video.get("status", "unknown")
        kb_indexed = video.get("kb_indexed", False)
        processed = video.get("processed", False)
        duration = video.get("duration", 0)

        context_str = f"""Video: {title}
Category: {category}
Status: {status}
Indexed in KB: {kb_indexed}
Already Processed: {processed}
Duration: {duration} minutes"""

        if context:
            context_str += f"\n\nQueue has {len(context)} items"
            cat_counts = {}
            for item in context:
                cat = item.get("category", "unknown")
                cat_counts[cat] = cat_counts.get(cat, 0) + 1
            context_str += f"\nCategory distribution: {cat_counts}"

        return context_str

    def _fallback_validation(self, video: Dict) -> AIAnalysisResult:
        """Fallback heurístico."""
        warnings = []
        impact_score = 1
        safe = True
        reversible = True

        if video.get("kb_indexed", False):
            warnings.append("Video is indexed in KB - orphaning risk")
            impact_score += 3

        if video.get("processed", False):
            warnings.append("Already processed - data may be valuable")

        if video.get("category") in ["legal", "formula", "matrix"]:
            warnings.append("Critical category - ensure backup")
            impact_score += 2
            safe = False

        if not video.get("status") == "completed":
            warnings.append("Incomplete download - safe to remove")
            impact_score = 1
            reversible = True

        return AIAnalysisResult(
            success=True,
            content=json.dumps({"safe_to_remove": safe}),
            score=10 - impact_score,
            metadata={
                "safe_to_remove": safe,
                "impact_score": impact_score,
                "warnings": warnings,
                "affected_modules": ["kb", "processing"],
                "reversible": reversible,
                "fallback": True
            }
        )


_singleton: Optional[PreRemovalValidator] = None


def get_pre_removal_validator() -> PreRemovalValidator:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = PreRemovalValidator()
    return _singleton