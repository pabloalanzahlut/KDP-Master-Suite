"""
KDP_MASTER - Surveillance Module: HTTP Header Validator
========================================================
Verifica que los headers HTTP de respuesta cumplan estándares mínimos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import re
import logging
from enum import Enum
from typing import Optional, List, Dict
from dataclasses import dataclass, field


logger = logging.getLogger(__name__)


class HeaderStatus(Enum):
    VALID = "valid"
    MISSING_REQUIRED = "missing_required"
    INSECURE = "insecure"
    MALFORMED = "malformed"
    ERROR = "error"


@dataclass
class HeaderCheckResult:
    status: HeaderStatus = HeaderStatus.VALID
    missing_headers: List[str] = field(default_factory=list)
    insecure_headers: List[str] = field(default_factory=list)
    malformed_headers: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    error_message: str = ""


@dataclass
class HeaderValidatorConfig:
    required_headers: List[str] = None
    security_headers: List[str] = None
    max_header_size: int = 8192
    allow_missing_security: bool = False

    def __post_init__(self):
        if self.required_headers is None:
            self.required_headers = ["content-type", "date"]
        if self.security_headers is None:
            self.security_headers = [
                "strict-transport-security",
                "x-content-type-options",
                "x-frame-options",
            ]


class HTTPHeaderValidator:
    """Valida headers HTTP de respuesta."""

    def __init__(self, config: Optional[HeaderValidatorConfig] = None):
        self.config = config or HeaderValidatorConfig()

    def validate(self, headers: Dict[str, str]) -> HeaderCheckResult:
        """Valida headers contra configuración."""
        headers_lower = {k.lower(): v for k, v in headers.items()}
        result = HeaderCheckResult()

        # Check required headers
        for req in self.config.required_headers:
            if req not in headers_lower:
                result.missing_headers.append(req)

        # Check security headers (warnings only unless configured otherwise)
        for sec in self.config.security_headers:
            if sec not in headers_lower:
                result.insecure_headers.append(sec)

        # Check header sizes
        for k, v in headers.items():
            if len(f"{k}: {v}") > self.config.max_header_size:
                result.malformed_headers.append(k)

        # Determine overall status
        if result.missing_headers:
            result.status = HeaderStatus.MISSING_REQUIRED
            result.error_message = f"Faltan headers requeridos: {', '.join(result.missing_headers)}"
        elif result.malformed_headers:
            result.status = HeaderStatus.MALFORMED
            result.error_message = f"Headers malformados: {', '.join(result.malformed_headers)}"
        elif result.insecure_headers and not self.config.allow_missing_security:
            result.status = HeaderStatus.INSECURE
            result.warnings = [f"Faltan headers de seguridad: {', '.join(result.insecure_headers)}"]
        else:
            result.status = HeaderStatus.VALID

        return result


def create_header_validator(**kwargs) -> HTTPHeaderValidator:
    return HTTPHeaderValidator(HeaderValidatorConfig(**kwargs))
