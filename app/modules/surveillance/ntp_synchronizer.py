"""
KDP_MASTER - Surveillance Module: NTP Synchronizer
===================================================
Asegura timestamps correctos sincronizando con servidores NTP.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import time
import threading
from typing import Optional, Dict, Tuple
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum

logger = logging.getLogger(__name__)


class SyncStatus(Enum):
    SYNCED = "synced"
    DRIFTING = "drifting"
    UNSYNCED = "unsynced"
    ERROR = "error"


@dataclass
class NTPResult:
    server: str
    offset_ms: float
    delay_ms: float
    timestamp: datetime
    status: SyncStatus
    stratum: int = 0


@dataclass
class NTPSynchronizerConfig:
    servers: list = None
    check_interval: int = 300
    max_offset_ms: float = 1000.0
    drift_threshold_ms: float = 100.0
    auto_adjust: bool = True


class NTPSynchronizer:
    """
    Sincronizador NTP para timestamps precisos.
    """

    DEFAULT_SERVERS = [
        'pool.ntp.org',
        'time.google.com',
        'time.cloudflare.com',
        'ntp.ubuntu.com'
    ]

    def __init__(self, config: Optional[NTPSynchronizerConfig] = None):
        self.config = config or NTPSynchronizerConfig()
        if self.config.servers is None:
            self.config.servers = self.DEFAULT_SERVERS
        self._lock = threading.Lock()
        self._last_sync: Optional[datetime] = None
        self._last_offset: float = 0.0
        self._status: SyncStatus = SyncStatus.UNSYNCED
        self._is_syncing = False

    def _get_ntp_time(self, server: str) -> Optional[Tuple[float, float]]:
        """Obtiene tiempo NTP (retorna offset, delay)."""
        try:
            import socket
            import struct
            
            NTP_PACKET = b'\x1b' + 47 * b'\0'
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(5.0)
            
            t1 = time.time()
            sock.sendto(NTP_PACKET, (server, 123))
            data, _ = sock.recvfrom(1024)
            t4 = time.time()
            sock.close()
            
            t2, t3 = struct.unpack('!8I', data)[-2:]
            t2 -= 2208988800
            t3 -= 2208988800
            
            offset = ((t2 - t1) + (t3 - t4)) / 2
            delay = (t4 - t1) - (t3 - t2)
            
            return offset, delay * 1000
        except Exception as e:
            logger.debug(f"NTP request to {server} failed: {e}")
            return None

    def sync(self) -> Optional[NTPResult]:
        """Sincroniza con servidor NTP."""
        with self._lock:
            if self._is_syncing:
                return None
            self._is_syncing = True

        try:
            for server in self.config.servers:
                result = self._get_ntp_time(server)
                if result:
                    offset, delay = result
                    offset_ms = offset * 1000
                    
                    with self._lock:
                        self._last_offset = offset_ms
                        self._last_sync = datetime.now()
                        
                        if abs(offset_ms) < self.config.drift_threshold_ms:
                            self._status = SyncStatus.SYNCED
                        elif abs(offset_ms) < self.config.max_offset_ms:
                            self._status = SyncStatus.DRIFTING
                        else:
                            self._status = SyncStatus.UNSYNCED
                    
                    return NTPResult(
                        server=server,
                        offset_ms=offset_ms,
                        delay_ms=delay,
                        timestamp=datetime.now(),
                        status=self._status
                    )
            
            with self._lock:
                self._status = SyncStatus.ERROR
            
            return None

        finally:
            with self._lock:
                self._is_syncing = False

    def get_corrected_time(self) -> datetime:
        """Retorna tiempo corregido según offset."""
        with self._lock:
            offset = self._last_offset
        
        uncorrected = datetime.now(timezone.utc)
        corrected = uncorrected.timestamp() + (offset / 1000)
        return datetime.fromtimestamp(corrected, tz=timezone.utc)

    def get_status(self) -> Dict:
        with self._lock:
            return {
                "status": self._status.value,
                "last_sync": self._last_sync.isoformat() if self._last_sync else None,
                "last_offset_ms": self._last_offset,
                "servers": self.config.servers
            }

    def is_synced(self) -> bool:
        with self._lock:
            return self._status == SyncStatus.SYNCED


def create_ntp_synchronizer(**kwargs) -> NTPSynchronizer:
    return NTPSynchronizer(NTPSynchronizerConfig(**kwargs))