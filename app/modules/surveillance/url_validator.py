"""
KDP_MASTER - Surveillance Module: URL Validator
================================================
Verifica que las URLs estén bien formadas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import re
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass
from urllib.parse import urlparse
from enum import Enum

logger = logging.getLogger(__name__)


class URLStatus(Enum):
    VALID = "valid"
    INVALID = "invalid"
    SUSPICIOUS = "suspicious"
    BLACKLISTED = "blacklisted"


@dataclass
class URLValidationResult:
    url: str
    status: URLStatus
    scheme: Optional[str]
    netloc: Optional[str]
    path: Optional[str]
    params: Optional[str]
    errors: List[str]


@dataclass
class URLValidatorConfig:
    allowed_schemes: List[str] = None
    blocked_domains: List[str] = None
    require_https: bool = False
    max_length: int = 2048


class URLValidator:
    """
    Validador de URLs.
    """

    URL_REGEX = re.compile(
        r'^https?://'
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
        r'localhost|'
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
        r'(?::\d+)?'
        r'(?:/?|[/?]\S+)$', re.IGNORECASE
    )

    SUSPICIOUS_PATTERNS = [
        r'\.\./', r'%00', r'\x00', r'eval\(', r'base64',
        r'<script', r'javascript:', r'data:text/html'
    ]

    def __init__(self, config: Optional[URLValidatorConfig] = None):
        self.config = config or URLValidatorConfig()
        if self.config.allowed_schemes is None:
            self.config.allowed_schemes = ['http', 'https']
        if self.config.blocked_domains is None:
            self.config.blocked_domains = []
        self._compiled_patterns = [re.compile(p, re.I) for p in self.SUSPICIOUS_PATTERNS]

    def validate(self, url: str) -> URLValidationResult:
        """Valida una URL."""
        errors = []
        
        if len(url) > self.config.max_length:
            errors.append(f"URL exceeds max length ({self.config.max_length})")
        
        parsed = urlparse(url)
        scheme = parsed.scheme.lower() if parsed.scheme else None
        netloc = parsed.netloc.lower() if parsed.netloc else None
        
        if not scheme:
            errors.append("Missing scheme")
            return URLValidationResult(
                url=url, status=URLStatus.INVALID, scheme=None, netloc=None,
                path=None, params=None, errors=errors
            )
        
        if scheme not in self.config.allowed_schemes:
            errors.append(f"Scheme '{scheme}' not allowed")
        
        if not netloc:
            errors.append("Missing netloc")
        
        for blocked in self.config.blocked_domains:
            if blocked.lower() in (netloc or ""):
                errors.append(f"Domain '{blocked}' is blocked")
        
        for pattern in self._compiled_patterns:
            if pattern.search(url):
                errors.append("Contains suspicious pattern")
                break
        
        if self.config.require_https and scheme != 'https':
            errors.append("HTTPS required")
        
        if not re.match(self.URL_REGEX, url) and not errors:
            errors.append("URL format invalid")
        
        if errors:
            if 'blocked' in str(errors).lower():
                status = URLStatus.BLACKLISTED
            else:
                status = URLStatus.INVALID
        elif len(errors) > 0:
            status = URLStatus.SUSPICIOUS
        else:
            status = URLStatus.VALID
        
        return URLValidationResult(
            url=url, status=status, scheme=scheme, netloc=netloc,
            path=parsed.path, params=parsed.params, errors=errors
        )

    def validate_batch(self, urls: List[str]) -> Dict[str, URLValidationResult]:
        """Valida múltiples URLs."""
        return {url: self.validate(url) for url in urls}

    def is_valid(self, url: str) -> bool:
        """Verifica rápidamente si es válida."""
        return self.validate(url).status == URLStatus.VALID

    def extract_domain(self, url: str) -> Optional[str]:
        """Extrae dominio de URL."""
        parsed = urlparse(url)
        return parsed.netloc.lower() if parsed.netloc else None


def create_url_validator(**kwargs) -> URLValidator:
    return URLValidator(URLValidatorConfig(**kwargs))