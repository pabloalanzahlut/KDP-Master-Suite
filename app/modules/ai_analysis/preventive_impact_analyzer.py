"""
Preventive Impact Analyzer - Módulo 67 (IA)
==========================================
Predice las consecuencias de vaciar la cola antes de ejecutar la acción.

Este módulo corresponde al módulo IA #67 del plan de implementación.
IA predice consecuencias de vaciar (ej: "Eliminarás 3 fuentes únicas críticas 
para [Categoría X]").

Filosofía para principiantes:
Este módulo es como un "adivino de consecuencias" que te muestra el futuro 
antes de que tomes una decisión. En lugar de descubrir después de borrar 
que perdiste algo valioso, te advierte ANTES: "Si borras estos videos, 
perderás acceso único a información sobre X tema que no encontrarás en 
ningún otro lugar".

Caso de uso real:
================
Estás a punto de vaciar 25 videos. En lugar de hacerlo a ciegas, 
este módulo te avisa: 
"Advertencia: Al vaciar esta cola, perderás acceso único a 3 fuentes 
críticas para [Categoría 7: Análisis Competitivo] que no tienes 
en ninguna otra parte de tu base de conocimiento."

Así puedes decidir si el beneficio de liberar espacio vale la pena 
perder ese conocimiento único, o si prefieres buscar alternativas 
antes de borrar.
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient
from app.modules.ai_analysis.redundancy_predictor import RedundancyPredictor

logger = logging.getLogger(__name__)


@dataclass
class PreventiveImpactResult:
    """Resultado del análisis preventivo de impacto."""
    unique_sources_at_risk: List[Dict[str, Any]]
    critical_categories_at_risk: List[str]
    impact_severity: str  # baja, media, alta, crítica
    warning_message: str
    recommendations: List[str]
    confidence_score: float


class PreventiveImpactAnalyzer:
    """
    Predice las consecuencias de vaciar la cola antes de ejecutar la acción.
    
    Este módulo implementa la funcionalidad de:
    - Análisis Preventivo de Impacto (del IA.txt)
    - Predice consecuencias de vaciar (ej: "Eliminarás 3 fuentes únicas críticas para [Categoría X]")
    """

    def __init__(self, 
                 ai_client: Optional[OllamaAIClient] = None,
                 redundancy_predictor: Optional[RedundancyPredictor] = None):
        """
        Inicializa el analizador preventivo de impacto.
        
        Args:
            ai_client: Cliente IA para análisis profundo.
            redundancy_predictor: Predictor de redundancia para verificar unicidad.
        """
        self.ai_client = ai_client or OllamaAIClient()
        self.redundancy_predictor = redundancy_predictor or RedundancyPredictor()
        logger.info("PreventiveImpactAnalyzer inicializado")

    def analyze_preventive_impact(
        self,
        items_to_clear: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> PreventiveImpactResult:
        """
        Analiza el impacto preventivo de vaciar ciertos items.
        
        Args:
            items_to_clear: Lista de items que se van a borrar.
            metadata_map: Metadatos opcionales de cada item.

        Returns:
            PreventiveImpactResult con el análisis de impacto preventivo.
        """
        try:
            if not items_to_clear:
                return self._empty_result()
            
            # Identificar items que son únicos (no redundantes)
            redundancy_result = self.redundancy_predictor.check_redundancy(
                items_to_clear, metadata_map
            )
            
            # Analizar qué hace único a cada item no redundante
            unique_items_analysis = self._analyze_unique_items(
                redundancy_result.unique_items, metadata_map
            )
            
            # Identificar fuentes únicas críticas en riesgo
            unique_sources_at_risk = self._identify_critical_unique_sources(
                unique_items_analysis
            )
            
            # Identificar categorías críticas en riesgo
            critical_categories_at_risk = self._identify_critical_categories_at_risk(
                unique_items_analysis, metadata_map
            )
            
            # Determinar severidad del impacto
            impact_severity = self._determine_impact_severity(
                unique_sources_at_risk, critical_categories_at_risk,
                len(items_to_clear), len(redundancy_result.redundant_items)
            )
            
            # Generar mensaje de advertencia
            warning_message = self._generate_warning_message(
                unique_sources_at_risk, critical_categories_at_risk, impact_severity
            )
            
            # Generar recomendaciones
            recommendations = self._generate_recommendations(
                unique_sources_at_risk, critical_categories_at_risk, impact_severity
            )
            
            # Calcular confianza
            confidence_score = self._calculate_confidence(
                items_to_clear, metadata_map, unique_sources_at_risk
            )
            
            return PreventiveImpactResult(
                unique_sources_at_risk=unique_sources_at_risk,
                critical_categories_at_risk=critical_categories_at_risk,
                impact_severity=impact_severity,
                warning_message=warning_message,
                recommendations=recommendations,
                confidence_score=confidence_score
            )
            
        except Exception as e:
            logger.error(f"Error en análisis preventivo de impacto: {e}")
            return self._empty_result()

    def _analyze_unique_items(
        self,
        unique_items: List[str],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> List[Dict[str, Any]]:
        """Analiza qué hace único a cada item identificado como no redundante."""
        if not unique_items:
            return []
        
        unique_analysis = []
        
        for url in unique_items:
            # Extraer información del item para análisis
            item_info = {
                'url': url,
                'title': '',
                'description': '',
                'category': '',
                'uniqueness_factors': []
            }
            
            # Obtener título y descripción
            if metadata_map and url in metadata_map:
                item_info['title'] = metadata_map[url].get('title', '')
                item_info['description'] = metadata_map[url].get('description', '')
                item_info['category'] = metadata_map[url].get('category', '')
            # TODO: Extraer de las propiedades del item si es necesario
            
            # Determinar factores de unicidad
            text_to_analyze = f"{item_info['title']} {item_info['description']}".lower()
            
            # Factores que podrían hacer algo único
            uniqueness_indicators = [
                ('exclusivo', 'Contenido marcado como exclusivo'),
                ('único', 'Contenido descrito como único'),
                ('original', 'Contenido original o primordial'),
                ('primicia', 'Contenido que podría ser una primicia'),
                ('investigación', 'Contenido basado en investigación original'),
                ('caso de estudio', 'Contenido que presenta un caso de estudio específico'),
                ('datos propietarios', 'Contenido que incluye datos propietarios'),
                ('metodología nueva', 'Contenido que presenta una metodología novel'),
                ('análisis profundo', 'Análisis en profundidad de un tema específico'),
                ('entrevista exclusiva', 'Contenido basado en entrevista exclusiva')
            ]
            
            for indicator, description in uniqueness_indicators:
                if indicator in text_to_analyze:
                    item_info['uniqueness_factors'].append(description)
            
            # Si no se encontraron factores específicos, analizar rareza temática
            if not item_info['uniqueness_factors']:
                rarity_score = self._calculate_topic_rarity(text_to_analyze)
                if rarity_score > 0.7:  # Temáticamente raro
                    item_info['uniqueness_factors'].append(
                        f"Tema poco común (rareza temática: {rarity_score:.2f})"
                    )
            
            unique_analysis.append(item_info)
        
        return unique_analysis

    def _identify_critical_unique_sources(
        self,
        unique_items_analysis: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Identifica qué fuentes únicas son críticas."""
        if not unique_items_analysis:
            return []
        
        critical_sources = []
        
        for item in unique_items_analysis:
            # Determinar criticidad basada en varios factores
            criticality_score = 0.0
            criticality_reasons = []
            
            # Factor 1: Número de factores de unicidad
            uniqueness_count = len(item['uniqueness_factors'])
            if uniqueness_count > 0:
                criticality_score += min(2.0, uniqueness_count * 0.5)
                if uniqueness_count >= 2:
                    criticality_reasons.append("Múltiples factores de unicidad")
            
            # Factor 2: Longitud y profundidad del contenido (indirectamente)
            title_len = len(item['title'])
            desc_len = len(item['description'])
            total_len = title_len + desc_len
            
            if total_len > 200:  # Contenido sustancial
                criticality_score += 1.0
                criticality_reasons.append("Contenido sustancial y detallado")
            elif total_len > 100:
                criticality_score += 0.5
            
            # Factor 3: Presencia de términos que indican valor crítico
            critical_indicators = [
                'crítico', 'vital', 'essential', 'fundamental', 'clave',
                'decisivo', 'determinante', 'importante', 'significativo',
                'revolucionario', 'innovador', 'pionero', 'breakthrough'
            ]
            
            text_to_check = f"{item['title']} {item['description']}".lower()
            critical_matches = sum(1 for ind in critical_indicators if ind in text_to_check)
            if critical_matches > 0:
                criticality_score += min(2.0, critical_matches * 0.5)
                criticality_reasons.append("Contiene terminología de valor crítico")
            
            # Factor 4: Especificidad temporal o geográfica
            specificity_indicators = [
                '2024', '2025', '2026',  # Reciente
                'local', 'regional', 'nacional', 'internacional',
                'estudio de caso', 'case study', 'análisis específico'
            ]
            
            specificity_matches = sum(1 for ind in specificity_indicators if ind in text_to_check)
            if specificity_matches > 0:
                criticality_score += min(1.5, specificity_matches * 0.3)
                criticality_reasons.append("Contenido específico temporal/geográficamente")
            
            # Si supera el umbral de criticidad, agregarlo a la lista crítica
            if criticality_score >= 2.5:
                item['criticality_score'] = criticality_score
                item['criticality_reasons'] = criticality_reasons
                critical_sources.append(item)
        
        # Ordenar por puntuación de criticidad (descendente)
        critical_sources.sort(key=lambda x: x['criticality_score'], reverse=True)
        
        return critical_sources

    def _identify_critical_categories_at_risk(
        self,
        unique_items_analysis: List[Dict[str, Any]],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> List[str]:
        """Identifica categorías temáticas críticas que están en riesgo."""
        if not unique_items_analysis:
            return []
        
        # Contador de items por categoría
        category_counter = {}
        
        for item in unique_items_analysis:
            category = item.get('category', '').lower()
            if not category:
                # Intentar inferir categoría del título/descripción
                text = f"{item['title']} {item['description']}".lower()
                category = self._infer_category_from_text(text)
            
            if category:
                category_counter[category] = category_counter.get(category, 0) + 1
        
        # Determinar qué categorías son críticas basado en:
        # 1. Número de items únicos en esa categoría
        # 2. Criticidad de esos items
        critical_categories = []
        
        for category, count in category_counter.items():
            # Obtener items de esta categoría
            category_items = [
                item for item in unique_items_analysis
                if item.get('category', '').lower() == category or
                   (not item.get('category') and self._infer_category_from_text(
                       f"{item['title']} {item['description']}".lower()
                   ) == category)
            ]
            
            # Calcular criticidad promedio de la categoría
            if category_items:
                avg_criticality = sum(
                    item.get('criticality_score', 0) for item in category_items
                ) / len(category_items)
                
                # Una categoría está en riesgo si:
                # 1. Tiene varios items únicos (>= 2), O
                # 2. Tiene items con alta criticidad individual (>= 3.0)
                if count >= 2 or avg_criticality >= 3.0:
                    critical_categories.append(category)
        
        return critical_categories

    def _infer_category_from_text(self, text: str) -> str:
        """Infiere la categoría temática a partir del texto."""
        category_keywords = {
            'legal': ['legal', 'jurídico', 'ley', 'regulación', 'compliance', 'court', 'court'],
            'medical': ['medical', 'medicina', 'health', 'salud', 'clínica', 'hospital', 'tratamiento'],
            'financial': ['financial', 'finanzas', 'economía', 'economy', 'inversión', 'investment', 'bolsa', 'stock', 'trading'],
            'educational': ['educational', 'educación', 'tutorial', 'curso', 'curso', 'lección', 'capacitación', 'training'],
            'technical': ['technical', 'técnico', 'tecnología', 'technology', 'programación', 'programming', 'coding', 'desarrollo', 'software', 'it'],
            'business': ['business', 'negocio', 'empresa', 'company', 'emprendimiento', 'entrepreneurship', 'startup', 'marketing', 'management', 'gestión'],
            'health': ['health', 'salud', 'fitness', 'ejercicio', 'nutrición', 'nutrition', 'wellness', 'bienestar'],
            'research': ['research', 'investigación', 'estudio', 'study', 'research', 'análisis', 'analysis', 'data', 'datos'],
            'news': ['news', 'noticias', 'actualidad', 'breaking', 'última hora', 'ultimas noticias'],
            'sports': ['sports', 'deporte', 'fútbol', 'football', 'baloncesto', 'basketball', 'tenis', 'tennis', 'olímpico', 'olympic'],
            'entertainment': ['entertainment', 'entretenimiento', 'música', 'music', 'película', 'movie', 'serie', 'show', 'videojuego', 'video game'],
            'politics': ['politics', 'política', 'gobierno', 'government', 'elección', 'election', 'votación', 'vote', 'congreso', 'congress', 'senado', 'senate'],
            'environment': ['environment', 'medio ambiente', 'ecología', 'ecology', 'clima', 'climate', 'sostenibilidad', 'sustainability', 'contaminación', 'pollution'],
            'arts': ['arts', 'arte', 'arte', 'painting', 'pintura', 'sculpture', 'escultura', 'danza', 'dance', 'teatro', 'theater', 'literatura', 'literature']
        }
        
        category_scores = {}
        for category, keywords in category_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                category_scores[category] = score
        
        if category_scores:
            # Devolver la categoría con mayor puntuación
            return max(category_scores.items(), key=lambda x: x[1])[0]
        return 'general'

    def _calculate_topic_rarity(self, text: str) -> float:
        """Calcula qué tan raro es un tema basado en su especificidad."""
        # En un sistema real, esto compararía con frecuencias históricas
        # Por ahora, usamos heurísticas de especificidad
        
        # Temas muy comunes (baja rareza)
        common_topics = [
            'noticias', 'news', 'actualidad', 'deporte', 'sports', 'fútbol', 'futbol',
            'entretenimiento', 'entertainment', 'música', 'music', 'película', 'movie',
            'tecnología', 'technology', 'noticia', 'noticia', 'vídeo', 'video'
        ]
        
        # Temas específicos/raros (alta rareza)
        rare_topics = [
            'investigación', 'research', 'estudio de caso', 'case study', 'análisis profundo',
            'metodología', 'methodology', 'primicia', 'exclusivo', 'exclusive', 'original',
            'datos propietarios', 'proprietary data', 'ensayo clínico', 'clinical trial',
            'análisis comparativo', 'comparative analysis', 'revisión sistemática', 'systematic review'
        ]
        
        common_score = sum(1 for topic in common_topics if topic in text)
        rare_score = sum(1 for topic in rare_topics if topic in text)
        
        # Normalizar a 0-1
        if common_score > 0 and rare_score == 0:
            return 0.2  # Poco raro
        elif rare_score > 0 and common_score == 0:
            return 0.8  # Bastante raro
        elif rare_score > 0 and common_score > 0:
            return 0.5 + (rare_score * 0.1)  # Algún raro entre común
        else:
            return 0.5  # Neutral

    def _determine_impact_severity(
        self,
        unique_sources: List[Dict[str, Any]],
        critical_categories: List[str],
        total_to_clear: int,
        redundant_count: int
    ) -> str:
        """Determina la severidad del impacto preventivo."""
        unique_count = len(unique_sources)
        critical_category_count = len(critical_categories)
        redundancy_ratio = redundant_count / total_to_clear if total_to_clear > 0 else 0
        
        # Lógica de severidad
        if unique_count >= 5 or critical_category_count >= 3:
            return "crítica"
        elif unique_count >= 3 or critical_category_count >= 2:
            return "alta"
        elif unique_count >= 1 or critical_category_count >= 1:
            return "media"
        else:
            return "baja"

    def _generate_warning_message(
        self,
        unique_sources: List[Dict[str, Any]],
        critical_categories: List[str],
        impact_severity: str
    ) -> str:
        """Genera el mensaje de advertencia preventiva."""
        if impact_severity == "baja":
            return "Impacto mínimo esperado: pérdida de contenido de bajo valor único."
        
        parts = []
        
        if unique_sources:
            unique_count = len(unique_sources)
            if unique_count == 1:
                source_desc = f"1 fuente única crítica"
            else:
                source_desc = f"{unique_count} fuentes únicas críticas"
            
            # Añadir detalles de las fuentes más críticas
            top_sources = unique_sources[:2]  # Top 2
            source_details = []
            for source in top_sources:
                title = source.get('title', 'Fuente sin título')
                if len(title) > 30:
                    title = title[:27] + "..."
                source_details.append(f'"{title}"')
            
            if source_details:
                parts.append(f"Perderás acceso a {source_desc} como {', '.join(source_details)}")
            else:
                parts.append(f"Perderás acceso a {source_desc}")
        
        if critical_categories:
            if len(critical_categories) == 1:
                cat_phrase = f"la categoría '{critical_categories[0]}'"
            elif len(critical_categories) == 2:
                cat_phrase = f"las categorías '{critical_categories[0]}' y '{critical_categories[1]}'"
            else:
                cat_phrase = f"las categorías {', '.join(critical_categories[:-1])} y '{critical_categories[-1]}'"
            
            parts.append(f"afectando gravemente a {cat_phrase}")
        
        if not parts:
            return f"Impacto {impact_severity} esperado al vaciar la cola."
        
        base_message = " ".join(parts)
        
        # Añadir contexto según severidad
        if impact_severity == "crítica":
            return f"⚠️ ADVERTENCIA CRÍTICA: {base_message}. Esta acción podría causar pérdida significativa de conocimiento único."
        elif impact_severity == "alta":
            return f"⚠️ ADVERTENCIA: {base_message}. Considere alternativas antes de proceder."
        elif impact_severity == "media":
            return f"ℹ️ NOTA: {base_message}. Evalúe si el beneficio justifica la pérdida."
        else:
            return base_message

    def _generate_recommendations(
        self,
        unique_sources: List[Dict[str, Any]],
        critical_categories: List[str],
        impact_severity: str
    ) -> List[str]:
        """Genera recomendaciones basadas en el análisis de impacto."""
        recommendations = []
        
        if impact_severity in ["crítica", "alta"]:
            recommendations.append("Considere hacer un backup selectivo de los items críticos antes de vaciar.")
            recommendations.append("Revise si existen alternativas para acceder a este contenido en el futuro.")
        
        if unique_sources:
            recommendations.append("Considere exportar selectivamente los items únicos más valiosos.")
            recommendations.append("Evalúe si estos items podrían tener valor histórico o de referencia.")
        
        if critical_categories:
            recommendations.append(f"Priorice la revisión de contenido en las categorías críticas: {', '.join(critical_categories)}.")
            recommendations.append("Considere aplicar filtros de protección a estas categorías en el futuro.")
        
        if impact_severity == "crítica":
            recommendations.append("RECOMENDACIÓN FUERTE: Reconsidere la acción de vaciado o aplique filtros selectivos extremos.")
        
        # Recomendación general si no hay otras
        if not recommendations:
            recommendations.append("Proceda con la acción estándar de vaciado.")
        
        return recommendations

    def _calculate_confidence(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]],
        unique_sources: List[Dict[str, Any]]
    ) -> float:
        """Calcula el nivel de confianza en el análisis preventivo."""
        if not items:
            return 0.0
        
        # Factores que aumentan la confianza:
        # 1. Proporción de items con metadata
        # 2. Claridad en la identificación de fuentes únicas
        # 3. Consistencia en los análisis
        
        items_with_metadata = 0
        for item in items:
            url = self._extract_url(item)
            if metadata_map and url in metadata_map:
                items_with_metadata += 1
        
        metadata_ratio = items_with_metadata / len(items) if items else 0
        
        # Factor de unicidad identificada
        uniqueness_factor = min(0.4, len(unique_sources) * 0.1)  # Máximo 0.4 para 4+ fuentes únicas
        
        # Factor de consistencia de análisis (basado en cantidad de datos)
        data_factor = min(0.3, len(items) * 0.01)  # Máximo 0.3 para 30+ items
        
        # Confidence base
        base_confidence = 0.3
        
        # Combinar factores
        confidence = base_confidence + metadata_ratio * 0.3 + uniqueness_factor + data_factor
        return min(confidence, 0.95)

    def _empty_result(self) -> PreventiveImpactResult:
        """Resultado vacío."""
        return PreventiveImpactResult(
            unique_sources_at_risk=[],
            critical_categories_at_risk=[],
            impact_severity="baja",
            warning_message="No hay items en la cola para analizar impacto preventivo",
            recommendations=["No hay análisis posible sin items en la cola"],
            confidence_score=0.0
        )

    def _extract_url(self, item: Any) -> str:
        """Extrae la URL de un item."""
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''


def create_preventive_impact_analyzer() -> PreventiveImpactAnalyzer:
    """Factory function."""
    return PreventiveImpactAnalyzer()