"""
Cookie Jar Manager - Módulo 31 de URL Intelligence
=================================================
Gestiona cookies de sesión para URLs que requieren autenticación.
Verificar videos privados o miembros del canal.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import json
import os
from typing import Optional, Dict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class CookieData:
    domain: str
    name: str
    value: str
    expires: Optional[datetime]
    secure: bool
    http_only: bool


class CookieJarManager:
    """
    Gestor de cookies de sesión.
    Persiste y carga cookies para autenticación.
    """

    def __init__(self, storage_path: Optional[str] = None):
        self.storage_path = storage_path or os.path.join(os.getcwd(), '.cookies')
        self._cookies: Dict[str, list] = {}
        self._load_cookies()

    def _load_cookies(self):
        """Carga cookies desde archivo."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    self._cookies = json.load(f)
            except Exception as e:
                logger.warning(f"Error cargando cookies: {e}")
                self._cookies = {}

    def _save_cookies(self):
        """Guarda cookies a archivo."""
        try:
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            with open(self.storage_path, 'w') as f:
                json.dump(self._cookies, f)
        except Exception as e:
            logger.error(f"Error guardando cookies: {e}")

    def add_cookie(self, domain: str, name: str, value: str, expires: Optional[datetime] = None, secure: bool = True, http_only: bool = True):
        """Agrega cookie para dominio."""
        if domain not in self._cookies:
            self._cookies[domain] = []

        cookie = CookieData(
            domain=domain,
            name=name,
            value=value,
            expires=expires,
            secure=secure,
            http_only=http_only
        )

        self._cookies[domain] = [c for c in self._cookies[domain] if c['name'] != name]
        self._cookies[domain].append({
            'name': cookie.name,
            'value': cookie.value,
            'expires': cookie.expires.isoformat() if cookie.expires else None,
            'secure': cookie.secure,
            'http_only': cookie.http_only
        })

        self._save_cookies()

    def get_cookies(self, domain: str) -> Dict[str, str]:
        """Obtiene cookies para dominio."""
        if domain not in self._cookies:
            return {}

        cookies = {}
        for cookie in self._cookies.get(domain, []):
            expires_str = cookie.get('expires')
            if expires_str:
                expires = datetime.fromisoformat(expires_str)
                if expires < datetime.now():
                    continue
            cookies[cookie['name']] = cookie['value']

        return cookies

    def clear_cookies(self, domain: Optional[str] = None):
        """Limpia cookies."""
        if domain:
            self._cookies.pop(domain, None)
        else:
            self._cookies.clear()
        self._save_cookies()


def create_cookie_jar_manager(storage_path: Optional[str] = None) -> CookieJarManager:
    """Factory function."""
    return CookieJarManager(storage_path=storage_path)