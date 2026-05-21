"""
Memory Manager Module for KDP_MASTER Surveillance
Manages memory usage and liberates cache when RAM exceeds limits.
"""

import psutil
import os
import gc
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Callable, Dict, Any
import threading
import time
import logging


logger = logging.getLogger(__name__)


class MemoryStatus(Enum):
    """Memory usage status levels."""
    NORMAL = "normal"
    WARNING = "warning"
    CRITICAL = "critical"
    OVERLOAD = "overload"


@dataclass
class MemoryInfo:
    """Memory usage information."""
    total: float  # in MB
    available: float  # in MB
    used: float  # in MB
    percent_used: float
    process_memory: float  # in MB
    timestamp: float


@dataclass
class MemoryConfig:
    """Configuration for memory management."""
    warning_threshold: float = 70.0   # percent of total RAM
    critical_threshold: float = 85.0  # percent of total RAM
    overload_threshold: float = 95.0  # percent of total RAM
    process_memory_limit: float = 500.0  # MB limit for this process
    check_interval: float = 10.0      # seconds
    auto_cleanup: bool = True         # Automatically run cleanup
    cleanup_callback: Optional[Callable[[], None]] = None
    liberation_ratio: float = 0.5     # Fraction of cache to liberate (0.0-1.0)


class MemoryManager:
    """Manages memory usage and performs cleanup when needed."""

    def __init__(self, config: Optional[MemoryConfig] = None):
        self.config = config or MemoryConfig()
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._last_info: Optional[MemoryInfo] = None
        self._cleanup_in_progress = False
        self._cleanup_lock = threading.Lock()

    def start_monitoring(self):
        """Start memory monitoring in a background thread."""
        if self._monitoring:
            return
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

    def stop_monitoring(self):
        """Stop memory monitoring."""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
            self._monitor_thread = None

    def get_memory_info(self) -> dict:
        """Get current memory information."""
        try:
            # System memory
            vm = psutil.virtual_memory()
            total_mb = vm.total / (1024 ** 2)
            available_mb = vm.available / (1024 ** 2)
            used_mb = vm.used / (1024 ** 2)
            percent_used = vm.percent
            
            # Process memory
            process = psutil.Process(os.getpid())
            process_memory = process.memory_info().rss / (1024 ** 2)  # RSS in MB

            info = {
                "total_mb": total_mb,
                "available_mb": available_mb,
                "used_mb": used_mb,
                "percent_used": percent_used,
                "rss_mb": process_memory,
                "timestamp": time.time()
            }
            return info
        except Exception as e:
            logger.error(f"Error getting memory info: {e}")
            # Return a default state
            return {
                "total_mb": 0.0,
                "available_mb": 0.0,
                "used_mb": 0.0,
                "percent_used": 0.0,
                "rss_mb": 0.0,
                "timestamp": time.time()
            }

    def cleanup(self) -> float:
        """Attempt to free memory and return amount freed in MB."""
        import gc
        before = psutil.Process(os.getpid()).memory_info().rss
        gc.collect()
        after = psutil.Process(os.getpid()).memory_info().rss
        freed_mb = (before - after) / (1024 ** 2)
        return max(0, freed_mb)

    def get_last_info(self) -> Optional[MemoryInfo]:
        """Get the last recorded memory info."""
        return self._last_info

    def get_status(self) -> MemoryStatus:
        """Get current memory status."""
        if self._last_info is None:
            return MemoryStatus.NORMAL
            
        if self._last_info.percent_used >= self.config.overload_threshold:
            return MemoryStatus.OVERLOAD
        elif self._last_info.percent_used >= self.config.critical_threshold:
            return MemoryStatus.CRITICAL
        elif self._last_info.percent_used >= self.config.warning_threshold:
            return MemoryStatus.WARNING
        else:
            return MemoryStatus.NORMAL

    def is_process_over_limit(self) -> bool:
        """Check if process memory exceeds its limit."""
        if self._last_info is None:
            return False
        return self._last_info.process_memory > self.config.process_memory_limit

    def liberate_memory(self, ratio: Optional[float] = None) -> bool:
        """Attempt to liberate memory by cleaning caches and running garbage collection."""
        with self._cleanup_lock:
            if self._cleanup_in_progress:
                return False  # Already cleaning
            
            self._cleanup_in_progress = True
            try:
                logger.info("Starting memory liberation process")
                
                # Run garbage collection
                collected = gc.collect()
                logger.info(f"Garbage collector freed {collected} objects")
                
                # Clear various caches if available
                try:
                    # Clear Python's internal caches
                    import sys
                    if hasattr(sys, 'intern'):
                        sys.intern.__dict__.clear() if hasattr(sys.intern, '__dict__') else None
                    
                    # Clear module cache (careful with this)
                    # We'll be selective about what we clear
                    
                except Exception as e:
                    logger.debug(f"Error clearing internal caches: {e}")
                
                # Call cleanup callback if provided
                if self.config.cleanup_callback:
                    try:
                        self.config.cleanup_callback()
                        logger.info("Cleanup callback executed")
                    except Exception as e:
                        logger.error(f"Error in cleanup callback: {e}")
                
                # Additional memory liberation techniques
                # Force garbage collection again
                gc.collect()
                
                logger.info("Memory liberation process completed")
                return True
                
            except Exception as e:
                logger.error(f"Error during memory liberation: {e}")
                return False
            finally:
                self._cleanup_in_progress = False

    def _check_thresholds(self, info: MemoryInfo):
        """Check memory usage against thresholds and trigger actions."""
        status = self.get_status()
        
        # Auto cleanup if enabled and we're in critical or overload state
        if self.config.auto_cleanup and status in [MemoryStatus.CRITICAL, MemoryStatus.OVERLOAD]:
            if not self._cleanup_in_progress:
                logger.info(f"Memory usage at {info.percent_used:.1f}% ({status.value}), triggering auto cleanup")
                self.liberate_memory(self.config.liberation_ratio)
        
        # Check process memory limit
        if self.is_process_over_limit():
            logger.warning(f"Process memory ({info.process_memory:.1f} MB) exceeds limit ({self.config.process_memory_limit} MB)")
            # Try to liberate memory even if auto_cleanup is disabled for process limit
            if not self._cleanup_in_progress:
                self.liberate_memory(self.config.liberation_ratio)

    def _monitor_loop(self):
        """Main monitoring loop."""
        while self._monitoring:
            self.get_memory_info()
            time.sleep(self.config.check_interval)


def create_memory_manager(config: Optional[MemoryConfig] = None) -> MemoryManager:
    """Factory function to create a memory manager."""
    return MemoryManager(config)