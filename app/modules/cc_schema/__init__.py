"""
CC Schema Monitor - Paquete de Extracción de Subtítulos/CC
=========================================================
Conjunto de módulos para validación, fetcheo paralelo y auto-adaptación
de parsers de subtítulos de YouTube.

Módulos FASE 1 (Completados 1-5):
- cc_availability_validator: Validador de disponibilidad de CC
- parallel_subtitle_fetcher: Fetcher paralelo de múltiples formatos
- space_validator: Pre-verificador de espacio en disco
- content_deduplicator: Deduplicador por hash SHA-256

Módulos FASE 2 (Completados 6-10):
- quality_filter: Filtro de calidad de subtítulos
- integrity_validator: Validador de integridad post-extracción
- audit_ledger: Registro de auditoría inmutable
- rate_limiter: Limiter de requests con backoff exponencial

Módulos FASE 3 (Completados 11-15):
- cc_metadata_cache: Cache de metadatos CC (24h TTL)
- ocr_fallback: Fallback OCR de miniaturas
- log_compressor: Compresor LZ4 para logs
- structure_validator: Validador de estructura de párrafos
- language_detector: Detector de idioma automático

Módulos FASE 4 (Completados 16-20):
- noise_cleaner: Protocolo de limpieza de ruido
- retry_handler: Sistema de reintentos con backoff
- fts5_validator: Validador de compatibilidad FTS5
- manifest_generator: Generador de manifest de extracción
- atomic_persistence: Persistencia atómica de transcripción

Módulos FASE HARDENING (Completados 41-44):
- rate_limit_enforcer: Limitador de rate entre módulos
- circuit_breaker: Previene cascadas de errores
- health_checker: Monitor de salud de módulos
- config_validator: Validador de configs antes de ejecutar

Módulos FASE URL INTELLIGENCE - Lista 1 (Completados 1-10):
- syntax_validator: Validador de sintaxis RFC 3986
- video_id_extractor: Extrae IDs de video de diferentes formatos
- domain_whitelist: Valida dominios permitidos
- dns_resolver: Resuelve DNS con timeout configurable
- http_head_validator: HEAD request para verificar disponibilidad
- ssl_validator: Valida certificados SSL
- http_status_interpreter: Interpreta códigos HTTP
- redirect_chain: Sigue redirecciones hasta URL final
- user_agent_rotator: Rota User-Agents para evitar detección de bot
- connection_pool: Pool de conexiones HTTP reutilizables

Módulos FASE URL INTELLIGENCE - Lista 1 (Completados 11-20):
- rate_limit_detector: Detecta rate limiting 429
- proxy_config: Valida configuración de proxy
- response_time: Mide latencia de respuesta HTTP
- content_type_validator: Valida Content-Type de respuesta
- captcha_detector: Detecta CAPTCHA en páginas
- login_requirement: Detecta requisitos de autenticación
- age_restriction: Verifica restricción de edad
- region_restriction: Detecta bloqueos geográficos
- privacy_status: Verifica privacidad (público/privado)
- embed_restriction: Detecta restricciones de embed

Módulos FASE URL INTELLIGENCE - Lista 1 (Completados 21-30):
- duration_parser: Extrae duración del video
- file_size_estimator: Calcula tamaño estimado
- upload_date: Verifica fecha de publicación
- view_count: Obtiene contador de visualizaciones
- channel_existence: Verifica que el canal exista
- channel_status: Verifica si el canal está verificado
- subtitle_availability: Verifica disponibilidad de CC
- subtitle_language: Detecta idiomas de subtítulos
- format_availability: Verifica formatos disponibles
- quality_options: Detecta calidades disponibles

Módulos FASE URL INTELLIGENCE - Lista 1 (Completados 41-50):
- cookie_jar: Gestor de cookies de sesión
- request_queue: Gestor de cola de peticiones por prioridad
- retry_logic: Motor de reintentos con backoff exponencial
- timeout_config: Configurador de timeouts por tipo
- bandwidth_throttler: Limitador de ancho de banda
- cache_response: Motor de cache de respuestas
- verification_report: Generador de reportes de verificación
- batch_url_validator: Validador batch de URLs
- url_normalization: Normalizador de URLs a formato canónico
- url_blacklist_checker: Verificador de lista negra de URLs
- network_connectivity: Verificador de conectividad a internet
- meta_tags_analyzer: Analizador de meta tags SEO/Open Graph
- social_media_card: Validador de tarjetas sociales Open Graph/Twitter
- accessibility_language: Validador de accesibilidad y detector de idioma
- duplicate_url_detector: Detector de URLs duplicadas
- playlist_channel_parser: Parser de URLs de playlists y canales

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

from .cc_availability_validator import (
    CCAvailabilityValidator,
    CCCheckResult,
    CCFormat,
)

from .parallel_subtitle_fetcher import (
    ParallelSubtitleFetcher,
    SubtitleFormat,
    SubtitleDownloadResult,
    ParallelFetchConfig,
)

from .space_validator import (
    SpaceValidator,
    SpaceCheckResult,
)

from .content_deduplicator import (
    ContentDeduplicator,
    ContentHasher,
    DeduplicationResult,
)

from .quality_filter import (
    SubtitleQualityFilter,
    QualityLevel,
    QualityMetrics,
    QualityFilterResult,
)

from .integrity_validator import (
    PostExtractionValidator,
    IntegrityStatus,
    IntegrityIssue,
    IntegrityValidationResult,
)

from .audit_ledger import (
    ImmutableAuditLedger,
    ExtractionAuditEntry,
)

from .rate_limiter import (
    DomainRateLimiter,
    AdaptiveRateLimiter,
    DomainStats,
    RateLimitResult,
)

from .cc_metadata_cache import (
    CCMetadataCacheManager,
    CCMetadataCache,
)

from .ocr_fallback import (
    ThumbnailOCRExtractor,
    LightweightOCRExtractor,
    OCRFrameResult,
    OCRExtractionResult,
)

from .log_compressor import (
    LogCompressor,
    CompressionResult,
    LogFileInfo,
)

from .structure_validator import (
    ParagraphStructureValidator,
    ParagraphInfo,
    StructureValidationResult,
)

from .language_detector import (
    LanguageDetector,
    LanguageInfo,
    DetectionResult,
    MultiLanguageSegmenter,
)

from .noise_cleaner import (
    NoiseCleaner,
    NoiseType,
    CleaningResult,
)

from .retry_handler import (
    RetryHandler,
    RetryConfig,
    RetryResult,
    RetryStrategy,
)

from .fts5_validator import (
    FTS5Validator,
    FTS5ValidationResult,
)

from .manifest_generator import (
    ManifestGenerator,
    ExtractionMetadata,
)

from .atomic_persistence import (
    AtomicPersistenceManager,
    PersistedTranscription,
    TransactionState,
)

from .rate_limit_enforcer import (
    RateLimitEnforcer,
    RateLimitConfig,
    RateLimitMetrics,
    RateLimitRegistry,
    create_rate_limiter,
)

from .circuit_breaker import (
    CircuitBreaker,
    CircuitConfig,
    CircuitMetrics,
    CircuitState,
    CircuitOpenError,
    CircuitBreakerRegistry,
    create_circuit_breaker,
)

from .health_checker import (
    HealthChecker,
    HealthCheck,
    HealthStatus,
    SystemHealth,
    create_health_checker,
)

from .config_validator import (
    ConfigValidator,
    ValidationLevel,
    ValidationResult,
    create_config_validator,
)

from .syntax_validator import (
    URLSyntaxValidator,
    URLSyntaxStatus,
    SyntaxValidationResult,
    create_syntax_validator,
)

from .video_id_extractor import (
    VideoIDExtractor,
    Platform,
    VideoIDResult,
    create_video_id_extractor,
)

from .domain_whitelist import (
    DomainWhitelist,
    DomainStatus,
    DomainValidationResult,
    create_domain_whitelist,
)

from .dns_resolver import (
    DNSResolver,
    DNSStatus,
    DNSResult,
    create_dns_resolver,
)

from .http_head_validator import (
    HTTPHeadValidator,
    HTTPValidationStatus,
    HTTPHeadResult,
    create_http_head_validator,
)

from .ssl_validator import (
    SSLValidator,
    SSLStatus,
    SSLValidationResult,
    create_ssl_validator,
)

from .http_status_interpreter import (
    HTTPStatusInterpreter,
    HTTPStatusCategory,
    RecommendedAction,
    HTTPStatusInterpretation,
    create_http_status_interpreter,
)

from .redirect_chain import (
    RedirectChain,
    RedirectType,
    RedirectHop,
    RedirectChainResult,
    create_redirect_chain,
)

from .user_agent_rotator import (
    UserAgentRotator,
    UserAgentInfo,
    create_user_agent_rotator,
)

from .connection_pool import (
    ConnectionPool,
    PoolStats,
    ConnectionPoolRegistry,
    create_connection_pool,
)

from .rate_limit_detector import (
    RateLimitDetector,
    RateLimitInfo,
    create_rate_limit_detector,
)

from .proxy_config import (
    ProxyConfigValidator,
    ProxyConfig,
    ProxyStatus,
    ProxyValidationResult,
    create_proxy_config_validator,
)

from .response_time import (
    ResponseTimeMeasurer,
    ResponseSpeed,
    ResponseTimeResult,
    create_response_time_measurer,
)

from .content_type_validator import (
    ContentTypeValidator,
    ContentTypeStatus,
    ContentTypeResult,
    create_content_type_validator,
)

from .captcha_detector import (
    CaptchaDetector,
    CaptchaStatus,
    CaptchaResult,
    create_captcha_detector,
)

from .login_requirement import (
    LoginRequirementDetector,
    LoginStatus,
    LoginResult,
    create_login_requirement_detector,
)

from .age_restriction import (
    AgeRestrictionChecker,
    AgeRestrictionStatus,
    AgeRestrictionResult,
    create_age_restriction_checker,
)

from .region_restriction import (
    RegionRestrictionValidator,
    RegionRestrictionStatus,
    RegionRestrictionResult,
    create_region_restriction_validator,
)

from .privacy_status import (
    PrivacyStatusChecker,
    PrivacyStatus,
    PrivacyResult,
    create_privacy_status_checker,
)

from .embed_restriction import (
    EmbedRestrictionDetector,
    EmbedStatus,
    EmbedRestrictionResult,
    create_embed_restriction_detector,
)

from .duration_parser import (
    VideoDurationParser,
    DurationResult,
    create_video_duration_parser,
)

from .file_size_estimator import (
    FileSizeEstimator,
    FileSizeEstimate,
    create_file_size_estimator,
)

from .upload_date import (
    UploadDateValidator,
    RecencyStatus,
    UploadDateResult,
    create_upload_date_validator,
)

from .view_count import (
    ViewCountVerifier,
    ViewCountResult,
    create_view_count_verifier,
)

from .channel_existence import (
    ChannelExistenceValidator,
    ChannelStatus,
    ChannelExistenceResult,
    create_channel_existence_validator,
)

from .channel_status import (
    ChannelStatusChecker,
    VerificationStatus,
    ChannelStatusResult,
    create_channel_status_checker,
)

from .subtitle_availability import (
    SubtitleAvailabilityChecker,
    SubtitleAvailabilityStatus,
    SubtitleAvailabilityResult,
    create_subtitle_availability_checker,
)

from .subtitle_language import (
    SubtitleLanguageDetector,
    SubtitleLanguageResult,
    create_subtitle_language_detector,
)

from .format_availability import (
    FormatAvailabilityChecker,
    FormatType,
    FormatAvailabilityResult,
    create_format_availability_checker,
)

from .quality_options import (
    QualityOptionsDetector,
    QualityOptionsResult,
    create_quality_options_detector,
)

from .cookie_jar import (
    CookieJarManager,
    CookieData,
    create_cookie_jar_manager,
)

from .request_queue import (
    RequestPriority,
    RequestStatus,
    QueuedRequest,
    RequestQueueManager,
    create_request_queue_manager,
)

from .retry_logic import (
    RetryStrategy,
    RetryResult,
    RetryLogicEngine,
    create_retry_logic_engine,
)

from .timeout_config import (
    TimeoutConfig,
    TimeoutProfile,
    TimeoutResult,
    create_timeout_config,
)

from .bandwidth_throttler import (
    BandwidthThrottler,
    ThrottleRate,
    BandwidthResult,
    create_bandwidth_throttler,
)

from .cache_response import (
    ResponseCache,
    CacheEntry,
    CachePolicy,
    CacheResult,
    create_response_cache,
)

from .verification_report import (
    VerificationReport,
    VerificationStatus,
    VerificationResult,
    create_verification_report,
)

from .batch_url_validator import (
    BatchURLValidator,
    ValidationSeverity,
    ValidationIssue,
    BatchValidationResult,
    create_batch_url_validator,
)

from .url_normalization import (
    URLNormalizationEngine,
    NormalizationResult,
    create_url_normalization_engine,
)

from .url_blacklist_checker import (
    URLBlacklistChecker,
    BlacklistCheckResult,
    create_url_blacklist_checker,
)

from .network_connectivity import (
    NetworkConnectivityChecker,
    NetworkStatus,
    ConnectivityResult,
    create_network_connectivity_checker,
)

from .session_persistence import (
    SessionPersistenceManager,
    SessionState,
    DownloadPointer,
    SessionCheckpoint,
    create_session_persistence,
)

from .network_throttler import (
    NetworkThrottler,
    GlobalThrottler,
    TokenBucket,
    ThrottleConfig,
    ThrottleMode,
    ThrottleStats,
    create_throttler,
    get_global_throttler,
)

from .cpu_affinity import (
    CPUAffinitySetter,
    ThreadPoolLimiter,
    CPUAffinityConfig,
    CPUAffinityMode,
    create_cpu_affinity,
    get_thread_limiter,
)

from .industrial_retry import (
    IndustrialRetryProtocol,
    RetryContext,
    RetryConfig,
    RetryStrategy,
    RetryResult,
    RetryAttempt,
    ErrorType,
    create_retry_protocol,
    create_aggressive_retry,
    create_conservative_retry,
)

from .checksum_validator import (
    ChecksumManifestValidator,
    ValidationStatus,
    FileChecksum,
    ManifestEntry,
    ManifestResult,
    create_checksum_validator,
)

from .priority_engine import (
    DynamicPriorityEngine,
    Priority,
    ItemStatus,
    QueueItem,
    PriorityResult,
    create_priority_engine,
)

from .storage_allocator import (
    StoragePreallocator,
    AllocationStatus,
    StorageEstimate,
    AllocationResult,
    create_storage_preallocator,
)

from .hook_executor import (
    PostBatchHookExecutor,
    HookType,
    HookStatus,
    HookConfig,
    HookResult,
    create_hook_executor,
    create_shutdown_hook,
    create_nas_hook,
    create_cleanup_hook,
    create_webhook_hook,
)

from .transaction_auditor import (
    BatchTransactionAuditor,
    TransactionStatus,
    TransactionRecord,
    create_transaction_auditor,
)

from .clock_synchronizer import (
    SessionClockSynchronizer,
    MetricType,
    TimeSegment,
    EfficiencyMetrics,
    create_clock_synchronizer,
)


def create_validator():
    return CCAvailabilityValidator()

def create_fetcher(config=None):
    return ParallelSubtitleFetcher(config=config)

def create_space_validator():
    return SpaceValidator()

def create_deduplicator(db_path=None):
    return ContentDeduplicator(db_path=db_path)

def create_filter(strict=False):
    return SubtitleQualityFilter(strict_mode=strict)

def create_integrity_validator(strict=False):
    return PostExtractionValidator(strict_mode=strict)

def create_ledger(db_path=None):
    return ImmutableAuditLedger(db_path=db_path)

def create_limiter(adaptive=False):
    if adaptive:
        return AdaptiveRateLimiter()
    return DomainRateLimiter()

def create_cache_manager(db_path=None, ttl=86400):
    return CCMetadataCacheManager(db_path=db_path, ttl_seconds=ttl)

def create_ocr_extractor(min_confidence=0.70):
    return ThumbnailOCRExtractor(min_confidence=min_confidence)

def create_compressor(compression_level=3):
    return LogCompressor(compression_level=compression_level)

def create_structure_validator(strict=False):
    return ParagraphStructureValidator(strict_mode=strict)

def create_detector():
    return LanguageDetector()

def create_cleaner(aggressive=False):
    return NoiseCleaner(aggressive=aggressive)

def create_retry_handler(config=None):
    return RetryHandler(config=config)

def create_fts5_validator():
    return FTS5Validator()

def create_manifest_generator(output_dir=None):
    return ManifestGenerator(output_dir=output_dir)

def create_persistence_manager(db_path=None):
    return AtomicPersistenceManager(db_path=db_path)

def create_session_persistence(db_path=None):
    return SessionPersistenceManager(db_path=db_path)

def create_throttler(config=None):
    return NetworkThrottler(config=config)

def get_global_throttler(config=None):
    return GlobalThrottler(config=config)

def create_cpu_affinity(config=None):
    return CPUAffinitySetter(config=config)

def get_thread_limiter(max_workers=4):
    return ThreadPoolLimiter(max_workers=max_workers)

def create_retry_protocol(config=None):
    return IndustrialRetryProtocol(config=config)

def create_aggressive_retry_protocol():
    config = RetryConfig(
        max_retries=10,
        base_delay_ms=2000,
        max_delay_ms=120000,
        strategy=RetryStrategy.EXPONENTIAL,
        exponential_base=2.0,
        jitter=0.2
    )
    return IndustrialRetryProtocol(config=config)

def create_conservative_retry_protocol():
    config = RetryConfig(
        max_retries=3,
        base_delay_ms=500,
        max_delay_ms=15000,
        strategy=RetryStrategy.LINEAR,
        jitter=0.05
    )
    return IndustrialRetryProtocol(config=config)

def create_checksum_validator(manifest_dir=None):
    return ChecksumManifestValidator(manifest_dir=manifest_dir)

def create_priority_engine():
    return DynamicPriorityEngine()

def create_storage_preallocator(safety_margin=0.20):
    return StoragePreallocator(safety_margin=safety_margin)

def create_hook_executor():
    return PostBatchHookExecutor()

def create_shutdown_hook(delay_seconds=0):
    return HookConfig(hook_type=HookType.SHUTDOWN, params={"delay_seconds": delay_seconds})

def create_nas_hook(source_dir="", dest_dir=""):
    return HookConfig(hook_type=HookType.MOVE_TO_NAS, params={"source_dir": source_dir, "dest_dir": dest_dir})

def create_cleanup_hook(target_dir="", patterns=None):
    return HookConfig(hook_type=HookType.CLEANUP, params={"target_dir": target_dir, "patterns": patterns or [".tmp", ".log"]})

def create_webhook_hook(url="", payload=None):
    return HookConfig(hook_type=HookType.WEBHOOK, params={"url": url, "payload": payload or {}})

def create_transaction_auditor(db_path=None):
    return BatchTransactionAuditor(db_path=db_path)

def create_clock_synchronizer():
    return SessionClockSynchronizer()

def create_cookie_jar_manager():
    from .cookie_jar import CookieJarManager
    return CookieJarManager()

def create_request_queue_manager():
    from .request_queue import RequestQueueManager
    return RequestQueueManager()

def create_retry_logic_engine():
    from .retry_logic import RetryLogicEngine
    return RetryLogicEngine()

def create_timeout_config():
    from .timeout_config import TimeoutConfig
    return TimeoutConfig()

def create_bandwidth_throttler():
    from .bandwidth_throttler import BandwidthThrottler
    return BandwidthThrottler()

def create_response_cache():
    from .cache_response import ResponseCache
    return ResponseCache()

def create_verification_report():
    from .verification_report import VerificationReport
    return VerificationReport()

def create_batch_url_validator():
    from .batch_url_validator import BatchURLValidator
    return BatchURLValidator()

def create_url_normalization_engine():
    from .url_normalization import URLNormalizationEngine
    return URLNormalizationEngine()

def create_url_blacklist_checker():
    from .url_blacklist_checker import URLBlacklistChecker
    return URLBlacklistChecker()

def create_network_connectivity_checker():
    from .network_connectivity import NetworkConnectivityChecker
    return NetworkConnectivityChecker()

def create_meta_tags_analyzer(strict_mode: bool = False, validate_schema: bool = True):
    return MetaTagsAnalyzer(strict_mode=strict_mode, validate_schema=validate_schema)

def create_social_card_validator(platform: Platform = None, strict_mode: bool = False):
    from .social_media_card import Platform as SocialPlatform
    from .social_media_card import SocialMediaCardValidator
    return SocialMediaCardValidator(platform=platform or SocialPlatform.GENERIC, strict_mode=strict_mode)

def create_a11y_checker(wcag_level: str = "AA", languages_preferred: list = None):
    return AccessibilityLanguageChecker(wcag_level=wcag_level, languages_preferred=languages_preferred)

def create_duplicate_detector(scope = None, threshold: float = 0.95):
    from .duplicate_url_detector import DuplicateCheckScope
    return DuplicateURLDetector(check_scope=scope or DuplicateCheckScope.CURRENT_QUEUE, similarity_threshold=threshold)

def create_playlist_parser(strict: bool = True, extract_all: bool = False):
    return PlaylistChannelParser(strict_validation=strict, extract_all_videos=extract_all)


__all__ = [
    'CCAvailabilityValidator',
    'CCCheckResult',
    'CCFormat',
    'ParallelSubtitleFetcher',
    'SubtitleFormat',
    'SubtitleDownloadResult',
    'ParallelFetchConfig',
    'SpaceValidator',
    'SpaceCheckResult',
    'ContentDeduplicator',
    'ContentHasher',
    'DeduplicationResult',
    'SubtitleQualityFilter',
    'QualityLevel',
    'QualityMetrics',
    'QualityFilterResult',
    'PostExtractionValidator',
    'IntegrityStatus',
    'IntegrityIssue',
    'IntegrityValidationResult',
    'ImmutableAuditLedger',
    'ExtractionAuditEntry',
    'DomainRateLimiter',
    'AdaptiveRateLimiter',
    'DomainStats',
    'RateLimitResult',
    'CCMetadataCacheManager',
    'CCMetadataCache',
    'ThumbnailOCRExtractor',
    'LightweightOCRExtractor',
    'OCRFrameResult',
    'OCRExtractionResult',
    'LogCompressor',
    'CompressionResult',
    'LogFileInfo',
    'ParagraphStructureValidator',
    'ParagraphInfo',
    'StructureValidationResult',
    'LanguageDetector',
    'LanguageInfo',
    'DetectionResult',
    'MultiLanguageSegmenter',
    'NoiseCleaner',
    'NoiseType',
    'CleaningResult',
    'RetryHandler',
    'RetryConfig',
    'RetryResult',
    'RetryStrategy',
    'FTS5Validator',
    'FTS5ValidationResult',
    'ManifestGenerator',
    'ExtractionMetadata',
    'AtomicPersistenceManager',
    'PersistedTranscription',
    'TransactionState',
    'URLSyntaxValidator',
    'URLSyntaxStatus',
    'SyntaxValidationResult',
    'VideoIDExtractor',
    'Platform',
    'VideoIDResult',
    'DomainWhitelist',
    'DomainStatus',
    'DomainValidationResult',
    'DNSResolver',
    'DNSStatus',
    'DNSResult',
    'HTTPHeadValidator',
    'HTTPValidationStatus',
    'HTTPHeadResult',
    'SSLValidator',
    'SSLStatus',
    'SSLValidationResult',
    'HTTPStatusInterpreter',
    'HTTPStatusCategory',
    'RecommendedAction',
    'HTTPStatusInterpretation',
    'RedirectChain',
    'RedirectType',
    'RedirectHop',
    'RedirectChainResult',
    'UserAgentRotator',
    'UserAgentInfo',
    'ConnectionPool',
    'PoolStats',
    'ConnectionPoolRegistry',
    'RateLimitDetector',
    'RateLimitInfo',
    'ProxyConfigValidator',
    'ProxyConfig',
    'ProxyStatus',
    'ProxyValidationResult',
    'ResponseTimeMeasurer',
    'ResponseSpeed',
    'ResponseTimeResult',
    'ContentTypeValidator',
    'ContentTypeStatus',
    'ContentTypeResult',
    'CaptchaDetector',
    'CaptchaStatus',
    'CaptchaResult',
    'LoginRequirementDetector',
    'LoginStatus',
    'LoginResult',
    'AgeRestrictionChecker',
    'AgeRestrictionStatus',
    'AgeRestrictionResult',
    'RegionRestrictionValidator',
    'RegionRestrictionStatus',
    'RegionRestrictionResult',
    'PrivacyStatusChecker',
    'PrivacyStatus',
    'PrivacyResult',
    'EmbedRestrictionDetector',
    'EmbedStatus',
    'EmbedRestrictionResult',
    'VideoDurationParser',
    'DurationResult',
    'FileSizeEstimator',
    'FileSizeEstimate',
    'UploadDateValidator',
    'RecencyStatus',
    'UploadDateResult',
    'ViewCountVerifier',
    'ViewCountResult',
    'ChannelExistenceValidator',
    'ChannelStatus',
    'ChannelExistenceResult',
    'ChannelStatusChecker',
    'VerificationStatus',
    'ChannelStatusResult',
    'SubtitleAvailabilityChecker',
    'SubtitleAvailabilityStatus',
    'SubtitleAvailabilityResult',
    'SubtitleLanguageDetector',
    'SubtitleLanguageResult',
    'FormatAvailabilityChecker',
    'FormatType',
    'FormatAvailabilityResult',
    'QualityOptionsDetector',
    'QualityOptionsResult',
    'create_validator',
    'create_fetcher',
    'create_space_validator',
    'create_deduplicator',
    'create_filter',
    'create_integrity_validator',
    'create_ledger',
    'create_limiter',
    'create_cache_manager',
    'create_ocr_extractor',
    'create_compressor',
    'create_structure_validator',
    'create_detector',
    'create_cleaner',
    'create_retry_handler',
    'create_fts5_validator',
    'create_manifest_generator',
    'create_persistence_manager',
    'create_rate_limiter',
    'create_circuit_breaker',
    'create_health_checker',
    'create_config_validator',
    'create_syntax_validator',
    'create_video_id_extractor',
    'create_domain_whitelist',
    'create_dns_resolver',
    'create_http_head_validator',
    'create_ssl_validator',
    'create_http_status_interpreter',
    'create_redirect_chain',
    'create_user_agent_rotator',
    'create_connection_pool',
    'create_rate_limit_detector',
    'create_proxy_config_validator',
    'create_response_time_measurer',
    'create_content_type_validator',
    'create_captcha_detector',
    'create_login_requirement_detector',
    'create_age_restriction_checker',
    'create_region_restriction_validator',
    'create_privacy_status_checker',
    'create_embed_restriction_detector',
    'create_video_duration_parser',
    'create_file_size_estimator',
    'create_upload_date_validator',
    'create_view_count_verifier',
    'create_channel_existence_validator',
    'create_channel_status_checker',
    'create_subtitle_availability_checker',
    'create_subtitle_language_detector',
    'create_format_availability_checker',
    'create_quality_options_detector',
    # URL Intelligence Modules 31-40
    'create_cookie_jar_manager',
    'create_request_queue_manager',
    'create_retry_logic_engine',
    'create_timeout_config',
    'create_bandwidth_throttler',
    'create_response_cache',
    'create_verification_report',
    'create_batch_url_validator',
    'create_url_normalization_engine',
    'create_url_blacklist_checker',
    'create_network_connectivity_checker',
    # Batch Infrastructure Modules 45-54
    'create_session_persistence',
    'create_throttler',
    'get_global_throttler',
    'create_cpu_affinity',
    'get_thread_limiter',
    'create_retry_protocol',
    'create_aggressive_retry_protocol',
    'create_conservative_retry_protocol',
    'create_checksum_validator',
    'create_priority_engine',
    'create_storage_preallocator',
    'create_hook_executor',
    'create_shutdown_hook',
    'create_nas_hook',
    'create_cleanup_hook',
    'create_webhook_hook',
    'create_transaction_auditor',
    'create_clock_synchronizer',
]

__version__ = '4.6.0'
__all_modules__ = [
    'cc_availability_validator',
    'parallel_subtitle_fetcher',
    'space_validator',
    'content_deduplicator',
    'quality_filter',
    'integrity_validator',
    'audit_ledger',
    'rate_limiter',
    'cc_metadata_cache',
    'ocr_fallback',
    'log_compressor',
    'structure_validator',
    'language_detector',
    'noise_cleaner',
    'retry_handler',
    'fts5_validator',
    'manifest_generator',
    'atomic_persistence',
    'rate_limit_enforcer',
    'circuit_breaker',
    'health_checker',
    'config_validator',
    'syntax_validator',
    'video_id_extractor',
    'domain_whitelist',
    'dns_resolver',
    'http_head_validator',
    'ssl_validator',
    'http_status_interpreter',
    'redirect_chain',
    'user_agent_rotator',
    'connection_pool',
    'rate_limit_detector',
    'proxy_config',
    'response_time',
    'content_type_validator',
    'captcha_detector',
    'login_requirement',
    'age_restriction',
    'region_restriction',
    'privacy_status',
    'embed_restriction',
    'duration_parser',
    'file_size_estimator',
    'upload_date',
    'view_count',
    'channel_existence',
    'channel_status',
    'subtitle_availability',
    'subtitle_language',
    'format_availability',
    'quality_options',
    # URL Intelligence Modules 31-40
    'cookie_jar',
    'request_queue',
    'retry_logic',
    'timeout_config',
    'bandwidth_throttler',
    'cache_response',
    'verification_report',
    'batch_url_validator',
    'url_normalization',
    'url_blacklist_checker',
    'network_connectivity',
    # Batch Infrastructure Modules 45-54
    'session_persistence',
    'network_throttler',
    'cpu_affinity',
    'industrial_retry',
    'checksum_validator',
    'priority_engine',
    'storage_allocator',
    'hook_executor',
    'transaction_auditor',
    'clock_synchronizer',
]