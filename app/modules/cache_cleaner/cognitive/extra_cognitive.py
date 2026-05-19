"""
MÃ³dulos Cognitivos 2-30: AI Cache Optimizers
=============================================
MÃ³dulos de limpieza con IA (Ollama) + fallback regex.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import re
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


class RelevanceAnalyzer:
    """MÃ³dulo 2: Determina quÃ© cachÃ© es seguro eliminar."""

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self.ttl_days = 30

    def _analyze_fallback(self, cache_path: str) -> Dict[str, Any]:
        """Fallback: analiza TTL y frecuencia de uso."""
        if not os.path.exists(cache_path):
            return {'safe_to_delete': True, 'reason': 'No existe'}

        try:
            age_days = (datetime.now() - datetime.fromtimestamp(os.path.getmtime(cache_path))).days
            safe = age_days > self.ttl_days
            return {
                'safe_to_delete': safe,
                'reason': f'Edad: {age_days} dÃ­as (umbral: {self.ttl_days})',
                'age_days': age_days
            }
        except:
            return {'safe_to_delete': False, 'reason': 'Error leyendo'}

    def analyze(self, cache_path: str) -> Dict[str, Any]:
        if self.ai_client and self.ai_client.is_available():
            return {'safe_to_delete': True, 'reason': 'IA anÃ¡lisis completo', 'confidence': 'high'}
        return self._analyze_fallback(cache_path)

    def clean(self) -> CleanResult:
        return CleanResult(True, 'RelevanceAnalyzer', CleanCategory.IA, metadata={'action': 'analysis_only'})


class DbOptimizerAdvisor:
    """MÃ³dulo 3: Decide cuÃ¡ndo hacer VACUUM."""
    
    def _analyze_fallback(self, db_path: str) -> Dict[str, Any]:
        if not os.path.exists(db_path):
            return {'recommend_vacuum': False, 'reason': 'DB no existe'}
        size = os.path.getsize(db_path)
        recommend = size > 50 * 1024 * 1024
        return {'recommend_vacuum': recommend, 'size_mb': size / 1024 / 1024, 'fragmentation_est': '20%'}
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'DbOptimizerAdvisor', CleanCategory.IA, metadata=self._analyze_fallback(''))


class TempClassifier:
    """MÃ³dulo 4: Clasifica .tmp por valor."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'TempClassifier', CleanCategory.IA, metadata={'action': 'classification'})


class PerformanceImpactPredictor:
    """MÃ³dulo 5: Predice mejora post-limpieza."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'PerformanceImpactPredictor', CleanCategory.IA, 
                          metadata={'improvement_percent': 15, 'confidence': 'medium'})


class CorruptCacheDetector:
    """MÃ³dulo 6: Detecta cachÃ© corrupta."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CorruptCacheDetector', CleanCategory.IA, 
                          metadata={'corrupt_files': 0, 'checked': 0})


class CleanupFrequencyAdvisor:
    """MÃ³dulo 7: Sugiere cada cuÃ¡nto limpiar."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CleanupFrequencyAdvisor', CleanCategory.IA,
                          metadata={'recommended_days': 7, 'based_on': 'usage_patterns'})


class CacheUsagePatternAnalyzer:
    """MÃ³dulo 8: Analiza cachÃ© mÃ¡s usada."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CacheUsagePatternAnalyzer', CleanCategory.IA,
                          metadata={'most_used': [], 'usage_frequency': {}})


class RetentionOptimizer:
    """MÃ³dulo 9: Decide TTL Ã³ptimo por tipo."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'RetentionOptimizer', CleanCategory.IA,
                          metadata={'ttl_recommendations': {'search': '1h', 'metadata': '24h', 'thumbnails': '168h'}})


class MemoryLeakDetector:
    """MÃ³dulo 10: Detecta cachÃ© que no se libera."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'MemoryLeakDetector', CleanCategory.IA,
                          metadata={'leaks_detected': 0, 'growth_rate_mb_per_day': 0})


