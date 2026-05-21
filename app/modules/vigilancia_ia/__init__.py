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

from app.modules.vigilancia_ia.maintenance_planner import (
    MaintenancePlanner,
    MaintenanceType,
    MaintenancePriority,
    MaintenanceTask,
    MaintenanceSchedule,
)

from app.modules.vigilancia_ia.bottleneck_detector import (
    BottleneckDetector,
    BottleneckType,
    Severity,
    BottleneckResult,
    BottleneckConfig,
)

from app.modules.vigilancia_ia.session_recovery import (
    SessionRecovery,
    FailureType,
    RecoveryAction,
    SessionState,
    RecoveryStep,
    RecoveryPlan,
    SessionRecoveryConfig,
)

from app.modules.vigilancia_ia.smart_alert_generator import (
    SmartAlertGenerator,
    AlertSeverity,
    AlertChannel,
    Alert,
    AlertThresholds,
    SmartAlertConfig,
)

from app.modules.vigilancia_ia.download_efficiency_analyzer import (
    DownloadEfficiencyAnalyzer,
    DownloadMetrics,
    EfficiencyScore,
    EfficiencyConfig,
)

from app.modules.vigilancia_ia.route_optimizer import (
    RouteOptimizer,
    RouteMetrics,
    RouteRecommendation,
    RouteOptimizerConfig,
)

from app.modules.vigilancia_ia.update_planner import (
    UpdatePlanner,
    UpdatePriority,
    Update,
    UpdateWindow,
    UpdatePlan,
    UpdatePlannerConfig,
)

from app.modules.vigilancia_ia.config_change_detector import (
    ConfigChangeDetector,
    ConfigSnapshot,
    ConfigChange,
    ChangeAlert,
)

from app.modules.vigilancia_ia.security_assistant import (
    SecurityAssistant,
    SecurityLevel,
    SecurityFinding,
    SecurityReport,
    SecurityCheckConfig,
)

from app.modules.vigilancia_ia.manual_generator import (
    ManualGenerator,
    ManualSection,
    Manual,
    ManualGeneratorConfig,
)

from app.modules.vigilancia_ia.usage_trend_analyzer import (
    UsageTrendAnalyzer,
    BandwidthUsage,
    TrendPrediction,
    UsageReport,
    UsageTrendConfig,
)

from app.modules.vigilancia_ia.resource_optimizer import (
    ResourceOptimizer,
    ResourceAllocation,
    OptimizationRecommendation,
    ResourceOptimizerConfig,
)

from app.modules.vigilancia_ia.backup_planner import (
    BackupPlanner,
    BackupType,
    BackupStatus,
    BackupTask,
    BackupSchedule,
    BackupPlannerConfig,
)

from app.modules.vigilancia_ia.logic_error_detector import (
    LogicErrorDetector,
    ErrorSeverity,
    LogicError,
    LogicErrorReport,
)

from app.modules.vigilancia_ia.memory_optimizer import (
    MemoryOptimizer,
    MemoryInfo,
    MemoryRecommendation,
    MemoryOptimizerConfig,
)

from app.modules.vigilancia_ia.diagnostic_script_generator import (
    DiagnosticScriptGenerator,
    DiagnosticScript,
    DiagnosticResult,
)

from app.modules.vigilancia_ia.compatibility_analyzer import (
    CompatibilityAnalyzer,
    CompatibilityLevel,
    CompatibilityIssue,
    CompatibilityReport,
    CompatibilityConfig,
)

from app.modules.vigilancia_ia.speed_optimizer import (
    SpeedOptimizer,
    SpeedParameter,
    SpeedOptimization,
    SpeedOptimizerConfig,
)

from app.modules.vigilancia_ia.deep_scan_planner import (
    DeepScanPlanner,
    ScanType,
    ScanTask,
    ScanSchedule,
    DeepScanConfig,
)

from app.modules.vigilancia_ia.data_inconsistency_detector import (
    DataInconsistencyDetector,
    InconsistencyType,
    InconsistencyAlert,
    DataConsistencyReport,
    DataInconsistencyConfig,
)

from app.modules.vigilancia_ia.migration_assistant import (
    MigrationAssistant,
    MigrationStatus,
    MigrationType,
    MigrationStep,
    MigrationPlan,
    MigrationResult,
    MigrationAssistantConfig,
)

from app.modules.vigilancia_ia.activity_summary_generator import (
    ActivitySummaryGenerator,
    ActivityEvent,
    ActivitySummary,
    ActivitySummaryConfig,
)

