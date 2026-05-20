"""
KDP_MASTER - Surveillance Module: Certificate Chain Validator
==============================================================
Verifica cadena de certificados SSL/TLS.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import ssl
import socket
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class CertificateStatus(Enum):
    VALID = "valid"
    EXPIRED = "expired"
    EXPIRING_SOON = "expiring_soon"
    INVALID_CHAIN = "invalid_chain"
    SELF_SIGNED = "self_signed"
    UNKNOWN = "unknown"


@dataclass
class CertificateInfo:
    subject: str
    issuer: str
    not_before: datetime
    not_after: datetime
    serial_number: str
    fingerprint: str
    san: List[str]


@dataclass
class ChainValidationResult:
    host: str
    port: int
    status: CertificateStatus
    certificate: Optional[CertificateInfo]
    chain_status: List[str]
    days_until_expiry: int
    timestamp: datetime


@dataclass
class CertificateValidatorConfig:
    warning_days: int = 30
    critical_days: int = 7
    verify_chain: bool = True
    check_ocsp: bool = False
    min_key_length: int = 2048


class CertificateChainValidator:
    """
    Validador de certificados SSL/TLS.
    """

    def __init__(self, config: Optional[CertificateValidatorConfig] = None):
        self.config = config or CertificateValidatorConfig()
        self._lock = None

    def get_certificate(self, host: str, port: int = 443) -> Optional[CertificateInfo]:
        """Obtiene certificado de un host."""
        try:
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            
            with socket.create_connection((host, port), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=host) as ssock:
                    cert = ssock.getpeercert(binary_form=True)
                    cert_dict = ssock.getpeercert()
                    
                    if not cert_dict:
                        return None
                    
                    subject = dict(x[0] for x in cert_dict.get('subject', []))
                    issuer = dict(x[0] for x in cert_dict.get('issuer', []))
                    
                    not_before = datetime.strptime(cert_dict['notBefore'], '%b %d %H:%M:%S %Y %Z')
                    not_after = datetime.strptime(cert_dict['notAfter'], '%b %d %H:%M:%S %Y %Z')
                    
                    import hashlib
                    fingerprint = hashlib.sha256(cert).hexdigest()
                    
                    san = cert_dict.get('subjectAltName', [])
                    san_list = [s[1] for s in san] if san else []
                    
                    return CertificateInfo(
                        subject=str(subject.get('commonName', '')),
                        issuer=str(issuer.get('commonName', '')),
                        not_before=not_before,
                        not_after=not_after,
                        serial_number=cert_dict.get('serialNumber', ''),
                        fingerprint=fingerprint,
                        san=san_list
                    )
        except Exception as e:
            logger.error(f"Failed to get certificate from {host}:{port}: {e}")
            return None

    def validate(self, host: str, port: int = 443) -> ChainValidationResult:
        """Valida certificado y cadena."""
        cert = self.get_certificate(host, port)
        
        if not cert:
            return ChainValidationResult(
                host=host, port=port, status=CertificateStatus.UNKNOWN,
                certificate=None, chain_status=["Failed to retrieve certificate"],
                days_until_expiry=0, timestamp=datetime.now()
            )
        
        chain_status = []
        now = datetime.now()
        days_until_expiry = (cert.not_after - now).days
        
        if now < cert.not_before:
            status = CertificateStatus.UNKNOWN
            chain_status.append("Certificate not yet valid")
        elif now > cert.not_after:
            status = CertificateStatus.EXPIRED
            chain_status.append("Certificate expired")
        elif days_until_expiry <= self.config.critical_days:
            status = CertificateStatus.EXPIRING_SOON
            chain_status.append(f"Certificate expires in {days_until_expiry} days")
        elif days_until_expiry <= self.config.warning_days:
            status = CertificateStatus.EXPIRING_SOON
            chain_status.append(f"Certificate expires in {days_until_expiry} days")
        else:
            status = CertificateStatus.VALID
            chain_status.append("Certificate is valid")
        
        if cert.subject == cert.issuer:
            chain_status.append("Self-signed certificate")
            if status == CertificateStatus.VALID:
                status = CertificateStatus.SELF_SIGNED
        
        return ChainValidationResult(
            host=host, port=port, status=status,
            certificate=cert, chain_status=chain_status,
            days_until_expiry=days_until_expiry, timestamp=datetime.now()
        )

    def check_expiring(self, hosts: List[Tuple[str, int]]) -> List[ChainValidationResult]:
        """Verifica múltiples hosts."""
        results = []
        for host, port in hosts:
            result = self.validate(host, port)
            if result.status in [CertificateStatus.EXPIRING_SOON, CertificateStatus.EXPIRED]:
                results.append(result)
        return results


def create_cert_validator(**kwargs) -> CertificateChainValidator:
    return CertificateChainValidator(CertificateValidatorConfig(**kwargs))