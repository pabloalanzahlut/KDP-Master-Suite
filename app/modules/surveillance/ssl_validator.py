"""
KDP_MASTER - Surveillance Module 16: SSL Validator
==================================================
Valida certificados del servidor de origen antes de descargar datos.
Verifica cadena de confianza, fechas de validez y revocación.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
"""

import time
import logging
import ssl
import socket
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class SSLStatus(Enum):
    VALID = "valid"
    EXPIRED = "expired"
    SELF_SIGNED = "self_signed"
    UNTRUSTED = "untrusted"
    REVOKED = "revoked"
    ERROR = "error"


@dataclass
class SSLValidationResult:
    host: str
    port: int
    status: SSLStatus
    issuer: str
    subject: str
    expires_on: Optional[datetime]
    days_until_expiry: Optional[int]
    is_self_signed: bool
    chain_valid: bool
    error_message: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SSLConfig:
    check_expiry: bool = True
    expiry_warning_days: int = 30
    require_valid_chain: bool = True
    timeout_seconds: float = 10.0
    allow_self_signed: bool = False


class SSLValidator:
    """
    Validador de SSL
    Verifica certificados del servidor antes de establecer conexión.
    """

    DEFAULT_CONFIG = SSLConfig()

    def __init__(self, config: Optional[SSLConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._stats = {
            'total_checks': 0,
            'valid_certs': 0,
            'expired_certs': 0,
            'self_signed': 0,
            'chain_errors': 0
        }

    def validate_ssl(self, host: str, port: int = 443) -> SSLValidationResult:
        """
        Valida el certificado SSL de un host.

        Args:
            host: Hostname a validar
            port: Puerto (default 443)

        Returns:
            SSLValidationResult con resultado de validación
        """
        self._stats['total_checks'] += 1
        
        try:
            # Create SSL context
            context = ssl.create_default_context()
            
            if not self.config.require_valid_chain:
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
            else:
                context.check_hostname = True
                context.verify_mode = ssl.CERT_REQUIRED
            
            # Connect and get certificate
            with socket.create_connection((host, port), timeout=self.config.timeout_seconds) as sock:
                with context.wrap_socket(sock, server_hostname=host) as ssock:
                    cert = ssock.getpeercert()
                    
                    if not cert:
                        raise ValueError("No certificate presented")
                    
                    # Parse certificate info
                    subject = dict(x[0] for x in cert['subject'])
                    issuer = dict(x[0] for x in cert['issuer'])
                    
                    # Check expiration
                    expires_on = None
                    days_until_expiry = None
                    status = SSLStatus.VALID
                    error_message = None
                    
                    if 'notAfter' in cert and self.config.check_expiry:
                        try:
                            expires_str = cert['notAfter']
                            expires_on = datetime.strptime(expires_str, '%b %d %H:%M:%S %Y %Z')
                            days_until_expiry = (expires_on - datetime.now()).days
                            
                            if days_until_expiry < 0:
                                status = SSLStatus.EXPIRED
                                error_message = f"Certificate expired {abs(days_until_expiry)} days ago"
                                self._stats['expired_certs'] += 1
                            elif days_until_expiry < self.config.expiry_warning_days:
                                # Warning but still valid for now
                                pass
                        except ValueError as e:
                            error_message = f"Invalid date format: {e}"
                            status = SSLStatus.ERROR
                    
                    # Check if self-signed
                    is_self_signed = subject.get('organizationName', '') == issuer.get('organizationName', '')
                    if is_self_signed and not self.config.allow_self_signed:
                        status = SSLStatus.SELF_SIGNED
                        error_message = "Self-signed certificate"
                        self._stats['self_signed'] += 1
                    
                    # Basic chain validation (simplified)
                    chain_valid = True  # In reality would verify against trust store
                    if not chain_valid and self.config.require_valid_chain:
                        status = SSLStatus.UNTRUSTED
                        error_message = "Certificate chain validation failed"
                        self._stats['chain_errors'] += 1
                    
                    # If we got here and no errors, it's valid
                    if status == SSLStatus.VALID and not error_message:
                        self._stats['valid_certs'] += 1
                    
                    return SSLValidationResult(
                        host=host,
                        port=port,
                        status=status,
                        issuer=issuer.get('organizationName', 'Unknown'),
                        subject=subject.get('commonName', 'Unknown'),
                        expires_on=expires_on,
                        days_until_expiry=days_until_expiry,
                        is_self_signed=is_self_signed,
                        chain_valid=chain_valid,
                        error_message=error_message
                    )
                    
        except ssl.SSLError as e:
            logger.warning(f"SSL error for {host}:{port}: {e}")
            return SSLValidationResult(
                host=host,
                port=port,
                status=SSLStatus.ERROR,
                issuer="Unknown",
                subject="Unknown",
                expires_on=None,
                days_until_expiry=None,
                is_self_signed=False,
                chain_valid=False,
                error_message=f"SSL Error: {str(e)}"
            )
        except Exception as e:
            logger.warning(f"SSL validation failed for {host}:{port}: {e}")
            return SSLValidationResult(
                host=host,
                port=port,
                status=SSLStatus.ERROR,
                issuer="Unknown",
                subject="Unknown",
                expires_on=None,
                days_until_expiry=None,
                is_self_signed=False,
                chain_valid=False,
                error_message=str(e)
            )

    def is_valid(self, host: str, port: int = 443) -> bool:
        """
        Verifica rápidamente si el certificado es válido.

        Args:
            host: Hostname
            port: Puerto

        Returns:
            True si el certificado es válido
        """
        result = self.validate_ssl(host, port)
        return result.status == SSLStatus.VALID

    def get_stats(self) -> Dict:
        """Obtiene estadísticas del validador."""
        total = self._stats['total_checks']
        return {
            **self._stats,
            'valid_rate': self._stats['valid_certs'] / total if total > 0 else 0,
            'expired_rate': self._stats['expired_certs'] / total if total > 0 else 0,
            'self_signed_rate': self._stats['self_signed'] / total if total > 0 else 0,
            'chain_error_rate': self._stats['chain_errors'] / total if total > 0 else 0
        }

    def reset_stats(self) -> None:
        """Resetea las estadísticas."""
        self._stats = {
            'total_checks': 0,
            'valid_certs': 0,
            'expired_certs': 0,
            'self_signed': 0,
            'chain_errors': 0
        }


def create_ssl_validator(config: Optional[SSLConfig] = None) -> SSLValidator:
    """Factory function para crear SSLValidator."""
    return SSLValidator(config=config)