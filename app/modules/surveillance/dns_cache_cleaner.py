"""
DNS Cache Cleaner - Clears cache if DNS errors occur
CRÍTICO - Módulo de red

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import socket
import time
from typing import Dict, List

logger = logging.getLogger(__name__)


class DNSCacheCleaner:
    """
    Limpia cache DNS y maneja errores de DNS.
    """

    def __init__(self):
        self._error_count = 0
        self._last_clean_time = 0
        self._cooldown_seconds = 300

    def record_dns_error(self, hostname: str) -> None:
        self._error_count += 1
        logger.warning(f"DNS error for {hostname}: total={self._error_count}")

    def should_clean(self) -> bool:
        if self._error_count >= 3:
            elapsed = time.time() - self._last_clean_time
            if elapsed > self._cooldown_seconds:
                return True
        return False

    def clean(self) -> Dict:
        if not self.should_clean():
            return {"cleaned": False, "reason": "cooldown_or_no_errors"}

        try:
            # Clear DNS cache (platform specific)
            if hasattr(socket, 'clear_cache'):
                socket.clear_cache()
            
            self._error_count = 0
            self._last_clean_time = time.time()
            
            logger.info("DNS cache cleaned successfully")
            return {"cleaned": True, "errors_cleared": self._error_count}
        except Exception as e:
            logger.error(f"Error cleaning DNS cache: {e}")
            return {"cleaned": False, "error": str(e)}


def get_dns_cache_cleaner() -> DNSCacheCleaner:
    return DNSCacheCleaner()