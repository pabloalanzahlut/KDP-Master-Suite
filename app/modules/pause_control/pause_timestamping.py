"""
Pause Control - Pause Timestamping
===================================
Módulo P9: Time-stamping de interrupción.
Registra la duración de la pausa para calcular métricas de eficiencia operativa (Throughput) reales.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import time
import threading
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class PauseReason(Enum):
    """Razón de la pausa."""
    USER_REQUEST = "user_request"
    RATE_LIMIT = "rate_limit"
    NETWORK_ERROR = "network_error"
    RESOURCE_LIMIT = "resource_limit"
    MAINTENANCE = "maintenance"
    SCHEDULED = "scheduled"


class PauseEvent:
    """Representa un evento de pausa."""
    def __init__(self, event_id: str, reason: PauseReason):
        self.event_id = event_id
        self.reason = reason
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.duration_seconds: Optional[float] = None
        self.download_progress_before: Optional[int] = None
        self.download_progress_after: Optional[int] = None
        self.metadata: Dict = {}
    
    def start(self, download_progress: int = 0):
        self.start_time = time.time()
        self.download_progress_before = download_progress
    
    def end(self, download_progress: int = 0):
        self.end_time = time.time()
        self.download_progress_after = download_progress
        if self.start_time:
            self.duration_seconds = self.end_time - self.start_time
    
    def to_dict(self) -> Dict:
        return {
            "event_id": self.event_id,
            "reason": self.reason.value,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_seconds": self.duration_seconds,
            "progress_before": self.download_progress_before,
            "progress_after": self.download_progress_after,
            "metadata": self.metadata
        }


class PauseTimestamper:
    """
    Gestor de timestamps de pausa.
    Registra duración de pausas para calcular métricas de eficiencia operativa.
    """
    
    def __init__(self):
        self._events: List[PauseEvent] = []
        self._current_event: Optional[PauseEvent] = None
        self._lock = threading.RLock()
        self._total_pause_time = 0.0
        self._total_pause_count = 0
        self._session_start_time = time.time()
    
    def start_pause(self, reason: PauseReason, download_progress: int = 0, 
                   metadata: Optional[Dict] = None) -> str:
        """
        Inicia una pausa y retorna el ID del evento.
        
        Args:
            reason: Razón de la pausa
            download_progress: Progreso de descarga actual
            metadata: Metadatos adicionales
            
        Returns:
            event_id del evento de pausa
        """
        with self._lock:
            # Cerrar cualquier pausa anterior que no se haya cerrado
            if self._current_event:
                logger.warning(f"Pausa anterior no cerrada: {self._current_event.event_id}")
                self._current_event.end(download_progress)
                self._save_event(self._current_event)
            
            event_id = f"pause_{len(self._events)}_{int(time.time() * 1000)}"
            event = PauseEvent(event_id, reason)
            event.start(download_progress)
            event.metadata = metadata or {}
            
            self._current_event = event
            logger.info(f"Pausa iniciada: {reason.value}, progress={download_progress}")
            
            return event_id
    
    def end_pause(self, event_id: str, download_progress: int = 0) -> Optional[PauseEvent]:
        """
        Finaliza una pausa.
        
        Args:
            event_id: ID del evento de pausa
            download_progress: Progreso de descarga al finalizar
            
        Returns:
            PauseEvent completado o None si no se encontró
        """
        with self._lock:
            # Si es el evento actual, cerrarlo
            if self._current_event and self._current_event.event_id == event_id:
                self._current_event.end(download_progress)
                self._save_event(self._current_event)
                
                self._total_pause_time += self._current_event.duration_seconds or 0
                self._total_pause_count += 1
                
                logger.info(f"Pausa finalizada: {event_id}, "
                           f"duración={self._current_event.duration_seconds:.1f}s")
                
                event = self._current_event
                self._current_event = None
                return event
            
            # Buscar en eventos anteriores
            for event in self._events:
                if event.event_id == event_id and event.duration_seconds is None:
                    event.end(download_progress)
                    self._save_event(event)
                    
                    self._total_pause_time += event.duration_seconds or 0
                    self._total_pause_count += 1
                    
                    return event
            
            logger.warning(f"Evento de pausa no encontrado: {event_id}")
            return None
    
    def cancel_pause(self, event_id: str) -> bool:
        """
        Cancela una pausa sin completarla (la marca como cancelada).
        
        Args:
            event_id: ID del evento
            
        Returns:
            True si se canceló correctamente
        """
        with self._lock:
            if self._current_event and self._current_event.event_id == event_id:
                self._current_event.metadata["cancelled"] = True
                self._current_event.end(self._current_event.download_progress_before or 0)
                self._save_event(self._current_event)
                self._current_event = None
                logger.info(f"Pausa cancelada: {event_id}")
                return True
            
            return False
    
    def get_current_pause_duration(self) -> Optional[float]:
        """Obtiene la duración de la pausa actual si hay una en progreso."""
        with self._lock:
            if self._current_event and self._current_event.start_time:
                return time.time() - self._current_event.start_time
            return None
    
    def get_session_duration(self) -> float:
        """Obtiene la duración total de la sesión."""
        return time.time() - self._session_start_time
    
    def get_efficiency_metrics(self) -> Dict:
        """
        Calcula métricas de eficiencia operativa.
        
        Returns:
            Diccionario con métricas de eficiencia
        """
        with self._lock:
            session_duration = self.get_session_duration()
            active_time = session_duration - self._total_pause_time
            
            return {
                "session_duration_seconds": session_duration,
                "active_time_seconds": active_time,
                "total_pause_time_seconds": self._total_pause_time,
                "total_pause_count": self._total_pause_count,
                "average_pause_duration_seconds": (
                    self._total_pause_time / self._total_pause_count 
                    if self._total_pause_count > 0 else 0
                ),
                "pause_ratio_percent": (
                    (self._total_pause_time / session_duration * 100)
                    if session_duration > 0 else 0
                ),
                "active_ratio_percent": (
                    (active_time / session_duration * 100)
                    if session_duration > 0 else 0
                ),
                "current_pause_active": self._current_event is not None,
                "current_pause_duration": self.get_current_pause_duration()
            }
    
    def get_events_by_reason(self, reason: PauseReason) -> List[PauseEvent]:
        """Obtiene todos los eventos de un tipo específico."""
        with self._lock:
            return [e for e in self._events if e.reason == reason]
    
    def get_recent_events(self, count: int = 10) -> List[Dict]:
        """Obtiene los últimos N eventos."""
        with self._lock:
            recent = sorted(self._events, key=lambda e: e.start_time or 0, reverse=True)[:count]
            return [e.to_dict() for e in recent]
    
    def get_all_events(self) -> List[Dict]:
        """Obtiene todos los eventos."""
        with self._lock:
            return [e.to_dict() for e in self._events]
    
    def clear_old_events(self, max_age_hours: int = 24) -> int:
        """
        Limpia eventos antiguos.
        
        Args:
            max_age_hours: Horas máximas de antigüedad
            
        Returns:
            Número de eventos eliminados
        """
        cutoff_time = time.time() - (max_age_hours * 3600)
        original_count = len(self._events)
        
        with self._lock:
            self._events = [
                e for e in self._events 
                if not e.start_time or e.start_time >= cutoff_time
            ]
        
        cleaned = original_count - len(self._events)
        logger.info(f"Limpiados {cleaned} eventos antiguos")
        return cleaned
    
    def reset_session(self):
        """Reinicia la sesión (para nueva sesión de descarga)."""
        with self._lock:
            self._events.clear()
            self._current_event = None
            self._total_pause_time = 0.0
            self._total_pause_count = 0
            self._session_start_time = time.time()
            logger.info("Sesión de timestamping reiniciada")
    
    def _save_event(self, event: PauseEvent):
        """Guarda un evento en la lista."""
        # Evitar duplicados
        for i, existing in enumerate(self._events):
            if existing.event_id == event.event_id:
                self._events[i] = event
                return
        
        self._events.append(event)
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas del gestory."""
        return {
            "total_events": len(self._events),
            "current_pause_active": self._current_event is not None,
            "total_pause_time": self._total_pause_time,
            "total_pause_count": self._total_pause_count,
            "session_duration": self.get_session_duration()
        }


_global_timestamper: Optional[PauseTimestamper] = None


def get_pause_timestamper() -> PauseTimestamper:
    """Obtiene la instancia global del gestor de timestamps."""
    global _global_timestamper
    if _global_timestamper is None:
        _global_timestamper = PauseTimestamper()
    return _global_timestamper


def reset_pause_timestamper() -> None:
    """Reinicia la instancia global (para testing)."""
    global _global_timestamper
    _global_timestamper = None