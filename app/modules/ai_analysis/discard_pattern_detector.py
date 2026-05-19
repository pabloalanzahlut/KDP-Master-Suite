"""
Discard Pattern Detector - Módulo 58 (IA)
==========================================
Detecta patrones de descarte en la cola y sugiere reglas de filtrado automático.

Este módulo corresponde al módulo IA #58 del plan de implementación.
Analiza qué tipo de contenido sueles vaciar (ej. videos de baja duración)
y sugiere una regla de filtrado automático para el futuro.

Filosofía para principiantes:
Este módulo es como un "asistente que aprende de tus hábitos".
Observa qué tipo de videos sueles borrar y te dice:
"Nota: Sueles borrar videos de menos de 5 minutos. ¿Quieres que
automáticamente filtre esos en el futuro?"

Caso de uso real:
================
Cada vez que vacías la cola, sueles eliminar videos cortos (<3min) 
o de ciertas categorías. Este módulo aprende ese patrón y sugiere:
"Ollama analiza qué tipo de contenido sueles vaciar (ej. videos de baja duración) 
y sugiere una regla de filtrado automático para el futuro."

Así no tienes que estar borrando manualmente lo mismo una y otra vez.
"""

import logging
import json
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
from collections import Counter, defaultdict
import re

logger = logging.getLogger(__name__)


@dataclass
class DiscardPattern:
    """Patrón de descarte detectado."""
    pattern_type: str  # duration, category, keyword, size
    pattern_value: Any  # valor del patrón (ej: 180 segundos, "tutorial")
    frequency: int  # cuántas veces se ha visto
    confidence: float  # nivel de confianza (0-1)
    suggestion: str  # sugerencia de regla de filtrado


@dataclass
class DiscardAnalysisResult:
    """Resultado del análisis de patrones de descarte."""
    detected_patterns: List[DiscardPattern]
    total_analyzed: int
    most_common_pattern: Optional[DiscardPattern]
    auto_filter_suggestion: str
    learning_data_points: int


