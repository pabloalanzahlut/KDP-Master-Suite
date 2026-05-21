"""
AI Analysis - Módulo 63: Semantic Naming Optimizer
=================================================
La IA renombra todos los archivos del lote basándose en su contenido
real y categorías maestras, eliminando los nombres genéricos de los
creadores originales.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import re
import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class NamingSuggestion:
    original_name: str
    suggested_name: str
    category: str
    confidence: float
    reason: str


class SemanticNamingOptimizer:
    """
    Optimizador de Naming Semántico en Bloque
    Renombra archivos basándose en contenido real.
    """

    AI_SYSTEM_PROMPT = """Eres un optimizador de nombres de archivos para contenido KDP.
Analiza el título/descripción y genera un nombre de archivo semántico:
1. Nombre optimizado (sin espacios, lowercase, con guiones)
2. Categoría principal
3. Confianza (0-100)
4. Razón del cambio

Responde SOLO con JSON: {"name": "...", "category": "...", "confidence": X, "reason": "..."}"""

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._ai = ai_client

    def suggest_name(
        self,
        title: str,
        description: str = "",
        current_name: str = ""
    ) -> NamingSuggestion:
        """
        Sugiere un nombre optimizado.

        Args:
            title: Título del contenido
            description: Descripción
            current_name: Nombre actual del archivo

        Returns:
            NamingSuggestion
        """
        suggested = self._generate_name(title)
        category = self._extract_category(title)
        confidence = 60.0
        reason = "Nombre generado basado en título"

        if self._ai and self._ai.is_available:
            ai_result = self._ai_suggest(title, description)
            if ai_result:
                suggested = ai_result.get("name", suggested)
                category = ai_result.get("category", category)
                confidence = ai_result.get("confidence", confidence)
                reason = ai_result.get("reason", reason)

        return NamingSuggestion(
            original_name=current_name or title,
            suggested_name=suggested,
            category=category,
            confidence=round(confidence, 1),
            reason=reason
        )

    def suggest_batch(self, items: List[Dict[str, str]]) -> List[NamingSuggestion]:
        """Sugiere nombres para un lote."""
        suggestions = []
        for item in items:
            suggestion = self.suggest_name(
                item.get("title", ""),
                item.get("description", ""),
                item.get("current_name", "")
            )
            suggestions.append(suggestion)
        return suggestions

    def apply_renames(self, directory: str, suggestions: List[NamingSuggestion]) -> Dict[str, Any]:
        """
        Aplica renombrados en un directorio.

        Args:
            directory: Directorio de archivos
            suggestions: Lista de sugerencias

        Returns:
            Dict con resultados
        """
        results = {"success": 0, "failed": 0, "errors": []}

        for suggestion in suggestions:
            try:
                old_path = os.path.join(directory, suggestion.original_name)
                if not os.path.exists(old_path):
                    results["failed"] += 1
                    results["errors"].append(f"File not found: {suggestion.original_name}")
                    continue

                ext = os.path.splitext(suggestion.original_name)[1]
                new_name = f"{suggestion.suggested_name}{ext}"
                new_path = os.path.join(directory, new_name)

                os.rename(old_path, new_path)
                results["success"] += 1

            except Exception as e:
                results["failed"] += 1
                results["errors"].append(f"{suggestion.original_name}: {str(e)}")

        return results

    def _generate_name(self, title: str) -> str:
        """Genera nombre optimizado."""
        name = title.lower()
        name = re.sub(r'[^\w\s-]', '', name)
        name = re.sub(r'[\s_]+', '-', name)
        name = name.strip('-')
        return name[:50]

    def _extract_category(self, title: str) -> str:
        """Extrae categoría del título."""
        categories = {
            "tutorial": ["tutorial", "how to", "guide", "step by step"],
            "review": ["review", "analysis", "comparison"],
            "news": ["news", "update", "announcement", "breaking"],
            "interview": ["interview", "podcast", "conversation"],
            "case_study": ["case study", "example", "real world"]
        }

        title_lower = title.lower()
        for category, keywords in categories.items():
            if any(kw in title_lower for kw in keywords):
                return category

        return "general"

    def _ai_suggest(self, title: str, description: str) -> Optional[Dict]:
        """Sugerencia usando IA."""
        try:
            import json
            context = f"Title: {title}\nDescription: {description[:300]}"

            result = self._ai.analyze(
                text=context,
                task_type="tags",
                system_prompt=self.AI_SYSTEM_PROMPT
            )

            if result and result.success:
                content = result.content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)
        except Exception as e:
            logger.warning(f"AI naming suggestion failed: {e}")

        return None


def create_naming_optimizer(ai_client: Optional[OllamaAIClient] = None) -> SemanticNamingOptimizer:
    """Factory function para crear el optimizador."""
    return SemanticNamingOptimizer(ai_client=ai_client)


__all__ = [
    'SemanticNamingOptimizer',
    'NamingSuggestion',
    'create_naming_optimizer'
]