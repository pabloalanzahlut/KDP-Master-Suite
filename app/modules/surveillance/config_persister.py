"""
Config Persister Module for KDP_MASTER Surveillance
Securely stores and retrieves configuration data with encryption.
"""

import json
import os
import base64
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, Callable
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import logging


logger = logging.getLogger(__name__)


class EncryptionMode(Enum):
    """Encryption modes for configuration persistence."""
    NONE = "none"
    BASIC = "basic"
    STRONG = "strong"


@dataclass
class PersistConfig:
    """Configuration for config persister."""
    encryption_mode: EncryptionMode = EncryptionMode.BASIC
    key_file: str = "surveillance.key"
    config_file: str = "surveillance_config.json"
    password: Optional[str] = None  # Used to derive encryption key
    auto_save: bool = True
    auto_load: bool = True
    backup_count: int = 3  # Number of backups to keep


@dataclass
class ConfigPersister:
    """Persists configuration data securely."""

    def __init__(self, config: Optional[PersistConfig] = None):
        self.config = config or PersistConfig()
        self._encryption_key: Optional[bytes] = None
        self._data: Dict[str, Any] = {}
        self._initialize_encryption()
        
        if self.config.auto_load:
            self.load()

    def _initialize_encryption(self):
        """Initialize encryption key based on configuration."""
        if self.config.encryption_mode == EncryptionMode.NONE:
            self._encryption_key = None
            return
        
        # Generate or load encryption key
        if self.config.password:
            # Derive key from password
            salt = b'fixed_salt_for_surveillance'  # In production, use random salt stored separately
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            self._encryption_key = base64.urlsafe_b64encode(kdf.derive(self.config.password.encode()))
        elif os.path.exists(self.config.key_file):
            # Load existing key
            try:
                with open(self.config.key_file, 'rb') as f:
                    self._encryption_key = f.read()
            except Exception as e:
                logger.warning(f"Could not load encryption key: {e}")
                self._encryption_key = self._generate_key()
        else:
            # Generate new key
            self._encryption_key = self._generate_key()
            try:
                with open(self.config.key_file, 'wb') as f:
                    f.write(self._encryption_key)
            except Exception as e:
                logger.warning(f"Could not save encryption key: {e}")

    def _generate_key(self) -> bytes:
        """Generate a new encryption key."""
        key = Fernet.generate_key()
        return key

    def _encrypt_data(self, data: str) -> str:
        """Encrypt data using Fernet symmetric encryption."""
        if self.config.encryption_mode == EncryptionMode.NONE or not self._encryption_key:
            return data
        
        try:
            f = Fernet(self._encryption_key)
            encrypted = f.encrypt(data.encode())
            return base64.urlsafe_b64encode(encrypted).decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            return data  # Return unencrypted as fallback

    def _decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt data using Fernet symmetric encryption."""
        if self.config.encryption_mode == EncryptionMode.NONE or not self._encryption_key:
            return encrypted_data
        
        try:
            f = Fernet(self._encryption_key)
            decoded = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted = f.decrypt(decoded)
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            return encrypted_data  # Return as-is as fallback

    def set(self, key: str, value: Any):
        """Set a configuration value."""
        self._data[key] = value
        if self.config.auto_save:
            self.save()

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        return self._data.get(key, default)

    def delete(self, key: str):
        """Delete a configuration value."""
        if key in self._data:
            del self._data[key]
            if self.config.auto_save:
                self.save()

    def clear(self):
        """Clear all configuration data."""
        self._data.clear()
        if self.config.auto_save:
            self.save()

    def save(self):
        """Save configuration to file."""
        try:
            # Convert data to JSON string
            json_data = json.dumps(self._data, indent=2)
            
            # Encrypt if needed
            if self.config.encryption_mode != EncryptionMode.NONE:
                json_data = self._encrypt_data(json_data)
            
            # Create backup if file exists
            if os.path.exists(self.config.config_file) and self.config.backup_count > 0:
                self._create_backup()
            
            # Write to file
            with open(self.config.config_file, 'w') as f:
                f.write(json_data)
                
            logger.debug(f"Configuration saved to {self.config.config_file}")
            
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")

    def load(self):
        """Load configuration from file."""
        try:
            if not os.path.exists(self.config.config_file):
                logger.debug(f"Config file {self.config.config_file} does not exist")
                return
            
            # Read file
            with open(self.config.config_file, 'r') as f:
                file_data = f.read()
            
            # Decrypt if needed
            if self.config.encryption_mode != EncryptionMode.NONE:
                file_data = self._decrypt_data(file_data)
            
            # Parse JSON
            self._data = json.loads(file_data)
            
            logger.debug(f"Configuration loaded from {self.config.config_file}")
            
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            self._data = {}  # Reset to empty on error

    def _create_backup(self):
        """Create a backup of the current config file."""
        try:
            if not os.path.exists(self.config.config_file):
                return
            
            # Find next backup number
            backup_num = 1
            while os.path.exists(f"{self.config.config_file}.backup{backup_num}"):
                backup_num += 1
                if backup_num > self.config.backup_count:
                    # Remove oldest backup
                    oldest = f"{self.config.config_file}.backup{self.config.backup_count}"
                    if os.path.exists(oldest):
                        os.remove(oldest)
                    break
            
            # Shift existing backups up
            for i in range(min(backup_num - 1, self.config.backup_count), 0, -1):
                src = f"{self.config.config_file}.backup{i}"
                dst = f"{self.config.config_file}.backup{i + 1}"
                if os.path.exists(src):
                    os.rename(src, dst)
            
            # Create new backup
            os.rename(self.config.config_file, f"{self.config.config_file}.backup1")
            
        except Exception as e:
            logger.warning(f"Failed to create backup: {e}")

    def get_all(self) -> Dict[str, Any]:
        """Get a copy of all configuration data."""
        return self._data.copy()


def create_config_persister(config: Optional[PersistConfig] = None) -> ConfigPersister:
    """Factory function to create a config persister."""
    return ConfigPersister(config)