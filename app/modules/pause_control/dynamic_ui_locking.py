"""
Pause Control - Dynamic UI Locking
=================================
Módulo P6: Bloqueo dinámico de UI.
Deshabilita controles conflictivos durante la transición de estado (Corriendo <-> Pausado).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import threading
import time
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class LockState(Enum):
    """Estado de bloqueo de un control."""
    UNLOCKED = "unlocked"
    LOCKED = "locked"
    TRANSITIONING = "transitioning"


@dataclass
class UIControl:
    """Representa un control de UI gestionado."""
    control_id: str
    widget_type: str  # button, entry, combobox, etc.
    original_state: Any  # Estado original (normal, disabled, etc.)
    current_state: LockState = LockState.UNLOCKED
    last_lock_time: Optional[float] = None
    lock_reason: Optional[str] = None
    metadata: Dict = field(default_factory=dict)


@dataclass
class LockRule:
    """Regla que define qué controles bloquear en ciertos estados."""
    rule_id: str
    trigger_state: str  # Estado que activa la regla
    controls_to_lock: List[str]  # Lista de control_ids a bloquear
    controls_to_unlock: List[str]  # Lista de control_ids a desbloquear
    priority: int = 0  # Prioridad de la regla (más alto = más importante)
    timeout_seconds: float = 0  # Timeout opcional (0 = sin timeout)


class DynamicUILocking:
    """
    Gestor de bloqueo dinámico de controles de UI.
    Asegura que controles conflictivos no se activen durante transiciones de estado.
    """
    
    def __init__(self):
        self._controls: Dict[str, UIControl] = {}
        self._rules: List[LockRule] = []
        self._callbacks: Dict[str, Callable[[str, LockState], None]] = {}
        self._lock = threading.RLock()
        self._current_state: str = "idle"
        self._transition_count = 0
        self._last_transition_time: Optional[float] = None
        
    def register_control(self, control_id: str, widget_type: str, 
                       initial_state: Any = None) -> UIControl:
        """
        Registra un control para gestión de bloqueo.
        
        Args:
            control_id: Identificador único del control
            widget_type: Tipo de widget (button, entry, combobox, etc.)
            initial_state: Estado inicial del control
            
        Returns:
            UIControl creado
        """
        with self._lock:
            control = UIControl(
                control_id=control_id,
                widget_type=widget_type,
                original_state=initial_state or "normal",
                current_state=LockState.UNLOCKED
            )
            self._controls[control_id] = control
            logger.debug(f"Control registrado: {control_id} ({widget_type})")
            return control
    
    def unregister_control(self, control_id: str) -> bool:
        """
        Desregistra un control.
        
        Args:
            control_id: Identificador del control
            
        Returns:
            True si se desregistró correctamente
        """
        with self._lock:
            if control_id in self._controls:
                del self._controls[control_id]
                logger.debug(f"Control desregistrado: {control_id}")
                return True
            return False
    
    def register_rule(self, rule: LockRule) -> None:
        """
        Registra una regla de bloqueo.
        
        Args:
            rule: LockRule a registrar
        """
        with self._lock:
            self._rules.append(rule)
            self._rules.sort(key=lambda r: r.priority, reverse=True)
            logger.debug(f"Regla registrada: {rule.rule_id} (prioridad={rule.priority})")
    
    def add_rule(self, rule_id: str, trigger_state: str, 
                controls_to_lock: List[str], controls_to_unlock: Optional[List[str]] = None,
                priority: int = 0, timeout_seconds: float = 0) -> None:
        """
        Añade una regla de bloqueo de forma simple.
        
        Args:
            rule_id: Identificador de la regla
            trigger_state: Estado que activa la regla
            controls_to_lock: IDs de controles a bloquear
            controls_to_unlock: IDs de controles a desbloquear (opcional)
            priority: Prioridad de la regla
            timeout_seconds: Timeout opcional
        """
        rule = LockRule(
            rule_id=rule_id,
            trigger_state=trigger_state,
            controls_to_lock=controls_to_lock,
            controls_to_unlock=controls_to_unlock or [],
            priority=priority,
            timeout_seconds=timeout_seconds
        )
        self.register_rule(rule)
    
    def lock_control(self, control_id: str, reason: str = "state_transition") -> bool:
        """
        Bloquea un control específico.
        
        Args:
            control_id: Identificador del control
            reason: Razón del bloqueo
            
        Returns:
            True si se bloqueó correctamente
        """
        with self._lock:
            if control_id not in self._controls:
                logger.warning(f"Control no registrado: {control_id}")
                return False
            
            control = self._controls[control_id]
            
            if control.current_state == LockState.LOCKED:
                logger.debug(f"Control ya bloqueado: {control_id}")
                return True
            
            control.current_state = LockState.LOCKED
            control.last_lock_time = time.time()
            control.lock_reason = reason
            
            # Ejecutar callback si existe
            if control_id in self._callbacks:
                try:
                    self._callbacks[control_id](control_id, LockState.LOCKED)
                except Exception as e:
                    logger.error(f"Error en callback de lock para {control_id}: {e}")
            
            logger.debug(f"Control bloqueado: {control_id} (razón: {reason})")
            return True
    
    def unlock_control(self, control_id: str) -> bool:
        """
        Desbloquea un control específico.
        
        Args:
            control_id: Identificador del control
            
        Returns:
            True si se desbloqueó correctamente
        """
        with self._lock:
            if control_id not in self._controls:
                logger.warning(f"Control no registrado: {control_id}")
                return False
            
            control = self._controls[control_id]
            
            if control.current_state == LockState.UNLOCKED:
                logger.debug(f"Control ya desbloqueado: {control_id}")
                return True
            
            control.current_state = LockState.UNLOCKED
            control.last_lock_time = None
            control.lock_reason = None
            
            # Ejecutar callback si existe
            if control_id in self._callbacks:
                try:
                    self._callbacks[control_id](control_id, LockState.UNLOCKED)
                except Exception as e:
                    logger.error(f"Error en callback de unlock para {control_id}: {e}")
            
            logger.debug(f"Control desbloqueado: {control_id}")
            return True
    
    def register_control_callback(self, control_id: str, 
                                  callback: Callable[[str, LockState], None]) -> None:
        """
        Registra un callback para cambios de estado de un control.
        
        Args:
            control_id: Identificador del control
            callback: Función a llamar (control_id, nuevo_estado)
        """
        self._callbacks[control_id] = callback
    
    def transition_to_state(self, new_state: str) -> Dict[str, bool]:
        """
        Realiza una transición de estado, aplicando las reglas relevantes.
        
        Args:
            new_state: Nuevo estado del sistema
            
        Returns:
            Diccionario de control_id -> éxito del bloqueo/desbloqueo
        """
        with self._lock:
            self._transition_count += 1
            self._last_transition_time = time.time()
            old_state = self._current_state
            self._current_state = new_state
            
            logger.info(f"Transición de estado: {old_state} -> {new_state}")
            
            results = {}
            
            # Encontrar reglas aplicables para el nuevo estado
            applicable_rules = [
                rule for rule in self._rules 
                if rule.trigger_state == new_state
            ]
            
            # Aplicar reglas en orden de prioridad
            for rule in applicable_rules:
                # Bloquear controles
                for control_id in rule.controls_to_lock:
                    if control_id in self._controls:
                        results[control_id] = self.lock_control(control_id, f"rule:{rule.rule_id}")
                
                # Desbloquear controles
                for control_id in rule.controls_to_unlock:
                    if control_id in self._controls:
                        results[control_id] = self.unlock_control(control_id)
            
            # Si no hay reglas, mantener el estado actual
            if not applicable_rules:
                logger.debug(f"No hay reglas para el estado {new_state}, manteniendo estado actual")
            
            return results
    
    def lock_all(self, reason: str = "manual") -> Dict[str, bool]:
        """
        Bloquea todos los controles registrados.
        
        Args:
            reason: Razón del bloqueo
            
        Returns:
            Diccionario de control_id -> éxito
        """
        results = {}
        with self._lock:
            for control_id in self._controls:
                results[control_id] = self.lock_control(control_id, reason)
        return results
    
    def unlock_all(self) -> Dict[str, bool]:
        """
        Desbloquea todos los controles registrados.
        
        Returns:
            Diccionario de control_id -> éxito
        """
        results = {}
        with self._lock:
            for control_id in self._controls:
                results[control_id] = self.unlock_control(control_id)
        return results
    
    def get_control_state(self, control_id: str) -> Optional[LockState]:
        """Obtiene el estado de un control."""
        with self._lock:
            if control_id in self._controls:
                return self._controls[control_id].current_state
            return None
    
    def get_locked_controls(self) -> List[str]:
        """Obtiene la lista de controles actualmente bloqueados."""
        with self._lock:
            return [
                control_id for control_id, control 
                in self._controls.items() 
                if control.current_state == LockState.LOCKED
            ]
    
    def get_current_state(self) -> str:
        """Obtiene el estado actual del sistema."""
        return self._current_state
    
    def is_transitioning(self) -> bool:
        """Verifica si hay una transición en progreso."""
        with self._lock:
            return any(
                control.current_state == LockState.TRANSITIONING 
                for control in self._controls.values()
            )
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas del gestor."""
        with self._lock:
            return {
                "current_state": self._current_state,
                "total_controls": len(self._controls),
                "locked_controls": len(self.get_locked_controls()),
                "total_rules": len(self._rules),
                "transition_count": self._transition_count,
                "last_transition_time": self._last_transition_time
            }
    
    def is_control_locked(self, control_id: str) -> bool:
        """Verifica si un control específico está bloqueado."""
        state = self.get_control_state(control_id)
        return state == LockState.LOCKED


