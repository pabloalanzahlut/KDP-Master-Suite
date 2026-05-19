"""
Response Cache Manager - Módulo 36 de URL Intelligence
=====================================================
Cachea respuestas HTTP para evitar requests duplicados.
"http://ejemplo.com" → {"cached": true, "age_seconds": 45}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import time
import hashlib
from typing import Optional, Any, Dict
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class CachePolicy(Enum):
    """Políticas de caché."""
    NONE = "none"               # No cachear
    SHORT_TERM = "short_term"   # 5 minutos
    MEDIUM_TERM = "medium_term" # 1 hora
    LONG_TERM = "long_term"     # 24 horas
    CUSTOM = "custom"           # TTL personalizado


@dataclass
class CacheEntry:
    """Entrada individual en el caché."""
    key: str
    value: Any
    created_at: float
    ttl: float  # Time to live in seconds
    access_count: int = 0
    last_accessed: float = 0.0
    
    def is_expired(self) -> bool:
        """Verifica si la entrada ha expirado."""
        if self.ttl <= 0:  # TTL 0 o negativo = sin expiración
            return False
        return (time.time() - self.created_at) > self.ttl
    
    def access(self) -> Any:
        """Registra un acceso y retorna el valor."""
        self.access_count += 1
        self.last_accessed = time.time()
        return self.value


@dataclass
class CacheResult:
    """Resultado de una operación de caché."""
    key: str
    hit: bool
    value: Any = None
    age_seconds: float = 0.0
    is_expired: bool = False
    access_count: int = 0


class ResponseCache:
    """
    Caché de respuestas HTTP.
    Almacena respuestas para evitar requests duplicados a la misma URL.
    """

    def __init__(self, default_ttl: float = 300.0, max_size: int = 1000):
        """
        Inicializa el caché de respuestas.

        Args:
            default_ttl: TTL por defecto en segundos (5 minutos)
            max_size: Número máximo de entradas en caché
        """
        self.default_ttl = default_ttl
        self.max_size = max_size
        self._cache: Dict[str, CacheEntry] = {}
        self._access_order: list = []  # Para LRU
        self._hits = 0
        self._misses = 0

    def _generate_key(self, url: str, method: str = "GET", headers: Optional[Dict] = None, body: Any = None) -> str:
        """
        Genera una clave única para la solicitud.

        Args:
            url: URL de la request
            method: Método HTTP
            headers: Headers de la request
            body: Body de la request

        Returns:
            Clave hash única
        """
        # Normalizar URL para consistencia
        normalized_url = url.lower().strip()
        
        # Crear string representativo de la request
        request_str = f"{method}:{normalized_url}"
        
        if headers:
            # Ordenar headers para consistencia
            sorted_headers = sorted(headers.items()) if headers else []
            request_str += f":{str(sorted_headers)}"
            
        if body is not None:
            if isinstance(body, (str, bytes)):
                request_str += f":{str(body)[:100]}"  # Limitar tamaño
            else:
                request_str += f":{str(body)[:100]}"
        
        # Generar hash
        return hashlib.md5(request_str.encode()).hexdigest()

    def put(self, url: str, value: Any, ttl: Optional[float] = None, 
            method: str = "GET", headers: Optional[Dict] = None, body: Any = None) -> bool:
        """
        Almacena un valor en caché.

        Args:
            url: URL de la request
            value: Valor a cachear
            ttl: Time to live en segundos (None = usar default)
            method: Método HTTP
            headers: Headers de la request
            body: Body de la request

        Returns:
            True si se almacenó correctamente
        """
        try:
            key = self._generate_key(url, method, headers, body)
            ttl = ttl if ttl is not None else self.default_ttl
            
            # Verificar si necesitamos hacer espacio
            if len(self._cache) >= self.max_size and key not in self._cache:
                self._evict_lru()
            
            entry = CacheEntry(
                key=key,
                value=value,
                created_at=time.time(),
                ttl=ttl
            )
            
            self._cache[key] = entry
            if key not in self._access_order:
                self._access_order.append(key)
            
            logger.debug(f"Cached response for {url} (key: {key[:8]}...)")
            return True
            
        except Exception as e:
            logger.error(f"Error caching response for {url}: {e}")
            return False

    def get(self, url: str, method: str = "GET", headers: Optional[Dict] = None, body: Any = None) -> CacheResult:
        """
        Obtiene un valor de caché.

        Args:
            url: URL de la request
            method: Método HTTP
            headers: Headers de la request
            body: Body de la request

        Returns:
            CacheResult con el valor encontrado o None
        """
        key = self._generate_key(url, method, headers, body)
        
        if key not in self._cache:
            self._misses += 1
            return CacheResult(
                key=key,
                hit=False,
                value=None,
                age_seconds=0.0,
                is_expired=False,
                access_count=0
            )
        
        entry = self._cache[key]
        
        # Verificar si ha expirado
        if entry.is_expired():
            # Remover entrada expirada
            del self._cache[key]
            if key in self._access_order:
                self._access_order.remove(key)
            self._misses += 1
            return CacheResult(
                key=key,
                hit=False,
                value=None,
                age_seconds=time.time() - entry.created_at,
                is_expired=True,
                access_count=entry.access_count
            )
        
        # Entrada válida - hacer hit
        self._hits += 1
        value = entry.access()
        
        # Actualizar orden LRU (mover al final)
        if key in self._access_order:
            self._access_order.remove(key)
            self._access_order.append(key)
        
        age_seconds = time.time() - entry.created_at
        
        return CacheResult(
            key=key,
            hit=True,
            value=value,
            age_seconds=age_seconds,
            is_expired=False,
            access_count=entry.access_count
        )

    def _evict_lru(self) -> None:
        """Elimina la entrada menos recientemente usada."""
        if not self._access_order:
            return
            
        lru_key = self._access_order.pop(0)
        if lru_key in self._cache:
            del self._cache[lru_key]
            logger.debug(f"Evicted LRU cache entry: {lru_key[:8]}...")

    def clear(self) -> None:
        """Limpia todo el caché."""
        self._cache.clear()
        self._access_order.clear()
        self._hits = 0
        self._misses = 0
        logger.info("Cache cleared")

    def remove(self, url: str, method: str = "GET", headers: Optional[Dict] = None, body: Any = None) -> bool:
        """
        Remueve una entrada específica del caché.

        Args:
            url: URL de la request
            method: Método HTTP
            headers: Headers de la request
            body: Body de la request

        Returns:
            True si se removió, False si no existía
        """
        key = self._generate_key(url, method, headers, body)
        if key in self._cache:
            del self._cache[key]
            if key in self._access_order:
                self._access_order.remove(key)
            logger.debug(f"Removed cache entry for {url}")
            return True
        return False

    def get_stats(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas del caché.

        Returns:
            Diccionario con estadísticas
        """
        total_requests = self._hits + self._misses
        hit_rate = (self._hits / total_requests * 100) if total_requests > 0 else 0.0
        
        return {
            "size": len(self._cache),
            "max_size": self.max_size,
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate_percent": round(hit_rate, 2),
            "total_requests": total_requests
        }

    def cleanup_expired(self) -> int:
        """
        Elimina entradas expiradas del caché.

        Returns:
            Número de entradas removidas
        """
        expired_keys = []
        current_time = time.time()
        
        for key, entry in self._cache.items():
            if entry.is_expired():
                expired_keys.append(key)
        
        for key in expired_keys:
            del self._cache[key]
            if key in self._access_order:
                self._access_order.remove(key)
        
        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
        
        return len(expired_keys)


def create_response_cache(
    default_ttl: float = 300.0,
    max_size: int = 1000
) -> ResponseCache:
    """Factory function."""
    return ResponseCache(default_ttl=default_ttl, max_size=max_size)