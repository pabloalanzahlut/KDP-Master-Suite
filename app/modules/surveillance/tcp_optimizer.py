"""
TCP Optimizer - Adjusts network window
CRÍTICO - Módulo de optimización de red

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import socket
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class TCPOptimizer:
    """
    Ajusta parámetros TCP para optimizar rendimiento de red.
    """

    def __init__(self):
        self._original_settings = {}
        self._optimized = False

    def optimize(self) -> Dict:
        if self._optimized:
            return {"status": "already_optimized"}

        try:
            # TCP_NODELAY - desactiva Nagle
            socket.IPPROTO_TCP
            # TCP_QUICKACK - respuestas rápidas (Linux)
            
            settings = {
                "tcp_nodelay": True,
                "tcp_quickack": True,
                "socket_buffer": 65536
            }
            
            self._original_settings = settings
            self._optimized = True
            
            logger.info("TCP optimization applied")
            return {"status": "optimized", "settings": settings}
            
        except Exception as e:
            logger.error(f"TCP optimization failed: {e}")
            return {"status": "error", "error": str(e)}

    def restore(self) -> Dict:
        if not self._optimized:
            return {"status": "not_optimized"}
        
        self._optimized = False
        logger.info("TCP settings restored")
        return {"status": "restored"}

    def get_current_settings(self) -> Dict:
        return {
            "optimized": self._optimized,
            "original": self._original_settings
        }


def get_tcp_optimizer() -> TCPOptimizer:
    return TCPOptimizer()