from app.modules.vigilancia_ia.vulnerability_analyzer import (
    VulnerabilityAnalyzer,
    VulnerabilityLevel,
    VulnerabilityCategory,
    VulnerabilityFinding,
    VulnerabilityReport,
    VulnerabilityAnalyzerConfig,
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
    # Maintenance Planner
    'MaintenancePlanner',
    'MaintenanceType',
    'MaintenancePriority',
    'MaintenanceTask',
    'MaintenanceSchedule',
    # Bottleneck Detector
    'BottleneckDetector',
    'BottleneckType',
    'Severity',
    'BottleneckResult',
    'BottleneckConfig',
    # Session Recovery
    'SessionRecovery',
    'FailureType',
    'RecoveryAction',
    'SessionState',
    'RecoveryStep',
    'RecoveryPlan',
    'SessionRecoveryConfig',
    # Smart Alert Generator
    'SmartAlertGenerator',
    'AlertSeverity',
    'AlertChannel',
    'Alert',
    'AlertThresholds',
    'SmartAlertConfig',
    # Download Efficiency Analyzer
    'DownloadEfficiencyAnalyzer',
    'DownloadMetrics',
    'EfficiencyScore',
    'EfficiencyConfig',
    # Route Optimizer
    'RouteOptimizer',
    'RouteMetrics',
    'RouteRecommendation',
    'RouteOptimizerConfig',
    # Update Planner
    'UpdatePlanner',
    'UpdatePriority',
    'Update',
    'UpdateWindow',
    'UpdatePlan',
    'UpdatePlannerConfig',
    # Config Change Detector
    'ConfigChangeDetector',
    'ConfigSnapshot',
    'ConfigChange',
    'ChangeAlert',
    # Security Assistant
    'SecurityAssistant',
    'SecurityLevel',
    'SecurityFinding',
    'SecurityReport',
    'SecurityCheckConfig',
    # Manual Generator
    'ManualGenerator',
    'ManualSection',
    'Manual',
    'ManualGeneratorConfig',
    # Usage Trend Analyzer
    'UsageTrendAnalyzer',
    'BandwidthUsage',
    'TrendPrediction',
    'UsageReport',
    'UsageTrendConfig',
    # Resource Optimizer
    'ResourceOptimizer',
    'ResourceAllocation',
    'OptimizationRecommendation',
    'ResourceOptimizerConfig',
    # Backup Planner
    'BackupPlanner',
    'BackupType',
    'BackupStatus',
    'BackupTask',
    'BackupSchedule',
    'BackupPlannerConfig',
    # Logic Error Detector
    'LogicErrorDetector',
    'ErrorSeverity',
    'LogicError',
    'LogicErrorReport',
    # Memory Optimizer
    'MemoryOptimizer',
    'MemoryInfo',
    'MemoryRecommendation',
    'MemoryOptimizerConfig',
    # Diagnostic Script Generator
    'DiagnosticScriptGenerator',
    'DiagnosticScript',
    'DiagnosticResult',
    # Compatibility Analyzer
    'CompatibilityAnalyzer',
    'CompatibilityLevel',
    'CompatibilityIssue',
    'CompatibilityReport',
    'CompatibilityConfig',
    # Speed Optimizer
    'SpeedOptimizer',
    'SpeedParameter',
    'SpeedOptimization',
    'SpeedOptimizerConfig',
    # Deep Scan Planner
    'DeepScanPlanner',
    'ScanType',
    'ScanTask',
    'ScanSchedule',
    'DeepScanConfig',
    # Data Inconsistency Detector
    'DataInconsistencyDetector',
    'InconsistencyType',
    'InconsistencyAlert',
    'DataConsistencyReport',
    'DataInconsistencyConfig',
    # Migration Assistant
    'MigrationAssistant',
    'MigrationStatus',
    'MigrationType',
    'MigrationStep',
    'MigrationPlan',
    'MigrationResult',
    'MigrationAssistantConfig',
    # Activity Summary Generator
    'ActivitySummaryGenerator',
    'ActivityEvent',
    'ActivitySummary',
    'ActivitySummaryConfig',
    # Vulnerability Analyzer
    'VulnerabilityAnalyzer',
    'VulnerabilityLevel',
    'VulnerabilityCategory',
    'VulnerabilityFinding',
    'VulnerabilityReport',
    'VulnerabilityAnalyzerConfig',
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
    'maintenance_planner',
    'bottleneck_detector',
    'session_recovery',
    'smart_alert_generator',
    'download_efficiency_analyzer',
    'route_optimizer',
    'update_planner',
    'config_change_detector',
    'security_assistant',
    'manual_generator',
    'usage_trend_analyzer',
    'resource_optimizer',
    'backup_planner',
    'logic_error_detector',
    'memory_optimizer',
    'diagnostic_script_generator',
    'compatibility_analyzer',
    'speed_optimizer',
    'deep_scan_planner',
    'data_inconsistency_detector',
    'migration_assistant',
    'activity_summary_generator',
    'vulnerability_analyzer',
]

__total_modules__ = 40
__status__ = 'ready'