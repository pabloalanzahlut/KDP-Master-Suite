"""
Hot Config Reloader Module for KDP_MASTER Surveillance
Reloads configuration without restarting the surveillance process.
"""

import os
import time
import json
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Callable, Dict, Any, List
import threading
import logging


logger = logging.getLogger(__name__)


class ConfigChangeType(Enum):
    """Type of configuration change."""
    ADDED = "added"
    MODIFIED = "modified"
    DELETED = "deleted"


@dataclass
class ConfigChange:
    """Represents a configuration change."""
    key: str
    change_type: ConfigChangeType
    old_value: Any = None
    new_value: Any = None
    timestamp: float = field(default_factory=time.time)


@dataclass
class HotReloaderConfig:
    """Configuration for hot config reloader."""
    config_file: str = "surveillance_config.json"
    check_interval: float = 5.0  # How often to check for changes
    auto_reload: bool = True
    callback: Optional[Callable[[ConfigChange], None]] = None
    validate_before_reload: bool = True


class HotConfigReloader:
    """Reloads configuration without restarting."""

    def __init__(self, config: Optional[HotReloaderConfig] = None):
        self.config = config or HotReloaderConfig()
        self._current_config: Dict[str, Any] = {}
        self._last_modified: float = 0.0
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._lock = threading.RLock()
        self._change_history: List[ConfigChange] = []

    def start_monitoring(self):
        """Start monitoring for configuration changes."""
        if self._monitoring:
            return
        self._monitoring = True
        # Load initial config
        self._load_config()
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

    def stop_monitoring(self):
        """Stop monitoring for configuration changes."""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
            self._monitor_thread = None

    def set(self, key: str, value: Any):
        """Set a configuration value."""
        with self._lock:
            self._current_config[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        with self._lock:
            return self._current_config.get(key, default)

    def reload(self) -> bool:
        """Manually reload configuration."""
        return self._load_config()

    def get_config(self) -> Dict[str, Any]:
        """Get current configuration."""
        with self._lock:
            return self._current_config.copy()

    def get_change_history(self) -> List[ConfigChange]:
        """Get history of configuration changes."""
        with self._lock:
            return list(self._change_history)

    def _load_config(self) -> bool:
        """Load configuration from file."""
        try:
            if not os.path.exists(self.config.config_file):
                logger.debug(f"Config file {self.config.config_file} does not exist")
                return False
            
            # Check modification time
            mtime = os.path.getmtime(self.config.config_file)
            if mtime <= self._last_modified:
                return False  # No change
            
            # Read new config
            with open(self.config.config_file, 'r') as f:
                new_config = json.load(f)
            
            # Detect changes
            changes = self._detect_changes(self._current_config, new_config)
            
            # Validate if configured
            if self.config.validate_before_reload:
                if not self._validate_config(new_config):
                    logger.warning("New configuration failed validation, skipping reload")
                    return False
            
            # Apply new config
            with self._lock:
                self._current_config = new_config
                self._last_modified = mtime
                self._change_history.extend(changes)
            
            # Notify callback for each change
            if self.config.callback:
                for change in changes:
                    try:
                        self.config.callback(change)
                    except Exception as e:
                        logger.error(f"Error in config change callback: {e}")
            
            if changes:
                logger.info(f"Configuration reloaded with {len(changes)} changes")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to reload configuration: {e}")
            return False

    def _detect_changes(self, old_config: Dict[str, Any], 
                        new_config: Dict[str, Any]) -> List[ConfigChange]:
        """Detect changes between old and new configuration."""
        changes = []
        
        # Check for added/modified keys
        for key, new_value in new_config.items():
            if key not in old_config:
                changes.append(ConfigChange(
                    key=key,
                    change_type=ConfigChangeType.ADDED,
                    new_value=new_value
                ))
            elif old_config[key] != new_value:
                changes.append(ConfigChange(
                    key=key,
                    change_type=ConfigChangeType.MODIFIED,
                    old_value=old_config[key],
                    new_value=new_value
                ))
        
        # Check for deleted keys
        for key in old_config:
            if key not in new_config:
                changes.append(ConfigChange(
                    key=key,
                    change_type=ConfigChangeType.DELETED,
                    old_value=old_config[key]
                ))
        
        return changes

    def _validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate configuration before applying."""
        # Basic validation - can be extended
        if not isinstance(config, dict):
            return False
        return True

    def _monitor_loop(self):
        """Main monitoring loop."""
        while self._monitoring:
            if self.config.auto_reload:
                self._load_config()
            time.sleep(self.config.check_interval)


def create_hot_reloader(config: Optional[HotReloaderConfig] = None) -> HotConfigReloader:
    """Factory function to create a hot config reloader."""
    return HotConfigReloader(config)