"""
Loss Executive Summary - Módulo 59 (IA)
======================================
Genera un resumen ejecutivo del contenido perdido al vaciar la cola.

Este módulo corresponde al módulo IA #59 del plan de implementación.
Al vaciar, la IA genera un párrafo breve: "Has descartado aproximadamente 
14 horas de contenido sobre Estrategias Amazon Ads".

Filosofía para principiantes:
Este módulo es como un "contador de contenido" que te dice exactamente
qué estás perdiendo cuando borras la cola. En lugar de decir "borraste 50 videos",
te dice "perdiste 14 horas de conocimiento sobre X tema".

Caso de uso real:
================
Vas a vaciar 30 videos. En lugar de un genérico "Se eliminaron 30 items",
este módulo te dice: "Has descartado aproximadamente 8.5 horas de contenido 
sobre Estrategias de Inversión y Análisis de Mercado".

Así te das cuenta REALMENTE de lo que estás perdiendo y puedes decidir
si realmente vale la pena borrarlo.
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class LossSummaryResult:
    """Resultado del resumen ejecutivo de pérdida."""
    total_items: int
    total_duration_hours: float
    total_size_gb: float
    main_topics: List[str]
    summary_paragraph: str
    confidence_score: float
    language: str = "es"


class LossExecutiveSummary:
    """
    Genera un resumen ejecutivo del contenido perdido al vaciar.
    
    Este módulo implementa la funcionalidad de:
    - Resumen Ejecutivo de Pérdida (del IA.txt)
    - Genera párrafo breve sobre qué se está perdiendo
    - Cuantifica la pérdida en horas y GB
    - Identifica los temas principales perdidos
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        """
        Inicializa el generador de resúmenes de pérdida.
        
        Args:
            ai_client: Cliente IA para análisis profundo. Si es None, usa fallback.
        """
        self.ai_client = ai_client or OllamaAIClient()
        logger.info("LossExecutiveSummary inicializado")

    def generate_loss_summary(
        self,
        items_to_clear: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> LossSummaryResult:
        """
        Genera un resumen ejecutivo del contenido que se va a perder.
        
        Args:
            items_to_clear: Lista de items que se van a borrar.
            metadata_map: Metadatos opcionales de cada item.

        Returns:
            LossSummaryResult con el resumen de pérdida.
        """
        try:
            if not items_to_clear:
                return self._empty_result()
            
            # Calcular métricas básicas
            total_items = len(items_to_clear)
            total_duration_hours = self._calculate_total_duration(items_to_clear, metadata_map) / 3600
            total_size_gb = self._calculate_total_size(items_to_clear, metadata_map) / (1024 * 1024 * 1024)
            
            # Extraer temas principales
            main_topics = self._extract_main_topics(items_to_clear, metadata_map)
            
            # Generar párrafo resumen
            if self.ai_client.is_available() and len(items_to_clear) > 0:
                summary_paragraph = self._generate_ai_summary(
                    items_to_clear, metadata_map, total_items, total_duration_hours, total_size_gb, main_topics
                )
                confidence_score = 0.85
            else:
                summary_paragraph = self._generate_fallback_summary(
                    total_items, total_duration_hours, total_size_gb, main_topics
                )
                confidence_score = 0.65
            
            return LossSummaryResult(
                total_items=total_items,
                total_duration_hours=total_duration_hours,
                total_size_gb=total_size_gb,
                main_topics=main_topics,
                summary_paragraph=summary_paragraph,
                confidence_score=confidence_score
            )
            
        except Exception as e:
            logger.error(f"Error generando resumen de pérdida: {e}")
            return self._empty_result()

    def _generate_ai_summary(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]],
        total_items: int,
        total_duration_hours: float,
        total_size_gb: float,
        main_topics: List[str]
    ) -> str:
        """Genera resumen usando IA."""
        try:
            # Preparar muestra de contenido para el prompt
            sample_texts = self._get_sample_content(items, metadata_map, max_samples=5)
            
            prompt = f"""
Genera un resumen ejecutivo en español sobre el contenido que se va a perder al vaciar la cola.

Datos cuantitativos:
- Número de videos: {total_items}
- Duración total: {total_duration_hours:.1f} horas
- Tamaño total: {total_size_gb:.2f} GB
- Temas principales detectados: {', '.join(main_topics) if main_topics else 'No detectados'}

Muestra de contenido a perder:
{chr(10).join([f"- {text}" for text in sample_texts])}

Genera un párrafo breve (máximo 2 oraciones) en español que cuantifique la pérdida 
de manera significativa y contextualizada. Ejemplos:
"Has descartado aproximadamente 14 horas de contenido sobre Estrategias Amazon Ads"
"Estás a punto de perder 8.5 horas de conocimientos sobre técnicas de negociación avanzada"

El resumen debe ser informativo, impactante y ayudar al usuario a tomar una decisión consciente.
"""
            
            response = self.ai_client.generate(
                prompt=prompt,
                system="Eres un experto en síntesis de información y comunicación de riesgos. "
                       "Generas resúmenes ejecutivos claros, concisos e impactantes en español.",
                temperature=0.4
            )
            
            # Limpiar y devolver el resumen
            summary = response.strip()
            # Asegurar que termine con punto
            if summary and not summary.endswith('.'):
                summary += '.'
            return summary
            
        except Exception as e:
            logger.warning(f"Error en resumen IA, usando fallback: {e}")
            return self._generate_fallback_summary(
                total_items, total_duration_hours, total_size_gb, main_topics
            )

    def _generate_fallback_summary(
        self,
        total_items: int,
        total_duration_hours: float,
        total_size_gb: float,
        main_topics: List[str]
    ) -> str:
        """Genera resumen de fallback cuando IA no está disponible."""
        if total_items == 0:
            return "No hay contenido para perder."
        
        # Construir resumen basado en lo que esté disponible
        parts = []
        
        if total_duration_hours > 0:
            hours_phrase = f"{total_duration_hours:.1f} hora" if total_duration_hours == 1.0 else f"{total_duration_hours:.1f} horas"
            parts.append(f"aproximadamente {hours_phrase} de contenido")
        
        if total_size_gb > 0:
            gb_phrase = f"{total_size_gb:.2f} GB"
            parts.append(f"{gb_phrase} de datos")
        
        if main_topics:
            if len(main_topics) == 1:
                topic_phrase = f"sobre {main_topics[0]}"
            elif len(main_topics) == 2:
                topic_phrase = f"sobre {main_topics[0]} y {main_topics[1]}"
            else:
                topic_phrase = f"sobre {', '.join(main_topics[:-1])} y {main_topics[-1]}"
            parts.append(topic_phrase)
        
        if not parts:
            return f"Has descartado {total_items} video{'s' if total_items != 1 else ''}."
        
        # Construir frase final
        if len(parts) == 1:
            detail = parts[0]
        elif len(parts) == 2:
            detail = f"{parts[0]} y {parts[1]}"
        else:
            detail = f"{', '.join(parts[:-1])}, y {parts[-1]}"
        
        return f"Has descartado aproximadamente {detail}."

    def _empty_result(self) -> LossSummaryResult:
        """Resultado vacío."""
        return LossSummaryResult(
            total_items=0,
            total_duration_hours=0.0,
            total_size_gb=0.0,
            main_topics=[],
            summary_paragraph="No hay contenido en la cola para analizar",
            confidence_score=0.0
        )

    def _calculate_total_duration(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> float:
        """Calcula la duración total en segundos."""
        total_seconds = 0.0
        for item in items:
            url = self._extract_url(item)
            duration = 0
            
            if metadata_map and url in metadata_map:
                duration = metadata_map[url].get('duration', 0)
            elif hasattr(item, 'duration_seconds'):
                duration = item.duration_seconds
            elif isinstance(item, dict):
                duration = item.get('duration_seconds', 0)
            
            total_seconds += float(duration)
        
        return total_seconds

    def _calculate_total_size(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> float:
        """Calcula el tamaño total en bytes."""
        total_bytes = 0.0
        for item in items:
            url = self._extract_url(item)
            size_mb = 0
            
            if metadata_map and url in metadata_map:
                size_mb = metadata_map[url].get('size_mb', 0)
            elif hasattr(item, 'file_size_mb'):
                size_mb = item.file_size_mb
            elif isinstance(item, dict):
                size_mb = item.get('file_size_mb', 0)
            
            total_bytes += float(size_mb) * 1024 * 1024  # Convertir MB a bytes
        
        return total_bytes

    def _extract_main_topics(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> List[str]:
        """Extrae los temas principales del contenido que se va a perder."""
        topic_counter = {}
        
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
            
            if not text:
                continue
            
            # Extraer palabras clave como temas
            topics = self._extract_topics_from_text(text)
            for topic in topics:
                topic_counter[topic] = topic_counter.get(topic, 0) + 1
        
        # Ordenar por frecuencia y devolver los top 5
        sorted_topics = sorted(topic_counter.items(), key=lambda x: x[1], reverse=True)
        return [topic for topic, count in sorted_topics[:5]]

    def _extract_topics_from_text(self, text: str) -> List[str]:
        """Extrae temas de un texto usando heurísticas simples."""
        # En un sistema real, esto usaría NER o topic modeling
        # Por ahora, buscamos palabras clave predefinidas
        
        topic_keywords = {
            'estrategias': ['estrategia', 'strategy', 'plan', 'planificación'],
            'marketing': ['marketing', 'publicidad', 'ads', 'campaña', 'branding'],
            'finanzas': ['finanzas', 'dinero', 'inversión', 'trading', 'bolsa', 'economía'],
            'salud': ['salud', 'medicina', 'health', 'doctor', 'tratamiento', 'bienestar'],
            'legal': ['legal', 'ley', 'jurídico', 'regulación', 'cumplimiento', 'normativa'],
            'educación': ['educación', 'curso', 'tutorial', 'aprendizaje', 'capacitación', 'clase'],
            'tecnología': ['tecnología', 'software', 'programación', 'desarrollo', 'IA', 'inteligencia artificial'],
            'negocios': ['negocio', 'emprendimiento', 'startup', 'empresa', 'gestión', 'liderazgo'],
            'deporte': ['deporte', 'fitness', 'entrenamiento', 'ejercicio', 'atleta', 'competencia'],
            'entretenimiento': ['entretenimiento', 'movie', 'película', 'serie', 'show', 'música', 'juego']
        }
        
        found_topics = set()
        text_lower = text.lower()
        
        for topic, keywords in topic_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    found_topics.add(topic)
                    break  # Solo contar una vez por tema
        
        return list(found_topics)

    def _get_sample_content(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]],
        max_samples: int = 5
    ) -> List[str]:
        """Obtiene una muestra de contenido para el prompt de IA."""
        samples = []
        count = 0
        
        for item in items:
            if count >= max_samples:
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
                samples.append(text.strip())
                count += 1
        
        return samples

    def _extract_url(self, item: Any) -> str:
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''


def create_loss_executive_summary() -> LossExecutiveSummary:
    """Factory function."""
    return LossExecutiveSummary()