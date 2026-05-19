"""
Deleted Summary Generator - Módulo 70 (IA)
==========================================
Genera un resumen de lo que se borró y qué se perdió.

Este módulo corresponde al módulo IA #70 del plan de implementación.
Después de vaciado opcional, muestra: "Borraste 120 videos. 
Perdiste acceso a 3 tutoriales de programación, 1 documental histórico..."

Filosofía para principiantes:
Este módulo es como un "archivista consciente" que te muestra exactamente
qué perdiste al borrar, para que tomes decisiones más informadas en el futuro.
En lugar de preguntarte "¿Qué borré?", te muestra concretamente qué conocimiento,
habilidades o información dejaste de tener acceso inmediato.

Caso de uso real:
Borraste 80 videos de tu cola. Este módulo analiza qué contenido se perdió 
y muestra: "Perdiste acceso a: 5 tutoriales de Python (valor educativo: 8/10), 
2 documentales de ciencia (valor cultural: 7/10), 10 videos de noticias 
(valor temporal: 2/10). Te recomendado proteger tutoriales similares en el futuro."

Así aprendes de tus decisiones de borrado y mejora tu juicio sobre qué conservar.
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from collections import Counter, defaultdict
import json
import os
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class LostContentItem:
    """Item de contenido que se perdió al borrar."""
    identifier: str  # URL o identificador único
    title: str
    category: str  # Categoría temática
    value_score: float  # Valor estimado perdido (0-10)
    value_type: str  # Tipo de valor (educativo, entretenimiento, temporal, etc.)
    duration: Optional[float]  # Duración en segundos si aplica


@dataclass
class DeletedSummaryResult:
    """Resultado del resumen de lo borrado."""
    total_items_deleted: int
    total_lost_value: float  # Valor total perdido
    lost_by_category: Dict[str, int]  # Cuántos items perdidos por categoría
    lost_by_value_type: Dict[str, int]  # Cuántos items perdidos por tipo de valor
    detailed_losses: List[LostContentItem]  # Detalle de pérdidas significativas
    summary_message: str  # Mensaje resumen para el usuario
    learning_insights: List[str]  # Insights para mejorar futuras decisiones
    confidence_score: float  # Confianza en el análisis (0-1)


class DeletedSummaryGenerator:
    """
    Genera un resumen de lo que se borró y qué se perdió.
    
    Este módulo implementa la funcionalidad de:
    - Generación de Resumen de Contenido Borrado (del IA.txt)
    - Después de vaciado opcional, muestra qué se perdió
    - Ayuda a aprender de las decisiones de borrado
    """

    def __init__(self, data_dir: Optional[Path] = None):
        """
        Inicializa el generador de resúmenes de borrado.
        
        Args:
            data_dir: Directorio para guardar historial de análisis.
        """
        if data_dir is None:
            import sys
            if getattr(sys, 'frozen', False):
                base_dir = Path(sys.executable).parent
            else:
                base_dir = Path(__file__).parent.parent.parent.parent
            data_dir = base_dir / "data"
        
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.history_file = self.data_dir / "deleted_content_history.json"
        self._load_history()
        
        logger.info("DeletedSummaryGenerator inicializado")

    def _load_history(self):
        """Carga el historial de contenido borrado."""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except Exception as e:
                logger.warning(f"Error cargando historial de borrado: {e}")
                self.history = {"sessions": []}
        else:
            self.history = {"sessions": []}

    def _save_history(self):
        """Guarda el historial de contenido borrado."""
        try:
            # Mantener solo las últimas 50 sesiones
            if len(self.history["sessions"]) > 50:
                self.history["sessions"] = self.history["sessions"][-50:]
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error guardando historial de borrado: {e}")

    def generate_deleted_summary(
        self,
        deleted_items: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> DeletedSummaryResult:
        """
        Genera un resumen de lo que se borró y qué se perdió.
        
        Args:
            deleted_items: Lista de items que fueron borrados.
            metadata_map: Metadatos opcionales de cada item borrado.
            
        Returns:
            DeletedSummaryResult con el análisis de lo perdido.
        """
        try:
            if not deleted_items:
                return self._empty_result()
            
            # Analizar cada item borrado
            lost_items = []
            total_value = 0.0
            
            for item in deleted_items:
                lost_item = self._analyze_lost_item(item, metadata_map)
                if lost_item:
                    lost_items.append(lost_item)
                    total_value += lost_item.value_score
            
            # Categorizar pérdidas
            lost_by_category = Counter(item.category for item in lost_items)
            lost_by_value_type = Counter(item.value_type for item in lost_items)
            
            # Seleccionar detalles significativos (top 5 por valor)
            detailed_losses = sorted(lost_items, key=lambda x: x.value_score, reverse=True)[:5]
            
            # Generar mensaje resumen
            summary_message = self._generate_summary_message(
                len(deleted_items), total_value, lost_by_category, lost_by_value_type
            )
            
            # Generar insights de aprendizaje
            learning_insights = self._generate_learning_insights(
                lost_items, lost_by_category, lost_by_value_type
            )
            
            # Calcular confianza
            confidence_score = self._calculate_confidence(len(deleted_items), lost_items)
            
            result = DeletedSummaryResult(
                total_items_deleted=len(deleted_items),
                total_lost_value=total_value,
                lost_by_category=dict(lost_by_category),
                lost_by_value_type=dict(lost_by_value_type),
                detailed_losses=detailed_losses,
                summary_message=summary_message,
                learning_insights=learning_insights,
                confidence_score=confidence_score
            )
            
            # Guardar en historial para aprendizaje futuro
            self._record_deletion_session(deleted_items, lost_items, metadata_map)
            
            return result
            
        except Exception as e:
            logger.error(f"Error generando resumen de borrado: {e}")
            return self._empty_result()

    def _analyze_lost_item(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]]
    ) -> Optional[LostContentItem]:
        """Analiza qué se perdió con un item borrado."""
        try:
            # Extraer identificador
            identifier = self._extract_identifier(item)
            if not identifier:
                return None
            
            # Extraer metadata
            title = ""
            category = "unknown"
            value_score = 5.0  # Valor medio por defecto
            value_type = "desconocido"
            duration = None
            
            if metadata_map:
                url = self._extract_url(item)
                if url and url in metadata_map:
                    meta = metadata_map[url]
                    title = meta.get('title', '')
                    category = self._determine_category(meta)
                    value_score = self._estimate_value_loss(meta)
                    value_type = self._determine_value_type(meta)
                    duration = meta.get('duration')
            
            # Fallback a propiedades del item
            if not title and hasattr(item, 'title'):
                title = item.title
            if category == "unknown" and hasattr(item, 'category'):
                category = item.category
            if value_score == 5.0 and hasattr(item, 'value_score'):
                value_score = float(item.value_score)
            if not duration and hasattr(item, 'duration_seconds'):
                duration = float(item.duration_seconds)
            
            return LostContentItem(
                identifier=identifier,
                title=title or f"Item {identifier[:50]}...",
                category=category,
                value_score=min(10.0, max(0.0, value_score)),
                value_type=value_type,
                duration=duration
            )
            
        except Exception as e:
            logger.warning(f"Error analizando item perdido: {e}")
            return None

    def _extract_identifier(self, item: Any) -> str:
        """Extrae identificador único del item."""
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', str(item))
        elif hasattr(item, 'id'):
            return str(item.id)
        else:
            return str(item)[:100]  # Limitar longitud

    def _extract_url(self, item: Any) -> str:
        """Extrae la URL de un item."""
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''

    def _determine_category(self, metadata: Dict[str, Any]) -> str:
        """Determina la categoría temática del contenido."""
        text_to_check = f"{metadata.get('title', '')} {metadata.get('description', '')}".lower()
        
        category_keywords = {
            'educational': ['tutorial', 'course', 'lesson', 'education', 'learn', 'how to', 'guide'],
            'entertainment': ['movie', 'film', 'show', 'episode', 'entertainment', 'fun', 'comedy'],
            'news': ['news', 'breaking', 'update', 'report', 'journalism', 'current events'],
            'documentary': ['documentary', 'docu', 'history', 'science', 'nature', 'biography'],
            'technical': ['programming', 'coding', 'software', 'technology', 'tech', 'engineering'],
            'business': ['business', 'finance', 'marketing', 'entrepreneur', 'startup', 'investment'],
            'health': ['health', 'medical', 'fitness', 'wellness', 'nutrition', 'exercise'],
            'legal': ['legal', 'law', 'court', 'regulation', 'compliance', 'legislation']
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in text_to_check for keyword in keywords):
                return category
        
        return 'general'

    def _estimate_value_loss(self, metadata: Dict[str, Any]) -> float:
        """Estima el valor perdido al borrar este contenido."""
        base_value = 5.0
        
        # Ajustar por duración (contenido más largo suele tener más valor)
        duration = metadata.get('duration', 0)
        if duration > 3600:  # > 1 hora
            base_value += 2.0
        elif duration > 1800:  # > 30 minutos
            base_value += 1.5
        elif duration > 600:  # > 10 minutos
            base_value += 1.0
        elif duration > 180:  # > 3 minutos
            base_value += 0.5
        
        # Ajustar por presencia de descripción detallada
        description = metadata.get('description', '')
        if len(description) > 500:
            base_value += 1.5
        elif len(description) > 200:
            base_value += 1.0
        elif len(description) > 50:
            base_value += 0.5
        
        # Ajustar por categoría
        category = self._determine_category(metadata)
        high_value_categories = ['educational', 'technical', 'documentary', 'legal']
        if category in high_value_categories:
            base_value += 1.0
        
        # Ajustar por palabras clave de alto valor
        text_to_check = f"{metadata.get('title', '')} {description}".lower()
        high_value_indicators = [
            'experto', 'expert', 'avanzado', 'advanced', 'profesional', 'professional',
            'certificado', 'certified', 'oficial', 'official', 'acreditado', 'accredited',
            'universidad', 'university', 'instituto', 'institute', 'estudio', 'study',
            'investigación', 'research', 'análisis', 'analysis', 'metodología', 'methodology',
            'técnico', 'technical', 'especializado', 'specialized'
        ]
        indicator_count = sum(1 for ind in high_value_indicators if ind in text_to_check)
        base_value += min(2.0, indicator_count * 0.3)
        
        return min(10.0, max(0.0, base_value))

    def _determine_value_type(self, metadata: Dict[str, Any]) -> str:
        """Determina el tipo de valor perdido."""
        text_to_check = f"{metadata.get('title', '')} {metadata.get('description', '')}".lower()
        
        value_types = {
            'educativo': ['tutorial', 'course', 'lesson', 'education', 'learn', 'how to', 'guide', 'training'],
            'entretenimiento': ['movie', 'film', 'show', 'episode', 'fun', 'comedy', 'game', 'play'],
            'informacional': ['news', 'update', 'report', 'information', 'fact', 'data'],
            'cultural': ['documentary', 'history', 'art', 'music', 'literature', 'philosophy'],
            'profesional': ['business', 'finance', 'marketing', 'career', 'job', 'skill', 'professional'],
            'temporal': ['today', 'daily', 'breaking', 'live', 'current', 'trending'],
            'referencial': ['reference', 'manual', 'guide', 'handbook', 'documentation']
        }
        
        for value_type, keywords in value_types.items():
            if any(keyword in text_to_check for keyword in keywords):
                return value_type
        
        return 'general'

    def _generate_summary_message(
        self,
        total_deleted: int,
        total_lost_value: float,
        lost_by_category: Counter,
        lost_by_value_type: Counter
    ) -> str:
        """Genera mensaje resumen de lo perdido."""
        if total_deleted == 0:
            return "No se borró ningún contenido."
        
        # Categorías principales
        top_categories = lost_by_category.most_common(3)
        cats_str = ", ".join([f"{count} {cat}" for cat, count in top_categories])
        
        # Tipos de valor principales
        top_value_types = lost_by_value_type.most_common(2)
        value_str = ", ".join([f"{count} {vt}" for vt, count in top_value_types])
        
        # Evaluación del valor perdido
        if total_lost_value >= 7.0 * total_deleted:
            value_assessment = "alto valor educativo/profesional"
        elif total_lost_value >= 4.0 * total_deleted:
            value_assessment = "valor mixto (educativo y entretenimiento)"
        else:
            value_assessment = "principalmente valor de entretenimiento/temporal"
        
        return (
            f"Borraste {total_deleted} videos. "
            f"Perdiste acceso a contenido principalmente de: {cats_str}. "
            f"Tipos de valor perdidos: {value_str}. "
            f"Evaluación: {value_assessment}. "
            f"Valor total estimado perdido: {total_lost_value:.1f}/10."
        )

    def _generate_learning_insights(
        self,
        lost_items: List[LostContentItem],
        lost_by_category: Counter,
        lost_by_value_type: Counter
    ) -> List[str]:
        """Genera insights de aprendizaje para mejorar futuras decisiones."""
        insights = []
        
        if not lost_items:
            return insights
        
        # Insight sobre categorías frecuentemente perdidas
        if lost_by_category:
            most_lost_category = lost_by_category.most_common(1)[0]
            if most_lost_category[1] >= 3:  # Al menos 3 items de esta categoría
                insights.append(
                    f"Notaste que frecuentemente borras contenido de '{most_lost_category[0]}'. "
                    f"Considera si realmente necesitas borrar este tipo de contenido o si podrías archivarlo."
                )
        
        # Insight sobre valor perdido vs. ganancia esperada
        high_value_lost = [item for item in lost_items if item.value_score >= 7.0]
        if high_value_lost:
            insights.append(
                f"Borraste {len(high_value_lost)} items de alto valor (≥7/10). "
                f"Revisa si realmente necesitabas borrarlos o si podrían haber sido archivados."
            )
        
        # Insight sobre tipos de valor
        if lost_by_value_type:
            most_lost_value_type = lost_by_value_type.most_common(1)[0]
            if most_lost_value_type[0] == 'educativo' and most_lost_value_type[1] >= 2:
                insights.append(
                    "Perdiste contenido educativo que podría haber contribuido a tus habilidades. "
                    "Considera crear una lista de 'contenido para aprender' en lugar de borrar inmediatamente."
                )
        
        # Insight sobre patrones temporales
        temporal_content = [item for item in lost_items if item.value_type == 'temporal']
        if len(temporal_content) > len(lost_items) * 0.6:  # Más del 60% es temporal
            insights.append(
                "Gran parte del contenido borrado era de valor temporal (noticias, tendencias). "
                "Este tipo de contenido suele perder relevancia rápidamente, por lo que tu decisión de borrado fue probablemente adecuada."
            )
        
        # Limitar a 3 insights máximo
        return insights[:3]

    def _calculate_confidence(
        self,
        total_items: int,
        lost_items: List[LostContentItem]
    ) -> float:
        """Calcula confianza en el análisis."""
        if total_items == 0:
            return 0.0
        
        # Confianza basada en:
        # 1. Cantidad de items analizados
        # 2. Proporción de items con metadata suficiente
        # 3. Consistencia en las categorizaciones
        
        items_with_data = len(lost_items)
        data_ratio = items_with_data / total_items if total_items > 0 else 0
        
        # Factor de cantidad (más items = más confianza)
        quantity_factor = min(0.4, total_items * 0.02)  # Máximo 0.4 para 20+ items
        
        # Factor de datos disponibles
        data_factor = data_ratio * 0.4  # Máximo 0.4 si todos tienen data
        
        # Factor de consistencia (simplificado)
        consistency_factor = 0.2  # Valor base
        
        base_confidence = 0.2
        confidence = base_confidence + quantity_factor + data_factor + consistency_factor
        
        return min(confidence, 0.95)

    def _record_deletion_session(
        self,
        deleted_items: List[Any],
        lost_items: List[LostContentItem],
        metadata_map: Optional[Dict[str, Dict]]
    ):
        """Registra esta sesión de borrado para aprendizaje futuro."""
        try:
            from datetime import datetime
            timestamp = datetime.now().isoformat()
            
            session_data = {
                "timestamp": timestamp,
                "total_items": len(deleted_items),
                "lost_items_count": len(lost_items),
                "total_lost_value": sum(item.value_score for item in lost_items),
                "categories_lost": list(set(item.category for item in lost_items)),
                "value_types_lost": list(set(item.value_type for item in lost_items))
            }
            
            self.history["sessions"].append(session_data)
            self._save_history()
            
        except Exception as e:
            logger.warning(f"Error registrando sesión de borrado: {e}")

    def _empty_result(self) -> DeletedSummaryResult:
        """Resultado vacío."""
        return DeletedSummaryResult(
            total_items_deleted=0,
            total_lost_value=0.0,
            lost_by_category={},
            lost_by_value_type={},
            detailed_losses=[],
            summary_message="No hay contenido borrado para analizar",
            learning_insights=[],
            confidence_score=0.0
        )

    def get_statistics(self) -> Dict[str, Any]:
        """Obtiene estadísticas del generador de resúmenes."""
        if not self.history["sessions"]:
            return {
                "total_sessions": 0,
                "total_items_deleted": 0,
                "average_value_lost_per_session": 0,
                "most_common_lost_category": None
            }
        
        sessions = self.history["sessions"]
        total_sessions = len(sessions)
        total_items = sum(s["total_items"] for s in sessions)
        avg_value = sum(s["total_lost_value"] for s in sessions) / total_sessions if total_sessions > 0 else 0
        
        # Categoría más frecuentemente perdida
        all_categories = []
        for s in sessions:
            all_categories.extend(s["categories_lost"])
        
        most_common_category = None
        if all_categories:
            from collections import Counter
            most_common_category = Counter(all_categories).most_common(1)[0][0]
        
        return {
            "total_sessions": total_sessions,
            "total_items_deleted": total_items,
            "average_items_per_session": total_items / total_sessions if total_sessions > 0 else 0,
            "average_value_lost_per_session": avg_value,
            "most_common_lost_category": most_common_category
        }


def create_deleted_summary_generator() -> DeletedSummaryGenerator:
    """Factory function."""
    return DeletedSummaryGenerator()