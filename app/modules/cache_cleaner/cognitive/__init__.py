"""
Cognitive Cache Cleaners - Módulos con IA
==========================================
30 módulos de limpieza cognitiva (predicción/optimización con Ollama).
Incluye fallback regex cuando Ollama no disponible.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

from .space_predictor import SpacePredictor
from .extra_cognitive import (
    RelevanceAnalyzer,
    DbOptimizerAdvisor,
    TempClassifier,
    PerformanceImpactPredictor,
    CorruptCacheDetector,
    CleanupFrequencyAdvisor,
    CacheUsagePatternAnalyzer,
    RetentionOptimizer,
    MemoryLeakDetector,
    CleanupNeedPredictor,
    CleanupPriorityClassifier,
    SpacePerformanceOptimizer,
    StaleCacheDetector,
    PreserveRecommender,
    CleanupCostBenefitAnalyzer,
    PerformanceDegradationPredictor,
    CleanupTypeClassifier,
    CleanupSequenceOptimizer,
    CacheDependencyDetector,
    PreCleanupBackupAdvisor,
    CacheValueAnalyzer,
    RebuildTimePredictor,
    DeletionRiskClassifier,
    SelectiveCleanupOptimizer,
    DuplicateCacheDetector,
    CompressVsDeleteAdvisor,
    AccessFrequencyAnalyzer,
    CacheGrowthPredictor,
    CacheTypeUtilityClassifier,
)

__version__ = '1.0.0'

__all__ = [
    'SpacePredictor',
    'RelevanceAnalyzer',
    'DbOptimizerAdvisor',
    'TempClassifier',
    'PerformanceImpactPredictor',
    'CorruptCacheDetector',
    'CleanupFrequencyAdvisor',
    'CacheUsagePatternAnalyzer',
    'RetentionOptimizer',
    'MemoryLeakDetector',
    'CleanupNeedPredictor',
    'CleanupPriorityClassifier',
    'SpacePerformanceOptimizer',
    'StaleCacheDetector',
    'PreserveRecommender',
    'CleanupCostBenefitAnalyzer',
    'PerformanceDegradationPredictor',
    'CleanupTypeClassifier',
    'CleanupSequenceOptimizer',
    'CacheDependencyDetector',
    'PreCleanupBackupAdvisor',
    'CacheValueAnalyzer',
    'RebuildTimePredictor',
    'DeletionRiskClassifier',
    'SelectiveCleanupOptimizer',
    'DuplicateCacheDetector',
    'CompressVsDeleteAdvisor',
    'AccessFrequencyAnalyzer',
    'CacheGrowthPredictor',
    'CacheTypeUtilityClassifier',
]