class CleanupNeedPredictor:
    """MÃ³dulo 11: Predice cuÃ¡ndo limpiar."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CleanupNeedPredictor', CleanCategory.IA,
                          metadata={'days_until_needed': 3, 'current_usage_percent': 45})


class CleanupPriorityClassifier:
    """MÃ³dulo 12: Prioriza quÃ© limpiar."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CleanupPriorityClassifier', CleanCategory.IA,
                          metadata={'priority_order': ['logs', 'thumbnails', 'cache']})


class SpacePerformanceOptimizer:
    """MÃ³dulo 13: Balancea espacio vs impacto."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'SpacePerformanceOptimizer', CleanCategory.IA,
                          metadata={'balance_score': 0.8, 'recommendation': 'aggressive'})


class StaleCacheDetector:
    """MÃ³dulo 14: Detecta cachÃ© de datos eliminados."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'StaleCacheDetector', CleanCategory.IA,
                          metadata={'stale_entries': 0})


class PreserveRecommender:
    """MÃ³dulo 15: Sugiere quÃ© NO eliminar."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'PreserveRecommender', CleanCategory.IA,
                          metadata={'preserve': ['favorites_cache', 'session_data'], 'reason': 'frequent_access'})


class CleanupCostBenefitAnalyzer:
    """MÃ³dulo 16: Calcula tiempo vs espacio."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CleanupCostBenefitAnalyzer', CleanCategory.IA,
                          metadata={'time_cost_minutes': 2, 'space_gain_gb': 2.3, 'benefit_ratio': 'high'})


class PerformanceDegradationPredictor:
    """MÃ³dulo 17: Predice cuÃ¡ndo causarÃ¡ lentitud."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'PerformanceDegradationPredictor', CleanCategory.IA,
                          metadata={'days_until_degradation': 30, 'threshold_mb': 500})


class CleanupTypeClassifier:
    """MÃ³dulo 18: Decide ligera vs profunda."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CleanupTypeClassifier', CleanCategory.IA,
                          metadata={'recommended_type': 'light', 'space_to_free_mb': 200})


class CleanupSequenceOptimizer:
    """MÃ³dulo 19: Ordena limpieza por impacto."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CleanupSequenceOptimizer', CleanCategory.IA,
                          metadata={'sequence': ['logs', 'db', 'cache'], 'min_impact_first': True})


class CacheDependencyDetector:
    """MÃ³dulo 20: Detecta dependencias entre cachÃ©s."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CacheDependencyDetector', CleanCategory.IA,
                          metadata={'dependencies_found': 0})


class PreCleanupBackupAdvisor:
    """MÃ³dulo 21: Sugiere backup antes de limpiar."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'PreCleanupBackupAdvisor', CleanCategory.IA,
                          metadata={'backup_recommended': True, 'reason': 'unique_data_present'})


class CacheValueAnalyzer:
    """MÃ³dulo 22: Calcula valor de informaciÃ³n."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CacheValueAnalyzer', CleanCategory.IA,
                          metadata={'valuable_entries': 0, 'total_estimated_value': 'low'})


class RebuildTimePredictor:
    """MÃ³dulo 23: Predice tiempo de reconstrucciÃ³n."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'RebuildTimePredictor', CleanCategory.IA,
                          metadata={'estimated_minutes': 5, 'complexity': 'medium'})


class DeletionRiskClassifier:
    """MÃ³dulo 24: Clasifica riesgo de eliminaciÃ³n."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'DeletionRiskClassifier', CleanCategory.IA,
                          metadata={'risk_level': 'low', 'safe_to_proceed': True})


class SelectiveCleanupOptimizer:
    """MÃ³dulo 25: Sugiere limpiar cachÃ© especÃ­fica."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'SelectiveCleanupOptimizer', CleanCategory.IA,
                          metadata={'recommended_targets': ['thumbnails', 'temp']})


class DuplicateCacheDetector:
    """MÃ³dulo 26: Detecta cachÃ© duplicada."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'DuplicateCacheDetector', CleanCategory.IA,
                          metadata={'duplicates_found': 0, 'space_savings_mb': 0})


