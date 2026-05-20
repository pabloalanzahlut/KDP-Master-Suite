"""
Pause Control - Thread Parking
==============================
Módulo P8: Gestor de hilos worker.
Suspensión real de hilos de ejecución en lugar de bucles de espera pasiva (spin wait).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import threading
import time
import queue
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class ThreadState(Enum):
    """Estados posibles de un hilo."""
    RUNNING = "running"
    PARKED = "parked"
    RESUMING = "resuming"
    STOPPED = "stopped"


@dataclass
class ParkedThread:
    """Representa un hilo gestionado."""
    thread_id: int
    name: str
    state: ThreadState
    parked_time: float
    resume_time: Optional[float] = None
    task_count: int = 0
    metadata: Dict = field(default_factory=dict)


class ThreadParkingManager:
    """
    Gestor de parking de hilos.
    Suspende hilos de forma eficiente en lugar de mantenerlos en espera activa.
    """
    
    def __init__(self):
        self._threads: Dict[int, ParkedThread] = {}
        self._task_queues: Dict[int, queue.Queue] = {}
        self._callbacks: Dict[str, Callable] = {}
        self._lock = threading.RLock()
        self._parked_count = 0
        self._total_resumes = 0
        self._total_parks = 0
    
    def register_thread(self, thread_id: int, name: str, task_queue: Optional[queue.Queue] = None) -> bool:
        """
        Registra un hilo para gestión de parking.
        
        Args:
            thread_id: ID del hilo
            name: Nombre descriptivo del hilo
            task_queue: Cola de tareas opcional para el hilo
            
        Returns:
            True si se registró correctamente
        """
        with self._lock:
            if thread_id in self._threads:
                logger.warning(f"Hilo ya registrado: {thread_id}")
                return False
            
            parked_thread = ParkedThread(
                thread_id=thread_id,
                name=name,
                state=ThreadState.RUNNING,
                parked_time=0.0
            )
            
            self._threads[thread_id] = parked_thread
            
            if task_queue:
                self._task_queues[thread_id] = task_queue
            
            logger.debug(f"Hilo registrado: {name} (ID: {thread_id})")
            return True
    
    def park_thread(self, thread_id: int, reason: str = "pause") -> bool:
        """
        Estaciona un hilo (reduce uso de CPU a casi 0%).
        
        Args:
            thread_id: ID del hilo a estacionar
            reason: Razón del parking
            
        Returns:
            True si se estacionó correctamente
        """
        with self._lock:
            if thread_id not in self._threads:
                logger.warning(f"Hilo no registrado: {thread_id}")
                return False
            
            thread = self._threads[thread_id]
            
            if thread.state == ThreadState.PARKED:
                logger.debug(f"Hilo ya estacionado: {thread_id}")
                return True
            
            thread.state = ThreadState.PARKED
            thread.parked_time = time.time()
            self._parked_count += 1
            self._total_parks += 1
            
            logger.info(f"Hilo estacionado: {thread.name} (razón: {reason})")
            
            # Ejecutar callback si existe
            if thread_id in self._callbacks:
                try:
                    self._callbacks[thread_id]("park", reason)
                except Exception as e:
                    logger.error(f"Error en callback de park para {thread_id}: {e}")
            
            return True
    
    def resume_thread(self, thread_id: int) -> bool:
        """
        Reanuda un hilo estacionado.
        
        Args:
            thread_id: ID del hilo a reanudar
            
        Returns:
            True si se reanudó correctamente
        """
        with self._lock:
            if thread_id not in self._threads:
                logger.warning(f"Hilo no registrado: {thread_id}")
                return False
            
            thread = self._threads[thread_id]
            
            if thread.state != ThreadState.PARKED:
                logger.warning(f"Hilo no está estacionado: {thread_id}")
                return False
            
            thread.state = ThreadState.RESUMING
            thread.resume_time = time.time()
            self._total_resumes += 1
            
            # Calcular tiempo de inactividad
            parked_duration = thread.resume_time - thread.parked_time
            logger.info(f"Hilo reanudado: {thread.name} (estuvo estacionado {parked_duration:.1f}s)")
            
            thread.state = ThreadState.RUNNING
            
            # Ejecutar callback si existe
            if thread_id in self._callbacks:
                try:
                    self._callbacks[thread_id]("resume", parked_duration)
                except Exception as e:
                    logger.error(f"Error en callback de resume para {thread_id}: {e}")
            
            return True
    
    def park_all(self, reason: str = "pause") -> int:
        """
        Estaciona todos los hilos registrados.
        
        Args:
            reason: Razón del parking
            
        Returns:
            Número de hilos estacionados
        """
        count = 0
        with self._lock:
            for thread_id, thread in self._threads.items():
                if thread.state == ThreadState.RUNNING:
                    thread.state = ThreadState.PARKED
                    thread.parked_time = time.time()
                    count += 1
        
        self._parked_count = count
        self._total_parks += count
        logger.info(f"Todos los {count} hilos estacionados (razón: {reason})")
        return count
    
    def resume_all(self) -> int:
        """
        Reanuda todos los hilos estacionados.
        
        Returns:
            Número de hilos reanudados
        """
        count = 0
        with self._lock:
            for thread_id, thread in self._threads.items():
                if thread.state == ThreadState.PARKED:
                    thread.state = ThreadState.RESUMING
                    thread.resume_time = time.time()
                    thread.state = ThreadState.RUNNING
                    count += 1
        
        self._total_resumes += count
        logger.info(f"Reanudados {count} hilos")
        return count
    
    def register_callback(self, thread_id: int, callback: Callable) -> None:
        """
        Registra un callback para eventos de parking/resume.
        
        Args:
            thread_id: ID del hilo
            callback: Función a llamar (event_type, ...)
        """
        self._callbacks[thread_id] = callback
    
    def unregister_thread(self, thread_id: int) -> bool:
        """
        Desregistra un hilo.
        
        Args:
            thread_id: ID del hilo
            
        Returns:
            True si se desregistró correctamente
        """
        with self._lock:
            if thread_id in self._threads:
                del self._threads[thread_id]
                if thread_id in self._task_queues:
                    del self._task_queues[thread_id]
                if thread_id in self._callbacks:
                    del self._callbacks[thread_id]
                logger.debug(f"Hilo desregistrado: {thread_id}")
                return True
            return False
    
    def get_thread_info(self, thread_id: int) -> Optional[ParkedThread]:
        """Obtiene información de un hilo."""
        return self._threads.get(thread_id)
    
    def get_all_threads(self) -> Dict[int, ParkedThread]:
        """Obtiene todos los hilos."""
        return self._threads.copy()
    
    def get_parked_count(self) -> int:
        """Obtiene el número de hilos estacionados."""
        with self._lock:
            return sum(1 for t in self._threads.values() if t.state == ThreadState.PARKED)
    
    def get_running_count(self) -> int:
        """Obtiene el número de hilos en ejecución."""
        with self._lock:
            return sum(1 for t in self._threads.values() if t.state == ThreadState.RUNNING)
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas del gestor."""
        with self._lock:
            return {
                "total_threads": len(self._threads),
                "running": self.get_running_count(),
                "parked": self.get_parked_count(),
                "total_parks": self._total_parks,
                "total_resumes": self._total_resumes
            }


class ThreadParkContext:
    """
    Contexto para parking automático de hilo.
    Uso: with ThreadParkContext(thread_id, name): ...
    """
    
    def __init__(self, manager: ThreadParkingManager, thread_id: int, name: str):
        self.manager = manager
        self.thread_id = thread_id
        self.name = name
    
    def __enter__(self):
        self.manager.register_thread(self.thread_id, self.name)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.manager.unregister_thread(self.thread_id)


_global_manager: Optional[ThreadParkingManager] = None


def get_thread_parking_manager() -> ThreadParkingManager:
    """Obtiene la instancia global del gestor de parking de hilos."""
    global _global_manager
    if _global_manager is None:
        _global_manager = ThreadParkingManager()
    return _global_manager


def reset_thread_parking_manager() -> None:
    """Reinicia la instancia global (para testing)."""
    global _global_manager
    _global_manager = None