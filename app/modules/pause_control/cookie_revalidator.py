"""
Pause Control - Cookie Revalidator
==================================
Módulo P10: Re-validación de cookies.
Verifica si los tokens de sesión de YouTube siguen activos al reanudar, especialmente después de pausas prolongadas (>1 hora).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import time
import threading
import requests
from typing import Dict, Optional, Tuple, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class CookieStatus(Enum):
    """Estado de validez de la cookie."""
    VALID = "valid"
    EXPIRED = "expired"
    REFRESHED = "refreshed"
    INVALID = "invalid"
    UNKNOWN = "unknown"


@dataclass
class CookieInfo:
    """Información de una cookie."""
    domain: str
    name: str
    value: str
    expires: Optional[float] = None
    created_at: float = field(default_factory=time.time)
    last_validated: Optional[float] = None
    status: CookieStatus = CookieStatus.UNKNOWN
    refresh_count: int = 0


class CookieRevalidator:
    """
    Revalidador de cookies de sesión.
    Verifica y refresca cookies de YouTube después de pausas prolongadas.
    """
    
    YOUTUBE_BASE_URL = "https://www.youtube.com"
    VALIDATION_THRESHOLD_HOURS = 1.0  # Horas después de las cuales se revalida
    
    def __init__(self):
        self._cookies: Dict[str, CookieInfo] = {}
        self._lock = threading.RLock()
        self._last_validation_time: Optional[float] = None
        self._validation_callback: Optional[callable] = None
        self._refresh_callback: Optional[callable] = None
        self._total_validations = 0
        self._total_refreshes = 0
        self._session = requests.Session()
    
    def register_cookie(self, domain: str, name: str, value: str, 
                       expires: Optional[float] = None) -> CookieInfo:
        """
        Registra una cookie para seguimiento.
        
        Args:
            domain: Dominio de la cookie (e.g., .youtube.com)
            name: Nombre de la cookie
            value: Valor de la cookie
            expires: Tiempo de expiración Unix (opcional)
            
        Returns:
            CookieInfo creada
        """
        with self._lock:
            cookie_key = f"{domain}:{name}"
            
            cookie = CookieInfo(
                domain=domain,
                name=name,
                value=value,
                expires=expires,
                status=CookieStatus.UNKNOWN
            )
            
            self._cookies[cookie_key] = cookie
            logger.info(f"Cookie registrada: {cookie_key}")
            
            return cookie
    
    def set_cookies_from_session(self, session: requests.Session) -> int:
        """
        Importa cookies de una sesión de requests.
        
        Args:
            session: Sesión de requests con cookies
            
        Returns:
            Número de cookies importadas
        """
        count = 0
        for cookie in session.cookies:
            self.register_cookie(
                domain=cookie.domain,
                name=cookie.name,
                value=cookie.value,
                expires=cookie.expires
            )
            count += 1
        
        logger.info(f"Importadas {count} cookies de sesión")
        return count
    
    def validate_cookies(self, force: bool = False) -> Dict[str, Tuple[CookieStatus, str]]:
        """
        Valida todas las cookies registradas.
        
        Args:
            force: Si True, fuerza validación aunque no haya pasado el threshold
            
        Returns:
            Diccionario de cookie_key -> (status, mensaje)
        """
        results = {}
        
        with self._lock:
            # Verificar si es necesario validar
            time_since_last = time.time() - (self._last_validation_time or 0)
            threshold_seconds = self.VALIDATION_THRESHOLD_HOURS * 3600
            
            if not force and time_since_last < threshold_seconds:
                logger.debug(f"Validación reciente, esperando (Última: {time_since_last:.0f}s)")
                return results
            
            # Marcar tiempo de validación
            self._last_validation_time = time.time()
            self._total_validations += 1
        
        logger.info(f"Iniciando validación de {len(self._cookies)} cookies")
        
        with self._lock:
            cookie_keys = list(self._cookies.keys())
        
        for cookie_key in cookie_keys:
            status, message = self._validate_single_cookie(cookie_key)
            results[cookie_key] = (status, message)
            
            # Callback de validación
            if self._validation_callback:
                try:
                    self._validation_callback(cookie_key, status, message)
                except Exception as e:
                    logger.error(f"Error en callback de validación: {e}")
        
        # Actualizar estado de cookies
        with self._lock:
            for cookie_key, (status, _) in results.items():
                if cookie_key in self._cookies:
                    self._cookies[cookie_key].status = status
                    self._cookies[cookie_key].last_validated = time.time()
        
        return results
    
    def _validate_single_cookie(self, cookie_key: str) -> Tuple[CookieStatus, str]:
        """
        Valida una cookie específica contra YouTube.
        
        Args:
            cookie_key: Clave de la cookie (domain:name)
            
        Returns:
            (status, mensaje)
        """
        with self._lock:
            if cookie_key not in self._cookies:
                return CookieStatus.UNKNOWN, "Cookie no encontrada"
            
            cookie = self._cookies[cookie_key]
        
        try:
            # Verificar primero si ya expiró por tiempo
            if cookie.expires:
                if time.time() > cookie.expires:
                    cookie.status = CookieStatus.EXPIRED
                    return CookieStatus.EXPIRED, f"Cookie expiró el {datetime.fromtimestamp(cookie.expires)}"
            
            # Probar cookie con una request simple a YouTube
            test_url = f"{self.YOUTUBE_BASE_URL}/feed/subscriptions"
            
            # Crear una sesión temporal con la cookie
            test_session = requests.Session()
            test_session.cookies.set(cookie.name, cookie.value, domain=cookie.domain)
            
            response = test_session.get(test_url, timeout=10, allow_redirects=False)
            
            if response.status_code == 200:
                return CookieStatus.VALID, "Cookie válida"
            elif response.status_code == 401 or response.status_code == 403:
                # Cookie inválida o expirada
                return self._refresh_cookie(cookie_key)
            else:
                return CookieStatus.UNKNOWN, f"Status code: {response.status_code}"
                
        except requests.exceptions.Timeout:
            return CookieStatus.UNKNOWN, "Timeout validando cookie"
        except requests.exceptions.RequestException as e:
            return CookieStatus.UNKNOWN, f"Error de request: {str(e)[:50]}"
        except Exception as e:
            logger.error(f"Error validando cookie {cookie_key}: {e}")
            return CookieStatus.UNKNOWN, str(e)
    
    def _refresh_cookie(self, cookie_key: str) -> Tuple[CookieStatus, str]:
        """
        Intenta refrescar una cookie expirada.
        
        Args:
            cookie_key: Clave de la cookie
            
        Returns:
            (status, mensaje)
        """
        with self._lock:
            if cookie_key not in self._cookies:
                return CookieStatus.INVALID, "Cookie no encontrada"
            
            cookie = self._cookies[cookie_key]
        
        logger.info(f"Intentando refrescar cookie: {cookie_key}")
        
        # Callback para intentar refresh externo
        if self._refresh_callback:
            try:
                new_value = self._refresh_callback(cookie.name, cookie.domain)
                if new_value:
                    cookie.value = new_value
                    cookie.refresh_count += 1
                    cookie.status = CookieStatus.REFRESHED
                    self._total_refreshes += 1
                    return CookieStatus.REFRESHED, "Cookie refrescada exitosamente"
            except Exception as e:
                logger.error(f"Error en callback de refresh: {e}")
        
        # Si no se puede refresh, marcar como expirada
        cookie.status = CookieStatus.EXPIRED
        return CookieStatus.EXPIRED, "Cookie expirada, no se pudo refrescar"
    
    def register_validation_callback(self, callback: callable) -> None:
        """
        Registra un callback para eventos de validación.
        
        Args:
            callback: Función a llamar (cookie_key, status, message)
        """
        self._validation_callback = callback
    
    def register_refresh_callback(self, callback: callable) -> None:
        """
        Registra un callback para intentar refrescar cookies.
        
        Args:
            callback: Función a llamar (cookie_name, domain) -> new_value
        """
        self._refresh_callback = callback
    
    def get_cookie_status(self, cookie_key: str) -> Optional[CookieStatus]:
        """Obtiene el estado de una cookie."""
        with self._lock:
            if cookie_key in self._cookies:
                return self._cookies[cookie_key].status
            return None
    
    def get_all_cookies(self) -> Dict[str, CookieInfo]:
        """Obtiene todas las cookies."""
        return self._cookies.copy()
    
    def get_expired_cookies(self) -> List[str]:
        """Obtiene lista de cookies expiradas."""
        with self._lock:
            return [
                key for key, cookie in self._cookies.items()
                if cookie.status == CookieStatus.EXPIRED
            ]
    
    def get_valid_cookies(self) -> List[str]:
        """Obtiene lista de cookies válidas."""
        with self._lock:
            return [
                key for key, cookie in self._cookies.items()
                if cookie.status == CookieStatus.VALID
            ]
    
    def needs_revalidation(self, pause_duration_seconds: float) -> bool:
        """
        Determina si las cookies necesitan revalidación después de una pausa.
        
        Args:
            pause_duration_seconds: Duración de la pausa en segundos
            
        Returns:
            True si necesita revalidación
        """
        threshold_seconds = self.VALIDATION_THRESHOLD_HOURS * 3600
        return pause_duration_seconds > threshold_seconds
    
    def revalidate_after_pause(self, pause_duration_seconds: float) -> Dict[str, Tuple[CookieStatus, str]]:
        """
        Revalida cookies después de una pausa si es necesario.
        
        Args:
            pause_duration_seconds: Duración de la pausa
            
        Returns:
            Resultados de validación
        """
        if self.needs_revalidation(pause_duration_seconds):
            logger.info(f"Revalidando cookies después de pausa de {pause_duration_seconds/3600:.1f}h")
            return self.validate_cookies(force=True)
        else:
            logger.debug("Pausa muy corta, no necesita revalidación")
            return {}
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas del revalidador."""
        with self._lock:
            status_counts = {status.value: 0 for status in CookieStatus}
            for cookie in self._cookies.values():
                status_counts[cookie.status.value] += 1
            
            return {
                "total_cookies": len(self._cookies),
                "status_counts": status_counts,
                "total_validations": self._total_validations,
                "total_refreshes": self._total_refreshes,
                "last_validation_time": self._last_validation_time
            }
    
    def clear_expired_cookies(self) -> int:
        """
        Elimina cookies expiradas del seguimiento.
        
        Returns:
            Número de cookies eliminadas
        """
        with self._lock:
            expired_keys = [
                key for key, cookie in self._cookies.items()
                if cookie.status == CookieStatus.EXPIRED
            ]
            
            for key in expired_keys:
                del self._cookies[key]
            
            logger.info(f"Limpiadas {len(expired_keys)} cookies expiradas")
            return len(expired_keys)


_global_revalidator: Optional[CookieRevalidator] = None


def get_cookie_revalidator() -> CookieRevalidator:
    """Obtiene la instancia global del revalidador de cookies."""
    global _global_revalidator
    if _global_revalidator is None:
        _global_revalidator = CookieRevalidator()
    return _global_revalidator


def reset_cookie_revalidator() -> None:
    """Reinicia la instancia global (para testing)."""
    global _global_revalidator
    _global_revalidator = None