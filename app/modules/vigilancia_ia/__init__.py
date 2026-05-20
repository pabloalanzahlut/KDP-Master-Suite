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

from app.modules.vigilancia_ia.report_generator import (
    ReportGenerator,
    DailyReport,
    ReportConfig,
)

from app.modules.vigilancia_ia.task_planner import (
    TaskPlanner,
    TaskPriority,
    TaskStatus,
    Task,
    SchedulePlan,
)

from app.modules.vigilancia_ia.log_sentiment_analyzer import (
    LogSentimentAnalyzer,
    SentimentLevel,
    SentimentAnalysis,
    LogSentimentConfig,
)

from app.modules.vigilancia_ia.energy_optimizer import (
    EnergyOptimizer,
    PowerMode,
    EnergyRecommendation,
)

from app.modules.vigilancia_ia.hardware_failure_predictor import (
    HardwareFailurePredictor,
    FailureRisk,
    HardwarePrediction,
    PredictorConfig,
)

from app.modules.vigilancia_ia.auto_config_assistant import (
    AutoConfigAssistant,
    ProxyConfig,
    AutoConfigResult,
    AutoConfigConfig,
)

from app.modules.vigilancia_ia.intrusion_detector import (
    IntrusionDetector,
    SecurityEvent,
    ThreatLevel,
)

from app.modules.vigilancia_ia.policy_generator import (
    PolicyGenerator,
    FirewallRule,
    PolicySet,
    PolicyGeneratorConfig,
)

from app.modules.vigilancia_ia.data_cost_analyzer import (
    DataCostAnalyzer,
    DataUsageMetrics,
    DataCostEstimate,
    DataCostConfig,
)

from app.modules.vigilancia_ia.cache_optimizer import (
    CacheOptimizer,
    CacheRecommendation,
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
    # Report Generator
    'ReportGenerator',
    'DailyReport',
    'ReportConfig',
    # Task Planner
    'TaskPlanner',
    'TaskPriority',
    'TaskStatus',
    'Task',
    'SchedulePlan',
    # Log Sentiment Analyzer
    'LogSentimentAnalyzer',
    'SentimentLevel',
    'SentimentAnalysis',
    'LogSentimentConfig',
    # Energy Optimizer
    'EnergyOptimizer',
    'PowerMode',
    'EnergyRecommendation',
    # Hardware Failure Predictor
    'HardwareFailurePredictor',
    'FailureRisk',
    'HardwarePrediction',
    'PredictorConfig',
    # Auto Config Assistant
    'AutoConfigAssistant',
    'ProxyConfig',
    'AutoConfigResult',
    'AutoConfigConfig',
    # Intrusion Detector
    'IntrusionDetector',
    'SecurityEvent',
    'ThreatLevel',
    # Policy Generator
    'PolicyGenerator',
    'FirewallRule',
    'PolicySet',
    'PolicyGeneratorConfig',
    # Data Cost Analyzer
    'DataCostAnalyzer',
    'DataUsageMetrics',
    'DataCostEstimate',
    'DataCostConfig',
    # Cache Optimizer
    'CacheOptimizer',
    'CacheRecommendation',
]

__all_modules__ = [
    'ip_block_predictor',
    'schedule_optimizer',
    'pattern_analyzer',
    'proxy_recommender',
    'traffic_anomaly_detector',
    'network_diagnostic',
    'quality_classifier',
    'report_generator',
    'task_planner',
    'log_sentiment_analyzer',
    'energy_optimizer',
    'hardware_failure_predictor',
    'auto_config_assistant',
    'intrusion_detector',
    'policy_generator',
    'data_cost_analyzer',
    'cache_optimizer',
]

__total_modules__ = 17
__status__ = 'ready'