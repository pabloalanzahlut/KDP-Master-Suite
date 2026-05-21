"""
TLS Enforcer Module for KDP_MASTER Surveillance
Forces secure TLS connections for surveillance operations.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict, Any
import ssl
import socket


class TLSVersion(Enum):
    """Supported TLS versions."""
    TLS_1_0 = "TLSv1"
    TLS_1_1 = "TLSv1.1"
    TLS_1_2 = "TLSv1.2"
    TLS_1_3 = "TLSv1.3"


@dataclass
class TLSScanResult:
    """Result of TLS connection scan."""
    host: str
    port: int
    tls_version: Optional[TLSVersion]
    cipher: str
    cert_valid: bool
    error: Optional[str] = None


@dataclass
class TLSConfig:
    """Configuration for TLS enforcement."""
    min_version: TLSVersion = TLSVersion.TLS_1_2
    verify_certificates: bool = True
    timeout: float = 10.0
    cipher_suites: Optional[list] = None


class TLSEnforcer:
    """Enforces TLS connections for secure communication."""

    def __init__(self, config: Optional[TLSConfig] = None):
        self.config = config or TLSConfig()

    def enforce_tls(self, host: str, port: int = 443) -> TLSScanResult:
        """Enforce TLS connection to host:port."""
        try:
            # Create SSL context with minimum TLS version
            context = ssl.create_default_context()
            
            if self.config.min_version == TLSVersion.TLS_1_2:
                context.minimum_version = ssl.TLSVersion.TLSv1_2
            elif self.config.min_version == TLSVersion.TLS_1_3:
                context.minimum_version = ssl.TLSVersion.TLSv1_3
            else:
                context.minimum_version = ssl.TLSVersion.TLSv1_2  # Default to TLS 1.2
            
            if not self.config.verify_certificates:
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
            
            if self.config.cipher_suites:
                context.set_ciphers(':'.join(self.config.cipher_suites))
            
            # Connect and get TLS info
            with socket.create_connection((host, port), timeout=self.config.timeout) as sock:
                with context.wrap_socket(sock, server_host=host) as ssock:
                    tls_version = ssock.version()
                    cipher = ssock.cipher()
                    
                    # Convert TLS version string to enum
                    version_enum = None
                    if tls_version:
                        if 'TLSv1.3' in tls_version:
                            version_enum = TLSVersion.TLS_1_3
                        elif 'TLSv1.2' in tls_version:
                            version_enum = TLSVersion.TLS_1_2
                        elif 'TLSv1.1' in tls_version:
                            version_enum = TLSVersion.TLS_1_1
                        elif 'TLSv1' in tls_version:
                            version_enum = TLSVersion.TLS_1_0
                    
                    # Check certificate validity
                    cert_valid = True
                    if self.config.verify_certificates:
                        cert = ssock.getpeercert()
                        cert_valid = bool(cert)  # Simplified check
                    
                    return TLSScanResult(
                        host=host,
                        port=port,
                        tls_version=version_enum,
                        cipher=cipher[0] if cipher else "",
                        cert_valid=cert_valid
                    )
                    
        except Exception as e:
            return TLSScanResult(
                host=host,
                port=port,
                tls_version=None,
                cipher="",
                cert_valid=False,
                error=str(e)
            )

    def is_tls_enforced(self, host: str, port: int = 443) -> bool:
        """Check if TLS is properly enforced for host:port."""
        result = self.enforce_tls(host, port)
        return (
            result.tls_version is not None and
            result.tls_version.value >= self.config.min_version.value and
            result.cert_valid
        )


def create_tls_enforcer(config: Optional[TLSConfig] = None) -> TLSEnforcer:
    """Factory function to create a TLS enforcer."""
    return TLSEnforcer(config)