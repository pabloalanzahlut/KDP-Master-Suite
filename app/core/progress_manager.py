"""
KDP_MASTER - Global Progress Manager
======================================
Singleton que centraliza el estado de progreso de todas las operaciones del sistema.
Thread-safe con patron Observer para notificacion de actualizaciones a la UI.

Autor: KDP Master System
Version: 1.0.0
"""

import threading
import logging
from typing import Callable, List, Optional, Dict

logger = logging.getLogger(__name__)


class GlobalProgressManager:
    """
    Singleton que centraliza el estado de progreso de todas las
    operaciones del sistema (Thread-safe). Patron Observer.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(GlobalProgressManager, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._initialize()

    def _initialize(self):
        """Inicializa el estado del manager."""
        self.current_percent = 0.0
        self.current_label = "Idle"
        self.current_operation = ""
        self.subscribers: List[Callable[[float, str], None]] = []
        self._subscribers_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self.is_running = False
        self.total_items = 0
        self.current_item = 0
        logger.info("GlobalProgressManager inicializado")

    def subscribe(self, callback: Callable[[float, str], None]):
        """
        Anade una funcion de callback para actualizar la UI (Observer Pattern).
        
        Args:
            callback: Funcion que recibe (percent, message)
        """
        with self._subscribers_lock:
            if callback not in self.subscribers:
                self.subscribers.append(callback)

    def unsubscribe(self, callback: Callable[[float, str], None]):
        """
        Elimina un suscriptor.
        
        Args:
            callback: Funcion a eliminar
        """
        with self._subscribers_lock:
            if callback in self.subscribers:
                self.subscribers.remove(callback)

    def update_progress(self, percent: float, message: str = ""):
        """
        Actualiza el estado global y notifica a los suscriptores.
        
        Args:
            percent: Valor flotante de 0.0 a 100.0
            message: Mensaje descriptivo del estado actual
        """
        with self._state_lock:
            self.current_percent = max(0.0, min(100.0, percent))
            if message:
                self.current_label = message
        
        self._notify_subscribers()

    def update_item_progress(self, current: int, total: int, message: str = None):
        """
        Actualiza el progreso basado en items procesados.
        
        Args:
            current: Items procesados actualmente
            total: Total de items a procesar
            message: Mensaje opcional
        """
        if total <= 0:
            return
        
        with self._state_lock:
            self.total_items = total
            self.current_item = current
            percent = (current / total) * 100
            self.current_percent = max(0.0, min(100.0, percent))
            
            if message:
                self.current_label = message
            else:
                self.current_label = f"Procesando {current}/{total}"
        
        self._notify_subscribers()

    def set_operation(self, operation: str):
        """
        Establece la operacion actual en curso.
        
        Args:
            operation: Nombre de la operacion
        """
        with self._state_lock:
            self.current_operation = operation
            self.is_running = True
            self.current_label = f"Iniciando: {operation}"
        
        self._notify_subscribers()

    def complete_operation(self, message: str = "Completado"):
        """
        Marca la operacion actual como completada.
        
        Args:
            message: Mensaje de completado
        """
        with self._state_lock:
            self.current_percent = 100.0
            self.current_label = message
            self.is_running = False
        
        self._notify_subscribers()

    def set_error(self, message: str):
        """
        Establece un estado de error.
        
        Args:
            message: Mensaje de error
        """
        with self._state_lock:
            self.current_label = f"Error: {message}"
            self.is_running = False
        
        self._notify_subscribers()

    def reset(self):
        """Reinicia el estado del manager."""
        with self._state_lock:
            self.current_percent = 0.0
            self.current_label = "Ready"
            self.current_operation = ""
            self.is_running = False
            self.total_items = 0
            self.current_item = 0
        
        self._notify_subscribers()

    def get_status(self) -> Dict:
        """
        Obtiene el estado actual del progreso.
        
        Returns:
            Diccionario con el estado actual
        """
        with self._state_lock:
            return {
                "percent": self.current_percent,
                "label": self.current_label,
                "operation": self.current_operation,
                "is_running": self.is_running,
                "current_item": self.current_item,
                "total_items": self.total_items
            }

    def _notify_subscribers(self):
        """Notifica a todos los suscriptores del cambio de estado."""
        with self._state_lock:
            percent = self.current_percent
            label = self.current_label
        
        with self._subscribers_lock:
            for callback in self.subscribers:
                try:
                    callback(percent, label)
                except Exception as e:
                    logger.error(f"Error al notificar suscriptor: {e}")

    @classmethod
    def get_instance(cls) -> 'GlobalProgressManager':
        """
        Obtiene la instancia singleton del manager.
        
        Returns:
            Instancia de GlobalProgressManager
        """
        return cls()
