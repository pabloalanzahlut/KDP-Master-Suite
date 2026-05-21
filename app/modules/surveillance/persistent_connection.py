"""
Persistent Connection Module for KDP_MASTER Surveillance
Maintains persistent connections to reduce overhead and improve performance.
"""

import socket
import time
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Callable, Dict, Any
import threading
import logging


logger = logging.getLogger(__name__)


class ConnectionStatus(Enum):
    """Status of a persistent connection."""
    IDLE = "idle"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    FAILED = "failed"
    CLOSED = "closed"


@dataclass
class PersistentConnection:
    """Represents a persistent connection."""
    host: str
    port: int
    status: ConnectionStatus = ConnectionStatus.IDLE
    last_used: float = field(default_factory=time.time)
    connect_time: float = 0.0
    fail_count: int = 0
    sock: Optional[socket.socket] = None


@dataclass
class PersistentConnectionConfig:
    """Configuration for persistent connection."""
    timeout: float = 30.0          # Connection timeout
    keepalive_interval: float = 300.0  # Seconds to keep connection alive
    max_idle_time: float = 600.0   # Max time to keep idle connection open
    retry_attempts: int = 3        # Retry attempts on failure
    retry_delay: float = 1.0       # Delay between retries
    enable_keepalive: bool = True  # Enable TCP keepalive


class PersistentConnectionManager:
    """Manages persistent connections for surveillance operations."""

    def __init__(self, config: Optional[PersistentConnectionConfig] = None):
        self.config = config or PersistentConnectionConfig()
        self._connections: Dict[str, PersistentConnection] = {}
        self._lock = threading.RLock()

    def get_connection(self, host: str, port: int = 80) -> PersistentConnection:
        """Get or create a persistent connection for host:port."""
        key = f"{host}:{port}"
        with self._lock:
            if key in self._connections:
                conn = self._connections[key]
                # Check if connection is still valid
                if self._is_connection_valid(conn):
                    conn.last_used = time.time()
                    return conn
                else:
                    # Remove invalid connection
                    self._close_connection(conn)
                    del self._connections[key]
            
            # Create new connection
            conn = PersistentConnection(host=host, port=port)
            self._connections[key] = conn
            self._connect_connection(conn)
            return conn

    def release_connection(self, conn: PersistentConnection):
        """Release a connection back to the pool (it remains open for reuse)."""
        # In this implementation, we keep connections open until they expire or fail
        # The connection is automatically returned to the pool by not closing it
        pass

    def close_connection(self, host: str, port: int = 80):
        """Close and remove a specific connection."""
        key = f"{host}:{port}"
        with self._lock:
            if key in self._connections:
                conn = self._connections[key]
                self._close_connection(conn)
                del self._connections[key]

    def close_all_connections(self):
        """Close all persistent connections."""
        with self._lock:
            for conn in list(self._connections.values()):
                self._close_connection(conn)
            self._connections.clear()

    def _is_connection_valid(self, conn: PersistentConnection) -> bool:
        """Check if a connection is still valid and usable."""
        if conn.status != ConnectionStatus.CONNECTED:
            return False
        
        # Check if connection has been idle too long
        idle_time = time.time() - conn.last_used
        if idle_time > self.config.max_idle_time:
            return False
        
        # Check if we should send keepalive
        if self.config.enable_keepalive:
            # For simplicity, we'll just rely on the idle time check
            # In a more complex implementation, we might send actual keepalive packets
            pass
        
        # Check if the socket is still alive
        if conn.sock:
            try:
                # This is a non-blocking check
                conn.sock.send(b'')
                return True
            except:
                return False
        return False

    def _connect_connection(self, conn: PersistentConnection):
        """Establish a connection."""
        conn.status = ConnectionStatus.CONNECTING
        conn.connect_time = time.time()
        
        for attempt in range(self.config.retry_attempts):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(self.config.timeout)
                
                if self.config.enable_keepalive:
                    # Enable TCP keepalive
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
                    # Note: Platform-specific keepalive settings would go here
                
                sock.connect((conn.host, conn.port))
                conn.sock = sock
                conn.status = ConnectionStatus.CONNECTED
                conn.fail_count = 0
                logger.debug(f"Connected to {conn.host}:{conn.port}")
                return
                
            except Exception as e:
                logger.debug(f"Connection attempt {attempt+1} failed: {e}")
                if sock:
                    sock.close()
                if attempt < self.config.retry_attempts - 1:
                    time.sleep(self.config.retry_delay)
                else:
                    conn.status = ConnectionStatus.FAILED
                    conn.fail_count += 1
                    logger.warning(f"Failed to connect to {conn.host}:{conn.port} after {self.config.retry_attempts} attempts")

    def _close_connection(self, conn: PersistentConnection):
        """Close a connection."""
        if conn.sock:
            try:
                conn.sock.shutdown(socket.SHUT_RDWR)
                conn.sock.close()
            except:
                pass
            finally:
                conn.sock = None
        conn.status = ConnectionStatus.CLOSED

    def get_stats(self) -> dict:
        """Get connection statistics."""
        with self._lock:
            total = len(self._connections)
            connected = sum(1 for c in self._connections.values() if c.status == ConnectionStatus.CONNECTED)
            failed = sum(1 for c in self._connections.values() if c.status == ConnectionStatus.FAILED)
            idle = sum(1 for c in self._connections.values() if c.status == ConnectionStatus.IDLE)
            
            return {
                "total_connections": total,
                "active_sessions": connected,
                "connected": connected,
                "failed": failed,
                "idle": idle,
                "connections": [
                    {
                        "host": c.host,
                        "port": c.port,
                        "status": c.status.value,
                        "fail_count": c.fail_count,
                        "last_used": c.last_used
                    }
                    for c in self._connections.values()
                ]
            }


def create_persistent_connection_manager(config: Optional[PersistentConnectionConfig] = None) -> PersistentConnectionManager:
    """Factory function to create a persistent connection manager."""
    return PersistentConnectionManager(config)


# Alias for backward compatibility
PersistentConnection = PersistentConnectionManager