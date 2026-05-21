"""
Metadata Header Validator Module for KDP_MASTER Surveillance
Validates HTTP response headers for required metadata and security.
"""

import re
from enum import Enum
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
import logging


logger = logging.getLogger(__name__)


class HeaderValidationResult(Enum):
    """Result of header validation."""
    VALID = "valid"
    MISSING_REQUIRED = "missing_required"
    INVALID_VALUE = "invalid_value"
    SECURITY_ISSUE = "security_issue"
    ERROR = "error"


@dataclass
class HeaderValidationDetails:
    """Details of header validation result."""
    is_valid: bool
    overall_valid: bool = True
    missing_headers: List[str] = None
    invalid_headers: List[str] = None
    security_warnings: List[str] = None
    validated_headers: Dict[str, str] = None
    error_message: str = ""

    def __post_init__(self):
        if self.missing_headers is None:
            self.missing_headers = []
        if self.invalid_headers is None:
            self.invalid_headers = []
        if self.security_warnings is None:
            self.security_warnings = []
        if self.validated_headers is None:
            self.validated_headers = {}
        self.overall_valid = self.is_valid


@dataclass
class HeaderValidationConfig:
    """Configuration for header validation."""
    required_headers: List[str] = None
    forbidden_headers: List[str] = None
    header_value_rules: Dict[str, Any] = None  # e.g., {'Content-Type': 'application/json'}
    security_headers: List[str] = None  # Headers that should be present for security
    security_header_rules: Dict[str, Any] = None  # Rules for security headers
    case_sensitive: bool = False

    def __post_init__(self):
        if self.required_headers is None:
            self.required_headers = ['Content-Type', 'Server']
        if self.forbidden_headers is None:
            self.forbidden_headers = ['X-Powered-By', 'Server']  # Example: hide server tech
        if self.header_value_rules is None:
            self.header_value_rules = {}
        if self.security_headers is None:
            self.security_headers = [
                'X-Content-Type-Options',
                'X-Frame-Options',
                'X-XSS-Protection',
                'Strict-Transport-Security',
                'Content-Security-Policy'
            ]
        if self.security_header_rules is None:
            self.security_header_rules = {
                'X-Content-Type-Options': 'nosniff',
                'X-Frame-Options': 'DENY',  # or 'SAMEORIGIN'
                'X-XSS-Protection': '1; mode=block',
                # Strict-Transport-Security and Content-Security-Policy are more complex
            }


class MetadataHeaderValidator:
    """Validates HTTP response headers."""

    def __init__(self, config: Optional[HeaderValidationConfig] = None):
        self.config = config or HeaderValidationConfig()

    def validate_headers(self, headers: Dict[str, str]) -> HeaderValidationDetails:
        """Validate a dictionary of HTTP headers."""
        details = HeaderValidationDetails(is_valid=True)
        
        # Normalize header keys if not case sensitive
        if not self.config.case_sensitive:
            normalized_headers = {}
            for key, value in headers.items():
                normalized_headers[key.lower()] = value
            headers = normalized_headers
            # Also normalize config lists
            required_headers = [h.lower() for h in self.config.required_headers]
            forbidden_headers = [h.lower() for h in self.config.forbidden_headers]
            security_headers = [h.lower() for h in self.config.security_headers]
            header_value_rules = {k.lower(): v for k, v in self.config.header_value_rules.items()}
            security_header_rules = {k.lower(): v for k, v in self.config.security_header_rules.items()}
        else:
            required_headers = self.config.required_headers
            forbidden_headers = self.config.forbidden_headers
            security_headers = self.config.security_headers
            header_value_rules = self.config.header_value_rules
            security_header_rules = self.config.security_header_rules

        # Check for required headers
        for header in required_headers:
            if header not in headers:
                details.missing_headers.append(header)
                details.is_valid = False
        
        # Check for forbidden headers
        for header in forbidden_headers:
            if header in headers:
                details.invalid_headers.append(header)
                details.is_valid = False  # Forbidden headers make validation fail
        
        # Validate header values against rules
        for header, rule in header_value_rules.items():
            if header in headers:
                value = headers[header]
                if isinstance(rule, str):
                    # Exact match
                    if value != rule:
                        details.invalid_headers.append(header)
                        details.is_valid = False
                elif isinstance(rule, dict):
                    # More complex rules (e.g., {'contains': 'json', 'starts_with': 'application/'})
                    if 'contains' in rule and rule['contains'] not in value:
                        details.invalid_headers.append(header)
                        details.is_valid = False
                    if 'starts_with' in rule and not value.startswith(rule['starts_with']):
                        details.invalid_headers.append(header)
                        details.is_valid = False
                    if 'ends_with' in rule and not value.endswith(rule['ends_with']):
                        details.invalid_headers.append(header)
                        details.is_valid = False
                    if 'regex' in rule:
                        if not re.match(rule['regex'], value):
                            details.invalid_headers.append(header)
                            details.is_valid = False
                # If rule is None or True, any value is acceptable (just checking presence)
        
        # Check security headers
        for header in security_headers:
            if header not in headers:
                details.security_warnings.append(f"Missing security header: {header}")
                # Depending on configuration, missing security headers might make validation fail
                # For now, we'll just warn
            else:
                # Validate security header value if rules exist
                if header in security_header_rules:
                    rule = security_header_rules[header]
                    value = headers[header]
                    if isinstance(rule, str):
                        if value != rule:
                            details.security_warnings.append(
                                f"Security header {header} has incorrect value. Expected: {rule}, Got: {value}"
                            )
                    # More complex rules could be added here
        
        # If we have validated headers, store them
        if details.is_valid and not details.missing_headers and not details.invalid_headers:
            details.validated_headers = headers.copy()
        
        # Set error message if any issues
        if not details.is_valid:
            error_parts = []
            if details.missing_headers:
                error_parts.append(f"Missing required headers: {', '.join(details.missing_headers)}")
            if details.invalid_headers:
                error_parts.append(f"Invalid/forbidden headers: {', '.join(details.invalid_headers)}")
            details.error_message = "; ".join(error_parts)
        elif details.security_warnings:
            details.error_message = "Security warnings: " + "; ".join(details.security_warnings)
        
        return details

    def validate_response(self, url: str, status_code: int, headers: Dict[str, str]) -> HeaderValidationDetails:
        """Validate HTTP response headers."""
        # First validate the headers
        details = self.validate_headers(headers)
        
        # Check status code
        if status_code >= 400:
            details.is_valid = False
            details.error_message += f"; HTTP status {status_code}" if details.error_message else f"HTTP status {status_code}"
        
        return details


def create_metadata_header_validator(config: Optional[HeaderValidationConfig] = None) -> MetadataHeaderValidator:
    """Factory function to create a metadata header validator."""
    return MetadataHeaderValidator(config)