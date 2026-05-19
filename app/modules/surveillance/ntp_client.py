"""
KDP_MASTER - Surveillance Module 12: NTP Client
================================================
Sincronizador de Hora (NTP): Asegura que los timestamps de ingesta coincidan 
con la fuente para evitar duplicados.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
"""

import time
import logging
import threading
import socket
import struct
from typing import Optional, Dict
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class NTPStatus(Enum):
    SYNCHRONIZED = "synchronized"
    UNSYNCHRONIZED = "unsynchronized"
    ERROR = "error"
    UNKNOWN = "unknown"


@dataclass
class NTPResult:
    status: NTPStatus
    offset_seconds: float
    delay_seconds: float
    timestamp: datetime
    server: str
    error: Optional[str] = None


@dataclass
class NTPConfig:
    servers: list = None
    sync_interval_seconds: int = 3600  # 1 hour
    timeout_seconds: float = 5.0
    max_retries: int = 3


class NTPClient:
    """
    Sincronizador de Hora (NTP)
    Sincroniza el reloj local con servidores NTP para timestamps precisos.
    """

    DEFAULT_CONFIG = NTPConfig(
        servers=['time.google.com', 'time.windows.com', 'pool.ntp.org']
    )

    def __init__(self, config: Optional[NTPConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        if self.config.servers is None:
            self.config.servers = ['time.google.com', 'time.windows.com', 'pool.ntp.org']
        
        self._lock = threading.Lock()
        self._last_sync: Optional[datetime] = None
        self._offset_seconds: float = 0.0
        self._status = NTPStatus.UNKNOWN
        self._is_syncing = False
        self._stats = {
            'total_syncs': 0,
            'successful_syncs': 0,
            'failed_syncs': 0
        }

    def _ntp_request(self, server: str, port: int = 123) -> Optional[NTPResult]:
        """Envía petición NTP a un servidor."""
        try:
            # NTP message format (RFC 5905)
            # LI (2 bits) | VN (3 bits) | Mode (3 bits) | Stratum (8 bits) | Poll (8 bits) | Precision (8 bits)
            # Followed by 8 bytes of zero for Root Delay, Root Dispersion, Reference ID
            # Then 4x 64-bit timestamps: Reference, Originate, Receive, Transmit
            
            msg = b'\x1b' + 47 * b'\0'  # LI=0, VN=3, Mode=3 (client)
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.config.timeout_seconds)
            
            send_time = time.time()
            sock.sendto(msg, (server, port))
            msg, addr = sock.recvfrom(1024)
            recv_time = time.time()
            sock.close()
            
            # Unpack the response
            if len(msg) >= 48:
                # Skip first 40 bytes (header fields we don't need)
                # Unpack the 4 timestamps as 64-bit values
                unpacked = struct.unpack("!12I", msg[40:40+48])  # 12 unsigned ints
                # NTP timestamps are 64-bit fixed point: seconds.fraction
                # We only need the transmit timestamp (index 9) and receive timestamp (index 8)
                # Actually, let's use a simpler approach for now
                
                # Extract transmit timestamp (seconds since 1900-01-01)
                tx_timestamp = struct.unpack("!I", msg[40:44])[0] + struct.unpack("!I", msg[44:48])[0] / 2**32
                rx_timestamp = struct.unpack("!I", msg[32:36])[0] + struct.unpack("!I", msg[36:40])[0] / 2**32
                
                # Convert from NTP epoch (1900) to Unix epoch (1970)
                ntp_to_unix = 2208988800  # 70 years * 365.25 days * 24 * 3600
                tx_time = tx_timestamp - ntp_to_unix
                rx_time = rx_timestamp - ntp_to_unix
                
                # Calculate offset and delay
                offset = ((rx_time - send_time) + (tx_time - recv_time)) / 2
                delay = (recv_time - send_time) - (tx_time - rx_time)
                
                return NTPResult(
                    status=NTPStatus.SYNCHRONIZED,
                    offset_seconds=offset,
                    delay_seconds=delay,
                    timestamp=datetime.fromtimestamp(tx_time),
                    server=server,
                    error=None
                )
            else:
                return NTPResult(
                    status=NTPStatus.ERROR,
                    offset_seconds=0,
                    delay_seconds=0,
                    timestamp=datetime.now(),
                    server=server,
                    error="Invalid NTP response length"
                )
                
        except socket.timeout:
            return NTPResult(
                status=NTPStatus.ERROR,
                offset_seconds=0,
                delay_seconds=0,
                timestamp=datetime.now(),
                server=server,
                error="NTP request timeout"
            )
        except Exception as e:
            return NTPResult(
                status=NTPStatus.ERROR,
                offset_seconds=0,
                delay_seconds=0,
                timestamp=datetime.now(),
                server=server,
                error=str(e)
            )

    def sync_time(self, force: bool = False) -> NTPResult:
        """
        Sincroniza el tiempo con servidores NTP.

        Args:
            force: Forzar sincronización incluso si no es tiempo

        Returns:
            NTPResult con el resultado de la sincronización
        """
        with self._lock:
            if not force and self._last_sync:
                time_since_sync = (datetime.now() - self._last_sync).total_seconds()
                if time_since_sync < self.config.sync_interval_seconds:
                    # Return cached result
                    return NTPResult(
                        status=self._status,
                        offset_seconds=self._offset_seconds,
                        delay_seconds=0,
                        timestamp=self._last_sync,
                        server="cached",
                        error=None
                    )

            self._is_syncing = True

        # Try each server until one succeeds
        result = None
        for server in self.config.servers:
            result = self._ntp_request(server)
            if result and result.status == NTPStatus.SYNCHRONIZED:
                break
            time.sleep(0.5)  # Brief pause between retries

        if result and result.status == NTPStatus.SYNCHRONIZED:
            with self._lock:
                self._last_sync = datetime.now()
                self._offset_seconds = result.offset_seconds
                self._status = NTPStatus.SYNCHRONIZED
                self._stats['successful_syncs'] += 1
                logger.info(f"NTP sync successful with {result.server}: offset={result.offset_seconds:.3f}s")
        else:
            with self._lock:
                self._status = NTPStatus.ERROR
                self._stats['failed_syncs'] += 1
                logger.warning(f"NTP sync failed: {result.error if result else 'No response'}")

        with self._lock:
            self._is_syncing = False
            self._stats['total_syncs'] += 1

        return result or NTPResult(
            status=NTPStatus.ERROR,
            offset_seconds=0,
            delay_seconds=0,
            timestamp=datetime.now(),
            server="none",
            error="No NTP servers responded"
        )

    def get_current_time(self) -> datetime:
        """Obtiene el tiempo actual ajustado por el offset NTP."""
        return datetime.now() + timedelta(seconds=self._offset_seconds)

    def get_offset(self) -> float:
        """Obtiene el offset actual en segundos."""
        with self._lock:
            return self._offset_seconds

    def is_synchronized(self) -> bool:
        """Verifica si el reloj está sincronizado."""
        with self._lock:
            return self._status == NTPStatus.SYNCHRONIZED

    def get_status(self) -> NTPStatus:
        """Obtiene el estado actual de sincronización."""
        with self._lock:
            return self._status

    def get_status_summary(self) -> Dict:
        """Obtiene resumen del estado NTP."""
        with self._lock:
            return {
                "status": self._status.value,
                "offset_seconds": self._offset_seconds,
                "last_sync": self._last_sync.isoformat() if self._last_sync else None,
                "is_synchronized": self.is_synchronized(),
                "stats": self._stats.copy()
            }

    def reset(self) -> None:
        """Resetea el cliente NTP."""
        with self._lock:
            self._last_sync = None
            self._offset_seconds = 0.0
            self._status = NTPStatus.UNKNOWN
            self._stats = {
                'total_syncs': 0,
                'successful_syncs': 0,
                'failed_syncs': 0
            }
            logger.info("NTP client reset")


def create_ntp_client(config: Optional[NTPConfig] = None) -> NTPClient:
    """Factory function para crear NTPClient."""
    return NTPClient(config=config)