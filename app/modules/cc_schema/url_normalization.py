"""
URL Normalization Engine - Módulo 38 de URL Intelligence
======================================================
Normaliza URLs a formato canónico.
"HTTPS://YOUTUBE.COM" → "https://youtube.com"

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from urllib.parse import urlparse, urlunparse
from typing import Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class NormalizationResult:
    original_url: str
    normalized_url: str
    scheme: str
    netloc: str
    path: str
    params: str
    query: str
    fragment: str
    is_changed: bool


class URLNormalizationEngine:
    """
    Motor de normalización de URLs.
    Convierte URLs a formato canónico estándar.
    """

    def __init__(self, force_https: bool = False, remove_fragment: bool = False):
        self.force_https = force_https
        self.remove_fragment = remove_fragment

    def normalize(self, url: str) -> NormalizationResult:
        """
        Normaliza URL a formato canónico.

        Args:
            url: URL a normalizar

        Returns:
            NormalizationResult con componentes normalizados
        """
        if not url:
            raise ValueError("URL no puede estar vacía")

        # Parse URL
        parsed = urlparse(url.strip())
        
        # Normalize scheme
        scheme = parsed.scheme.lower()
        if self.force_https and scheme == 'http':
            scheme = 'https'
        
        # Normalize netloc (lowercase, remove default ports)
        netloc = parsed.netloc.lower()
        if ':80' in netloc and scheme == 'http':
            netloc = netloc.replace(':80', '')
        if ':443' in netloc and scheme == 'https':
            netloc = netloc.replace(':443', '')
        
        # Normalize path (remove duplicate slashes, etc.)
        path = parsed.path.lower()  # Lowercase path for normalization
        if not path:
            path = '/'
        # Remove duplicate slashes but keep leading slash
        while '//' in path and path != '//':
            path = path.replace('//', '/')
        
        # Normalize params (usually empty for HTTP)
        params = parsed.params
        
        # Normalize query (lowercase parameter names for consistency, keep values as-is)
        query = parsed.query
        if query:
            # Parse query string, lowercase parameter names, preserve values
            query_parts = query.split('&')
            normalized_parts = []
            for part in query_parts:
                if '=' in part:
                    param_name, param_value = part.split('=', 1)
                    normalized_parts.append(param_name.lower() + '=' + param_value)
                else:
                    # Handle params without values (just lowercase the param name)
                    normalized_parts.append(part.lower())
            query = '&'.join(normalized_parts)
        # Note: Full query param sorting would require parsing, keeping as-is for simplicity
        
        # Normalize fragment
        fragment = parsed.fragment
        if self.remove_fragment:
            fragment = ''
        
        # Reconstruct normalized URL
        normalized = urlunparse((
            scheme, netloc, path, params, query, fragment
        ))
        
        is_changed = (url != normalized)

        return NormalizationResult(
            original_url=url,
            normalized_url=normalized,
            scheme=scheme,
            netloc=netloc,
            path=path,
            params=params,
            query=query,
            fragment=fragment,
            is_changed=is_changed
        )

    def normalize_batch(self, urls: list) -> list:
        """Normaliza múltiples URLs."""
        return [self.normalize(url) for url in urls]


def create_url_normalization_engine(
    force_https: bool = False,
    remove_fragment: bool = False
) -> URLNormalizationEngine:
    """Factory function."""
    return URLNormalizationEngine(
        force_https=force_https,
        remove_fragment=remove_fragment
    )