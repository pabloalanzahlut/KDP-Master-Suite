"""
Metadata Header Validator - Verifies response headers
CRÍTICO - Módulo de validación

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class HeaderValidationResult:
    valid: bool
    required_headers: List[str]
    missing_headers: List[str]
    issues: List[str]


class MetadataHeaderValidator:
    """
    Valida headers de respuesta HTTP.
    """

    REQUIRED_HEADERS = ['content-type', 'content-length']
    OPTIONAL_HEADERS = ['last-modified', 'etag', 'cache-control']

    def validate(self, headers: Dict) -> HeaderValidationResult:
        missing = []
        issues = []

        header_keys = [k.lower() for k in headers.keys()]

        for required in self.REQUIRED_HEADERS:
            if required not in header_keys:
                missing.append(required)

        # Validar content-type válido
        content_type = headers.get('Content-Type', '')
        if content_type and not any(ct in content_type.lower() for ct in ['text', 'json', 'xml', 'html']):
            issues.append(f"Content-Type suspect: {content_type}")

        valid = len(missing) == 0

        return HeaderValidationResult(
            valid=valid,
            required_headers=self.REQUIRED_HEADERS,
            missing_headers=missing,
            issues=issues
        )


def get_header_validator() -> MetadataHeaderValidator:
    return MetadataHeaderValidator()