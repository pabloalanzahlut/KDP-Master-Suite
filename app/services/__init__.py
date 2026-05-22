"""
KDP Master - Services Layer
=============================
Capa de servicios que orquesta todos los módulos del sistema.
Sigue el principio ADD_ONLY: no modifica servicios existentes,
solo agrega nuevas capacidades.

Exporta:
  - DataEngine (módulos 1-20 SIN IA)
  - SemanticEngine (módulos 21-40 CON IA)
  - DataPersistence (módulos 41-60 SIN IA)
  - WorkflowOrchestrator (módulos 61-80 SIN IA)
  - AIWorkflow (módulos 81-100 CON IA)
  - EnterpriseGovernance (módulos 81-100 SIN IA)
  - AIGovernance (módulos 101-120 CON IA)
  - EliteCorporateHub (10 funcionalidades Elite)
  - BusinessLogic (orquestador transversal)
"""

from app.services.data_engine import DataEngine, create_data_engine, TextNormalizer, TimestampValidator, \
    HashDeduplicator, RegexSpeakerTagger, ComplianceScanner, PIIRedactor, MetadataExtractor, \
    DeltaVersioner, RuleChunker, CrossRefIndexer, PipelineExecutor, TaxonomyAssigner, ReadabilityCalc, \
    HeaderGenerator, CitationFormatter, StateMachineCtrl, DependencyResolver, BatchQueueMgr, \
    ResourceThrottler, RetryFramework

from app.services.semantic_engine import SemanticEngine, create_semantic_engine, OllamaClient, \
    LLMCleaner, PunctuationRestorer, TopicSegmenter, ZeroShotExtractor, MultiSummarizer, \
    SentimentAnalyzer, EntityMapper, JargonExpander, StyleNormalizer, Clusterizer, QAGenerator, \
    TaskExtractor, AgendaBuilder, ContradictionDetector, FactVerifier, EmbeddingTagger, \
    MaturityScorer, ContextExpander, EssenceCondenser, LocalAligner

from app.services.data_persistence import DataPersistence, create_data_persistence, IntegrityChecksum, \
    SchemaEnforcer, AuditLogger, DataRBAC, RetentionMgr, EncryptionAtRest, ExportTokenGen, \
    PerfTelemetry, HistBenchmark, VolumeAnalyzer, AnomalyRuleDet, ResourceCalc, MemOptimizer, \
    IncBackupSched, SyncResolver, RateLimitAdapter, OfflineFallback, SchemaMigrator, FieldMapper, \
    SandboxExecutor

from app.services.workflow_orchestrator import WorkflowOrchestrator, create_workflow_orchestrator, \
    BizLogicVersioner, AutoTestSuite, StressSim, LineageTracker, ProvenanceEnricher, ComplianceReport, \
    PolicyException, DynamicRouter, PriorityQueue, SLAMonitor, PostCleaner, FTS5Optimizer, CacheWarmup, \
    MemPoolMgr, GarbageCollector, LogAggregator, HealthExec, EncodingValidator, TextCompressor, \
    PromptTemplateMgr

from app.services.ai_workflow import AIWorkflow, create_ai_workflow, ContextSplitter, \
    HallucinationFilter, HybridValidator, DynamicRewriter, KGNodeGen, HierarchyBuilder, \
    MetaEnricherLLM, SemanticDedup, ExecSummaryGen, AudienceAdapter

from app.services.enterprise_governance import EnterpriseGovernance, create_enterprise_governance, \
    ZeroTrustDataFlow, MultiTenantIsolator, AdvancedCompliance, CloudSyncReady, PredictiveCache, \
    SelfHealingPipe, FederatedPrep, DeepAudit, PolicyAsCode, DataWatermarker, ImmutableLog, \
    EntropyMonitor

from app.services.ai_governance import AIGovernance, create_ai_governance, AutoCorrectAI, \
    PromptShieldAI, ThresholdAdapterAI, RankerAI, AnonymizerAI, LinkGenAI, TriggerAI, \
    FineTunePrepAI, ZeroTrustAI, TenantAI, ComplianceAI, SyncAI, CacheAI, HealingAI, \
    FedLearnAI, DeepAuditAI, PolicyAI, WatermarkAI, LogAI, EntropyAI

from app.services.elite_corporate_features import EliteCorporateHub, create_elite_corporate_hub, \
    FilterMetricsDashboard, CooldownLogger, PerformanceAlert, FilterConfigIO, ChannelFilterOverrides, \
    AsyncBatchQueue, AutoKeywordTuner, FilterDecisionHistory, CompoundFilterEngine, FilterConfigManager

from app.services.business_logic import BusinessLogic, create_business_logic, BusinessRule

