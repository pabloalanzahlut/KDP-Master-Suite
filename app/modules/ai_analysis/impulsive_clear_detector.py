"""
Impulsive Clear Detector - Módulo 69 (IA)
==========================================
Detecta intentos de vaciado impulsivo y sugiere pausas o reflexión.

Este módulo corresponde al módulo IA #69 del plan de implementación.
Analiza el comportamiento de vaciado reciente y detecta si el usuario
está intentando vaciar la cola de forma impulsiva (ej. muchas veces en corto tiempo)
y sugiere pausas o reflexión antes de proceder.

Filosofía para principiantes:
Este módulo es como un "coach de productividad" que nota cuando estás
a punto de tomar una decisión apresurada y te dice: "Espera un momento,
¿estás seguro de querer hacer esto ahora? Podrías estar actuando por impulso."

Caso de uso real:
Has vaciado la cola 3 veces en los últimos 10 minutos. Este módulo detecta
ese patrón y muestra: "Has vaciado la cola 3 veces en poco tiempo. 
¿Estás seguro de que no estás actuando por impulso? Te sugiero esperar 5 minutos
y revisar qué contenido realmente necesitas borrar."

Así evitas decisiones de borrado que podrías lamentar después.
"""

import logging
import time
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from collections import deque
import json
import os
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class ClearAttempt:
    """Registro de un intento de vaciado."""
    timestamp: float  # Unix timestamp
    items_cleared: int  # Número de items borrados
    trigger_reason: str  # Razón del vaciado (manual, automático, etc.)
    was_impulsive: bool  # Si se clasificó como impulsivo en ese momento


@dataclass
class ImpulsiveAnalysisResult:
    """Resultado del análisis de comportamiento impulsivo."""
    is_impulsive_pattern: bool  # Si se detecta patrón impulsivo
    recent_attempts: List[ClearAttempt]  # Intentos recientes
    attempts_in_window: int  # Número de intentos en la ventana de tiempo
    time_since_last_clear: float  # Segundos desde el último vaciado
    suggestion_message: str  # Mensaje de sugerencia para el usuario
    recommended_delay: int  # Segundos recomendados de espera (0 si no se recomienda espera)
    confidence_score: float  # Confianza en el análisis (0-1)


