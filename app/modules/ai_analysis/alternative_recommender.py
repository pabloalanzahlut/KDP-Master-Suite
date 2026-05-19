"""
Alternative Recommender - Módulo 64 (IA)
=======================================
Sugiere fuentes alternativas de mayor autoridad cuando se vacía por baja calidad.

Este módulo corresponde al módulo IA #64 del plan de implementación.
Si vacías un lote de videos por "Baja Calidad", la IA busca y sugiere 
automáticamente 3 fuentes de mayor autoridad sobre el mismo tema.

Filosofía para principiantes:
Este módulo es como un "bibliotecario experto" que no solo te dice qué 
estarás perdiendo, sino qué MEJOR podrías conseguir en su lugar. En lugar 
de solo decir "Estás borrando videos de baja calidad", te dice:
"Si estás borrando estos 5 videos de introducción a Python básicos, 
te sugiero estos 3 cursos avanzados de instituciones reconocidas 
(Coursera, MIT OpenCourseWare, etc.) sobre el mismo tema."

Así transformas una acción de pérdida en una oportunidad de mejora.
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class AlternativeSuggestion:
    """Una sugerencia de fuente alternativa."""
    title: str
    url: str
    authority_score: float  # 0-10 (qué tan autoritativa es la fuente)
    relevance_score: float  # 0-10 (qué tan relacionada está con el tema original)
    description: str
    source_type: str  # curso, tutorial, documentación, libro, etc.


@dataclass
class AlternativeRecommendationResult:
    """Resultado de la recomendación de alternativas."""
    original_topic: str
    quality_reason: str  # por qué se considera baja calidad
    alternatives: List[AlternativeSuggestion]
    improvement_potential: str  # descripción de cómo mejora la situación
    confidence_score: float


class AlternativeRecommender:
    """
    Recomienda fuentes alternativas de mayor autoridad.
    
    Este módulo implementa la funcionalidad de:
    - Recomendador de Alternativas (del IA.txt)
    - Cuando se vacía por baja calidad, sugiere fuentes mejores
    - Busca contenido de mayor autoridad sobre el mismo tema
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        """
        Inicializa el recomendador de alternativas.
        
        Args:
            ai_client: Cliente IA para análisis profundo. Si es None, usa fallback.
        """
        self.ai_client = ai_client or OllamaAIClient()
        
        # Fuentes de autoridad predefinidas para fallback
        self.authoritative_sources = {
            'programming': [
                ('MIT OpenCourseWare', 'https://ocw.mit.edu', 9.5),
                ('Stanford CS Education', 'https://cs.stanford.edu/education', 9.0),
                ('Coursera', 'https://www.coursera.org', 8.5),
                ('edX', 'https://www.edx.org', 8.5),
                ('freeCodeCamp', 'https://www.freecodecamp.org', 8.0),
                ('Mozilla Developer Network', 'https://developer.mozilla.org', 9.0)
            ],
            'data_science': [
                ('Stanford Statistics', 'https://statistics.stanford.edu', 9.5),
                ('Harvard Data Science Initiative', 'https://dsi.harvard.edu', 9.0),
                ('Coursera Data Science', 'https://www.coursera.org/business/data-science', 8.5),
                ('Kaggle Learn', 'https://www.kaggle.com/learn', 8.0),
                ('Google AI Education', 'https://ai.google/education', 9.0)
            ],
            'business': [
                ('Harvard Business Review', 'https://hbr.org', 9.5),
                ('Wharton Online', 'https://online.wharton.upenn.edu', 9.0),
                ('MIT Sloan Management', 'https://sloanreview.mit.edu', 9.0),
                ('Coursera Business', 'https://www.coursera.org/business/management', 8.5),
                ('LinkedIn Learning', 'https://www.linkedin.com/learning', 8.0)
            ],
            'health': [
                ('Mayo Clinic', 'https://www.mayoclinic.org', 9.5),
                ('Johns Hopkins Medicine', 'https://www.hopkinsmedicine.org', 9.5),
                ('CDC Public Health', 'https://www.cdc.gov/publichealthgateway/', 9.0),
                ('WHO Training', 'https://www.who.int/training', 9.0),
                ('Coursera Health', 'https://www.coursera.org/health', 8.5)
            ],
            'general': [
                ('TED Talks', 'https://www.ted.com/talks', 9.0),
                ('Khan Academy', 'https://www.khanacademy.org', 9.5),
                ('MIT OpenCourseWare', 'https://ocw.mit.edu', 9.5),
                ('Stanford Online', 'https://online.stanford.edu', 9.0),
                ('Coursera', 'https://www.coursera.org', 8.5),
                ('edX', 'https://www.edx.org', 8.5)
            ]
        }
        
        logger.info("AlternativeRecommender inicializado")

    def recommend_alternatives(
        self,
        items_to_clear: List[Any],
        quality_reason: str,
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> AlternativeRecommendationResult:
        """
        Recomienda fuentes alternativas cuando se vacía por baja calidad.
        
        Args:
            items_to_clear: Lista de items que se van a borrar.
            quality_reason: Razón por la que se considera baja calidad.
            metadata_map: Metadatos opcionales de cada item.

        Returns:
            AlternativeRecommendationResult con las sugerencias.
        """
        try:
            if not items_to_clear or not quality_reason:
                return self._empty_result()
            
            # Determinar el tema principal del contenido a borrar
            original_topic = self._extract_main_topic(items_to_clear, metadata_map)
            
            # Si la razón es específicamente "baja calidad" o similar, buscar alternativas
            if self._is_quality_related_reason(quality_reason):
                if self.ai_client.is_available():
                    alternatives = self._generate_ai_alternatives(
                        original_topic, quality_reason, items_to_clear, metadata_map
                    )
                    confidence_score = 0.8
                else:
                    alternatives = self._generate_fallback_alternatives(
                        original_topic, quality_reason
                    )
                    confidence_score = 0.6
                
                # Generar descripción de mejora potencial
                improvement = self._describe_improvement_potential(
                    original_topic, alternatives, quality_reason
                )
                
                return AlternativeRecommendationResult(
                    original_topic=original_topic,
                    quality_reason=quality_reason,
                    alternatives=alternatives[:3],  # Top 3 alternativas
                    improvement_potential=improvement,
                    confidence_score=confidence_score
                )
            else:
                # Si no es razón de calidad, no dar alternativas
                return AlternativeRecommendationResult(
                    original_topic=original_topic,
                    quality_reason=quality_reason,
                    alternatives=[],
                    improvement_potential="No se detectó razón de calidad relacionada",
                    confidence_score=0.5
                )
                
        except Exception as e:
            logger.error(f"Error generando recomendaciones de alternativas: {e}")
            return self._empty_result()

    def _generate_ai_alternatives(
        self,
        topic: str,
        quality_reason: str,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> List[AlternativeSuggestion]:
        """Genera alternativas usando IA."""
        try:
            # Preparar contexto de los items a borrar
            items_context = self._get_items_context_summary(items, metadata_map, max_items=3)
            
            prompt = f"""
Eres un experto en curación de contenido educativo y profesional. 
Tu tarea es recomendar fuentes de alta autoridad y calidad sobre un tema específico, 
para reemplazar contenido que se considera de baja calidad.

Tema original: {topic}
Razón de baja calidad: {quality_reason}
Contexto del contenido a borrar: {items_context}

Genera exactamente 3 recomendaciones de fuentes alternativas que:
1. Sean sobre el mismo tema: "{topic}"
2. Tenga claramente mayor autoridad y calidad que el contenido a borrar
3. Sean recursos reputados (instituciones educativas, expertos reconocidos, plataformas acreditadas)
4. Incluyan título, URL o fuente, breve descripción y por qué son mejores

Responde SOLO con JSON en este formato:
[
  {{
    "title": "Título del recurso alternativo",
    "url": "https://ejemplo.com/recurso",
    "authority_score": 9.0,
    "relevance_score": 8.5,
    "descripcion": "Breve descripción de qué trata el recurso y por qué es mejor",
    "fuente_tipo": "curso/tutorial/documentación/libro/etc"
  }},
  {{
    "title": "Segundo recurso alternativo",
    "url": "https://ejemplo2.com/recurso",
    "authority_score": 9.2,
    "relevance_score": 9.0,
    "descripcion": "Breve descripción de qué trata el recurso y por qué es mejor",
    "fuente_tipo": "curso/tutorial/documentación/libro/etc"
  }},
  {{
    "title": "Tercer recurso alternativo",
    "url": "https://ejemplo3.com/recurso",
    "authority_score": 8.8,
    "relevance_score": 8.0,
    "descripcion": "Breve descripción de qué trata el recurso y por qué es mejor",
    "fuente_tipo": "curso/tutorial/documentación/libro/etc"
  }}
]

Asegúrate de que las puntuaciones sean realistas (0-10) y que las URLs sean accesibles.
"""
            
            response = self.ai_client.generate(
                prompt=prompt,
                system="Eres un experto en curación de contenido y evaluación de calidad educativa. "
                       "Recomiendas recursos de alta autoridad y valor educativo legítimo.",
                temperature=0.4
            )
            
            # Procesar respuesta JSON
            import json
            import re
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                alternatives_data = json.loads(json_match.group())
                alternatives = []
                for alt_data in alternatives_data:
                    alternatives.append(AlternativeSuggestion(
                        title=str(alt_data.get('title', 'Recurso alternativo')),
                        url=str(alt_data.get('url', '')),
                        authority_score=float(alt_data.get('authority_score', 7.0)),
                        relevance_score=float(alt_data.get('relevance_score', 7.0)),
                        description=str(alt_data.get('descripcion', '')),
                        source_type=str(alt_data.get('fuente_tipo', 'recurso'))
                    ))
                return alternatives
            else:
                # Fallback si no se puede parsear JSON
                logger.warning("No se pudo parsear respuesta JSON de IA, usando fallback")
                return self._generate_fallback_alternatives(topic, quality_reason)
                
        except Exception as e:
            logger.warning(f"Error en generación IA de alternativas: {e}")
            return self._generate_fallback_alternatives(topic, quality_reason)

    def _generate_fallback_alternatives(
        self,
        topic: str,
        quality_reason: str
    ) -> List[AlternativeSuggestion]:
        """Genera alternativas de fallback usando fuentes predefinidas."""
        # Determinar categoría del tema
        category = self._categorize_topic(topic)
        
        # Obtener fuentes autoritativas para esa categoría
        sources = self.authoritative_sources.get(category, self.authoritative_sources['general'])
        
        alternatives = []
        for i, (source_name, base_url, authority) in enumerate(sources[:3]):
            # Generar una URL específica basada en el tema
            specific_url = self._generate_specific_url(base_url, topic, source_name)
            
            alternatives.append(AlternativeSuggestion(
                title=f"{source_name}: Curso avanzado de {topic.title()}",
                url=specific_url,
                authority_score=authority,
                relevance_score=8.0 - (i * 0.3),  # Ligera disminución en relevancia
                description=f"Recurso de alta calidad de {source_name} sobre {topic}. "
                          f"Recomendado como alternativa superior a contenido de baja calidad.",
                source_type="curso"
            ))
        
        return alternatives

    def _extract_main_topic(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> str:
        """Extrae el tema principal de los items a borrar."""
        if not items:
            return "contenido general"
        
        # Recopilar texto de todos los items
        all_text = ""
        for item in items:
            url = self._extract_url(item)
            text = ""
            
            if metadata_map and url in metadata_map:
                title = metadata_map[url].get('title', '')
                desc = metadata_map[url].get('description', '')
                text = f"{title} {desc}".lower()
            elif hasattr(item, 'title') and hasattr(item, 'description'):
                text = f"{item.title} {item.description}".lower()
            elif isinstance(item, dict):
                title = item.get('title', '')
                desc = item.get('description', '')
                text = f"{title} {desc}".lower()
            
            if text:
                all_text += " " + text
        
        if not all_text.strip():
            return "contenido general"
        
        # Extraer temas usando heurísticas
        topic_keywords = {
            'programación': ['programación', 'coding', 'python', 'javascript', 'java', 'c++', 'software', 'desarrollo'],
            'datos': ['datos', 'data', 'análisis', 'analysis', 'estadística', 'statistics', 'machine learning', 'ml'],
            'negocios': ['negocio', 'business', 'marketing', 'finanzas', 'finance', 'emprendimiento', 'emprendimiento', 'startup', 'management'],
            'salud': ['salud', 'health', 'medicina', 'medical', 'fitness', 'ejercicio', 'nutrition', 'nutrición'],
            'derecho': ['derecho', 'law', 'legal', 'jurídico', 'regulación', 'regulation', 'compliance'],
            'educación': ['educación', 'education', 'teaching', 'enseñanza', 'tutorial', 'curso', 'course', 'capacitación'],
            'tecnología': ['tecnología', 'technology', 'IA', 'inteligencia artificial', 'ai', 'blockchain', 'cloud', 'computación'],
            'diseño': ['diseño', 'design', 'ui', 'ux', 'gráfico', 'graphic', 'fotografía', 'photography', 'ilustración'],
            'idiomas': ['idiomas', 'language', 'inglés', 'english', 'español', 'spanish', 'francés', 'french', 'alemán', 'german']
        }
        
        topic_scores = {}
        for topic_name, keywords in topic_keywords.items():
            score = sum(1 for keyword in keywords if keyword in all_text)
            if score > 0:
                topic_scores[topic_name] = score
        
        if topic_scores:
            # Devolver el tema con mayor puntuación
            main_topic = max(topic_scores.items(), key=lambda x: x[1])[0]
            return main_topic
        else:
            return "contenido general"

    def _categorize_topic(self, topic: str) -> str:
        """Categoriza un tema para seleccionar el conjunto apropiado de fuentes."""
        topic_lower = topic.lower()
        
        if any(word in topic_lower for word in ['programación', 'coding', 'software', 'desarrollo', 'python', 'java', 'javascript']):
            return 'programming'
        elif any(word in topic_lower for word in ['datos', 'data', 'análisis', 'analysis', 'estadística', 'statistics', 'machine learning', 'ml']):
            return 'data_science'
        elif any(word in topic_lower for word in ['negocio', 'business', 'marketing', 'finanzas', 'finance', 'emprendimiento', 'startup', 'management']):
            return 'business'
        elif any(word in topic_lower for word in ['salud', 'health', 'medicina', 'medical', 'fitness', 'nutrición']):
            return 'health'
        else:
            return 'general'

    def _generate_specific_url(
        self,
        base_url: str,
        topic: str,
        source_name: str
    ) -> str:
        """Genera una URL específica basada en la fuente base y el tema."""
        # Limpiar el tema para usar en URL
        clean_topic = topic.lower().replace(' ', '-')
        
        # Algunas transformaciones comunes para sitios educativos
        if 'mit' in source_name.lower() or 'opencourseware' in base_url.lower():
            return f"{base_url}/courses/{topic.replace(' ', '_')}/"
        elif 'coursera' in base_url.lower():
            return f"{base_url}/search?query={topic.replace(' ', '%20')}"
        elif 'edx' in base_url.lower():
            return f"{base_url}/search?q={topic.replace(' ', '%20')}"
        elif 'khan' in source_name.lower():
            return f"{base_url}/search?page_search_query={topic.replace(' ', '%20')}"
        elif 'ted' in source_name.lower():
            return f"{base_url}/search?q={topic.replace(' ', '%20')}"
        else:
            # URL genérica
            return f"{base_url}/{clean_topic}/"

    def _describe_improvement_potential(
        self,
        topic: str,
        alternatives: List[AlternativeSuggestion],
        quality_reason: str
    ) -> str:
        """Describe el potencial de mejora al usar las alternativas sugeridas."""
        if not alternatives:
            return "No se sugirieron alternativas de mejora."
        
        # Contar cuántas alternativas tienen alta autoridad
        high_authority_count = sum(1 for alt in alternatives if alt.authority_score >= 8.5)
        high_relevance_count = sum(1 for alt in alternatives if alt.relevance_score >= 8.0)
        
        if high_authority_count >= 2 and high_relevance_count >= 2:
            return (f"Sustituir contenido de baja calidad por estas alternativas "
                    f"elevará significativamente la calidad y autoridad de tu base de conocimiento "
                    f"sobre {topic}, proporcionando información más precisa y actualizada.")
        elif alternatives:
            return (f"Estas alternativas ofrecen opciones de mayor calidad para estudiar {topic}, "
                    f"lo que podría mejorar tu comprensión y aplicación práctica del tema.")
        else:
            return "Considerar buscar contenido de fuentes más autoritativas sobre este tema."

    def _is_quality_related_reason(self, reason: str) -> bool:
        """Determina si la razón está relacionada con calidad."""
        quality_indicators = [
            'calidad', 'quality', 'baja', 'low', 'pobre', 'poor',
            'irrelevante', 'irrelevant', 'obsoleto', 'obsolete',
            'antiguo', 'old', 'desactualizado', 'outdated',
            'superficial', 'superficial', 'incompleto', 'incomplete',
            'error', 'mistake', 'incorrecto', 'incorrect'
        ]
        
        reason_lower = reason.lower()
        return any(indicator in reason_lower for indicator in quality_indicators)

    def _get_items_context_summary(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]],
        max_items: int = 3
    ) -> List[str]:
        """Obtiene un resumen del contexto de los items para el prompt de IA."""
        contexts = []
        count = 0
        
        for item in items:
            if count >= max_items:
                break
            
            url = self._extract_url(item)
            text = ""
            
            if metadata_map and url in metadata_map:
                title = metadata_map[url].get('title', '')
                if title:
                    text = title
            elif hasattr(item, 'title'):
                text = item.title
            elif isinstance(item, dict):
                text = item.get('title', '')
            
            if text and len(text.strip()) > 5:
                contexts.append(f"- {text.strip()}")
                count += 1
        
        return contexts

    def _empty_result(self) -> AlternativeRecommendationResult:
        """Resultado vacío."""
        return AlternativeRecommendationResult(
            original_topic="",
            quality_reason="",
            alternatives=[],
            improvement_potential="No hay items para analizar o razón no proporcionada",
            confidence_score=0.0
        )


def create_alternative_recommender() -> AlternativeRecommender:
    """Factory function."""
    return AlternativeRecommender()