__all__ = [
    # DataEngine (SIN IA - módulos 1-20)
    'DataEngine', 'create_data_engine',
    'TextNormalizer', 'TimestampValidator', 'HashDeduplicator', 'RegexSpeakerTagger',
    'ComplianceScanner', 'PIIRedactor', 'MetadataExtractor', 'DeltaVersioner',
    'RuleChunker', 'CrossRefIndexer', 'PipelineExecutor', 'TaxonomyAssigner',
    'ReadabilityCalc', 'HeaderGenerator', 'CitationFormatter', 'StateMachineCtrl',
    'DependencyResolver', 'BatchQueueMgr', 'ResourceThrottler', 'RetryFramework',

    # SemanticEngine (CON IA - módulos 21-40)
    'SemanticEngine', 'create_semantic_engine', 'OllamaClient',
    'LLMCleaner', 'PunctuationRestorer', 'TopicSegmenter', 'ZeroShotExtractor',
    'MultiSummarizer', 'SentimentAnalyzer', 'EntityMapper', 'JargonExpander',
    'StyleNormalizer', 'Clusterizer', 'QAGenerator', 'TaskExtractor',
    'AgendaBuilder', 'ContradictionDetector', 'FactVerifier', 'EmbeddingTagger',
    'MaturityScorer', 'ContextExpander', 'EssenceCondenser', 'LocalAligner',

    # DataPersistence (SIN IA - módulos 41-60)
    'DataPersistence', 'create_data_persistence',
    'IntegrityChecksum', 'SchemaEnforcer', 'AuditLogger', 'DataRBAC',
    'RetentionMgr', 'EncryptionAtRest', 'ExportTokenGen', 'PerfTelemetry',
    'HistBenchmark', 'VolumeAnalyzer', 'AnomalyRuleDet', 'ResourceCalc',
    'MemOptimizer', 'IncBackupSched', 'SyncResolver', 'RateLimitAdapter',
    'OfflineFallback', 'SchemaMigrator', 'FieldMapper', 'SandboxExecutor',

    # WorkflowOrchestrator (SIN IA - módulos 61-80)
    'WorkflowOrchestrator', 'create_workflow_orchestrator',
    'BizLogicVersioner', 'AutoTestSuite', 'StressSim', 'LineageTracker',
    'ProvenanceEnricher', 'ComplianceReport', 'PolicyException', 'DynamicRouter',
    'PriorityQueue', 'SLAMonitor', 'PostCleaner', 'FTS5Optimizer', 'CacheWarmup',
    'MemPoolMgr', 'GarbageCollector', 'LogAggregator', 'HealthExec',
    'EncodingValidator', 'TextCompressor', 'PromptTemplateMgr',

    # AIWorkflow (CON IA - módulos 81-100)
    'AIWorkflow', 'create_ai_workflow',
    'ContextSplitter', 'HallucinationFilter', 'HybridValidator', 'DynamicRewriter',
    'KGNodeGen', 'HierarchyBuilder', 'MetaEnricherLLM', 'SemanticDedup',
    'ExecSummaryGen', 'AudienceAdapter',

    # EnterpriseGovernance (SIN IA - módulos 81-100)
    'EnterpriseGovernance', 'create_enterprise_governance',
    'ZeroTrustDataFlow', 'MultiTenantIsolator', 'AdvancedCompliance', 'CloudSyncReady',
    'PredictiveCache', 'SelfHealingPipe', 'FederatedPrep', 'DeepAudit',
    'PolicyAsCode', 'DataWatermarker', 'ImmutableLog', 'EntropyMonitor',

    # AIGovernance (CON IA - módulos 101-120)
    'AIGovernance', 'create_ai_governance',
    'AutoCorrectAI', 'PromptShieldAI', 'ThresholdAdapterAI', 'RankerAI',
    'AnonymizerAI', 'LinkGenAI', 'TriggerAI', 'FineTunePrepAI',
    'ZeroTrustAI', 'TenantAI', 'ComplianceAI', 'SyncAI', 'CacheAI',
    'HealingAI', 'FedLearnAI', 'DeepAuditAI', 'PolicyAI', 'WatermarkAI',
    'LogAI', 'EntropyAI',

    # Elite Corporate Features
    'EliteCorporateHub', 'create_elite_corporate_hub',
    'FilterMetricsDashboard', 'CooldownLogger', 'PerformanceAlert', 'FilterConfigIO',
    'ChannelFilterOverrides', 'AsyncBatchQueue', 'AutoKeywordTuner',
    'FilterDecisionHistory', 'CompoundFilterEngine', 'FilterConfigManager',

    # BusinessLogic
    'BusinessLogic', 'create_business_logic', 'BusinessRule',
]