class ImpulsiveClearDetector:
    """
    Detecta intentos de vaciado impulsivo y sugiere pausas o reflexión.
    
    Este módulo implementa la funcionalidad de:
    - Detección de Patrones de Vaciado Impulsivo (del IA.txt)
    - Analiza el comportamiento de vaciado reciente
    - Sugiere pausas o reflexión antes de proceder
    """

    def __init__(self, data_dir: Optional[Path] = None, window_minutes: int = 30, threshold_attempts: int = 3):
        """
        Inicializa el detector de vaciado impulsivo.
        
        Args:
            data_dir: Directorio para guardar historial de intentos.
            window_minutes: Ventana de tiempo en minutos para analizar patrones.
            threshold_attempts: Número mínimo de intentos en la ventana para considerar impulsivo.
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
        
        self.history_file = self.data_dir / "clear_attempts_history.json"
        self.window_seconds = window_minutes * 60
        self.threshold_attempts = threshold_attempts
        
        self._load_history()
        
        logger.info(f"ImpulsiveClearDetector inicializado (ventana: {window_minutes}min, umbral: {threshold_attempts} intentos)")

    def _load_history(self):
        """Carga el historial de intentos de vaciado."""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Convertir listas de diccionarios a objetos ClearAttempt
                    self.history = [
                        ClearAttempt(**item) for item in data.get("attempts", [])
                    ]
            except Exception as e:
                logger.warning(f"Error cargando historial de intentos: {e}")
                self.history = []
        else:
            self.history = []

    def _save_history(self):
        """Guarda el historial de intentos de vaciado."""
        try:
            # Mantener solo los últimos 100 intentos
            if len(self.history) > 100:
                self.history = self.history[-100:]
            
            data = {
                "attempts": [asdict(attempt) for attempt in self.history]
            }
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error guardando historial de intentos: {e}")

    def analyze_clear_attempt(
        self,
        items_count: int,
        trigger_reason: str = "manual"
    ) -> ImpulsiveAnalysisResult:
        """
        Analiza si el intento actual de vaciado forma parte de un patrón impulsivo.
        
        Args:
            items_count: Número de items que se van a borrar.
            trigger_reason: Razón del vaciado (manual, automático, etc.).
            
        Returns:
            ImpulsiveAnalysisResult con el análisis.
        """
        try:
            current_time = time.time()
            
            # Registrar este intento (tentativamente, para análisis)
            current_attempt = ClearAttempt(
                timestamp=current_time,
                items_cleared=items_count,
                trigger_reason=trigger_reason,
                was_impulsive=False  # Se determinará después
            )
            
            # Obtener intentos recientes dentro de la ventana
            window_start = current_time - self.window_seconds
            recent_attempts = [
                attempt for attempt in self.history
                if attempt.timestamp >= window_start
            ]
            
            # Añadir el intento actual al análisis
            attempts_in_window = len(recent_attempts) + 1  # +1 por el intento actual
            
            # Tiempo desde el último intento
            time_since_last_clear = (
                current_time - self.history[-1].timestamp 
                if self.history else float('inf')
            )
            
            # Determinar si es patrón impulsivo
            is_impulsive = attempts_in_window >= self.threshold_attempts
            
            # Generar mensaje de sugerencia
            suggestion_message, recommended_delay = self._generate_suggestion(
                is_impulsive, attempts_in_window, time_since_last_clear, items_count
            )
            
            # Calcular confianza basada en datos históricos
            confidence_score = self._calculate_confidence(len(recent_attempts))
            
            result = ImpulsiveAnalysisResult(
                is_impulsive_pattern=is_impulsive,
                recent_attempts=recent_attempts,
                attempts_in_window=attempts_in_window,
                time_since_last_clear=time_since_last_clear,
                suggestion_message=suggestion_message,
                recommended_delay=recommended_delay,
                confidence_score=confidence_score
            )
            
            # Si se determina que es impulsivo, marcar el intento actual como tal
            if is_impulsive:
                current_attempt.was_impulsive = True
            
            # Guardar el intento actual en el historial (solo si no es duplicado muy reciente)
            self._record_attempt(current_attempt)
            
            return result
            
        except Exception as e:
            logger.error(f"Error analizando intento de vaciado: {e}")
            return self._empty_result()

    def _generate_suggestion(
        self,
        is_impulsive: bool,
        attempts_in_window: int,
        time_since_last_clear: float,
        items_count: int
    ) -> tuple[str, int]:
        """Genera mensaje de sugerencia y retraso recomendado."""
        if not is_impulsive:
            return (
                f"Primer intento de vaciado en la última {int(self.window_seconds/60)} minutos. "
                f"Procediendo normalmente.",
                0
            )
        
        # Caso impulsivo
        minutes_window = int(self.window_seconds / 60)
        if time_since_last_clear < 60:  # Menos de 1 minuto
            urgency = "muy reciente"
            suggested_delay = 30
        elif time_since_last_clear < 300:  # Menos de 5 minutos
            urgency = "reciente"
            suggested_delay = 60
        else:
            urgency = "frecuente"
            suggested_delay = 120
        
        message = (
            f"Se detecta patrón de vaciado impulsivo: {attempts_in_window} intentos "
            f"en los últimos {minutes_window} minutos ({urgency}). "
        )
        
        if items_count > 50:
            message += f"Además, se van a borrar {items_count} items (cantidad significativa). "
        
        message += (
            f"Te sugiero esperar {suggested_delay} segundos y revisar qué contenido "
            f"realmente necesitas borrar para evitar decisiones apresuradas."
        )
        
        return message, suggested_delay

    def _calculate_confidence(self, recent_count: int) -> float:
        """Calcula confianza basada en la cantidad de datos históricos."""
        if recent_count == 0:
            return 0.3  # Baja confianza sin historial
        elif recent_count < self.threshold_attempts:
            # Confianza aumenta conforme nos acercamos al umbral
            return 0.3 + 0.4 * (recent_count / self.threshold_attempts)
        else:
            # Alta confianza cuando superamos el umbral
            return min(0.95, 0.7 + 0.25 * (recent_count / (self.threshold_attempts * 2)))

    def _record_attempt(self, attempt: ClearAttempt):
        """Registra un intento en el historial."""
        # Evitar registrar duplicados muy cercanos en tiempo (< 5 segundos)
        if self.history:
            last_attempt = self.history[-1]
            if attempt.timestamp - last_attempt.timestamp < 5:
                return  # Duplicado muy cercano, ignorar
        
        self.history.append(attempt)
        self._save_history()

    def _empty_result(self) -> ImpulsiveAnalysisResult:
        """Resultado vacío cuando no se puede analizar."""
        return ImpulsiveAnalysisResult(
            is_impulsive_pattern=False,
            recent_attempts=[],
            attempts_in_window=0,
            time_since_last_clear=float('inf'),
            suggestion_message="No hay historial de intentos de vaciado para analizar",
            recommended_delay=0,
            confidence_score=0.0
        )

    def get_statistics(self) -> Dict[str, Any]:
        """Obtiene estadísticas del detector."""
        if not self.history:
            return {
                "total_attempts": 0,
                "impulsive_attempts": 0,
                "average_items_per_clear": 0,
                "time_since_first_attempt": None
            }
        
        total_attempts = len(self.history)
        impulsive_attempts = sum(1 for a in self.history if a.was_impulsive)
        avg_items = sum(a.items_cleared for a in self.history) / total_attempts
        time_since_first = time.time() - self.history[0].timestamp if self.history else None
        
        return {
            "total_attempts": total_attempts,
            "impulsive_attempts": impulsive_attempts,
            "impulsive_percentage": (impulsive_attempts / total_attempts) * 100 if total_attempts > 0 else 0,
            "average_items_per_clear": avg_items,
            "time_since_first_attempt": time_since_first
        }


def create_impulsive_clear_detector() -> ImpulsiveClearDetector:
    """Factory function."""
    return ImpulsiveClearDetector()