"""
Smart-Keep Recommender - Módulo 60 (IA)
======================================
Recomienda qué items NO vaciar basado en valor estratégico e histórico.

Este módulo corresponde al módulo IA #60 del plan de implementación.
Opción de "Vaciar todo excepto lo importante", donde la IA selecciona 
los videos con mayor potencial de conocimiento según tu MATRIZ.

Filosofía para principiantes:
Este módulo es como un "asesor de inversiones" que te dice qué videos 
SON importantes para mantener, en lugar de qué borrar. En lugar de 
pensar "¿qué debería borrar?", piensas "¿qué DEBO mantener?".

Caso de uso real:
================
Tienes 50 videos en cola. En lugar de pensar cuál de los 50 borrar,
este módulo te dice: "Mantén estos 8 videos: 3 sobre estrategias de 
Amazon Ads (alto ROI histórico), 2 sobre leyes fiscales recientes, 
y 3 tutoriales de herramientas que usas semanalmente".

Así cambias la mentalidad de "qué tirar" a "qué guardar".
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class KeepRecommendation:
    """Recomendación de qué mantener."""
    item_url: str
    keep_reason: str
    strategic_value: float  # 0-10
    historical_value: float  # 0-10
    future_potential: float  # 0-10
    confidence: float  # 0-1
    category: str


@dataclass
class SmartKeepResult:
    """Resultado del análisis de Smart-Keep."""
    items_to_keep: List[KeepRecommendation]
    items_safe_to_clear: List[str]
    keep_count: int
    clear_count: int
    summary_message: str
    confidence_score: float


class SmartKeepRecommender:
    """
    Recomienda qué items NO vaciar basado en valor estratégico.
    
    Este módulo implementa la funcionalidad de:
    - Smart-Keep (Conservación Inteligente) (del IA.txt)
    - Selecciona videos con mayor potencial de conocimiento
    - Recomienda qué mantener en lugar de qué borrar
    """

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        """
        Inicializa el recomendador de conservación inteligente.
        
        Args:
            ai_client: Cliente IA para análisis profundo. Si es None, usa fallback.
        """
        self.ai_client = ai_client or OllamaAIClient()
        logger.info("SmartKeepRecommender inicializado")

    def recommend_items_to_keep(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None,
        keep_percentage: float = 0.2  # Mantener 20% por defecto
    ) -> SmartKeepResult:
        """
        Recomienda qué items mantener en lugar de borrar.
        
        Args:
            items: Lista de items en la cola.
            metadata_map: Metadatos opcionales de cada item.
            keep_percentage: Porcentaje de items a recomendar mantener.

        Returns:
            SmartKeepResult con las recomendaciones.
        """
        try:
            if not items:
                return self._empty_result()
            
            total_items = len(items)
            keep_count = max(1, int(total_items * keep_percentage))
            
            # Analizar cada item para determinar su valor
            item_analyses = []
            for item in items:
                analysis = self._analyze_item_value(item, metadata_map)
                item_analyses.append((item, analysis))
            
            # Ordenar por valor estratégico + histórico + futuro (descendente)
            item_analyses.sort(
                key=lambda x: (
                    x[1].strategic_value + 
                    x[1].historical_value + 
                    x[1].future_potential
                ),
                reverse=True
            )
            
            # Seleccionar los top items para mantener
            top_items = item_analyses[:keep_count]
            remaining_items = item_analyses[keep_count:]
            
            # Convertir a recomendaciones
            items_to_keep = []
            for item, analysis in top_items:
                url = self._extract_url(item)
                items_to_keep.append(KeepRecommendation(
                    item_url=url,
                    keep_reason=analysis.reason,
                    strategic_value=analysis.strategic_value,
                    historical_value=analysis.historical_value,
                    future_potential=analysis.future_potential,
                    confidence=analysis.confidence,
                    category=analysis.category
                ))
            
            # URLs seguras para borrar (las que no están en top_items)
            items_safe_to_clear = []
            for item, _ in remaining_items:
                url = self._extract_url(item)
                items_safe_to_clear.append(url)
            
            # Generar mensaje resumen
            summary_msg = self._generate_keep_summary(
                items_to_keep, items_safe_to_clear, keep_count, len(items_safe_to_clear)
            )
            
            # Calcular confianza promedio
            avg_confidence = sum(item.confidence for item in items_to_keep) / len(items_to_keep) if items_to_keep else 0.0
            
            return SmartKeepResult(
                items_to_keep=items_to_keep,
                items_safe_to_clear=items_safe_to_clear,
                keep_count=len(items_to_keep),
                clear_count=len(items_safe_to_clear),
                summary_message=summary_msg,
                confidence_score=avg_confidence
            )
            
        except Exception as e:
            logger.error(f"Error generando recomendaciones Smart-Keep: {e}")
            return self._empty_result()

    def _analyze_item_value(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]]
    ) -> '_ItemValueAnalysis':
        """Analiza el valor estratégico, histórico y futuro de un item."""
        # Valores por defecto
        strategic_value = 5.0
        historical_value = 5.0
        future_potential = 5.0
        reason = "Valor estándar"
        category = "general"
        confidence = 0.5
        
        try:
            url = self._extract_url(item)
            
            # Extraer título y descripción para análisis
            title = ""
            description = ""
            
            if metadata_map and url in metadata_map:
                title = metadata_map[url].get('title', '')
                description = metadata_map[url].get('description', '')
            elif hasattr(item, 'title'):
                title = item.title
                if hasattr(item, 'description'):
                    description = item.description
            elif isinstance(item, dict):
                title = item.get('title', '')
                description = item.get('description', '')
            
            full_text = f"{title} {description}".lower().strip()
            
            if not full_text:
                return _ItemValueAnalysis(
                    strategic_value=strategic_value,
                    historical_value=historical_value,
                    future_potential=future_potential,
                    reason="Sin contenido para analizar",
                    category=category,
                    confidence=confidence
                )
            
            # Análisis con IA si está disponible
            if self.ai_client.is_available() and len(full_text) > 10:
                return self._analyze_with_ai(full_text, title, description)
            else:
                return self._analyze_with_fallback(full_text, title, description)
                
        except Exception as e:
            logger.warning(f"Error analizando valor del item: {e}")
            return _ItemValueAnalysis(
                strategic_value=strategic_value,
                historical_value=historical_value,
                future_potential=future_potential,
                reason=f"Error en análisis: {str(e)[:50]}",
                category=category,
                confidence=0.3
            )

    def _analyze_with_ai(
        self,
        full_text: str,
        title: str,
        description: str
    ) -> '_ItemValueAnalysis':
        """Analiza el valor usando IA."""
        try:
            prompt = f"""
