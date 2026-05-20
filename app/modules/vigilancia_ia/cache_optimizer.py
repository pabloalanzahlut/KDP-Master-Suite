"""
KDP_MASTER - Vigilancia IA: Cache Optimizer
=========================================
Sugiere qué cachear para optimizar rendimiento.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import defaultdict
from enum import Enum

logger = logging.getLogger(__name__)


class CachePriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class CacheItem:
    key: str
    size_bytes: int
    size_mb: float
    access_count: int
    last_access: datetime
    priority: CachePriority
    ttl_seconds: int
    reason: str


@dataclass
class CacheRecommendation:
    action: str
    items: List[CacheItem]
    space_saved_mb: float
    priority: CachePriority


@dataclass
class CacheOptimizerConfig:
    max_cache_size_mb: float = 500.0
    high_priority_threshold: float = 0.8
    low_access_threshold: int = 2
    stale_threshold_hours: int = 24


from enum import Enum


class CacheOptimizer:
    """
    Optimizador de caché para vigilancia.
    Sugiere qué cachear para maximizar命中率.
    """

    def __init__(self, config: Optional[CacheOptimizerConfig] = None):
        self.config = config or CacheOptimizerConfig()
        self._access_log: List[Dict] = []
        self._cache_items: Dict[str, Dict] = {}

    def record_access(self, key: str, size_bytes: int = 0) -> None:
        """Registra acceso a un item de caché."""
        now = datetime.now()
        
        if key not in self._cache_items:
            self._cache_items[key] = {
                'size_bytes': size_bytes,
                'access_count': 0,
                'first_access': now,
                'last_access': now
            }
        
        self._cache_items[key]['access_count'] += 1
        self._cache_items[key]['last_access'] = now
        
        self._access_log.append({
            'key': key,
            'timestamp': now,
            'size_bytes': size_bytes
        })

    def analyze_and_recommend(self) -> List[CacheRecommendation]:
        """Analiza patrón de uso y genera recomendaciones."""
        recommendations = []
        
        total_size = sum(item['size_bytes'] for item in self._cache_items.values())
        total_size_mb = total_size / (1024 * 1024)
        
        if total_size_mb > self.config.max_cache_size_mb:
            overage = total_size_mb - self.config.max_cache_size_mb
            
            items_to_remove = []
            for key, item in sorted(
                self._cache_items.items(),
                key=lambda x: x[1]['access_count']
            ):
                if item['access_count'] <= self.config.low_access_threshold:
                    items_to_remove.append(CacheItem(
                        key=key,
                        size_bytes=item['size_bytes'],
                        size_mb=item['size_bytes'] / (1024 * 1024),
                        access_count=item['access_count'],
                        last_access=item['last_access'],
                        priority=CachePriority.LOW,
                        ttl_seconds=0,
                        reason="Bajo uso"
                    ))
                    
                    if sum(i.size_bytes for i in items_to_remove) >= overage * 1024 * 1024:
                        break
            
            if items_to_remove:
                recommendations.append(CacheRecommendation(
                    action="evict_low_priority",
                    items=items_to_remove,
                    space_saved_mb=sum(i.size_mb for i in items_to_remove),
                    priority=CachePriority.HIGH
                ))
        
        hot_items = self._find_hot_items()
        if hot_items:
            recommendations.append(CacheRecommendation(
                action="promote_to_memory",
                items=hot_items,
                space_saved_mb=0,
                priority=CachePriority.MEDIUM
            ))
        
        stale_items = self._find_stale_items()
        if stale_items:
            recommendations.append(CacheRecommendation(
                action="remove_stale",
                items=stale_items,
                space_saved_mb=sum(i.size_mb for i in stale_items),
                priority=CachePriority.MEDIUM
            ))
        
        return sorted(recommendations, key=lambda r: r.priority.value, reverse=True)

    def _find_hot_items(self) -> List[CacheItem]:
        """Encuentra items frecuentemente accedidos."""
        threshold = len(self._cache_items) * 0.2
        threshold = max(threshold, self.config.high_priority_threshold)
        
        hot = []
        for key, item in self._cache_items.items():
            if item['access_count'] >= threshold:
                hot.append(CacheItem(
                    key=key,
                    size_bytes=item['size_bytes'],
                    size_mb=item['size_bytes'] / (1024 * 1024),
                    access_count=item['access_count'],
                    last_access=item['last_access'],
                    priority=CachePriority.HIGH,
                    ttl_seconds=3600,
                    reason="Alta frecuencia de acceso"
                ))
        
        return hot[:10]

    def _find_stale_items(self) -> List[CacheItem]:
        """Encuentra items no accedidos recientemente."""
        stale = []
        cutoff = datetime.now() - timedelta(hours=self.config.stale_threshold_hours)
        
        for key, item in self._cache_items.items():
            if item['last_access'] < cutoff:
                stale.append(CacheItem(
                    key=key,
                    size_bytes=item['size_bytes'],
                    size_mb=item['size_bytes'] / (1024 * 1024),
                    access_count=item['access_count'],
                    last_access=item['last_access'],
                    priority=CachePriority.LOW,
                    ttl_seconds=0,
                    reason=f"No accedido en {self.config.stale_threshold_hours}+ horas"
                ))
        
        return stale

    def get_cache_stats(self) -> Dict:
        """Obtiene estadísticas de caché."""
        total_items = len(self._cache_items)
        total_size_mb = sum(
            item['size_bytes'] for item in self._cache_items.values()
        ) / (1024 * 1024)
        
        access_counts = [item['access_count'] for item in self._cache_items.values()]
        avg_access = sum(access_counts) / len(access_counts) if access_counts else 0
        
        return {
            "total_items": total_items,
            "total_size_mb": round(total_size_mb, 2),
            "average_access_count": round(avg_access, 2),
            "max_cache_size_mb": self.config.max_cache_size_mb,
            "utilization_percent": round(total_size_mb / self.config.max_cache_size_mb * 100, 1),
            "recommendations_count": len(self.analyze_and_recommend())
        }


def create_cache_optimizer(**kwargs) -> CacheOptimizer:
    return CacheOptimizer(CacheOptimizerConfig(**kwargs))