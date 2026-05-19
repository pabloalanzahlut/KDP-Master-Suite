"""
Complementarity Analyzer - Módulo 15
====================================
Analista de complementariedad.
Determina si nuevo contenido complementa en lugar de reemplazar.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from typing import Optional, Dict, Any, List
from . import ValueDecision, ValueAnalysisResult, _load_ai_client

logger = logging.getLogger(__name__)


class ComplementarityAnalyzer:
    """
    Analizador de complementariedad.
    Evalúa si el contenido nuevo complementa al existente.
    """

    def __init__(self):
        self.ai_client = _load_ai_client()
        self.complementarity_threshold = 0.6

    def analyze(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """
        Analiza si el nuevo contenido complementa al existente.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            ValueAnalysisResult con análisis de complementariedad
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
            return self._analyze_with_ai(new_content, existing_content)

        return self._analyze_local(new_content, existing_content)

    def _analyze_with_ai(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """Análisis usando Ollama."""
        prompt = f"""Analiza si el nuevo contenido COMPLEMENTA o REEMPLAZA al existente.
Responde SOLO con JSON: {{"complementarity": 0-1, "verdict": "complement/replace/neutral", "new_aspects": ["aspecto1"], "shared_aspects": ["aspecto1"]}}

Contenido existente:
{existing_content[:1500]}

Nuevo contenido:
{new_content[:1500]}"""

        try:
            result = self.ai_client.analyze(
                prompt,
                analysis_type="custom",
                custom_prompt="Eres un analizador de complementariedad. Determina si el nuevo contenido complementa o reemplaza al existente."
            )

            if result.success and result.metadata:
                comp = float(result.metadata.get('complementarity', 0.5))
                verdict = result.metadata.get('verdict', 'neutral')
                new_aspects = result.metadata.get('new_aspects', [])
                return self._create_result(comp, verdict, new_aspects)

        except Exception as e:
            logger.warning(f"Complementarity: Error IA: {e}")

        return self._analyze_local(new_content, existing_content)

    def _analyze_local(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """Análisis usando heurísticas locales."""
        new_topics = set(self._extract_topics(new_content))
        existing_topics = set(self._extract_topics(existing_content))

        shared = len(new_topics & existing_topics)
        unique_new = len(new_topics - existing_topics)

        if shared > 0:
            complementarity = unique_new / (shared + unique_new) if (shared + unique_new) > 0 else 0
        else:
            complementarity = 1.0

        verdict = 'complement' if complementarity >= self.complementarity_threshold else 'replace'

        return self._create_result(complementarity, verdict, list(unique_new)[:5])

    def _extract_topics(self, content: str) -> List[str]:
        """Extrae temas principales del contenido."""
        import re
        words = re.findall(r'\b[a-z]{4,}\b', content.lower())
        from collections import Counter
        common = Counter(words).most_common(20)
        return [w for w, c in common if w not in {'para', 'como', 'este', 'esta', 'tener', 'hacer'}]

    def _create_result(
        self,
        complementarity: float,
        verdict: str,
        new_aspects: List[str]
    ) -> ValueAnalysisResult:
        """Crea resultado según complementariedad."""
        if verdict == 'complement':
            return ValueAnalysisResult(
                decision=ValueDecision.FUSE,
                confidence=0.85,
                similarity_score=1.0 - complementarity,
                incremental_value=complementarity,
                message="Contenido complementario - fusionar",
                details={
                    'complementarity': complementarity,
                    'verdict': verdict,
                    'new_aspects': new_aspects,
                    'action': 'fuse_content'
                },
                reasoning=f"Complementariedad: {complementarity:.0%}"
            )
        elif verdict == 'replace':
            return ValueAnalysisResult(
                decision=ValueDecision.OVERWRITE,
                confidence=0.80,
                similarity_score=1.0 - complementarity,
                incremental_value=1.0 - complementarity,
                message="Contenido reemplazante - sobrescribir",
                details={
                    'complementarity': complementarity,
                    'verdict': verdict,
                    'action': 'overwrite'
                },
                reasoning=f"Contenido reemplaza existente"
            )
        else:
            return ValueAnalysisResult(
                decision=ValueDecision.KEEP_BOTH,
                confidence=0.70,
                similarity_score=0.5,
                incremental_value=0.5,
                message="Contenido neutral - mantener ambos",
                details={
                    'complementarity': complementarity,
                    'verdict': verdict,
                    'action': 'keep_both'
                },
                reasoning=f"Complementariedad: {complementarity:.0%}"
            )


def create_complementarity_analyzer() -> ComplementarityAnalyzer:
    """Factory function."""
    return ComplementarityAnalyzer()


__all__ = ['ComplementarityAnalyzer', 'create_complementarity_analyzer']
__module_id__ = 15