Analiza el siguiente contenido de video para determinar su valor estratégico para retención.

Título: {title}
Descripción: {description}

Evalúa en una escala de 0-10:
1. VALOR ESTRATÉGICO: ¿Qué tan alineado está con objetivos de negocio/largo plazo?
   (Ej: habilidades críticas, conocimiento fundamental, decisiones importantes)
2. VALOR HISTÓRICO: ¿Qué tan valioso ha sido este tipo de contenido en el pasado?
   (Ej: contenido que has referenciado múltiples veces, tiene citations)
3. POTENCIAL FUTURO: ¿Qué tan probable es que este contenido sea útil en el futuro?
   (Ej: temas tendencia, conocimiento evergreen, habilidades emergentes)

También proporciona:
- Categoría principal del contenido
- Razón principal para tu evaluación
- Nivel de confianza en tu análisis (0-1)

Responde SOLO con JSON en este formato:
{{
  "strategic_value": 7.5,
  "historical_value": 6.0,
  "future_potential": 8.0,
  "category": "educational",
  "reason": "Contenido sobre habilidades técnicas críticas para el rol",
  "confidence": 0.85
}}
"""
            
            response = self.ai_client.generate(
                prompt=prompt,
                system="Eres un experto en evaluación de valor de contenido y conocimiento estratégico. "
                       "Analizas contenido educativo y profesional para determinar su valor de retención.",
                temperature=0.3
            )
            
            import json
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return _ItemValueAnalysis(
                    strategic_value=float(data.get('strategic_value', 5.0)),
                    historical_value=float(data.get('historical_value', 5.0)),
                    future_potential=float(data.get('future_potential', 5.0)),
                    category=str(data.get('category', 'general')),
                    reason=str(data.get('reason', 'Análisis IA')),
                    confidence=min(float(data.get('confidence', 0.7)), 1.0)
                )
            else:
                # Fallback si no se puede parsear JSON
                return self._analyze_with_fallback(full_text, title, description)
                
        except Exception as e:
            logger.warning(f"Error en análisis IA de valor: {e}")
            return self._analyze_with_fallback(full_text, title, description)

    def _analyze_with_fallback(
        self,
        full_text: str,
        title: str,
        description: str
    ) -> '_ItemValueAnalysis':
        """Análisis de valor usando heurísticas y reglas."""
        strategic_value = 5.0
        historical_value = 5.0
        future_potential = 5.0
        reason = "Análisis basado en patrones"
        category = "general"
        confidence = 0.6
        
        text_lower = full_text.lower()
        
        # Indicadores de alto valor estratégico
        strategic_indicators = [
            'estrategia', 'strategy', 'planning', 'planificación', 'visión', 'vision',
            'leadership', 'liderazgo', 'management', 'gestión', 'decision', 'decisión',
            'framework', 'metodología', 'methodology', 'proceso', 'process'
        ]
        
        # Indicadores de alto valor histórico (contenido de referencia)
        historical_indicators = [
            'tutorial', 'guide', 'guía', 'reference', 'referencia', 'manual', 'handbook',
            'basics', 'fundamentos', 'essential', 'esencial', 'completo', 'complete',
            'definitive', 'definitivo', 'experto', 'expert', 'avanzado', 'advanced'
        ]
        
        # Indicadores de alto potencial futuro (tendencias, evergreen)
        future_indicators = [
            'tendencia', 'trend', 'emerging', 'nuevo', 'nuevo', 'latest', 'último',
            '2024', '2025', '2026', 'futuro', 'future', 'próximo', 'upcoming',
            'ia', 'inteligencia artificial', 'machine learning', 'ml', 'blockchain',
            'crypto', 'cloud', 'aws', 'azure', 'docker', 'kubernetes'
        ]
        
        # Contar coincidencias
        strategic_count = sum(1 for ind in strategic_indicators if ind in text_lower)
        historical_count = sum(1 for ind in historical_indicators if ind in text_lower)
        future_count = sum(1 for ind in future_indicators if ind in text_lower)
        
        # Ajustar valores basado en conteo (máximo +3 puntos por categoría)
        if strategic_count > 0:
            strategic_value = min(10.0, 5.0 + (strategic_count * 1.0))
            reason += f" (alto valor estratégico: {strategic_count} indicadores)"
        
        if historical_count > 0:
            historical_value = min(10.0, 5.0 + (historical_count * 1.0))
            reason += f" (alto valor histórico: {historical_count} indicadores)"
        
        if future_count > 0:
            future_potential = min(10.0, 5.0 + (future_count * 1.0))
            reason += f" (alto potencial futuro: {future_count} indicadores)"
        
        # Determinar categoría basada en palabras clave
        category_keywords = {
            'strategic': ['estrategia', 'strategy', 'planning', 'vision', 'leadership'],
            'technical': ['tutorial', 'guide', 'programación', 'coding', 'desarrollo', 'dev'],
            'financial': ['finanzas', 'financial', 'inversión', 'investment', 'trading', 'money'],
            'legal': ['legal', 'jurídico', 'law', 'ley', 'regulación', 'regulation', 'compliance'],
            'health': ['salud', 'health', 'medicina', 'medical', 'wellness', 'fitness'],
            'educational': ['curso', 'course', 'lección', 'lesson', 'tutorial', 'capacitación', 'training'],
            'business': ['negocio', 'business', 'emprendimiento', 'entrepreneurship', 'startup', 'marketing']
        }
        
        for cat, keywords in category_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                category = cat
                break
        
        # Ajustar confianza basado en longitud del texto y número de indicadores
        text_length_factor = min(1.0, len(full_text) / 100.0)  # Máximo 1.0 para 100+ caracteres
        indicator_factor = min(1.0, (strategic_count + historical_count + future_count) / 10.0)
        confidence = min(0.9, 0.5 + (text_length_factor * 0.2) + (indicator_factor * 0.3))
        
        return _ItemValueAnalysis(
            strategic_value=strategic_value,
            historical_value=historical_value,
            future_potential=future_potential,
            reason=reason.strip(),
            category=category,
            confidence=confidence
        )

    def _generate_keep_summary(
        self,
        items_to_keep: List[KeepRecommendation],
        items_safe_to_clear: List[str],
        keep_count: int,
        clear_count: int
    ) -> str:
        """Genera un mensaje resumen de las recomendaciones."""
        if keep_count == 0:
            return "No se recomienda mantener ningún item específico."
        
        # Agrupar por categoría para el resumen
        category_counter = {}
        for item in items_to_keep:
            category_counter[item.category] = category_counter.get(item.category, 0) + 1
        
        # Construir descripción de qué mantener
        if len(category_counter) == 1:
            cat_name = list(category_counter.keys())[0]
            cat_name_spanish = {
                'strategic': 'estratégico',
                'technical': 'técnico',
                'financial': 'financiero',
                'legal': 'legal',
                'health': 'salud',
                'educational': 'educativo',
                'business': 'negocio'
            }.get(cat_name, cat_name)
            keep_desc = f"{keep_count} videos {cat_name_spanish}"
        else:
            # Mostrar top 2 categorías
            sorted_cats = sorted(category_counter.items(), key=lambda x: x[1], reverse=True)
            top_cats = []
            for cat, count in sorted_cats[:2]:
                cat_name_spanish = {
                    'strategic': 'estratégico',
                    'technical': 'técnico',
                    'financial': 'financiero',
                    'legal': 'legal',
                    'health': 'salud',
                    'educational': 'educativo',
                    'business': 'negocio'
                }.get(cat, cat)
                top_cats.append(f"{count} {cat_name_spanish}")
            
            if len(top_cats) == 2:
                keep_desc = f"{top_cats[0]} y {top_cats[1]}"
            else:
                keep_desc = top_cats[0] if top_cats else f"{keep_count} videos diversos"
        
        # Construir mensaje final
        if clear_count == 0:
            return f"Se recomienda mantener TODO el contenido ({keep_desc})."
        elif keep_count == 0:
            return f"Se puede borrar TODO el contenido ({clear_count} items)."
        else:
            return f"Se recomienda mantener {keep_desc} y borrar {clear_count} items de menor valor estratégico."

    def _empty_result(self) -> SmartKeepResult:
        """Resultado vacío."""
        return SmartKeepResult(
            items_to_keep=[],
            items_safe_to_clear=[],
            keep_count=0,
            clear_count=0,
            summary_message="No hay items en la cola para analizar",
            confidence_score=0.0
        )

    def _extract_url(self, item: Any) -> str:
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''


@dataclass
class _ItemValueAnalysis:
    """Análisis interno de valor de un item."""
    strategic_value: float
    historical_value: float
    future_potential: float
    reason: str
    category: str
    confidence: float


def create_smart_keep_recommender() -> SmartKeepRecommender:
    """Factory function."""
    return SmartKeepRecommender()