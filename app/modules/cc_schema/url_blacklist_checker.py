"""
URL Blacklist Checker - Módulo 39 de URL Intelligence
=====================================================
Verifica si una URL está en listas negras de dominios maliciosos.
"http://malware-site.com" → {"is_blacklisted": true, "reason": "known_malware"}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from typing import Optional, Set, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class BlacklistCheckResult:
    url: str
    is_blacklisted: bool
    reason: Optional[str] = None
    blacklist_source: Optional[str] = None
    confidence_score: float = 0.0  # 0.0 to 1.0


class URLBlacklistChecker:
    """
    Verificador de listas negras de URLs.
    Revisa dominios contra listas conocidas de sitios maliciosos, phishing, etc.
    """

    def __init__(self, custom_blacklist: Optional[Set[str]] = None):
        # Lista básica de dominios maliciosos conocidos (en producción vendría de feeds actualizados)
        self.internal_blacklist: Set[str] = {
            # Dominios de ejemplo para testing
            'malware-site.com',
            'phishing-example.net',
            'scam-domain.org',
            'virus-distributor.com',
            'fake-bank-login.net',
            # Algunos dominios de parking conocido
            'suspended-domain.com',
            'expired-domain.net',
        }
        
        if custom_blacklist:
            self.internal_blacklist.update(custom_blacklist)
            
        # Fuentes de blacklist simuladas
        self.blacklist_sources = {
            'internal': self.internal_blacklist,
            # En producción: 'google_safe_browsing', 'virustotal', 'urlhaus', etc.
        }

    def check_blacklist(self, url: str) -> BlacklistCheckResult:
        """
        Verifica si URL está en lista negra.

        Args:
            url: URL a verificar

        Returns:
            BlacklistCheckResult con resultado de la verificación
        """
        if not url:
            return BlacklistCheckResult(
                url=url,
                is_blacklisted=False,
                reason="empty_url",
                confidence_score=0.0
            )
        
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url.lower().strip())
            domain = parsed.netloc
            
            # Remover puerto si existe
            if ':' in domain:
                domain = domain.split(':')[0]
                
            # Remover www. para comparación
            if domain.startswith('www.'):
                domain = domain[4:]
            
            # Verificar contra listas negras
            for source_name, blacklist in self.blacklist_sources.items():
                if domain in blacklist:
                    return BlacklistCheckResult(
                        url=url,
                        is_blacklisted=True,
                        reason=f"domain_in_{source_name}",
                        blacklist_source=source_name,
                        confidence_score=0.95  # Alta confianza para listas internas
                    )
                    
                # Verificar subdominios (ej: evil.malware-site.com)
                for blacklisted_domain in blacklist:
                    if domain.endswith('.' + blacklisted_domain):
                        return BlacklistCheckResult(
                            url=url,
                            is_blacklisted=True,
                            reason=f"subdomain_of_{blacklisted_domain}_in_{source_name}",
                            blacklist_source=source_name,
                            confidence_score=0.90
                        )
            
            # No está en lista negra
            return BlacklistCheckResult(
                url=url,
                is_blacklisted=False,
                reason="not_found_in_blacklists",
                confidence_score=0.85  # Confianza moderada (podría ser falso negativo)
            )
            
        except Exception as e:
            logger.warning(f"Error checking blacklist for URL {url}: {e}")
            return BlacklistCheckResult(
                url=url,
                is_blacklisted=False,
                reason=f"check_error: {str(e)}",
                confidence_score=0.0
            )

    def check_batch(self, urls: List[str]) -> List[BlacklistCheckResult]:
        """Verifica múltiples URLs contra listas negras."""
        return [self.check_blacklist(url) for url in urls]

    def add_to_blacklist(self, domain: str, source: str = "custom") -> None:
        """Agrega dominio a la blacklist interna."""
        self.internal_blacklist.add(domain.lower().strip())
        logger.info(f"Added {domain} to blacklist from source {source}")

    def remove_from_blacklist(self, domain: str) -> bool:
        """Remueve dominio de la blacklist interna."""
        domain = domain.lower().strip()
        if domain in self.internal_blacklist:
            self.internal_blacklist.remove(domain)
            logger.info(f"Removed {domain} from blacklist")
            return True
        return False


def create_url_blacklist_checker(
    custom_blacklist: Optional[Set[str]] = None
) -> URLBlacklistChecker:
    """Factory function."""
    return URLBlacklistChecker(custom_blacklist=custom_blacklist)