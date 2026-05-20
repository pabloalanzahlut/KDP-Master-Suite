"""
KDP_MASTER - Surveillance Module: Hot Config Reloader
====================================================
Aplica cambios de configuración sin reiniciar.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import json
import logging
import threading
import time
import hashlib
from typing import Optional, Dict, Any, Callable
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ConfigChange:
    key: str
    old_value: Any
    new_value: Any
    timestamp: datetime
    source: str = "manual"


@dataclass
class HotReloaderConfig:
    config_file: str = "config.json"
    check_interval: int = 5
    auto_backup: bool = True
    backup_dir: str = "backups"


class HotConfigReloader:
    """
    Recargador de configuración en caliente.
    """

    def __init__(self, config: Optional[HotReloaderConfig] = None):
        self.config = config or HotReloaderConfig()
        self._lock = threading.Lock()
        self._config: Dict[str, Any] = {}
        self._last_hash: Optional[str] = None
        self._callbacks: Dict[str, list] = {}
        self._change_history: list = []
        self._is_monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None

    def load(self) -> Dict[str, Any]:
        """Carga configuración desde archivo."""
        if not os.path.exists(self.config.config_file):
            logger.warning(f"Config file not found: {self.config.config_file}")
            return {}
        
        try:
            with open(self.config.config_file, 'r') as f:
                self._config = json.load(f)
            self._last_hash = self._compute_hash()
            logger.info(f"Configuration loaded from {self.config.config_file}")
            return self._config
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return {}

    def save(self) -> bool:
        """Guarda configuración a archivo."""
        try:
            if self.config.auto_backup:
                self._create_backup()
            
            with open(self.config.config_file, 'w') as f:
                json.dump(self._config, f, indent=2)
            
            self._last_hash = self._compute_hash()
            logger.info(f"Configuration saved to {self.config.config_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save config: {e}")
            return False

    def get(self, key: str, default: Any = None) -> Any:
        """Obtiene valor de configuración."""
        return self._config.get(key, default)

    def set(self, key: str, value: Any, save: bool = True) -> None:
        """Establece valor de configuración."""
        with self._lock:
            old_value = self._config.get(key)
            self._config[key] = value
            
            change = ConfigChange(
                key=key,
                old_value=old_value,
                new_value=value,
                timestamp=datetime.now()
            )
            self._change_history.append(change)
            
            self._notify_callbacks('on_change', change)
        
        if save:
            self.save()

    def update(self, updates: Dict[str, Any], save: bool = True) -> None:
        """Actualiza múltiples valores."""
        changes = []
        
        with self._lock:
            for key, value in updates.items():
                old_value = self._config.get(key)
                self._config[key] = value
                changes.append(ConfigChange(
                    key=key,
                    old_value=old_value,
                    new_value=value,
                    timestamp=datetime.now()
                ))
            
            self._change_history.extend(changes)
            
            for change in changes:
                self._notify_callbacks('on_change', change)
        
        if save:
            self.save()

    def _compute_hash(self) -> Optional[str]:
        """Computa hash del archivo."""
        if not os.path.exists(self.config.config_file):
            return None
        try:
            with open(self.config.config_file, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except Exception:
            return None

    def _has_changes(self) -> bool:
        """Verifica si hay cambios en el archivo."""
        current_hash = self._compute_hash()
        return current_hash != self._last_hash

    def _create_backup(self) -> None:
        """Crea backup de configuración."""
        if not os.path.exists(self.config.config_file):
            return
        
        import shutil
        os.makedirs(self.config.backup_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(self.config.backup_dir, f"config_{timestamp}.json")
        shutil.copy2(self.config.config_file, backup_path)
        
        backups = sorted([
            f for f in os.listdir(self.config.backup_dir)
            if f.startswith("config_")
        ], reverse=True)
        
        while len(backups) > 10:
            os.remove(os.path.join(self.config.backup_dir, backups.pop()))

    def check_for_changes(self) -> bool:
        """Verifica cambios y recarga si es necesario."""
        if not self._has_changes():
            return False
        
        logger.info("Configuration file changed, reloading...")
        
        old_config = dict(self._config)
        self.load()
        
        changes = []
        for key in set(list(old_config.keys()) + list(self._config.keys())):
            if old_config.get(key) != self._config.get(key):
                changes.append(ConfigChange(
                    key=key,
                    old_value=old_config.get(key),
                    new_value=self._config.get(key),
                    timestamp=datetime.now()
                ))
        
        for change in changes:
            self._notify_callbacks('on_change', change)
        
        self._notify_callbacks('on_reload', old_config, dict(self._config))
        
        return True

    def register_callback(self, event: str, callback: Callable) -> None:
        """Registra callback para eventos."""
        if event not in self._callbacks:
            self._callbacks[event] = []
        if callback not in self._callbacks[event]:
            self._callbacks[event].append(callback)

    def _notify_callbacks(self, event: str, *args) -> None:
        for cb in self._callbacks.get(event, []):
            try:
                cb(*args)
            except Exception as e:
                logger.error(f"Callback error: {e}")

    def start_monitoring(self) -> None:
        """Inicia monitoreo de cambios."""
        if self._is_monitoring:
            return
        
        self._is_monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
        logger.info("Hot config monitoring started")

    def stop_monitoring(self) -> None:
        """Detiene monitoreo."""
        self._is_monitoring = False
        logger.info("Hot config monitoring stopped")

    def _monitor_loop(self) -> None:
        """Loop de monitoreo."""
        while self._is_monitoring:
            self.check_for_changes()
            time.sleep(self.config.check_interval)

    def get_change_history(self) -> list:
        """Retorna historial de cambios."""
        return list(self._change_history)

    def rollback(self, key: str) -> bool:
        """Revierte un cambio específico."""
        for change in reversed(self._change_history):
            if change.key == key:
                self.set(key, change.old_value)
                return True
        return False


def create_hot_reloader(**kwargs) -> HotConfigReloader:
    return HotConfigReloader(HotReloaderConfig(**kwargs))