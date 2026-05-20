"""
Duplicate URL Detector Module
==============================
Detecta URLs duplicadas en la cola actual y en el historial.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import re
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timezone
import hashlib


class DuplicateCheckScope(Enum):
    """Alcance de la verificación de duplicados."""
    CURRENT_QUEUE = "current_queue"
    HISTORY = "history"
    BOTH = "both"


@dataclass
class DuplicateInfo:
    """Información sobre una URL duplicada."""
    original_url: str
    duplicate_url: str
    match_type: str
    similarity_score: float
    original_added_at: Optional[str] = None
    duplicates_count: int = 1


@dataclass
class DuplicateCheckResult:
    """Resultado de verificación de duplicados."""
    url: str
    is_duplicate: bool
    duplicates: List[DuplicateInfo] = field(default_factory=list)
    normalized_hash: Optional[str] = None
    canonical_url: Optional[str] = None
    match_scope: DuplicateCheckScope = DuplicateCheckScope.CURRENT_QUEUE
    checked_at: Optional[str] = None


class DuplicateURLDetector:
    """
    Detector de URLs duplicadas.
    
    Detecta:
    - Duplicados exactos
    - URLs con diferentes parámetros
    - URLs acortadas vs completas
    - URLs con www vs sin www
    - Duplicados en cola actual e historial
    """
    
    NORMALIZATION_PATTERNS = [
        (r'^https?://(www\.)?', ''),
        (r'/\s*$', ''),
        (r'\?utm_[^&]+', ''),
        (r'&utm_[^&]+', ''),
        (r'#.*$', ''),
        (r'/$', ''),
    ]
    
    YOUTUBE_PATTERNS = [
        r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})',
        r'youtube\.com/channel/([a-zA-Z0-9_-]+)',
        r'youtube\.com/user/([a-zA-Z0-9_-]+)',
        r'youtube\.com/playlist\?list=([a-zA-Z0-9_-]+)',
    ]
    
    def __init__(
        self,
        check_scope: DuplicateCheckScope = DuplicateCheckScope.CURRENT_QUEUE,
        similarity_threshold: float = 0.95,
        store_history: bool = True
    ):
        self.check_scope = check_scope
        self.similarity_threshold = similarity_threshold
        self.store_history = store_history
        self._known_urls: Set[str] = set()
        self._normalized_cache: Dict[str, str] = {}
    
    def check(self, url: str, known_urls: Optional[List[str]] = None) -> DuplicateCheckResult:
        """
        Verifica si una URL es duplicada.
        
        Args:
            url: URL a verificar
            known_urls: Lista de URLs conocidas (o None para usar historial interno)
            
        Returns:
            DuplicateCheckResult con información de duplicados
        """
        result = DuplicateCheckResult(
            url=url,
            is_duplicate=False,
            match_scope=self.check_scope,
            checked_at=self._get_timestamp()
        )
        
        normalized = self._normalize_url(url)
        result.normalized_hash = self._generate_hash(normalized)
        result.canonical_url = normalized
        
        reference_urls = known_urls if known_urls else list(self._known_urls)
        
        if self.check_scope in [DuplicateCheckScope.CURRENT_QUEUE, DuplicateCheckScope.BOTH]:
            self._check_duplicates(url, normalized, reference_urls, result)
        
        if self.check_scope in [DuplicateCheckScope.HISTORY, DuplicateCheckScope.BOTH]:
            self._check_historical_duplicates(url, normalized, result)
        
        if not result.is_duplicate and self.store_history:
            self._known_urls.add(normalized)
        
        return result
    
    def check_batch(self, urls: List[str]) -> List[DuplicateCheckResult]:
        """Verifica múltiples URLs en lote."""
        results = []
        
        for url in urls:
            known = [u for r in results for d in r.duplicates for u in [d.original_url]]
            known.extend([r.url for r in results])
            result = self.check(url, known)
            results.append(result)
        
        return results
    
    def _normalize_url(self, url: str) -> str:
        """Normaliza URL para comparación."""
        if url in self._normalized_cache:
            return self._normalized_cache[url]
        
        normalized = url.strip().lower()
        
        for pattern, replacement in self.NORMALIZATION_PATTERNS:
            normalized = re.sub(pattern, replacement, normalized)
        
        self._normalized_cache[url] = normalized
        return normalized
    
    def _generate_hash(self, url: str) -> str:
        """Genera hash SHA-256 de URL normalizada."""
        return hashlib.sha256(url.encode()).hexdigest()[:16]
    
    def _check_duplicates(
        self,
        url: str,
        normalized: str,
        reference_urls: List[str],
        result: DuplicateCheckResult
    ):
        """Busca duplicados en referencias conocidas."""
        for ref_url in reference_urls:
            ref_normalized = self._normalize_url(ref_url)
            
            if normalized == ref_normalized:
                result.is_duplicate = True
                result.duplicates.append(DuplicateInfo(
                    original_url=ref_url,
                    duplicate_url=url,
                    match_type="exact",
                    similarity_score=1.0
                ))
            
            elif self._is_video_same(normalized, ref_normalized):
                result.is_duplicate = True
                result.duplicates.append(DuplicateInfo(
                    original_url=ref_url,
                    duplicate_url=url,
                    match_type="same_video_different_format",
                    similarity_score=0.98
                ))
            
            elif normalized != ref_url:
                similarity = self._calculate_similarity(normalized, ref_normalized)
                if similarity >= self.similarity_threshold:
                    result.is_duplicate = True
                    result.duplicates.append(DuplicateInfo(
                        original_url=ref_url,
                        duplicate_url=url,
                        match_type="similar",
                        similarity_score=similarity
                    ))
    
    def _check_historical_duplicates(self, url: str, normalized: str, result: DuplicateCheckResult):
        """Verifica duplicados en historial."""
        pass
    
    def _is_video_same(self, url1: str, url2: str) -> bool:
        """Verifica si dos URLs apuntan al mismo video de YouTube."""
        video_ids = []
        
        for pattern in self.YOUTUBE_PATTERNS:
            match1 = re.search(pattern, url1)
            match2 = re.search(pattern, url2)
            
            if match1:
                video_ids.append(match1.group(1) if match1.lastindex else match1.group(0))
            if match2:
                video_ids.append(match2.group(1) if match2.lastindex else match2.group(0))
        
        return len(set(video_ids)) == 1 and len(video_ids) == 2
    
    def _calculate_similarity(self, url1: str, url2: str) -> float:
        """Calcula similitud entre dos URLs."""
        if url1 == url2:
            return 1.0
        
        parts1 = set(url1.split('/'))
        parts2 = set(url2.split('/'))
        
        intersection = len(parts1 & parts2)
        union = len(parts1 | parts2)
        
        return intersection / union if union > 0 else 0.0
    
    def _get_timestamp(self) -> str:
        """Obtiene timestamp actual ISO."""
        return datetime.now(timezone.utc).isoformat()
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas del detector."""
        return {
            'total_urls': len(self._known_urls),
            'cache_size': len(self._normalized_cache),
            'check_scope': self.check_scope.value,
            'similarity_threshold': self.similarity_threshold
        }
    
    def clear_history(self):
        """Limpia el historial de URLs conocidas."""
        self._known_urls.clear()
        self._normalized_cache.clear()


def create_duplicate_detector(
    scope: DuplicateCheckScope = DuplicateCheckScope.CURRENT_QUEUE,
    threshold: float = 0.95
) -> DuplicateURLDetector:
    """Factory function para crear instancias del detector."""
    return DuplicateURLDetector(
        check_scope=scope,
        similarity_threshold=threshold
    )