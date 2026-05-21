"""
TCP Optimizer Module for KDP_MASTER Surveillance
Optimizes TCP socket parameters for better network performance.
"""

import socket
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict, Any
import logging


logger = logging.getLogger(__name__)


class TCPOptimizerMode(Enum):
    """Modes of TCP optimization."""
    NORMAL = "normal"
    LATENCY_OPTIMIZED = "latency_optimized"
    THROUGHPUT_OPTIMIZED = "throughput_optimized"
    CONSERVATIVE = "conservative"


@dataclass
class TCPOptimizer:
    """TCP optimizer for adjusting socket parameters."""
    mode: TCPOptimizerMode = TCPOptimizerMode.NORMAL
    custom_settings: Dict[str, int] = None

    def __post_init__(self):
        if self.custom_settings is None:
            self.custom_settings = {}


@dataclass
class TCPOptimizerConfig:
    """Configuration for TCP optimization."""
    mode: TCPOptimizerMode = TCPOptimizerMode.NORMAL
    # Socket buffer sizes
    send_buffer_size: int = 65535  # bytes
    receive_buffer_size: int = 65535  # bytes
    # TCP specific options
    tcp_nodelay: bool = True  # Disable Nagle's algorithm
    tcp_keepalive: bool = True
    tcp_keepidle: int = 600  # seconds
    tcp_keepintvl: int = 60  # seconds
    tcp_keepcnt: int = 6     # number of probes
    # Timeout settings
    timeout: float = 30.0    # seconds


class TCPOptimizer:
    """Optimizes TCP socket parameters for better performance."""

    def __init__(self, config: Optional[TCPOptimizerConfig] = None):
        self.config = config or TCPOptimizerConfig()
        self._apply_preset_settings()

    def _apply_preset_settings(self):
        """Apply preset configurations based on mode."""
        if self.config.mode == TCPOptimizerMode.LATENCY_OPTIMIZED:
            # Optimize for low latency
            self.config.send_buffer_size = 16384
            self.config.receive_buffer_size = 16384
            self.config.tcp_nodelay = True  # Disable Nagle's
            self.config.tcp_keepalive = False  # Disable keepalive to reduce overhead
            
        elif self.config.mode == TCPOptimizerMode.THROUGHPUT_OPTIMIZED:
            # Optimize for high throughput
            self.config.send_buffer_size = 256 * 1024  # 256KB
            self.config.receive_buffer_size = 256 * 1024  # 256KB
            self.config.tcp_nodelay = False  # Enable Nagle's for better batching
            self.config.tcp_keepalive = True
            
        elif self.config.mode == TCPOptimizerMode.CONSERVATIVE:
            # Conservative settings for stability
            self.config.send_buffer_size = 8192
            self.config.receive_buffer_size = 8192
            self.config.tcp_nodelay = False
            self.config.tcp_keepalive = True
            self.config.tcp_keepidle = 300
            self.config.tcp_keepintvl = 30
            self.config.tcp_keepcnt = 3
            
        # NORMAL mode uses default values

    def optimize_socket(self, sock: socket.socket) -> bool:
        """Apply TCP optimizations to a socket."""
        try:
            # Set buffer sizes
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, self.config.send_buffer_size)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, self.config.receive_buffer_size)
            
            # Set TCP-specific options if available
            if hasattr(socket, 'TCP_NODELAY'):
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 
                              1 if self.config.tcp_nodelay else 0)
            
            if hasattr(socket, 'TCP_KEEPALIVE'):
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPALIVE,
                              1 if self.config.tcp_keepalive else 0)
                
            if hasattr(socket, 'TCP_KEEPIDLE'):
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPIDLE,
                              self.config.tcp_keepidle)
                              
            if hasattr(socket, 'TCP_KEEPINTVL'):
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPINTVL,
                              self.config.tcp_keepintvl)
                              
            if hasattr(socket, 'TCP_KEEPCNT'):
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPCNT,
                              self.config.tcp_keepcnt)
            
            # Set timeout
            sock.settimeout(self.config.timeout)
            
            logger.debug(f"Applied TCP optimizations: mode={self.config.mode.value}")
            return True
            
        except Exception as e:
            logger.warning(f"Failed to apply TCP optimizations: {e}")
            return False

    def get_current_parameters(self) -> dict:
        """Get current TCP optimization parameters."""
        return {
            "mode": self.config.mode.value,
            "send_buffer_size": self.config.send_buffer_size,
            "receive_buffer_size": self.config.receive_buffer_size,
            "tcp_nodelay": self.config.tcp_nodelay,
            "tcp_keepalive": self.config.tcp_keepalive,
            "tcp_keepidle": self.config.tcp_keepidle,
            "tcp_keepintvl": self.config.tcp_keepintvl,
            "tcp_keepcnt": self.config.tcp_keepcnt,
            "timeout": self.config.timeout
        }

    def update_config(self, config: TCPOptimizerConfig):
        """Update the optimizer configuration."""
        self.config = config
        self._apply_preset_settings()


def create_tcp_optimizer(config: Optional[TCPOptimizerConfig] = None) -> TCPOptimizer:
    """Factory function to create a TCP optimizer."""
    return TCPOptimizer(config)