"""
Pause Control - RAM Flushing
============================
Módulo P3: Liberación de memoria virtual (RAM Flushing).
Vacia los buffers de red y punteros de memoria asignados al proceso de descarga.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import gc
import logging
import sys
import os
import weakref
import threading
from typing import Dict, List, Callable, Optional
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class MemorySnapshot:
    """Captura del estado de memoria en un momento dado."""
    timestamp: float
    rss_mb: float  # Resident Set Size
    vms_mb: float  # Virtual Memory Size
    available_mb: float
    buffers_cleared: int
    objects_collected: int


class RAMFlushing:
    """
    Gestor de liberación de memoria para operaciones de pausa.
    Vacía buffers de red, limpia referencias y fuerza garbage collection.
    """
    
    def __init__(self):
        self._tracked_buffers: Dict[str, object] = {}
        self._callbacks: List[Callable[[], None]] = []
        self._lock = threading.RLock()
        self._flush_count = 0
        self._last_flush_time = 0.0
        self._initial_memory: Optional[float] = None
    
    def register_buffer(self, buffer_id: str, buffer: object) -> None:
        """
        Registra un buffer para seguimiento y limpieza posterior.
        
        Args:
            buffer_id: Identificador único del buffer
            buffer: Objeto buffer a registrar
        """
        with self._lock:
            self._tracked_buffers[buffer_id] = buffer
            logger.debug(f"Buffer registrado: {buffer_id}")
    
    def unregister_buffer(self, buffer_id: str) -> None:
        """
        Desregistra un buffer.
        
        Args:
            buffer_id: Identificador del buffer
        """
        with self._lock:
            if buffer_id in self._tracked_buffers:
                del self._tracked_buffers[buffer_id]
                logger.debug(f"Buffer desregistrado: {buffer_id}")
    
    def flush_all(self, force_gc: bool = True) -> MemorySnapshot:
        """
        Libera todos los buffers registrados y opcionalmente fuerza GC.
        
        Args:
            force_gc: Si True, fuerza garbage collection
            
        Returns:
            MemorySnapshot con el estado antes/después de la limpieza
        """
        with self._lock:
            before_memory = self._get_memory_usage()
            
            # Limpiar referencias a buffers
            buffers_cleared = len(self._tracked_buffers)
            self._tracked_buffers.clear()
            
            # Forzar garbage collection si se solicita
            objects_collected = 0
            if force_gc:
                before_gc = gc.collect()
                objects_collected = before_gc
            
            after_memory = self._get_memory_usage()
            
            self._flush_count += 1
            self._last_flush_time = datetime.now().timestamp()
            
            snapshot = MemorySnapshot(
                timestamp=datetime.now().timestamp(),
                rss_mb=after_memory['rss'],
                vms_mb=after_memory['vms'],
                available_mb=after_memory['available'],
                buffers_cleared=buffers_cleared,
                objects_collected=objects_collected
            )
            
            logger.info(f"RAM flushed: {buffers_cleared} buffers, {objects_collected} objetos colectados, "
                       f"memoria liberada: {before_memory['rss'] - after_memory['rss']:.1f} MB")
            
            # Ejecutar callbacks
            for callback in self._callbacks:
                try:
                    callback()
                except Exception as e:
                    logger.error(f"Error en callback de flush: {e}")
            
            return snapshot
    
    def flush_buffer(self, buffer_id: str) -> bool:
        """
        Libera un buffer específico.
        
        Args:
            buffer_id: Identificador del buffer
            
        Returns:
            True si se liberó correctamente
        """
        with self._lock:
            if buffer_id in self._tracked_buffers:
                del self._tracked_buffers[buffer_id]
                logger.debug(f"Buffer liberado: {buffer_id}")
                return True
            return False
    
    def set_initial_memory(self) -> None:
        """Establece la memoria inicial como baseline."""
        self._initial_memory = self._get_memory_usage()['rss']
        logger.debug(f"Memoria inicial establecida: {self._initial_memory:.1f} MB")
    
    def get_memory_delta(self) -> float:
        """
        Obtiene la diferencia de memoria respecto al baseline.
        
        Returns:
            Diferencia en MB (positiva = más memoria usada)
        """
        if self._initial_memory is None:
            return 0.0
        current = self._get_memory_usage()['rss']
        return current - self._initial_memory
    
    def register_callback(self, callback: Callable[[], None]) -> None:
        """
        Registra un callback que se ejecutará después del flush.
        
        Args:
            callback: Función a ejecutar
        """
        self._callbacks.append(callback)
    
    def get_tracked_buffers_count(self) -> int:
        """Obtiene el número de buffers registrados."""
        return len(self._tracked_buffers)
    
    def get_flush_stats(self) -> Dict:
        """Obtiene estadísticas de operaciones de flush."""
        return {
            "total_flushes": self._flush_count,
            "last_flush_time": self._last_flush_time,
            "tracked_buffers": len(self._tracked_buffers),
            "memory_delta_mb": self.get_memory_delta(),
            "initial_memory_mb": self._initial_memory
        }
    
    def _get_memory_usage(self) -> Dict:
        """
        Obtiene el uso de memoria actual del proceso.
        
        Returns:
            Diccionario con rss, vms, y available en MB
        """
        try:
            import psutil
            process = psutil.Process(os.getpid())
            mem_info = process.memory_info()
            return {
                'rss': mem_info.rss / (1024 * 1024),  # MB
                'vms': mem_info.vms / (1024 * 1024),  # MB
                'available': psutil.virtual_memory().available / (1024 * 1024)  # MB
            }
        except ImportError:
            # Fallback si psutil no está disponible
            import resource
            usage = resource.getrusage(resource.RUSAGE_SELF)
            return {
                'rss': usage.ru_maxrss / 1024,  # MB (en Linux es KB)
                'vms': 0,
                'available': 0
            }
        except Exception as e:
            logger.warning(f"Error obteniendo uso de memoria: {e}")
            return {'rss': 0, 'vms': 0, 'available': 0}


class BufferWrapper:
    """
    Wrapper para gestionar buffers de red con cleanup automático.
    """
    
    def __init__(self, buffer_id: str, data: bytes, ram_flushing: Optional[RAMFlushing] = None):
        self.buffer_id = buffer_id
        self.data = data
        self.size = len(data)
        self._ram_flushing = ram_flushing
        
        if self._ram_flushing:
            self._ram_flushing.register_buffer(buffer_id, self)
    
    def get_data(self) -> bytes:
        """Obtiene los datos del buffer."""
        return self.data
    
    def clear(self) -> None:
        """Limpia el buffer y desregistra."""
        self.data = b''
        if self._ram_flushing:
            self._ram_flushing.unregister_buffer(self.buffer_id)
    
    def __del__(self):
        """Cleanup automático cuando el objeto es garbage collected."""
        if self._ram_flushing:
            self._ram_flushing.unregister_buffer(self.buffer_id)


_global_flusher: Optional[RAMFlushing] = None


def get_ram_flushing() -> RAMFlushing:
    """Obtiene la instancia global del gestor de RAM flushing."""
    global _global_flusher
    if _global_flusher is None:
        _global_flusher = RAMFlushing()
    return _global_flusher


def reset_ram_flushing() -> None:
    """Reinicia la instancia global (para testing)."""
    global _global_flusher
    _global_flusher = None