# Configuración de reglas predefinidas para el sistema de descargas
def get_default_download_rules() -> List[LockRule]:
    """Obtiene las reglas predefinidas para el flujo de descargas."""
    return [
        LockRule(
            rule_id="running_to_paused",
            trigger_state="paused",
            controls_to_lock=["btn_start_queue", "btn_clear_queue"],
            controls_to_unlock=["btn_pause_queue"],
            priority=10
        ),
        LockRule(
            rule_id="paused_to_running",
            trigger_state="running",
            controls_to_lock=["btn_clear_queue"],
            controls_to_unlock=["btn_pause_queue"],
            priority=10
        ),
        LockRule(
            rule_id="stopped_all_unlock",
            trigger_state="stopped",
            controls_to_lock=[],
            controls_to_unlock=["btn_start_queue", "btn_clear_queue", "btn_pause_queue"],
            priority=5
        )
    ]


_global_locking: Optional[DynamicUILocking] = None


def get_dynamic_ui_locking() -> DynamicUILocking:
    """Obtiene la instancia global del gestor de bloqueo de UI."""
    global _global_locking
    if _global_locking is None:
        _global_locking = DynamicUILocking()
        # Registrar reglas por defecto
        for rule in get_default_download_rules():
            _global_locking.register_rule(rule)
    return _global_locking


def reset_dynamic_ui_locking() -> None:
    """Reinicia la instancia global (para testing)."""
    global _global_locking
    _global_locking = None