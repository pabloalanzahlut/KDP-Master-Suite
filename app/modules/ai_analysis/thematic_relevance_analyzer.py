"""
Thematic Relevance Analyzer - Módulo 57 (IA)
=============================================
Analiza la relevancia temática de la cola y advierte sobre contenido crítico.

Este módulo corresponde al módulo IA #57 del plan de implementación.
Analiza la cola de videos y detecta si contiene contenido crítico o estratégico
según categorías predefinidas o aprendidas.

Filosofía para principiantes:
Este módulo es como un "asesor experto" que revisa tu cola de videos y te dice:
"Oye, tienes 5 videos sobre [Legal] que son súper importantes, ¿estás seguro
de querer borrarlos?"

Caso de uso real:
================
Tienes 50 videos en cola. 45 son de entretenimiento, 5 son de temas legales
importantes para tu trabajo. Antes de vaciar, este módulo te advierte:
"Atención: La cola contiene 5 videos críticos sobre [Categoría 15: Legalidad]"
que aún no han sido procesados.

Así evitas borrar accidentalmente contenido valioso.
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class ThematicAnalysisResult:
    """Resultado del análisis de relevancia temática."""
    critical_categories: List[str]
    critical_count: int
    total_analyzed: int
    warning_message: str
    confidence_score: float
    categories_found: Dict[str, int]


class ThematicRelevanceAnalyzer:
    """
    Analiza la relevancia temática de la cola y detecta contenido crítico.
    
    Este módulo implementa la funcionalidad de:
    - Análisis de Relevancia Temática (del IA.txt)
    - Advierte antes de vaciar sobre contenido crítico
    - Identifica categorías temáticas en la cola
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        """
        Inicializa el analizador de relevancia temática.
        
        Args:
            ai_client: Cliente IA para análisis profundo. Si es None, usa fallback.
        """
        self.ai_client = ai_client or OllamaAIClient()
        
        # Categorías predefinidas para detección rápida (fallback)
        self.critical_categories = [
            'legal', 'legality', 'law', 'court', 'regulation',
            'medical', 'health', 'medicina', 'salud',
            'financial', 'finanzas', 'economy', 'economía',
            'educational', 'educación', 'tutorial', 'course',
            'security', 'seguridad', 'privacy', 'privacidad',
            'research', 'investigación', 'study', 'estudio'
        ]
        
        logger.info("ThematicRelevanceAnalyzer inicializado")

    def analyze_queue_thematic_relevance(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> ThematicAnalysisResult:
        """
        Analiza la relevancia temática de la cola.
        
        Args:
            items: Lista de items en la cola.
            metadata_map: Metadatos opcionales de cada item (por URL).

        Returns:
            ThematicAnalysisResult con el análisis.
        """
        try:
            # Extraer títulos y descripciones para análisis
            texts_to_analyze = []
            urls = []
            
            for item in items:
                url = self._extract_url(item)
                urls.append(url)
                
                # Obtener texto para análisis
                title = self._extract_title(item, metadata_map, url)
                description = self._extract_description(item, metadata_map, url)
                
                combined_text = f"{title} {description}".strip()
                if combined_text:
                    texts_to_analyze.append(combined_text)
            
            if not texts_to_analyze:
                return self._empty_result()
            
            # Intentar análisis con IA primero
            if self.ai_client.is_available():
                return self._analyze_with_ai(texts_to_analyze, urls)
            else:
                return self._analyze_with_fallback(texts_to_analyze, urls)
                
        except Exception as e:
            logger.error(f"Error en análisis temático: {e}")
            return self._empty_result()

    def _analyze_with_ai(
        self,
        texts: List[str],
        urls: List[str]
    ) -> ThematicAnalysisResult:
        """Analiza usando el cliente IA (Ollama)."""
        try:
            # Preparar prompt para análisis temático
            prompt = self._build_thematic_prompt(texts)
            
            # Llamar a Ollama
            response = self.ai_client.generate(
                prompt=prompt,
                system="Eres un experto en análisis de contenido y categorización temática. "
                       "Analiza los siguientes títulos y descripciones de videos y identifica "
                       "categorías temáticas críticas o importantes. Responde en formato JSON.",
                temperature=0.3
            )
            
            # Procesar respuesta IA
            result = self._parse_ai_response(response, texts, urls)
            return result
            
        except Exception as e:
            logger.warning(f"IA no disponible, usando fallback: {e}")
            return self._analyze_with_fallback(texts, urls)

    def _analyze_with_fallback(
        self,
        texts: List[str],
        urls: List[str]
    ) -> ThematicAnalysisResult:
        """Análisis de fallback usando heurísticas y regex."""
        categories_found = {}
        critical_count = 0
        
        for i, text in enumerate(texts):
            text_lower = text.lower()
            
            # Buscar coincidencias con categorías críticas
            for category in self.critical_categories:
                if category in text_lower:
                    categories_found[category] = categories_found.get(category, 0) + 1
                    critical_count += 1
                    break  # Solo contar una categoría por item para evitar doble conteo
        
        # Generar mensaje de advertencia
        warning_msg = ""
        if critical_count > 0:
            top_categories = sorted(categories_found.items(), key=lambda x: x[1], reverse=True)[:3]
            cats_str = ", ".join([f"[{cat.upper()}: {count}]" for cat, count in top_categories])
            warning_msg = f"Atención: La cola contiene {critical_count} videos críticos sobre {cats_str} que aún no han sido procesados"
        else:
            warning_msg = "No se detectó contenido crítico en la cola"
        
        confidence = min(0.8, 0.5 + (len(texts) * 0.05))  # Confianza basada en cantidad de datos
        
        return ThematicAnalysisResult(
            critical_categories=list(categories_found.keys()),
            critical_count=critical_count,
            total_analyzed=len(texts),
            warning_message=warning_msg,
            confidence_score=confidence,
            categories_found=categories_found
        )

    def _build_thematic_prompt(self, texts: List[str]) -> str:
        """Construye el prompt para el análisis temático con IA."""
        # Limitar a los primeros 10 items para no sobrecargar el prompt
        sample_texts = texts[:10]
        
        prompt = """
Analiza los siguientes títulos y descripciones de videos para identificar categorías temáticas.

Texto a analizar:
{}
        
Identifica:
1. Categorías temáticas presentes (legal, medical, financial, educational, security, research, etc.)
2. Cuál categoría tiene mayor presencia
3. Si hay contenido crítico o estratégico que debería preservarse
4. Confianza en el análisis (0-1)

Responde SOLO con JSON en este formato:
{
  "categories": {"category1": count1, "category2": count2, ...},
  "primary_category": "categoria_principal",
  "critical_count": numero_de_videos_criticos,
  "warning_message": "mensaje_de_advertencia_para_usuario",
  "confidence": 0.85
}
""".format("\n---\n".join(sample_texts))
        
        return prompt

    def _parse_ai_response(
        self,
        response: str,
        texts: List[str],
        urls: List[str]
    ) -> ThematicAnalysisResult:
        """Procesa la respuesta de la IA."""
        import json
        import re
        
        try:
            # Extraer JSON de la respuesta
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
            else:
                # Si no hay JSON, usar fallback
                return self._analyze_with_fallback(texts, urls)
            
            categories = data.get("categories", {})
            critical_count = data.get("critical_count", 0)
            warning_msg = data.get("warning_message", "Análisis temático completado")
            confidence = float(data.get("confidence", 0.7))
            
            return ThematicAnalysisResult(
                critical_categories=list(categories.keys()),
                critical_count=critical_count,
                total_analyzed=len(texts),
                warning_message=warning_msg,
                confidence_score=min(confidence, 1.0),
                categories_found=categories
            )
            
        except Exception as e:
            logger.error(f"Error parseando respuesta IA: {e}")
            return self._analyze_with_fallback(texts, urls)

    def _empty_result(self) -> ThematicAnalysisResult:
        """Resultado vacío cuando no hay datos para analizar."""
        return ThematicAnalysisResult(
            critical_categories=[],
            critical_count=0,
            total_analyzed=0,
            warning_message="No hay contenido en la cola para analizar",
            confidence_score=0.0,
            categories_found={}
        )

    def _extract_url(self, item: Any) -> str:
        """Extrae la URL de un item."""
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''

    def _extract_title(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]],
        url: str
    ) -> str:
        """Extrae el título de un item."""
        if metadata_map and url in metadata_map:
            return metadata_map[url].get('title', '')
        elif hasattr(item, 'title'):
            return item.title
        elif isinstance(item, dict):
            return item.get('title', '')
        return ''

    def _extract_description(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]],
        url: str
    ) -> str:
        """Extrae la descripción de un item."""
        if metadata_map and url in metadata_map:
            return metadata_map[url].get('description', '')
        elif hasattr(item, 'description'):
            return item.description
        elif isinstance(item, dict):
            return item.get('description', '')
        return ''


def create_thematic_relevance_analyzer() -> ThematicRelevanceAnalyzer:
    """Factory function."""
    return ThematicRelevanceAnalyzer()