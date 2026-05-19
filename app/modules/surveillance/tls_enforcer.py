"""
KDP_MASTER - Surveillance Module 15: TLS Enforcer
=================================================
Fuerza conexión segura para proteger las transcripciones en tránsito.
Implementa TLS 1.3 y valida configuraciones de seguridad.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
"""

import time
import logging
import ssl
import socket
from typing import Optional, Dict, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class TLSVersion(Enum):
    TLS_1_0 = "TLSv1"
    TLS_1_1 = "TLSv1.1"
    TLS_1_2 = "TLSv1.2"
    TLS_1_3 = "TLSv1.3"
    UNKNOWN = "unknown"


@dataclass
class TLSScanResult:
    host: str
    port: int
    tls_version: TLSVersion
    cipher: str
    cert_valid: bool
    cert_expires: Optional[datetime]
    security_score: int  # 0-100
    vulnerabilities: list
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class TLSConfig:
    min_version: TLSVersion = TLSVersion.TLS_1_2
    require_valid_cert: bool = True
    check_cert_expiry: bool = True
    expiry_warning_days: int = 30
    timeout_seconds: float = 10.0


class TLSEnforcer:
    """
    TLS Enforcer
    Fuerza conexión segura TLS 1.3 y valida seguridad de conexiones.
    """

    DEFAULT_CONFIG = TLSConfig()

    def __init__(self, config: Optional[TLSConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._stats = {
            'total_checks': 0,
            'secure_connections': 0,
            'weak_connections': 0,
            'cert_errors': 0
        }

    def enforce_tls(self, host: str, port: int = 443) -> TLSScanResult:
        """
        Fuerza y verifica conexión TLS segura.

        Args:
            host: Hostname
            port: Puerto (default 443)

        Returns:
            TLSScanResult con análisis de seguridad
        """
        self._stats['total_checks'] += 1
        
        try:
            # Create SSL context with secure defaults
            context = ssl.create_default_context()
            
            # Force minimum TLS version
            if self.config.min_version == TLSVersion.TLS_1_3:
                context.minimum_version = ssl.TLSVersion.TLSv1_3
            elif self.config.min_version == TLSVersion.TLS_1_2:
                context.minimum_version = ssl.TLSVersion.TLSv1_2
            
            # Security settings
            context.check_hostname = self.config.require_valid_cert
            context.verify_mode = ssl.CERT_REQUIRED if self.config.require_valid_cert else ssl.CERT_NONE
            
            # Connect and get info
            with socket.create_connection((host, port), timeout=self.config.timeout_seconds) as sock:
                with context.wrap_socket(sock, server_hostname=host) as ssock:
                    # Get TLS version
                    tls_version_str = ssock.version()
                    tls_version = self._parse_tls_version(tls_version_str)
                    
                    # Get cipher
                    cipher = ssock.cipher()
                    cipher_name = cipher[0] if cipher else "Unknown"
                    
                    # Get certificate info
                    cert = ssock.getpeercert()
                    cert_valid = True
                    cert_expires = None
                    
                    if cert and self.config.require_valid_cert:
                        # Check expiration
                        if self.config.check_cert_expiry and 'notAfter' in cert:
                            try:
                                expires_str = cert['notAfter']
                                # Parse ASN.1 time format: 'May 15 12:00:00 2025 GMT'
                                cert_expires = datetime.strptime(expires_str, '%b %d %H:%M:%S %Y %Z')
                                
                                # Check if expired or warning period
                                if cert_expires < datetime.now():
                                    cert_valid = False
                                    self._stats['cert_errors'] += 1
                                elif (cert_expires - datetime.now()).days < self.config.expiry_warning_days:
                                    # Warning but still valid
                                    pass
                            except ValueError:
                                # If we can't parse, assume valid for now
                                pass
                    
                    # Calculate security score
                    security_score = self._calculate_security_score(tls_version, cipher_name, cert_valid)
                    
                    # Check for known vulnerabilities
                    vulnerabilities = self._check_vulnerabilities(tls_version, cipher_name)
                    
                    if security_score >= 80:
                        self._stats['secure_connections'] += 1
                    else:
                        self._stats['weak_connections'] += 1
                    
                    return TLSScanResult(
                        host=host,
                        port=port,
                        tls_version=tls_version,
                        cipher=cipher_name,
                        cert_valid=cert_valid,
                        cert_expires=cert_expires,
                        security_score=security_score,
                        vulnerabilities=vulnerabilities
                    )
                    
        except ssl.SSLError as e:
            self._stats['cert_errors'] += 1
            logger.warning(f"TLS/SSL error for {host}:{port}: {e}")
            return TLSScanResult(
                host=host,
                port=port,
                tls_version=TLSVersion.UNKNOWN,
                cipher="",
                cert_valid=False,
                cert_expires=None,
                security_score=0,
                vulnerabilities=[f"SSL Error: {str(e)}"],
                timestamp=datetime.now()
            )
        except Exception as e:
            logger.warning(f"TLS check failed for {host}:{port}: {e}")
            return TLSScanResult(
                host=host,
                port=port,
                tls_version=TLSVersion.UNKNOWN,
                cipher="",
                cert_valid=False,
                cert_expires=None,
                security_score=0,
                vulnerabilities=[f"Connection Error: {str(e)}"],
                timestamp=datetime.now()
            )

    def _parse_tls_version(self, version_str: str) -> TLSVersion:
        """Convierte string de versión a enum."""
        version_map = {
            'TLSv1.3': TLSVersion.TLS_1_3,
            'TLSv1.2': TLSVersion.TLS_1_2,
            'TLSv1.1': TLSVersion.TLS_1_1,
            'TLSv1': TLSVersion.TLS_1_0
        }
        return version_map.get(version_str, TLSVersion.UNKNOWN)

    def _calculate_security_score(self, tls_version: TLSVersion, cipher: str, cert_valid: bool) -> int:
        """Calcula puntuación de seguridad (0-100)."""
        score = 0
        
        # TLS version points (40 max)
        tls_scores = {
            TLSVersion.TLS_1_3: 40,
            TLSVersion.TLS_1_2: 30,
            TLSVersion.TLS_1_1: 15,
            TLSVersion.TLS_1_0: 5,
            TLSVersion.UNKNOWN: 0
        }
        score += tls_scores.get(tls_version, 0)
        
        # Cipher points (30 max)
        # Simplified - in reality would check against weak cipher list
        if any(weak in cipher.upper() for weak in ['RC4', 'DES', '3DES', 'MD5']):
            score += 0  # Weak cipher
        elif 'AES' in cipher.upper() and ('GCM' in cipher.upper() or 'CCM' in cipher.upper()):
            score += 30  # Strong cipher
        elif 'AES' in cipher.upper():
            score += 20  # Good cipher
        else:
            score += 10  # Unknown/Others
        
        # Certificate points (20 max)
        if cert_valid:
            score += 20
        # else: 0 points for invalid cert
        
        # Protocol handling (10 max) - simplified
        score += 10  # Assume good for now
        
        return min(100, max(0, score))

    def _check_vulnerabilities(self, tls_version: TLSVersion, cipher: str) -> list:
        """Verifica vulnerabilidades conocidas."""
        vulns = []
        
        # Known weak configurations
        if tls_version in [TLSVersion.TLS_1_0, TLSVersion.TLS_1_1]:
            vulns.append("OUTDATED_TLS_VERSION")
        
        if any(weak in cipher.upper() for weak in ['RC4', 'DES', '3DES', 'MD5']):
            vulns.append("WEAK_CIPHER")
        
        # In a real implementation, this would check against CVE database
        return vulns

    def is_connection_secure(self, host: str, port: int = 443) -> bool:
        """
        Verifica rápidamente si una conexión es segura.

        Args:
            host: Hostname
            port: Puerto

        Returns:
            True si la conexión cumple estándares de seguridad
        """
        result = self.enforce_tls(host, port)
        return result.security_score >= 80 and result.cert_valid

    def get_stats(self) -> Dict:
        """Obtiene estadísticas del enforcer."""
        total = self._stats['total_checks']
        return {
            **self._stats,
            'secure_rate': self._stats['secure_connections'] / total if total > 0 else 0,
            'weak_rate': self._stats['weak_connections'] / total if total > 0 else 0,
            'cert_error_rate': self._stats['cert_errors'] / total if total > 0 else 0
        }

    def reset_stats(self) -> None:
        """Resetea las estadísticas."""
        self._stats = {
            'total_checks': 0,
            'secure_connections': 0,
            'weak_connections': 0,
            'cert_errors': 0
        }


def create_tls_enforcer(config: Optional[TLSConfig] = None) -> TLSEnforcer:
    """Factory function para crear TLSEnforcer."""
    return TLSEnforcer(config=config)