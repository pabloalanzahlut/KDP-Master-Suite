"""
SSL Validator Module for KDP_MASTER Surveillance
Validates SSL certificates for secure connections.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
import ssl
import socket
from datetime import datetime


class SSLStatus(Enum):
    """Status of SSL certificate validation."""
    VALID = "valid"
    EXPIRED = "expired"
    SELF_SIGNED = "self_signed"
    UNTRUSTED = "untrusted"
    ERROR = "error"


@dataclass
class SSLValidationResult:
    """Result of SSL certificate validation."""
    host: str
    port: int
    status: SSLStatus
    subject: str = ""
    issuer: str = ""
    expires_on: Optional[datetime] = None
    days_until_expire: Optional[int] = None
    error_message: str = ""
    san_list: List[str] = None  # Subject Alternative Names

    def __post_init__(self):
        if self.san_list is None:
            self.san_list = []


@dataclass
class SSLConfig:
    """Configuration for SSL validation."""
    timeout: float = 10.0
    check_expiry: bool = True
    expiry_warning_days: int = 30
    allow_self_signed: bool = False


class SSLValidator:
    """Validates SSL certificates."""

    def __init__(self, config: Optional[SSLConfig] = None):
        self.config = config or SSLConfig()

    def validate_ssl(self, host: str, port: int = 443) -> SSLValidationResult:
        """Validate SSL certificate for host:port."""
        try:
            context = ssl.create_default_context()
            
            with socket.create_connection((host, port), timeout=self.config.timeout) as sock:
                with context.wrap_socket(sock, server_host=host) as ssock:
                    cert = ssock.getpeercert()
                    
                    if not cert:
                        return SSLValidationResult(
                            host=host,
                            port=port,
                            status=SSLStatus.ERROR,
                            error_message="No certificate presented"
                        )
                    
                    # Parse certificate info
                    subject = dict(x[0] for x in cert.get('subject', []))
                    issuer = dict(x[0] for x in cert.get('issuer', []))
                    
                    # Get expiration date
                    expires_on = None
                    days_until_expire = None
                    if 'notAfter' in cert:
                        expires_on = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                        if self.config.check_expiry:
                            days_until_expire = (expires_on - datetime.now()).days
                    
                    # Get Subject Alternative Names
                    san_list = []
                    for ext in cert.get('extensions', []):
                        if ext.get('oid') == '2.5.29.17':  # SAN OID
                            san_list = ext.value.get('DNSNames', [])
                            break
                    
                    # Determine status
                    status = SSLStatus.VALID
                    error_message = ""
                    
                    if self.config.check_expiry and days_until_expire is not None:
                        if days_until_expire < 0:
                            status = SSLStatus.EXPIRED
                            error_message = f"Certificate expired {abs(days_until_expire)} days ago"
                        elif days_until_expire < self.config.expiry_warning_days:
                            status = SSLStatus.VALID  # Still valid but warning
                            error_message = f"Certificate expires in {days_until_expire} days"
                    
                    # Check if self-signed
                    if issuer.get('commonName') == subject.get('commonName'):
                        if not self.config.allow_self_signed:
                            status = SSLStatus.SELF_SIGNED
                            error_message = "Self-signed certificate"
                    
                    return SSLValidationResult(
                        host=host,
                        port=port,
                        status=status,
                        subject=subject.get('commonName', ''),
                        issuer=issuer.get('commonName', ''),
                        expires_on=expires_on,
                        days_until_expire=days_until_expire,
                        error_message=error_message,
                        san_list=san_list
                    )
                    
        except ssl.SSLError as e:
            return SSLValidationResult(
                host=host,
                port=port,
                status=SSLStatus.ERROR,
                error_message=f"SSL Error: {str(e)}"
            )
        except Exception as e:
            return SSLValidationResult(
                host=host,
                port=port,
                status=SSLStatus.ERROR,
                error_message=f"Error: {str(e)}"
            )

    def is_valid(self, host: str, port: int = 443) -> bool:
        """Check if SSL certificate is valid."""
        result = self.validate_ssl(host, port)
        return result.status in [SSLStatus.VALID, SSLStatus.SELF_SIGNED] or \
               (self.config.allow_self_signed and result.status == SSLStatus.SELF_SIGNED)


def create_ssl_validator(config: Optional[SSLConfig] = None) -> SSLValidator:
    """Factory function to create an SSL validator."""
    return SSLValidator(config)