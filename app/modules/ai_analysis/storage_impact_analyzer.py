"""
Storage Impact Analyzer - Módulo 63 (IA)
=======================================
Proyecta el impacto de vaciado en espacio de almacenamiento y tiempo de procesamiento.

Este módulo corresponde al módulo IA #63 del plan de implementación.
La IA proyecta cuánto espacio en disco ganarás y cuánto tiempo de procesamiento 
ahorrarás al confirmar el vaciado.

Filosofía para principiantes:
Este módulo es como un "contador de ahorro" que te dice exactamente qué 
vas a ganar al borrar la cola. En lugar de pensar abstractamente "liberaré espacio",
te dice concretamente: "Vas a liberar 2.3 GB de disco y ahorrarás aproximadamente 
15 minutos de tiempo de procesamiento futuro".

Caso de uso real:
================
Estás a punto de vaciar 40 videos. En lugar de adivinar cuánto espacio 
liberarás, este módulo te muestra un mensaje claro: 
"Al vaciar esta cola, liberarás aproximadamente 2.3 GB de espacio en disco 
y ahorrarás ~15 minutos de tiempo de procesamiento futuro (basado en promedio 
de 22 segundos por video)."

Esto te ayuda a tomar una decisión informada: ¿vale la pena esperar esos 15 
minutos de procesamiento para ganar 2.3 GB, o prefieres mantener la cola y 
el espacio?
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class StorageImpactResult:
    """Resultado del análisis de impacto de almacenamiento."""
    space_to_free_mb: float
    space_to_free_gb: float
    time_saved_minutes: float
    time_saved_seconds: float
    items_analyzed: int
    avg_processing_time_per_item: float  # segundos
    confidence_score: float
    projection_message: str


class StorageImpactAnalyzer:
    """
    Analiza el impacto de vaciado en espacio y tiempo de procesamiento.
    
    Este módulo implementa la funcionalidad de:
    - Análisis de Impacto en Almacenamiento (del IA.txt)
    - Proyecta espacio en disco a liberar
    - Proyecta tiempo de procesamiento ahorrado
    """

    def __init__(self):
        """Inicializa el analizador de impacto de almacenamiento."""
        # Estos valores se pueden ajustar basado en métricas históricas del sistema
        self.base_processing_time_per_item = 22.0  # segundos (promedio basado en experiencia)
        self.size_to_time_ratio = 0.5  # minutos de procesamiento por GB (ajustable)
        
        logger.info("StorageImpactAnalyzer inicializado")

    def analyze_storage_impact(
        self,
        items_to_clear: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> StorageImpactResult:
        """
        Analiza el impacto de almacenamiento y tiempo de vaciado.
        
        Args:
            items_to_clear: Lista de items que se van a borrar.
            metadata_map: Metadatos opcionales de cada item.

        Returns:
            StorageImpactResult con las proyecciones.
        """
        try:
            if not items_to_clear:
                return self._empty_result()
            
            # Calcular espacio total a liberar
            total_size_mb = self._calculate_total_size(items_to_clear, metadata_map)
            total_size_gb = total_size_mb / 1024
            
            # Calcular tiempo de procesamiento ahorrado
            # Esto es cuánto tiempo NO tendremos que gastar procesando estos items
            # en el futuro si los dejamos en la cola
            items_count = len(items_to_clear)
            avg_time_per_item = self._estimate_avg_processing_time(items_to_clear, metadata_map)
            total_time_saved_seconds = items_count * avg_time_per_item
            total_time_saved_minutes = total_time_saved_seconds / 60
            
            # Generar mensaje de proyección
            projection_msg = self._generate_projection_message(
                total_size_mb, total_size_gb, total_time_saved_minutes, items_count, avg_time_per_item
            )
            
            # Calcular confianza basada en cantidad y calidad de datos
            confidence = self._calculate_confidence(items_to_clear, metadata_map)
            
            return StorageImpactResult(
                space_to_free_mb=total_size_mb,
                space_to_free_gb=total_size_gb,
                time_saved_minutes=total_time_saved_minutes,
                time_saved_seconds=total_time_saved_seconds,
                items_analyzed=items_count,
                avg_processing_time_per_item=avg_time_per_item,
                confidence_score=confidence,
                projection_message=projection_msg
            )
            
        except Exception as e:
            logger.error(f"Error analizando impacto de almacenamiento: {e}")
            return self._empty_result()

    def _calculate_total_size(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> float:
        """Calcula el tamaño total en MB de los items a borrar."""
        total_mb = 0.0
        
        for item in items:
            url = self._extract_url(item)
            size_mb = 0
            
            # Obtener tamaño desde metadata si está disponible
            if metadata_map and url in metadata_map:
                size_mb = metadata_map[url].get('size_mb', 0)
            elif hasattr(item, 'file_size_mb'):
                size_mb = item.file_size_mb
            elif isinstance(item, dict):
                size_mb = item.get('file_size_mb', 0)
            
            total_mb += float(size_mb)
        
        return total_mb

    def _estimate_avg_processing_time(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> float:
        """
        Estima el tiempo promedio de procesamiento por item.
        
        En un sistema real, esto vendría de métricas históricas.
        Aquí usamos una estimación basada en duración del video y factores de procesamiento.
        """
        if not items:
            return self.base_processing_time_per_item
        
        total_estimated_time = 0.0
        valid_items = 0
        
        for item in items:
            url = self._extract_url(item)
            
            # Intentar obtener duración desde metadata
            duration_seconds = 0
            if metadata_map and url in metadata_map:
                duration_seconds = metadata_map[url].get('duration', 0)
            elif hasattr(item, 'duration_seconds'):
                duration_seconds = item.duration_seconds
            elif isinstance(item, dict):
                duration_seconds = item.get('duration_seconds', 0)
            
            # Si no hay duración, usar valor por defecto
            if duration_seconds <= 0:
                duration_seconds = 300  # 5 minutos por defecto
            
            # Estimar tiempo de procesamiento basado en duración
            # Factores: descarga de metadata, extracción de subtítulos, validación, etc.
            # En promedio, procesar un video toma ~20% de su duración en tiempo de CPU/IO
            # Pero tiene un mínimo fijo por sobrecostos de inicialización
            if duration_seconds < 60:  # videos cortos (<1min)
                estimated_time = max(15.0, duration_seconds * 0.3)  # mínimo 15s
            elif duration_seconds < 300:  # videos medianos (1-5min)
                estimated_time = max(20.0, duration_seconds * 0.25)
            else:  # videos largos (>5min)
                estimated_time = max(25.0, duration_seconds * 0.2)
            
            total_estimated_time += estimated_time
            valid_items += 1
        
        if valid_items > 0:
            return total_estimated_time / valid_items
        else:
            return self.base_processing_time_per_item

    def _generate_projection_message(
        self,
        size_mb: float,
        size_gb: float,
        time_min: float,
        items_count: int,
        avg_time_per_item: float
    ) -> str:
        """Genera un mensaje legible de la proyección de impacto."""
        # Formatear espacio
        if size_gb >= 1.0:
            size_str = f"{size_gb:.2f} GB"
        else:
            size_str = f"{size_mb:.1f} MB"
        
        # Formatear tiempo
        if time_min >= 60:
            hours = time_min / 60
            time_str = f"{hours:.1f} horas"
        elif time_min >= 10:
            time_str = f"{time_min:.0f} minutos"
        else:
            time_str = f"{time_min:.1f} minutos"
        
        # Construir mensaje
        if items_count == 1:
            items_word = "video"
        else:
            items_word = "videos"
        
        return (f"Al vaciar esta cola ({items_count} {items_word}), "
                f"liberarás aproximadamente {size_str} de espacio en disco "
                f"y ahorrarás ~{time_str} de tiempo de procesamiento futuro "
                f"(basado en promedio de {avg_time_per_item:.0f} segundos por video).")

    def _calculate_confidence(
        self,
        items: List[Any],
        metadata_map: Optional[Dict[str, Dict]]
    ) -> float:
        """Calcula el nivel de confianza en las proyecciones."""
        if not items:
            return 0.0
        
        # Factores que aumentan la confianza:
        # 1. Número de items (más items = más confianza)
        # 2. Porcentaje de items con metadata completa
        # 3. Consistencia en los tamaños/duraciones
        
        item_count_factor = min(0.4, len(items) * 0.02)  # Máximo 0.4 para 20+ items
        
        # Contar items con metadata útil
        items_with_size = 0
        items_with_duration = 0
        
        for item in items:
            url = self._extract_url(item)
            has_size = False
            has_duration = False
            
            # Verificar tamaño
            if metadata_map and url in metadata_map:
                if metadata_map[url].get('size_mb', 0) > 0:
                    has_size = True
            elif hasattr(item, 'file_size_mb') and item.file_size_mb > 0:
                has_size = True
            elif isinstance(item, dict) and item.get('file_size_mb', 0) > 0:
                has_size = True
            
            # Verificar duración
            if metadata_map and url in metadata_map:
                if metadata_map[url].get('duration', 0) > 0:
                    has_duration = True
            elif hasattr(item, 'duration_seconds') and item.duration_seconds > 0:
                has_duration = True
            elif isinstance(item, dict) and item.get('duration_seconds', 0) > 0:
                has_duration = True
            
            if has_size:
                items_with_size += 1
            if has_duration:
                items_with_duration += 1
        
        # Porcentaje de items con metadata
        size_metadata_ratio = items_with_size / len(items) if items else 0
        duration_metadata_ratio = items_with_duration / len(items) if items else 0
        metadata_factor = (size_metadata_ratio + duration_metadata_ratio) / 2 * 0.4  # Máximo 0.4
        
        # Factor base
        base_confidence = 0.3
        
        # Confidence total (máximo 0.95)
        confidence = base_confidence + item_count_factor + metadata_factor
        return min(confidence, 0.95)

    def _empty_result(self) -> StorageImpactResult:
        """Resultado vacío cuando no hay items para analizar."""
        return StorageImpactResult(
            space_to_free_mb=0.0,
            space_to_free_gb=0.0,
            time_saved_minutes=0.0,
            time_saved_seconds=0.0,
            items_analyzed=0,
            avg_processing_time_per_item=0.0,
            confidence_score=0.0,
            projection_message="No hay items en la cola para analizar impacto"
        )

    def _extract_url(self, item: Any) -> str:
        """Extrae la URL de un item."""
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''


def create_storage_impact_analyzer() -> StorageImpactAnalyzer:
    """Factory function."""
    return StorageImpactAnalyzer()