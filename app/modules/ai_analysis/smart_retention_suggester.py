"""
Smart Retention Suggester - Módulo 68 (IA)
=========================================
Recomienda qué items NO vaciar basado en valor estratégico histórico.

Este módulo corresponde al módulo IA #68 del plan de implementación.
IA recomienda qué items NO vaciar basándose en valor estratégico histórico.

Filosofía para principiantes:
Este módulo es como un "gestor de patrimonio intelectual" que conoce 
tu historial de consumo de contenido y te dice qué mantener basado en 
qué te ha sido más valioso en el pasado. En lugar de adivinar qué 
podría ser útil, recuerda qué realmente te ha resultado valioso.

Caso de uso real:
================
Has visto que en el pasado, los videos sobre "técnicas de negociación" 
siempre te han llevado a cerrar mejores acuerdos, mientras que los 
videos de "noticias del día" raramente tienen valor duradero. 
Este módulo aprende ese patrón y te dice: 
"Basado en tu historial, mantener videos sobre técnicas de negociación 
tiene un ROI histórico de 8.5/10, mientras que las noticias del día 
solo tienen 2.1/10. Te sugiero proteger los primeros y considerar 
borrar los segundos."

Así tomas decisiones de retención basadas en evidencia histórica, 
no en suposiciones.
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from collections import defaultdict
import json
import os
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class RetentionSuggestion:
    """Sugerencia de retención basada en historial."""
    item_identifier: str  # URL, título, o categoría
    historical_value: float  # 0-10 (valor demostrado en el pasado)
    confidence: float  # 0-1 (confianza en la predicción)
    reason: str  # explicación de por qué se sugiere retener
    usage_count: int  # cuántas veces se ha consultado este tipo de contenido
    last_used: Optional[str]  # última vez que se usó (timestamp)


@dataclass
class SmartRetentionResult:
    """Resultado del análisis de retención inteligente."""
    retention_suggestions: List[RetentionSuggestion]
    items_safe_to_clear: List[str]
    historical_value_map: Dict[str, float]
    summary_message: str
    confidence_score: float


@dataclass
class _HistoricalValueAnalysis:
    """Análisis interno del valor histórico de un item."""
    historical_value: float  # 0-10 (valor demostrado en el pasado)
    reason: str  # explicación del valor
    confidence: float  # 0-1 (confianza en la predicción)
    usage_count: int  # cuántas veces se ha consultado
    last_used: Optional[str]  # última vez que se usó (timestamp)


class SmartRetentionSuggester:
    """
    Recomienda qué items NO vaciar basado en valor estratégico histórico.
    
    Este módulo implementa la funcionalidad de:
    - Sugerencia Inteligente de Retención (del IA.txt)
    - IA recomienda qué items NO vaciar basándose en valor estratégico histórico
    """

    def __init__(self, data_dir: Optional[Path] = None, ai_client=None):
        """
        Inicializa el sugirente de retención inteligente.
        
        Args:
            data_dir: Directorio para guardar historial de uso y valor.
            ai_client: Cliente IA (opcional, no utilizado actualmente pero mantenido para consistencia).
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
        
        self.history_file = self.data_dir / "content_usage_history.json"
        self.value_file = self.data_dir / "content_value_scores.json"
        
        self._load_history()
        self._load_value_scores()
        
        logger.info("SmartRetentionSuggester inicializado")

    def _load_history(self):
        """Carga el historial de uso de contenido."""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.usage_history = json.load(f)
            except Exception as e:
                logger.warning(f"Error cargando historial de uso: {e}")
                self.usage_history = {"items": [], "events": []}
        else:
            self.usage_history = {"items": [], "events": []}

    def _save_history(self):
        """Guarda el historial de uso de contenido."""
        try:
            # Mantener solo los últimos 1000 eventos para evitar crecimiento ilimitado
            if len(self.usage_history["events"]) > 1000:
                self.usage_history["events"] = self.usage_history["events"][-1000:]
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.usage_history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error guardando historial de uso: {e}")

    def _load_value_scores(self):
        """Carga las puntuaciones de valor histórico."""
        if self.value_file.exists():
            try:
                with open(self.value_file, 'r', encoding='utf-8') as f:
                    self.value_scores = json.load(f)
            except Exception as e:
                logger.warning(f"Error cargando puntuaciones de valor: {e}")
                self.value_scores = {}
        else:
            self.value_scores = {}

    def _save_value_scores(self):
        """Guarda las puntuaciones de valor histórico."""
        try:
            with open(self.value_file, 'w', encoding='utf-8') as f:
                json.dump(self.value_scores, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error guardando puntuaciones de valor: {e}")

    def suggest_items_to_retain(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None,
        retention_percentage: float = 0.3  # Retener 30% por defecto basado en valor histórico
    ) -> SmartRetentionResult:
        """
        Sugiere qué items retener basado en valor histórico.
        
        Args:
            items: Lista de items en la cola.
            metadata_map: Metadatos opcionales de cada item.
            retention_percentage: Porcentaje de items a sugerir retener.

        Returns:
            SmartRetentionResult con las sugerencias de retención.
        """
        try:
            if not items:
                return self._empty_result()
            
            # Analizar valor histórico de cada item
            item_analyses = []
            for item in items:
                analysis = self._analyze_historical_value(item, metadata_map)
                item_analyses.append((item, analysis))
            
            # Ordenar por valor histórico (descendente)
            item_analyses.sort(key=lambda x: x[1].historical_value, reverse=True)
            
            # Determinar cuántos items retener
            total_items = len(items)
            retain_count = max(1, int(total_items * retention_percentage))
            
            # Seleccionar los top items para retener
            top_items = item_analyses[:retain_count]
            remaining_items = item_analyses[retain_count:]
            
            # Convertir a sugerencias de retención
            retention_suggestions = []
            for item, analysis in top_items:
                identifier = self._get_item_identifier(item, metadata_map)
                retention_suggestions.append(RetentionSuggestion(
                    item_identifier=identifier,
                    historical_value=analysis.historical_value,
                    confidence=analysis.confidence,
                    reason=analysis.reason,
                    usage_count=analysis.usage_count,
                    last_used=analysis.last_used
                ))
            
            # Items seguros para borrar (los que no están en el top)
            items_safe_to_clear = []
            for item, _ in remaining_items:
                identifier = self._get_item_identifier(item, metadata_map)
                items_safe_to_clear.append(identifier)
            
            # Crear mapa de valor histórico
            historical_value_map = {}
            for item, analysis in item_analyses:
                identifier = self._get_item_identifier(item, metadata_map)
                historical_value_map[identifier] = analysis.historical_value
            
            # Generar mensaje resumen
            summary_msg = self._generate_summary_message(
                retention_suggestions, items_safe_to_clear, retain_count, len(items_safe_to_clear)
            )
            
            # Calcular confianza promedio
            avg_confidence = sum(s.confidence for s in retention_suggestions) / len(retention_suggestions) if retention_suggestions else 0.0
            
            # Actualizar historial con esta consulta (para aprendizaje futuro)
            self._record_retention_analysis(items, metadata_map, retention_suggestions)
            
            return SmartRetentionResult(
                retention_suggestions=retention_suggestions,
                items_safe_to_clear=items_safe_to_clear,
                historical_value_map=historical_value_map,
                summary_message=summary_msg,
                confidence_score=avg_confidence
            )
            
        except Exception as e:
            logger.error(f"Error generando sugerencias de retención: {e}")
            return self._empty_result()

    def _analyze_historical_value(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]]
    ) -> _HistoricalValueAnalysis:
        """Analiza el valor histórico de un item basado en uso previo."""
        identifier = self._get_item_identifier(item, metadata_map)
        
        # Obtener historial de uso para este identificador
        usage_events = self._get_usage_events_for_item(identifier)
        
        # Calcular valor histórico basado en:
        # 1. Frecuencia de uso
        # 2. Recencia de uso
        # 3. Tipo de uso (consulta, referencia, aplicación, etc.)
        # 4. Retroalimentación explícita (si está disponible)
        
        usage_count = len(usage_events)
        
        if usage_count == 0:
            # Nunca usado antes - valor basado en características inherentes
            inherent_value = self._estimate_inherent_value(item, metadata_map)
            return _HistoricalValueAnalysis(
                historical_value=inherent_value,
                reason="Valor estimado basado en características (sin historial de uso)",
                confidence=0.4,
                usage_count=0,
                last_used=None
            )
        
        # Calcular valor basado en historial
        historical_value = self._calculate_historical_value_from_events(usage_events)
        
        # Determinar razón basada en patrones de uso
        reason = self._generate_retention_reason(usage_events, usage_count)
        
        # Obtener último uso
        last_used = usage_events[-1].get('timestamp') if usage_events else None
        
        # Confianza basada en cantidad y calidad de datos
        confidence = self._calculate_confidence_from_history(usage_events)
        
        return _HistoricalValueAnalysis(
            historical_value=historical_value,
            reason=reason,
            confidence=confidence,
            usage_count=usage_count,
            last_used=last_used
        )

    def _get_item_identifier(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]]
    ) -> str:
        """Obtiene un identificador único para el item."""
        # Primero intentar URL
        url = self._extract_url(item)
        if url:
            return url
        
        # Luego intentar título + canal si está disponible
        if metadata_map:
            # Esto requeriría tener el item en metadata_map al revés
            pass
        
        # Finalmente, usar representación string
        return str(item)

    def _extract_url(self, item: Any) -> str:
        """Extrae la URL de un item."""
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''

    def _get_usage_events_for_item(self, identifier: str) -> List[Dict[str, Any]]:
        """Obtiene todos los eventos de uso para un identificador."""
        events = []
        
        for event in self.usage_history.get("events", []):
            if event.get("item_identifier") == identifier:
                events.append(event)
        
        # Ordenar por timestamp (más reciente primero)
        events.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        return events

    def _estimate_inherent_value(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]]
    ) -> float:
        """Estima el valor inherente cuando no hay historial de uso."""
        # Este es un valor estimado basado en características del contenido
        # En un sistema real, esto podría usar análisis de contenido, etc.
        
        base_value = 5.0  # Valor neutral por defecto
        
        # Ajustar basado en metadata disponible
        if metadata_map:
            url = self._extract_url(item)
            if url in metadata_map:
                meta = metadata_map[url]
                
                # Ajustar por duración (contenido más sustancial suele tener más valor)
                duration = meta.get('duration', 0)
                if duration > 1800:  # > 30 minutos
                    base_value += 1.5
                elif duration > 600:  # > 10 minutos
                    base_value += 1.0
                elif duration > 180:  # > 3 minutos
                    base_value += 0.5
                
                # Ajustar por presencia de descripción detallada
                description = meta.get('description', '')
                if len(description) > 200:
                    base_value += 1.0
                elif len(description) > 50:
                    base_value += 0.5
                
                # Ajustar por categoría conocida de alto valor
                category = meta.get('category', '').lower()
                high_value_categories = ['educational', 'tutorial', 'training', 'course', 
                                       'documentation', 'reference', 'guide', 'manual']
                if any(cat in category for cat in high_value_categories):
                    base_value += 1.0
                
                # Ajustar por palabras clave de valor en título/descripción
                text_to_check = f"{meta.get('title', '')} {description}".lower()
                value_indicators = [
                    'experto', 'expert', 'avanzado', 'advanced', 'profesional', 'professional',
                    'certificado', 'certified', 'oficial', 'official', 'acreditado', 'accredited',
                    'universidad', 'university', 'instituto', 'institute', 'estudio', 'study',
                    'investigación', 'research', 'análisis', 'analysis', 'metodología', 'methodology'
                ]
                indicator_count = sum(1 for ind in value_indicators if ind in text_to_check)
                base_value += min(2.0, indicator_count * 0.3)
        
        # Ajustar basado en propiedades del item si no hay metadata
        else:
            if hasattr(item, 'duration_seconds'):
                duration = item.duration_seconds
                if duration > 1800:
                    base_value += 1.5
                elif duration > 600:
                    base_value += 1.0
                elif duration > 180:
                    base_value += 0.5
            
            if hasattr(item, 'description'):
                desc_len = len(item.description)
                if desc_len > 200:
                    base_value += 1.0
                elif desc_len > 50:
                    base_value += 0.5
        
        return min(10.0, max(0.0, base_value))

    def _calculate_historical_value_from_events(
        self,
        events: List[Dict[str, Any]]
    ) -> float:
        """Calcula el valor histórico basado en eventos de uso."""
        if not events:
            return 0.0
        
        total_value = 0.0
        now = self._get_current_timestamp()
        
        for event in events:
            # Valor base del evento
            event_value = event.get('value_score', 5.0)  # valor medio por defecto
            
            # Factor de recencia: eventos más recientes pesan más
            event_time = event.get('timestamp')
            if event_time:
                try:
                    # Asumiendo formato ISO: YYYY-MM-DDTHH:MM:SS
                    from datetime import datetime
                    event_dt = datetime.fromisoformat(event_time.replace('Z', '+00:00'))
                    now_dt = datetime.fromisoformat(now.replace('Z', '+00:00'))
                    days_diff = (now_dt - event_dt).days
                    
                    # Decaimiento exponético: mitad de vida de 30 días
                    recency_factor = 0.5 ** (days_diff / 30.0)
                except:
                    recency_factor = 0.5  # valor medio si no se puede parsear fecha
            else:
                recency_factor = 0.5
            
            # Factor de tipo de uso
            usage_type = event.get('usage_type', 'consulta')
            type_multiplier = self._get_usage_type_multiplier(usage_type)
            
            # Factor de retroalimentación explícita
            feedback = event.get('feedback_score', 0.0)  # -5 a +5
            feedback_factor = 1.0 + (feedback / 10.0)  # convierte -5:+5 a 0.5:1.5
            
            event_total = event_value * recency_factor * type_multiplier * feedback_factor
            total_value += event_total
        
        # Promedio ponderado
        average_value = total_value / len(events)
        
        # Aplicar regla de diminishing returns: el valor no aumenta linealmente con el uso
        # Después de cierto punto, cada uso adicional aporta menos valor marginal
        if len(events) > 10:
            # Usar ley de Weber-Fechner: sensación logarítmica del estímulo
            import math
            log_factor = min(1.5, 1.0 + 0.5 * math.log(len(events)))
            average_value *= log_factor
        elif len(events) > 5:
            # Bonificación moderada para uso frecuente
            average_value *= 1.2
        
        return min(10.0, max(0.0, average_value))

    def _get_usage_type_multiplier(self, usage_type: str) -> float:
        """Obtiene el multiplicador basado en el tipo de uso."""
        multipliers = {
            'aplicación': 1.5,  # aplicar el conocimiento tiene alto valor
            'application': 1.5,
            'referencia': 1.3,  # usar como referencia tiene buen valor
            'reference': 1.3,
            'consulta': 1.0,    # solo consultar tiene valor medio
            'revisión': 1.1,    # revisar ligeramente más valioso que consultar
            'review': 1.1,
            'tutorial': 1.2,    # seguir un tutorial tiene buen valor
            'estudio': 1.4,     # estudiar profundamente tiene alto valor
            'study': 1.4
        }
        return multipliers.get(usage_type.lower(), 1.0)

    def _generate_retention_reason(
        self,
        events: List[Dict[str, Any]],
        usage_count: int
    ) -> str:
        """Genera una razón basada en los patrones de uso histórico."""
        if usage_count == 0:
            return "Sin historial de uso previo"
        
        # Analizar tipos de uso
        usage_types = [event.get('usage_type', 'consulta') for event in events]
        type_counter = {}
        for utype in usage_types:
            type_counter[utype] = type_counter.get(utype, 0) + 1
        
        # Analizar feedback si está disponible
        feedback_scores = [event.get('feedback_score', 0) for event in events if 'feedback_score' in event]
        avg_feedback = sum(feedback_scores) / len(feedback_scores) if feedback_scores else 0
        
        # Analizar recencia
        if events:
            last_event_time = events[0].get('timestamp')
            if last_event_time:
                try:
                    from datetime import datetime
                    last_dt = datetime.fromisoformat(last_event_time.replace('Z', '+00:00'))
                    from datetime import datetime as dt
                    now_dt = dt.fromisoformat(self._get_current_timestamp().replace('Z', '+00:00'))
                    days_since = (now_dt - last_dt).days
                    
                    if days_since == 0:
                        recency_desc = "usado hoy"
                    elif days_since == 1:
                        recency_desc = "usado ayer"
                    elif days_since < 7:
                        recency_desc = f"usado hace {days_since} días"
                    elif days_since < 30:
                        recency_desc = f"usado hace {days_since // 7} semanas"
                    else:
                        recency_desc = f"usado hace {days_since // 30} meses"
                except:
                    recency_desc = "uso reciente"
            else:
                recency_desc = "uso previo"
        else:
            recency_desc = "historial de uso disponible"
        
        # Construir razón
        if usage_count >= 10:
            freq_desc = "uso muy frecuente"
        elif usage_count >= 5:
            freq_desc = "uso frecuente"
        elif usage_count >= 2:
            freq_desc = "uso ocasional"
        else:
            freq_desc = "uso limitado"
        
        # Tipo de uso predominante
        if type_counter:
            most_common_type = max(type_counter.items(), key=lambda x: x[1])[0]
            type_desc = f"principalmente como {most_common_type}"
        else:
            type_desc = "uso general"
        
        # Feedback
        if avg_feedback > 1.5:
            feedback_desc = "con retroalimentación muy positiva"
        elif avg_feedback > 0.5:
            feedback_desc = "con retroalimentación positiva"
        elif avg_feedback < -1.5:
            feedback_desc = "con retroalimentación negativa (valor histórico a pesar de esto)"
        elif avg_feedback < -0.5:
            feedback_desc = "con alguna retroalimentación negativa"
        else:
            feedback_desc = "con retroalimentación neutral"
        
        return f"{freq_desc}, {type_desc}, {recency_desc}, {feedback_desc}"

    def _calculate_confidence_from_history(
        self,
        events: List[Dict[str, Any]]
    ) -> float:
        """Calcula la confianza basada en el historial de uso."""
        if not events:
            return 0.3  # baja confianza sin historial
        
        # Factores que aumentan la confianza:
        # 1. Número de eventos (más eventos = más confianza)
        # 2. Consistencia en los valores de feedback
        # 3. Recencia de los eventos
        
        event_count_factor = min(0.4, len(events) * 0.02)  # Máximo 0.4 para 20+ eventos
        
        # Consistencia en feedback (si está disponible)
        feedback_scores = [event.get('feedback_score', 0) for event in events if 'feedback_score' in event]
        feedback_consistency = 0.0
        if len(feedback_scores) >= 2:
            import statistics
            try:
                feedback_std = statistics.stdev(feedback_scores)
                # Menor desviación estándar = mayor consistencia
                feedback_consistency = max(0.0, 0.3 - (feedback_std / 5.0))  # Normalizar
            except:
                feedback_consistency = 0.1
        
        # Factor de recencia (eventos más recientes = más confianza)
        if events:
            try:
                from datetime import datetime
                now = datetime.fromisoformat(self._get_current_timestamp().replace('Z', '+00:00'))
                days_list = []
                for event in events:
                    event_time = event.get('timestamp')
                    if event_time:
                        event_dt = datetime.fromisoformat(event_time.replace('Z', '+00:00'))
                        days_diff = (now - event_dt).days
                        days_list.append(days_diff)
                
                if days_list:
                    avg_days = sum(days_list) / len(days_list)
                    # Eventos más recientes = mayor confianza
                    recency_factor = max(0.0, 0.3 - (avg_days / 100.0))  # Decae en 100 días
                else:
                    recency_factor = 0.1
            except:
                recency_factor = 0.1
        else:
            recency_factor = 0.1
        
        # Confidence base
        base_confidence = 0.3
        
        # Combinar factores
        confidence = base_confidence + event_count_factor + feedback_consistency + recency_factor
        return min(confidence, 0.95)

    def _get_current_timestamp(self) -> str:
        """Obtiene el timestamp actual en formato ISO."""
        from datetime import datetime
        return datetime.now().isoformat()

    def _generate_summary_message(
        self,
        suggestions: List[RetentionSuggestion],
        safe_to_clear: List[str],
        retain_count: int,
        clear_count: int
    ) -> str:
        """Genera un mensaje resumen de las sugerencias de retención."""
        if retain_count == 0:
            return "No se recomienda retener ningún item específico basado en historial."
        
        if clear_count == 0:
            return f"Se recomienda retener TODO el contenido ({len(suggestions)} items) basado en alto valor histórico."
        
        # Analizar qué tipo de contenido se sugiere retener
        high_value_items = [s for s in suggestions if s.historical_value >= 7.0]
        medium_value_items = [s for s in suggestions if 4.0 <= s.historical_value < 7.0]
        low_value_items = [s for s in suggestions if s.historical_value < 4.0]
        
        parts = []
        
        if high_value_items:
            parts.append(f"{len(high_value_items)} items con alto valor histórico (≥7.0/10)")
        if medium_value_items:
            parts.append(f"{len(medium_value_items)} items con valor histórico medio (4.0-6.9/10)")
        if low_value_items:
            parts.append(f"{len(low_value_items)} items con valor histórico bajo (<4.0/10)")
        
        value_desc = ", ".join(parts) if parts else f"{len(suggestions)} items"
        
        return (f"Se recomienda retener {value_desc} ({retain_count} items) "
                f"y considerar borrar {clear_count} items de menor valor histórico.")

    def _record_retention_analysis(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]],
        suggestions: List[RetentionSuggestion]
    ):
        """Registra este análisis para mejorar futuras recomendaciones."""
        try:
            from datetime import datetime
            timestamp = datetime.now().isoformat()
            
            # Registrar que se realizó este tipo de análisis
            self.usage_history["events"].append({
                "timestamp": timestamp,
                "event_type": "retention_analysis",
                "items_analyzed": len(items),
                "retention_suggestions_count": len(suggestions)
            })
            
            # Guardar cambios
            self._save_history()
        except Exception as e:
            logger.warning(f"Error registrando análisis de retención: {e}")

    def record_item_usage(
        self,
        item: Any,
        usage_type: str = "consulta",
        feedback_score: float = 0.0,
        metadata_map: Optional[Dict[str, Dict]] = None
    ):
        """
        Registra que un item ha sido utilizado (para aprendizaje futuro).
        
        Args:
            item: Item que fue utilizado.
            usage_type: Tipo de uso (consulta, referencia, aplicación, etc.).
            feedback_score: Retroalimentación explícita (-5 a +5).
            metadata_map: Metadatos opcionales del item.
        """
        try:
            identifier = self._get_item_identifier(item, metadata_map)
            if not identifier:
                return
            
            from datetime import datetime
            timestamp = datetime.now().isoformat()
            
            # Registrar el evento de uso
            self.usage_history["events"].append({
                "timestamp": timestamp,
                "item_identifier": identifier,
                "usage_type": usage_type,
                "feedback_score": feedback_score,
                "metadata_snapshot": self._get_metadata_snapshot(item, metadata_map) if metadata_map else None
            })
            
            # Actualizar o crear entrada de item si es nueva
            item_exists = any(item.get("item_identifier") == identifier 
                            for item in self.usage_history.get("items", []))
            
            if not item_exists:
                item_info = {
                    "item_identifier": identifier,
                    "first_seen": timestamp,
                    "item_type": self._infer_item_type(item, metadata_map)
                }
                self.usage_history.setdefault("items", []).append(item_info)
            
            # Guardar cambios
            self._save_history()
        except Exception as e:
            logger.warning(f"Error registrando uso de item: {e}")

    def _get_metadata_snapshot(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]]
    ) -> Optional[Dict[str, Any]]:
        """Obtiene una instantánea de metadata para el historial."""
        if not metadata_map:
            return None
        
        identifier = self._get_item_identifier(item, metadata_map)
        if identifier in metadata_map:
            return metadata_map[identifier].copy()
        return None

    def _infer_item_type(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]]
    ) -> str:
        """Infere el tipo de item para el historial."""
        if metadata_map:
            url = self._extract_url(item)
            if url and url in metadata_map:
                return metadata_map[url].get('type', 'unknown')
        
        if hasattr(item, 'type'):
            return item.type
        elif isinstance(item, dict):
            return item.get('type', 'unknown')
        return 'unknown'

    def _empty_result(self) -> SmartRetentionResult:
        """Resultado vacío."""
        return SmartRetentionResult(
            retention_suggestions=[],
            items_safe_to_clear=[],
            historical_value_map={},
            summary_message="No hay items en la cola para analizar retención",
            confidence_score=0.0
        )


def create_smart_retention_suggester() -> SmartRetentionSuggester:
    """Factory function."""
    return SmartRetentionSuggester()