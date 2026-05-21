"""
NTP Synchronizer Module for KDP_MASTER Surveillance
Synchronizes time with NTP servers and handles time drift.
"""

import time
import threading
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Callable
import ntplib
import logging


logger = logging.getLogger(__name__)


class SyncStatus(Enum):
    """Status of NTP synchronization."""
    UNSYNCHRONIZED = "unsynchronized"
    SYNCHRONIZED = "synchronized"
    FAILED = "failed"


@dataclass
class NTPResult:
    """Result of an NTP synchronization attempt."""
    status: SyncStatus
    offset: float = 0.0  # Offset in seconds
    delay: float = 0.0   # Round trip delay
    timestamp: float = 0.0  # Local timestamp of the sync
    server: str = ""     # NTP server used
    error_message: str = ""  # Error message if status is FAILED


@dataclass
class NTPSynchronizerConfig:
    """Configuration for NTP synchronization."""
    servers: list = None
    sync_interval: float = 3600.0  # Sync every hour by default
    timeout: float = 5.0
    retry_attempts: int = 3
    retry_delay: float = 1.0
    offset_threshold: float = 0.1  # Threshold to consider offset significant (seconds)

    def __post_init__(self):
        if self.servers is None:
            self.servers = [
                "time.google.com",
                "time.windows.com",
                "time.nist.gov",
                "pool.ntp.org"
            ]


class NTPSynchronizer:
    """Synchronizes system time with NTP servers."""

    def __init__(self, config: Optional[NTPSynchronizerConfig] = None):
        self.config = config or NTPSynchronizerConfig()
        self._last_sync_result: Optional[NTPResult] = None
        self._last_sync_time: float = 0.0
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._offset_callback: Optional[Callable[[float], None]] = None

    def start_monitoring(self):
        """Start NTP synchronization monitoring in a background thread."""
        if self._monitoring:
            return
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

    def stop_monitoring(self):
        """Stop NTP synchronization monitoring."""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
            self._monitor_thread = None

    def set_offset_callback(self, callback: Callable[[float], None]):
        """Set a callback to be called when significant time offset is detected."""
        self._offset_callback = callback

    def get_status(self) -> dict:
        """Get current sync status."""
        if self._last_sync_result:
            return {
                "status": self._last_sync_result.status.value,
                "offset_ms": self._last_sync_result.offset_ms,
                "server": self._last_sync_result.server,
                "last_sync": self._last_sync_time
            }
        return {
            "status": SyncStatus.UNSYNCHRONIZED.value,
            "offset_ms": 0.0,
            "server": None,
            "last_sync": 0.0
        }

    def sync_now(self) -> NTPResult:
        """Perform an immediate NTP synchronization."""
        return self._perform_sync()

    def get_last_sync_result(self) -> Optional[NTPResult]:
        """Get the result of the last synchronization attempt."""
        return self._last_sync_result

    def need_sync(self) -> bool:
        """Check if time synchronization is needed."""
        if self._last_sync_time == 0.0:
            return True
        return (time.time() - self._last_sync_time) > self.config.sync_interval

    def _perform_sync(self) -> NTPResult:
        """Perform NTP synchronization with retry logic."""
        start_time = time.time()
        
        for attempt in range(self.config.retry_attempts):
            for server in self.config.servers:
                try:
                    client = ntplib.NTPClient()
                    response = client.request(server, version=3, timeout=self.config.timeout)
                    
                    offset = response.offset
                    delay = response.delay
                    timestamp = response.tx_time
                    
                    result = NTPResult(
                        status=SyncStatus.SYNCHRONIZED,
                        offset=offset,
                        delay=delay,
                        timestamp=timestamp,
                        server=server,
                        error_message=""
                    )
                    
                    self._last_sync_result = result
                    self._last_sync_time = time.time()
                    
                    # Check if offset is significant and trigger callback
                    if self._offset_callback and abs(offset) > self.config.offset_threshold:
                        try:
                            self._offset_callback(offset)
                        except Exception as e:
                            logger.warning(f"Error in offset callback: {e}")
                    
                    logger.info(f"NTP sync successful with {server}: offset={offset:.3f}s")
                    return result
                    
                except ntplib.NTPException as e:
                    logger.debug(f"NTP error with {server}: {e}")
                    continue
                except Exception as e:
                    logger.debug(f"Unexpected error with {server}: {e}")
                    continue
            
            # If we got here, all servers failed for this attempt
            if attempt < self.config.retry_attempts - 1:
                time.sleep(self.config.retry_delay)
        
        # All attempts failed
        result = NTPResult(
            status=SyncStatus.FAILED,
            error_message=f"Failed to synchronize with any NTP server after {self.config.retry_attempts} attempts"
        )
        self._last_sync_result = result
        self._last_sync_time = time.time()
        logger.warning("NTP synchronization failed")
        return result

    def _monitor_loop(self):
        """Main monitoring loop."""
        while self._monitoring:
            if self.need_sync():
                self.sync_now()
            time.sleep(min(60, self.config.sync_interval))  # Check at least every minute


def create_ntp_synchronizer(config: Optional[NTPSynchronizerConfig] = None) -> NTPSynchronizer:
    """Factory function to create an NTP synchronizer."""
    return NTPSynchronizer(config)