class DiscardPatternDetector:
    """
    Detecta patrones de descarte y sugiere reglas de filtrado automático.
    
    Este módulo implementa la funcionalidad de:
    - Detección de Patrones de Descarte (del IA.txt)
    - Analiza qué tipo de contenido sueles vaciar
    - Sugiere reglas de filtrado automático para el futuro
    """

    def __init__(self, data_dir: Optional[Path] = None):
        """
        Inicializa el detector de patrones de descarte.
        
        Args:
            data_dir: Directorio para guardar historial de aprendizaje.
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
        
        self.history_file = self.data_dir / "discard_patterns_history.json"
        self._load_history()
        
        logger.info("DiscardPatternDetector inicializado")

    def _load_history(self):
        """Carga el historial de patrones de descarte."""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except Exception as e:
                logger.warning(f"Error cargando historial: {e}")
                self.history = {"patterns": [], "timestamps": []}
        else:
            self.history = {"patterns": [], "timestamps": []}

    def _save_history(self):
        """Guarda el historial de patrones de descarte."""
        try:
            # Mantener solo los últimos 100 registros
            if len(self.history["patterns"]) > 100:
                self.history["patterns"] = self.history["patterns"][-100:]
                self.history["timestamps"] = self.history["timestamps"][-100:]
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error guardando historial: {e}")

    def analyze_discard_patterns(
        self,
        cleared_items: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> DiscardAnalysisResult:
        """
        Analiza patrones en los items que fueron descartados/borrados.
        
        Args:
            cleared_items: Lista de items que fueron borrados.
            metadata_map: Metadatos opcionales de cada item.

        Returns:
            DiscardAnalysisResult con los patrones detectados.
        """
        try:
            if not cleared_items:
                return self._empty_result()
            
            # Extraer características de los items borrados
            patterns_found = self._extract_patterns_from_items(cleared_items, metadata_map)
            
            # Actualizar historial
            self._update_history(patterns_found)
            
            # Detectar patrones recurrentes
            detected_patterns = self._detect_recurrent_patterns()
            
            # Generar sugerencia de filtro automático
            auto_suggestion = self._generate_auto_filter_suggestion(detected_patterns)
            
            result = DiscardAnalysisResult(
                detected_patterns=detected_patterns,
                total_analyzed=len(cleared_items),
                most_common_pattern=detected_patterns[0] if detected_patterns else None,
                auto_filter_suggestion=auto_suggestion,
                learning_data_points=len(self.history["patterns"])
            )
            
            # Guardar historial actualizado
            self._save_history()
            
            return result
            
        except Exception as e:
            logger.error(f"Error analizando patrones de descarte: {e}")
            return self._empty_result()

    def _extract_patterns_from_items(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> Dict[str, List[Any]]:
        """Extrae patrones característicos de los items."""
        patterns = {
            "duration": [],
            "category": [],
            "keyword": [],
            "size": [],
            "title_length": []
        }
        
        for item in items:
            url = self._extract_url(item)
            
            # Duración
            duration = self._extract_duration(item, metadata_map, url)
            if duration is not None:
                patterns["duration"].append(duration)
            
            # Categoría (desde título/descripción)
            category = self._extract_category(item, metadata_map, url)
            if category:
                patterns["category"].append(category)
            
            # Palabras clave en título
            keywords = self._extract_keywords(item, metadata_map, url)
            patterns["keyword"].extend(keywords)
            
            # Tamaño de archivo
            size_mb = self._extract_size(item, metadata_map, url)
            if size_mb is not None:
                patterns["size"].append(size_mb)
            
            # Longitud del título
            title_len = self._extract_title_length(item, metadata_map, url)
            if title_len is not None:
                patterns["title_length"].append(title_len)
        
        return patterns

    def _detect_recurrent_patterns(self) -> List[DiscardPattern]:
        """Detecta patrones que se repiten en el historial."""
        if not self.history["patterns"]:
            return []
        
        # Contar frecuencia de cada tipo de patrón
        pattern_counter = Counter()
        pattern_details = defaultdict(list)
        
        for pattern_record in self.history["patterns"]:
            pattern_type = pattern_record.get("type")
            pattern_value = pattern_record.get("value")
            if pattern_type and pattern_value is not None:
                key = f"{pattern_type}:{pattern_value}"
                pattern_counter[key] += 1
                pattern_details[key].append(pattern_record)
        
        # Convertir a objetos DiscardPattern
        detected = []
        total_records = len(self.history["patterns"])
        
        for key, count in pattern_counter.most_common(10):  # Top 10 patrones
            if count >= 2:  # Al menos 2 ocurrencias para ser significativo
                pattern_type, pattern_value = key.split(":", 1)
                
                # Convertir valor al tipo apropiado
                try:
                    if pattern_type in ["duration", "size", "title_length"]:
                        pattern_value = float(pattern_value)
                    elif pattern_type == "category":
                        pattern_value = str(pattern_value)
                    elif pattern_type == "keyword":
                        pattern_value = str(pattern_value)
                except:
                    pattern_value = pattern_value  # Mantener como string
                
                confidence = min(0.95, 0.5 + (count / total_records) * 0.5)
                
                suggestion = self._generate_pattern_suggestion(pattern_type, pattern_value, count)
                
                detected.append(DiscardPattern(
                    pattern_type=pattern_type,
                    pattern_value=pattern_value,
                    frequency=count,
                    confidence=confidence,
                    suggestion=suggestion
                ))
        
        return detected

    def _generate_auto_filter_suggestion(
        self,
        patterns: List[DiscardPattern]
    ) -> str:
        """Genera una sugerencia de filtro automático basado en patrones detectados."""
        if not patterns:
            return "No hay suficientes datos para sugerir reglas de filtrado"
        
        suggestions = []
        for pattern in patterns[:3]:  # Top 3 patrones
            if pattern.confidence > 0.7:
                if pattern.pattern_type == "duration":
                    suggestions.append(
                        f"Filtrar automáticamente videos < {pattern.pattern_value:.0f} segundos "
                        f"(detectado en {pattern.frequency} ocasiones)"
                    )
                elif pattern.pattern_type == "category":
                    suggestions.append(
                        f"Revisar antes de borrar contenido de categoría: '{pattern.pattern_value}' "
                        f"(detectado {pattern.frequency} veces)"
                    )
                elif pattern.pattern_type == "keyword":
                    suggestions.append(
                        f"Filtrar videos que contengan: '{pattern.pattern_value}' "
                        f"(patrón detectado {pattern.frequency} veces)"
                    )
        
        if suggestions:
            return "Sugerencias de filtrado automático:\n- " + "\n- ".join(suggestions)
        else:
            return "Continúa usando el sistema para generar más datos de aprendizaje"

    def _generate_pattern_suggestion(
        self,
        pattern_type: str,
        pattern_value: Any,
        frequency: int
    ) -> str:
        """Genera sugerencia específica para un patrón."""
        if pattern_type == "duration":
            return f"Considerar filtro de duración mínima: {pattern_value:.0f}s"
        elif pattern_type == "category":
            return f"Revisar manualmente contenido de '{pattern_value}' antes de descartar"
        elif pattern_type == "keyword":
            return f"Crear regla de exclusión para videos con '{pattern_value}'"
        elif pattern_type == "size":
            return f"Considerar filtro de tamaño mínimo: {pattern_value:.1f} MB"
        else:
            return f"Patrón detectado: {pattern_type} = {pattern_value}"

    def _update_history(self, patterns: Dict[str, List[Any]]):
        """Actualiza el historial con nuevos patrones observados."""
        import time
        
        timestamp = time.time()
        
        # Agregar patrones de esta sesión
        for pattern_type, values in patterns.items():
            if not values:
                continue
            
            # Para duración y size, usar promedio
            if pattern_type in ["duration", "size"]:
                avg_value = sum(values) / len(values)
                self.history["patterns"].append({
                    "type": pattern_type,
                    "value": avg_value,
                    "count": len(values)
                })
                self.history["timestamps"].append(timestamp)
            
            # Para categoría y keyword, usar los más frecuentes
            elif pattern_type in ["category", "keyword"]:
                counter = Counter(values)
                most_common = counter.most_common(3)
                for value, count in most_common:
                    self.history["patterns"].append({
                        "type": pattern_type,
                        "value": value,
                        "count": count
                    })
                    self.history["timestamps"].append(timestamp)

    def _empty_result(self) -> DiscardAnalysisResult:
        """Resultado vacío."""
        return DiscardAnalysisResult(
            detected_patterns=[],
            total_analyzed=0,
            most_common_pattern=None,
            auto_filter_suggestion="No hay datos para analizar",
            learning_data_points=len(self.history["patterns"])
        )

    # Métodos de extracción de características
    def _extract_url(self, item: Any) -> str:
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''

    def _extract_duration(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]],
        url: str
    ) -> Optional[float]:
        if metadata_map and url in metadata_map:
            return metadata_map[url].get('duration')
        elif hasattr(item, 'duration_seconds'):
            return float(item.duration_seconds)
        elif isinstance(item, dict):
            return float(item.get('duration_seconds', 0))
        return None

    def _extract_category(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]],
        url: str
    ) -> Optional[str]:
        text = self._extract_text_for_category(item, metadata_map, url)
        if not text:
            return None
        
        text_lower = text.lower()
        categories = ['legal', 'medical', 'financial', 'educational', 
                     'security', 'research', 'tutorial', 'news', 'sports', 'entertainment']
        
        for cat in categories:
            if cat in text_lower:
                return cat
        return None

    def _extract_text_for_category(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]],
        url: str
    ) -> str:
        if metadata_map and url in metadata_map:
            title = metadata_map[url].get('title', '')
            desc = metadata_map[url].get('description', '')
            return f"{title} {desc}".strip()
        elif hasattr(item, 'title') and hasattr(item, 'description'):
            return f"{item.title} {item.description}".strip()
        elif isinstance(item, dict):
            title = item.get('title', '')
            desc = item.get('description', '')
            return f"{title} {desc}".strip()
        return ''

    def _extract_keywords(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]],
        url: str
    ) -> List[str]:
        text = self._extract_text_for_category(item, metadata_map, url)
        if not text:
            return []
        
        # Palabras clave simples (en un sistema real sería más sofisticado)
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        # Filtrar palabras comunes
        stop_words = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'any', 'can', 'has', 'her', 'was', 'one', 'our', 'out', 'day', 'get', 'him', 'his', 'how', 'its', 'may', 'new', 'now', 'old', 'see', 'two', 'who', 'boy', 'did', 'man', 'men', 'put', 'too', 'use'}
        keywords = [w for w in words if w not in stop_words and len(w) >= 3]
        return keywords[:5]  # Máximo 5 keywords por item

    def _extract_size(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]],
        url: str
    ) -> Optional[float]:
        if metadata_map and url in metadata_map:
            return metadata_map[url].get('size_mb')
        elif hasattr(item, 'file_size_mb'):
            return float(item.file_size_mb)
        elif isinstance(item, dict):
            return float(item.get('file_size_mb', 0))
        return None

    def _extract_title_length(
        self,
        item: Any,
        metadata_map: Optional[Dict[str, Dict]],
        url: str
    ) -> Optional[int]:
        if metadata_map and url in metadata_map:
            return len(metadata_map[url].get('title', ''))
        elif hasattr(item, 'title'):
            return len(item.title)
        elif isinstance(item, dict):
            return len(item.get('title', ''))
        return None


def create_discard_pattern_detector() -> DiscardPatternDetector:
    """Factory function."""
    return DiscardPatternDetector()