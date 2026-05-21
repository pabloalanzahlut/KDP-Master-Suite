"""
URL Validator Module for KDP_MASTER Surveillance
Validates URLs for proper format and accessibility.
"""

import re
from enum import Enum
from dataclasses import dataclass
from typing import Optional, List
import logging


logger = logging.getLogger(__name__)


class URLStatus(Enum):
    """Status of URL validation."""
    VALID = "valid"
    INVALID = "invalid"
    INVALID_FORMAT = "invalid_format"
    INVALID_SCHEME = "invalid_scheme"
    INVALID_DOMAIN = "invalid_domain"
    INVALID_PORT = "invalid_port"
    INACCESSIBLE = "inaccessible"
    ERROR = "error"


@dataclass
class URLValidationResult:
    """Result of URL validation."""
    url: str
    status: URLStatus
    scheme: str = ""
    domain: str = ""
    port: int = 0
    path: str = ""
    error_message: str = ""
    accessible: bool = False


@dataclass
class URLValidatorConfig:
    """Configuration for URL validation."""
    allowed_schemes: List[str] = None
    allowed_domains: List[str] = None  # Empty means all allowed
    blocked_domains: List[str] = None
    allowed_ports: List[int] = None  # Empty means all allowed
    max_url_length: int = 2048
    require_path: bool = False
    check_accessibility: bool = False
    timeout: float = 5.0

    def __post_init__(self):
        if self.allowed_schemes is None:
            self.allowed_schemes = ['http', 'https']
        if self.blocked_domains is None:
            self.blocked_domains = []


class URLValidator:
    """Validates URLs for format and accessibility."""

    def __init__(self, config: Optional[URLValidatorConfig] = None):
        self.config = config or URLValidatorConfig()
        self._url_pattern = re.compile(
            r'^(?P<scheme>https?)://'  # scheme
            r'(?P<domain>(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,})'  # domain
            r'(?::(?P<port>\d{1,5}))?'  # optional port
            r'(?P<path>/[^\s]*)?$'  # optional path
        )

    def validate(self, url: str) -> URLValidationResult:
        """Validate a URL."""
        return self.validate_url(url)

    def validate_url(self, url: str) -> URLValidationResult:
        """Validate a URL."""
        # Check length
        if len(url) > self.config.max_url_length:
            return URLValidationResult(
                url=url,
                status=URLStatus.INVALID_FORMAT,
                error_message=f"URL exceeds maximum length of {self.config.max_url_length}"
            )
        
        # Parse URL
        match = self._url_pattern.match(url)
        if not match:
            return URLValidationResult(
                url=url,
                status=URLStatus.INVALID,
                error_message="URL format is invalid"
            )
        
        scheme = match.group('scheme')
        domain = match.group('domain')
        port_str = match.group('port')
        path = match.group('path') or ''
        
        # Check scheme
        if scheme not in self.config.allowed_schemes:
            return URLValidationResult(
                url=url,
                status=URLStatus.INVALID_SCHEME,
                scheme=scheme,
                error_message=f"Scheme '{scheme}' not allowed. Allowed: {self.config.allowed_schemes}"
            )
        
        # Check domain
        if self.config.allowed_domains and domain not in self.config.allowed_domains:
            return URLValidationResult(
                url=url,
                status=URLStatus.INVALID_DOMAIN,
                domain=domain,
                error_message=f"Domain '{domain}' not in allowed list"
            )
        
        if domain in self.config.blocked_domains:
            return URLValidationResult(
                url=url,
                status=URLStatus.INVALID_DOMAIN,
                domain=domain,
                error_message=f"Domain '{domain}' is blocked"
            )
        
        # Check port
        port = int(port_str) if port_str else (443 if scheme == 'https' else 80)
        if self.config.allowed_ports and port not in self.config.allowed_ports:
            return URLValidationResult(
                url=url,
                status=URLStatus.INVALID_PORT,
                port=port,
                error_message=f"Port {port} not allowed"
            )
        
        # Check path requirement
        if self.config.require_path and not path:
            return URLValidationResult(
                url=url,
                status=URLStatus.INVALID_FORMAT,
                error_message="URL must include a path"
            )
        
        # Check accessibility if configured
        accessible = False
        if self.config.check_accessibility:
            try:
                import urllib.request
                req = urllib.request.Request(url, method='HEAD')
                with urllib.request.urlopen(req, timeout=self.config.timeout) as response:
                    accessible = response.status < 400
            except Exception as e:
                logger.debug(f"URL accessibility check failed: {e}")
                return URLValidationResult(
                    url=url,
                    status=URLStatus.INACCESSIBLE,
                    scheme=scheme,
                    domain=domain,
                    port=port,
                    path=path,
                    error_message=f"URL is not accessible: {e}",
                    accessible=False
                )
        
        return URLValidationResult(
            url=url,
            status=URLStatus.VALID,
            scheme=scheme,
            domain=domain,
            port=port,
            path=path,
            accessible=accessible
        )

    def is_valid(self, url: str) -> bool:
        """Check if URL is valid."""
        result = self.validate_url(url)
        return result.status == URLStatus.VALID


def create_url_validator(config: Optional[URLValidatorConfig] = None) -> URLValidator:
    """Factory function to create a URL validator."""
    return URLValidator(config)