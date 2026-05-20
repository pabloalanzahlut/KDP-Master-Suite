"""
KDP_MASTER - Surveillance Module: Config Persister
==================================================
Guarda configuración cifrada de forma segura.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import json
import logging
import base64
from typing import Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class EncryptionMode(Enum):
    NONE = "none"
    KEY = "key"
    PASSWORD = "password"


@dataclass
class PersistConfig:
    path: str = "config.json.enc"
    encryption_mode: EncryptionMode = EncryptionMode.KEY
    key_env_var: str = "KDP_MASTER_KEY"
    max_backups: int = 3


class ConfigPersister:
    """
    Persistencia de configuración con encriptación.
    """

    def __init__(self, config: Optional[PersistConfig] = None):
        self.config = config or PersistConfig()
        self._config: Dict[str, Any] = {}
        self._key: Optional[bytes] = None
        self._load_key()

    def _load_key(self) -> None:
        """Carga clave de entorno."""
        if self.config.encryption_mode == EncryptionMode.NONE:
            return
        
        key_str = os.environ.get(self.config.key_env_var, "")
        if key_str:
            self._key = base64.b64decode(key_str)
        else:
            self._key = os.urandom(32)
            os.environ[self.config.key_env_var] = base64.b64encode(self._key).decode()
            logger.warning(f"Generated new encryption key. Set {self.config.key_env_var} to persist it.")

    def _encrypt(self, data: bytes) -> bytes:
        """Encripta datos."""
        if not self._key:
            return data
        
        try:
            from cryptography.fernet import Fernet
            return Fernet(self._key).encrypt(data)
        except ImportError:
            logger.warning("cryptography not available, storing unencrypted")
            return data

    def _decrypt(self, data: bytes) -> bytes:
        """Desencripta datos."""
        if not self._key:
            return data
        
        try:
            from cryptography.fernet import Fernet
            return Fernet(self._key).decrypt(data)
        except ImportError:
            return data

    def save(self, config: Dict[str, Any]) -> bool:
        """Guarda configuración."""
        try:
            self._config = config
            json_data = json.dumps(config, indent=2).encode('utf-8')
            
            if self.config.encryption_mode != EncryptionMode.NONE:
                json_data = self._encrypt(json_data)
            
            with open(self.config.path, 'wb') as f:
                f.write(json_data)
            
            self._create_backup()
            logger.info(f"Configuration saved to {self.config.path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save config: {e}")
            return False

    def load(self) -> Optional[Dict[str, Any]]:
        """Carga configuración."""
        if not os.path.exists(self.config.path):
            logger.debug("No saved configuration found")
            return None
        
        try:
            with open(self.config.path, 'rb') as f:
                data = f.read()
            
            if self.config.encryption_mode != EncryptionMode.NONE:
                data = self._decrypt(data)
            
            self._config = json.loads(data.decode('utf-8'))
            logger.info(f"Configuration loaded from {self.config.path}")
            return self._config
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return None

    def _create_backup(self) -> None:
        """Crea backup de configuración."""
        if not os.path.exists(self.config.path):
            return
        
        import shutil
        backup_path = f"{self.config.path}.bak"
        shutil.copy2(self.config.path, backup_path)
        
        backups = sorted([f for f in os.listdir('.') if f.startswith(f"{self.config.path}.bak")])
        while len(backups) > self.config.max_backups:
            os.remove(backups.pop(0))

    def get(self, key: str, default: Any = None) -> Any:
        """Obtiene valor de config."""
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Establece valor en config."""
        self._config[key] = value

    def merge(self, updates: Dict[str, Any]) -> None:
        """Fusiona actualizaciones."""
        self._config.update(updates)

    def clear(self) -> None:
        """Limpia configuración."""
        self._config.clear()


def create_persister(**kwargs) -> ConfigPersister:
    return ConfigPersister(PersistConfig(**kwargs))