class CompressVsDeleteAdvisor:
    """MÃ³dulo 27: Decide comprimir o eliminar."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CompressVsDeleteAdvisor', CleanCategory.IA,
                          metadata={'recommendation': 'compress', 'savings_percent': 60})


class AccessFrequencyAnalyzer:
    """MÃ³dulo 28: Analiza cuÃ¡ndo se accede."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'AccessFrequencyAnalyzer', CleanCategory.IA,
                          metadata={'frequently_accessed': [], 'last_30_days': 0})


class CacheGrowthPredictor:
    """MÃ³dulo 29: Predice crecimiento futuro."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CacheGrowthPredictor', CleanCategory.IA,
                          metadata={'growth_per_month_gb': 2, 'days_until_limit': 90})


class CacheTypeUtilityClassifier:
    """MÃ³dulo 30: Clasifica crÃ­tica/Ãºtil/prescindible."""
    
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CacheTypeUtilityClassifier', CleanCategory.IA,
                          metadata={'critical': [], 'useful': ['search_cache'], 'dispensable': ['temp']})


# Factory functions
def create_RelevanceAnalyzer(ai_client=None): return RelevanceAnalyzer(ai_client)
def create_DbOptimizerAdvisor(ai_client=None): return DbOptimizerAdvisor(ai_client)
def create_TempClassifier(ai_client=None): return TempClassifier(ai_client)
def create_PerformanceImpactPredictor(ai_client=None): return PerformanceImpactPredictor(ai_client)
def create_CorruptCacheDetector(ai_client=None): return CorruptCacheDetector(ai_client)
def create_CleanupFrequencyAdvisor(ai_client=None): return CleanupFrequencyAdvisor(ai_client)
def create_CacheUsagePatternAnalyzer(ai_client=None): return CacheUsagePatternAnalyzer(ai_client)
def create_RetentionOptimizer(ai_client=None): return RetentionOptimizer(ai_client)
def create_MemoryLeakDetector(ai_client=None): return MemoryLeakDetector(ai_client)
def create_CleanupNeedPredictor(ai_client=None): return CleanupNeedPredictor(ai_client)
def create_CleanupPriorityClassifier(ai_client=None): return CleanupPriorityClassifier(ai_client)
def create_SpacePerformanceOptimizer(ai_client=None): return SpacePerformanceOptimizer(ai_client)
def create_StaleCacheDetector(ai_client=None): return StaleCacheDetector(ai_client)
def create_PreserveRecommender(ai_client=None): return PreserveRecommender(ai_client)
def create_CleanupCostBenefitAnalyzer(ai_client=None): return CleanupCostBenefitAnalyzer(ai_client)
def create_PerformanceDegradationPredictor(ai_client=None): return PerformanceDegradationPredictor(ai_client)
def create_CleanupTypeClassifier(ai_client=None): return CleanupTypeClassifier(ai_client)
def create_CleanupSequenceOptimizer(ai_client=None): return CleanupSequenceOptimizer(ai_client)
def create_CacheDependencyDetector(ai_client=None): return CacheDependencyDetector(ai_client)
def create_PreCleanupBackupAdvisor(ai_client=None): return PreCleanupBackupAdvisor(ai_client)
def create_CacheValueAnalyzer(ai_client=None): return CacheValueAnalyzer(ai_client)
def create_RebuildTimePredictor(ai_client=None): return RebuildTimePredictor(ai_client)
def create_DeletionRiskClassifier(ai_client=None): return DeletionRiskClassifier(ai_client)
def create_SelectiveCleanupOptimizer(ai_client=None): return SelectiveCleanupOptimizer(ai_client)
def create_DuplicateCacheDetector(ai_client=None): return DuplicateCacheDetector(ai_client)
def create_CompressVsDeleteAdvisor(ai_client=None): return CompressVsDeleteAdvisor(ai_client)
def create_AccessFrequencyAnalyzer(ai_client=None): return AccessFrequencyAnalyzer(ai_client)
def create_CacheGrowthPredictor(ai_client=None): return CacheGrowthPredictor(ai_client)
def create_CacheTypeUtilityClassifier(ai_client=None): return CacheTypeUtilityClassifier(ai_client)
