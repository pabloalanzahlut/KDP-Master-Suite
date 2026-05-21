"""
Rotating Log Manager Module for KDP_MASTER Surveillance
Manages log files with rotation to keep only the most recent logs.
"""

import os
import time
import glob
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List
import logging
import shutil


logger = logging.getLogger(__name__)


@dataclass
class LogFile:
    """Information about a log file."""
    path: str
    size: int = 0
    modified_time: float = 0.0
    is_active: bool = False


@dataclass
class RotatingLogConfig:
    """Configuration for rotating log manager."""
    log_dir: str = "logs"
    log_prefix: str = "surveillance"
    max_files: int = 10  # Maximum number of log files to keep
    max_size_mb: float = 10.0  # Maximum size per log file in MB
    rotation_interval: float = 3600.0  # Rotation interval in seconds (1 hour)
    compress_old: bool = True  # Compress old log files


class RotatingLogManager:
    """Manages log files with rotation."""

    def __init__(self, config: Optional[RotatingLogConfig] = None):
        self.config = config or RotatingLogConfig()
        self._current_log_file: Optional[str] = None
        self._current_log_size: int = 0
        self._last_rotation_time: float = 0.0
        self._ensure_log_dir()

    def _ensure_log_dir(self):
        """Ensure log directory exists."""
        os.makedirs(self.config.log_dir, exist_ok=True)

    def get_stats(self) -> dict:
        """Get log manager statistics."""
        log_files = self.get_log_files()
        total_size = sum(f.size for f in log_files)
        return {
            "total_files": len(log_files),
            "total_size_bytes": total_size,
            "total_size_mb": total_size / (1024 * 1024),
            "max_files": self.config.max_files,
            "current_log": self._current_log_file,
            "active_file": self._current_log_file,
            "files": [f.path for f in log_files[:5]]
        }

    def get_current_log_file(self) -> str:
        """Get or create the current log file."""
        if self._current_log_file is None or self._should_rotate():
            self._rotate()
        return self._current_log_file

    def write_log(self, message: str):
        """Write a message to the current log file."""
        log_file = self.get_current_log_file()
        try:
            with open(log_file, 'a') as f:
                f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - {message}\n")
            self._current_log_size = os.path.getsize(log_file)
        except Exception as e:
            logger.error(f"Failed to write to log file: {e}")

    def _should_rotate(self) -> bool:
        """Check if we should rotate the log file."""
        if self._current_log_file is None:
            return True
        
        # Check size
        max_size_bytes = self.config.max_size_mb * 1024 * 1024
        if self._current_log_size >= max_size_bytes:
            return True
        
        # Check time
        if time.time() - self._last_rotation_time >= self.config.rotation_interval:
            return True
        
        return False

    def _rotate(self):
        """Rotate the log file."""
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        
        # Create new log file
        self._current_log_file = os.path.join(
            self.config.log_dir,
            f"{self.config.log_prefix}_{timestamp}.log"
        )
        self._current_log_size = 0
        self._last_rotation_time = time.time()
        
        # Clean up old files
        self._cleanup_old_logs()
        
        logger.debug(f"Rotated log file to {self._current_log_file}")

    def _cleanup_old_logs(self):
        """Remove old log files exceeding max_files limit."""
        pattern = os.path.join(self.config.log_dir, f"{self.config.log_prefix}_*.log")
        log_files = glob.glob(pattern)
        
        # Sort by modification time (oldest first)
        log_files.sort(key=lambda f: os.path.getmtime(f))
        
        # Remove excess files
        while len(log_files) > self.config.max_files:
            old_file = log_files.pop(0)
            try:
                if self.config.compress_old:
                    # Compress before deleting
                    compressed = old_file + '.gz'
                    import gzip
                    with open(old_file, 'rb') as f_in:
                        with gzip.open(compressed, 'wb') as f_out:
                            shutil.copyfileobj(f_in, f_out)
                    os.remove(old_file)
                    logger.debug(f"Compressed old log file: {old_file}")
                else:
                    os.remove(old_file)
                    logger.debug(f"Removed old log file: {old_file}")
            except Exception as e:
                logger.warning(f"Failed to clean up old log file {old_file}: {e}")

    def get_log_files(self) -> List[LogFile]:
        """Get list of all log files."""
        pattern = os.path.join(self.config.log_dir, f"{self.config.log_prefix}_*.log*")
        log_files = glob.glob(pattern)
        
        result = []
        for path in log_files:
            stat = os.stat(path)
            result.append(LogFile(
                path=path,
                size=stat.st_size,
                modified_time=stat.st_mtime,
                is_active=(path == self._current_log_file)
            ))
        
        # Sort by modification time (newest first)
        result.sort(key=lambda f: f.modified_time, reverse=True)
        return result

    def get_active_log_file(self) -> Optional[LogFile]:
        """Get the active log file."""
        if self._current_log_file and os.path.exists(self._current_log_file):
            stat = os.stat(self._current_log_file)
            return LogFile(
                path=self._current_log_file,
                size=stat.st_size,
                modified_time=stat.st_mtime,
                is_active=True
            )
        return None


def create_log_manager(config: Optional[RotatingLogConfig] = None) -> RotatingLogManager:
    """Factory function to create a rotating log manager."""
    return RotatingLogManager(config)