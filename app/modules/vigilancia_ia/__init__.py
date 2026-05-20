"""
KDP_MASTER - Vigilancia IA Package
=================================
Módulos de IA para análisis predictivo de vigilancia 24h.
Usa Ollama local para predicción y análisis.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

from app.modules.vigilancia_ia.ip_block_predictor import (
    IPBlockPredictor,
    PredictionConfidence,
    IPBlockPrediction,
    IPBlockPredictorConfig,
)

from app.modules.vigilancia_ia.schedule_optimizer import (
    ScheduleOptimizer,
    OptimizationConfidence,
    ScheduleRecommendation,
    ScheduleOptimizerConfig,
)

from app.modules.vigilancia_ia.pattern_analyzer import (
    PatternAnalyzer,
    PatternConfidence,
    PatternAnalysisResult,
    PatternAnalyzerConfig,
)

from app.modules.vigilancia_ia.proxy_recommender import (
    ProxyRecommender,
    ProxyRecommendationConfidence,
    ProxyRecommendation,
    ProxyRecommenderConfig,
)

from app.modules.vigilancia_ia.traffic_anomaly_detector import (
    TrafficAnomalyDetector,
    AnomalyConfidence,
    TrafficAnomalyAlert,
    TrafficAnomalyConfig,
)

from app.modules.vigilancia_ia.network_diagnostic import (
    NetworkDiagnostic,
    DiagnosticSeverity,
    NetworkDiagnosticResult,
    NetworkDiagnosticConfig,
)

from app.modules.vigilancia_ia.quality_classifier import (
    QualityClassifier,
    QualityGrade,
    QualityClassificationResult,
    QualityClassifierConfig,
)


__version__ = '1.0.0'
__all__ = [
    # IP Block Predictor
    'IPBlockPredictor',
    'PredictionConfidence',
    'IPBlockPrediction',
    'IPBlockPredictorConfig',
    # Schedule Optimizer
    'ScheduleOptimizer',
    'OptimizationConfidence',
    'ScheduleRecommendation',
    'ScheduleOptimizerConfig',
    # Pattern Analyzer
    'PatternAnalyzer',
    'PatternConfidence',
    'PatternAnalysisResult',
    'PatternAnalyzerConfig',
    # Proxy Recommender
    'ProxyRecommender',
    'ProxyRecommendationConfidence',
    'ProxyRecommendation',
    'ProxyRecommenderConfig',
    # Traffic Anomaly Detector
    'TrafficAnomalyDetector',
    'AnomalyConfidence',
    'TrafficAnomalyAlert',
    'TrafficAnomalyConfig',
    # Network Diagnostic
    'NetworkDiagnostic',
    'DiagnosticSeverity',
    'NetworkDiagnosticResult',
    'NetworkDiagnosticConfig',
    # Quality Classifier
    'QualityClassifier',
    'QualityGrade',
    'QualityClassificationResult',
    'QualityClassifierConfig',
]

__all_modules__ = [
    'ip_block_predictor',
    'schedule_optimizer',
    'pattern_analyzer',
    'proxy_recommender',
    'traffic_anomaly_detector',
    'network_diagnostic',
    'quality_classifier',
]

__total_modules__ = 7
__status__ = 'ready'