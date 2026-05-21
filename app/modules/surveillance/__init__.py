"""
KDP_MASTER - Surveillance Package
=================================
Paquete de módulos para el Modo Vigilancia 24h.
Contiene los módulos de vigilancia organizados por fases.

Módulos FASE 1 (Críticos - 11 módulos):
- latency_validator: Mide tiempo de respuesta cada 60s
- proxy_rotator: Cambia proxy si latencia > umbral
- backoff_manager: Reintentos con intervals crecientes
- network_drop_detector: Pausa si pierde conectividad
- session_manager: Mantiene cookies/sesiones activas
- http_response_validator: Verifica códigos 200 OK
- timeout_manager: Timeouts configurables por tipo
- connection_validator: Verifica conexión antes de pedir
- dns_verifier: Valida resolución de dominios
- ip_block_detector: Detecta respuestas 403/429
- safe_disconnect: Cierra conexiones limpiamente

Módulos FASE 2 (Esenciales - 9 módulos):
- ntp_client: Sincroniza hora con servidores NTP
- async_buffer: Cola de peticiones asíncronas
- resource_monitor: Monitorea CPU/RAM del proceso
- tls_enforcer: Fuerza conexión segura TLS 1.3
- ssl_validator: Valida certificados SSL del servidor
- priority_queue: Cola de prioridad para canales
- thread_isolator: Ejecuta vigilancia en proceso separado
- format_validator: Valida formato de transcripción
- user_agent_rotator: Rota identificadores de navegador

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
Versión: 2.0.0
"""

from .latency_validator import (
    LatencyValidator,
    LatencyStatus,
    LatencyCheckResult,
    LatencyConfig,
    create_latency_validator,
)

from .proxy_rotator import (
    ProxyRotator,
    ProxyStatus,
    ProxyNode,
    ProxyRotationResult,
    ProxyConfig,
    create_proxy_rotator,
)

from .backoff_manager import (
    BackoffManager,
    BackoffStrategy,
    BackoffTrigger,
    BackoffResult,
    BackoffConfig,
    create_backoff_manager,
)

from .network_drop_detector import (
    NetworkDropDetector,
    NetworkStatus,
    NetworkDropEvent,
    NetworkConfig,
    create_network_drop_detector,
)

from .session_manager import (
    SessionManager,
    SessionStatus,
    SessionData,
    SessionConfig,
    create_session_manager,
)

from .http_response_validator import (
    HTTPResponseValidator,
    HTTPStatusCategory,
    HTTPValidationResult,
    HTTPConfig,
    create_http_validator,
)

from .timeout_manager import (
    TimeoutManager,
    OperationType,
    TimeoutConfig,
    TimeoutResult,
    create_timeout_manager,
)

from .connection_validator import (
    ConnectionValidator,
    ConnectionStatus,
    ConnectionCheckResult,
    ConnectionConfig,
    create_connection_validator,
)

from .dns_verifier import (
    DNSVerifier,
    DNSStatus,
    DNSResult,
    DNSConfig,
    create_dns_verifier,
)

from .ip_block_detector import (
    IPBlockDetector,
    BlockType,
    BlockSeverity,
    BlockEvent,
    IPBlockConfig,
    create_ip_block_detector,
)

from .safe_disconnect import (
    SafeDisconnect,
    DisconnectPhase,
    DisconnectResult,
    SafeDisconnectConfig,
    create_safe_disconnect,
)

# FASE 2 - Módulos esenciales
from .ntp_client import (
    NTPClient,
    NTPStatus,
    NTPResult,
    NTPConfig,
    create_ntp_client,
)

from .async_buffer import (
    AsyncBuffer,
    RequestStatus,
    RequestItem,
    BufferConfig,
    create_async_buffer,
)

from .resource_monitor import (
    ResourceMonitor,
    ResourceStatus,
    ResourceUsage,
    ResourceAlert,
    ResourceConfig,
    create_resource_monitor,
)

from .tls_enforcer import (
    TLSEnforcer,
    TLSVersion,
    TLSScanResult,
    TLSConfig,
    create_tls_enforcer,
)

from .ssl_validator import (
    SSLValidator,
    SSLStatus,
    SSLValidationResult,
    SSLConfig,
    create_ssl_validator,
)

from .priority_queue import (
    PriorityQueue,
    PriorityLevel,
    QueuedItem,
    QueueConfig,
    create_priority_queue,
)

from .thread_isolator import (
    ThreadIsolator,
    ProcessStatus,
    ProcessConfig,
    ProcessMessage,
    create_thread_isolator,
)

from .format_validator import (
    FormatValidator,
    FormatStatus,
    FormatValidationResult,
    FormatConfig,
    create_format_validator,
)

from .user_agent_rotator import (
    UserAgentRotator,
    UserAgentStrategy,
    UserAgentInfo,
    UserAgentConfig,
    create_user_agent_rotator,
)

# FASE 3 - CRÍTICOS (10 módulos)
from .load_balancer import (
    LoadBalancer,
    ProxyEndpoint,
    LoadBalancerConfig,
    LoadBalanceStrategy,
    create_load_balancer,
)

from .disk_space_monitor import (
    DiskSpaceMonitor,
    DiskSpaceAlert,
    DiskHealthStatus,
    get_disk_space_monitor,
)

from .data_integrity_checker import (
    DataIntegrityChecker,
    IntegrityCheckResult,
    IntegrityStatus,
)

from .dns_cache_cleaner import (
    DNSCacheCleaner,
    get_dns_cache_cleaner,
)

from .memory_manager import (
    MemoryManager,
    MemoryStatus,
)

from .persistent_connection import (
    PersistentConnection,
    PersistentConnectionManager,
    ConnectionStatus,
)

from .metadata_header_validator import (
    MetadataHeaderValidator,
    HeaderValidationResult,
)

from .alarm_system import (
    AlarmSystem,
    Alarm,
    AlarmConfig,
    AlarmSystemConfig,
)

from .exception_handler import (
    ExceptionHandler,
    ExceptionRecord,
    ExceptionType,
)

from .tcp_optimizer import (
    TCPOptimizer,
)

# FASE 4 - ESENCIALES (13 módulos)
from .ntp_synchronizer import (
    NTPSynchronizer,
    SyncStatus,
    NTPResult,
    NTPSynchronizerConfig,
    create_ntp_synchronizer,
)

from .fallback_dns import (
    FallbackDNSResolver,
    DNSResult,
    FallbackDNSConfig,
    create_fallback_dns,
)

from .certificate_chain_validator import (
    CertificateChainValidator,
    CertificateStatus,
    CertificateInfo,
    ChainValidationResult,
    CertificateValidatorConfig,
    create_cert_validator,
)

from .request_prioritizer import (
    RequestPrioritizer,
    RequestPriority,
    RequestType,
    PrioritizedRequest,
    RequestPrioritizerConfig,
    create_prioritizer,
)

from .config_persister import (
    ConfigPersister,
    EncryptionMode,
    PersistConfig,
    create_config_persister,
)

from .error_429_handler import (
    Error429Handler,
    RateLimitState,
    RateLimitInfo,
    Error429HandlerConfig,
    create_429_handler,
)

from .url_validator import (
    URLValidator,
    URLStatus,
    URLValidationResult,
    URLValidatorConfig,
    create_url_validator,
)

from .status_notifier import (
    StatusNotifier,
    NotificationLevel,
    Notification,
    StatusNotifierConfig,
    create_notifier,
    get_global_notifier,
)

from .hot_config_reloader import (
    HotConfigReloader,
    ConfigChange,
    HotReloaderConfig,
    create_hot_reloader,
)

from .service_availability_validator import (
    ServiceAvailabilityValidator,
    ServiceStatus,
    ServiceCheck,
    ServiceAvailabilityConfig,
    create_service_validator,
)

from .thread_stability_monitor import (
    ThreadStabilityMonitor,
    ThreadStatus,
    ThreadSnapshot,
    ThreadMonitorConfig,
    create_thread_monitor,
)

from .rotating_log_manager import (
    RotatingLogManager,
    LogFile,
    RotatingLogConfig,
    create_log_manager,
)

from .permission_validator import (
    PermissionValidator,
    PermissionStatus,
    PermissionCheck,
    PermissionValidatorConfig,
    create_permission_validator,
)

from .config_rollback import (
    ConfigRollback,
    ConfigSnapshot,
    RollbackResult,
    create_rollback_manager,
)

from .network_performance_graph import (
    NetworkPerformanceGraph,
    NetworkSample,
    NetworkStats,
    SimpleNetworkMonitor,
    create_network_graph,
)

from .json_response_validator import (
    JSONResponseValidator,
    JSONValidationStatus,
    ValidationError,
    JSONValidationResult,
    JSONSchema,
    create_json_validator,
)

from .config_backup import (
    ConfigBackup,
    BackupInfo,
    create_config_backup,
)

from .cpu_usage_monitor import (
    CPUUsageMonitor,
    CPUSample,
    create_cpu_monitor,
)

from .io_manager import (
    IOManager,
    IOErrorType,
    IOOperation,
    IOManagerConfig,
    create_io_manager,
)

from .http_header_validator import (
    HTTPHeaderValidator,
    HeaderStatus,
    HeaderCheckResult,
    HeaderValidatorConfig,
    create_header_validator,
)

from .api_latency_monitor import (
    APILatencyMonitor,
    LatencyLevel,
    LatencySample,
    EndpointStats,
    APILatencyConfig,
    create_latency_monitor,
)

from .connection_limiter import (
    ConnectionLimiter,
    LimitAction,
    ConnectionSlot,
    LimiterStats,
    ConnectionLimiterConfig,
    create_connection_limiter,
)

from .auto_restart_system import (
    AutoRestartSystem,
    RestartPolicy,
    ComponentStatus,
    Component,
    RestartEvent,
    AutoRestartConfig,
    create_auto_restart_system,
)


__version__ = '4.0.0'
__all__ = [
    # FASE 1 - Críticos
    'LatencyValidator',
    'LatencyStatus',
    'LatencyCheckResult',
    'LatencyConfig',
    'create_latency_validator',
    'ProxyRotator',
    'ProxyStatus',
    'ProxyNode',
    'ProxyRotationResult',
    'ProxyConfig',
    'create_proxy_rotator',
    'BackoffManager',
    'BackoffStrategy',
    'BackoffTrigger',
    'BackoffResult',
    'BackoffConfig',
    'create_backoff_manager',
    'NetworkDropDetector',
    'NetworkStatus',
    'NetworkDropEvent',
    'NetworkConfig',
    'create_network_drop_detector',
    'SessionManager',
    'SessionStatus',
    'SessionData',
    'SessionConfig',
    'create_session_manager',
    'HTTPResponseValidator',
    'HTTPStatusCategory',
    'HTTPValidationResult',
    'HTTPConfig',
    'create_http_validator',
    'TimeoutManager',
    'OperationType',
    'TimeoutConfig',
    'TimeoutResult',
    'create_timeout_manager',
    'ConnectionValidator',
    'ConnectionStatus',
    'ConnectionCheckResult',
    'ConnectionConfig',
    'create_connection_validator',
    'DNSVerifier',
    'DNSStatus',
    'DNSResult',
    'DNSConfig',
    'create_dns_verifier',
    'IPBlockDetector',
    'BlockType',
    'BlockSeverity',
    'BlockEvent',
    'IPBlockConfig',
    'create_ip_block_detector',
    'SafeDisconnect',
    'DisconnectPhase',
    'DisconnectResult',
    'SafeDisconnectConfig',
    'create_safe_disconnect',
    # FASE 2 - Esenciales
    'NTPClient',
    'NTPStatus',
    'NTPResult',
    'NTPConfig',
    'create_ntp_client',
    'AsyncBuffer',
    'RequestStatus',
    'RequestItem',
    'BufferConfig',
    'create_async_buffer',
    'ResourceMonitor',
    'ResourceStatus',
    'ResourceUsage',
    'ResourceAlert',
    'ResourceConfig',
    'create_resource_monitor',
    'TLSEnforcer',
    'TLSVersion',
    'TLSScanResult',
    'TLSConfig',
    'create_tls_enforcer',
    'SSLValidator',
    'SSLStatus',
    'SSLValidationResult',
    'SSLConfig',
    'create_ssl_validator',
    'PriorityQueue',
    'PriorityLevel',
    'QueuedItem',
    'QueueConfig',
    'create_priority_queue',
    'ThreadIsolator',
    'ProcessStatus',
    'ProcessConfig',
    'ProcessMessage',
    'create_thread_isolator',
    'FormatValidator',
    'FormatStatus',
    'FormatValidationResult',
    'FormatConfig',
    'create_format_validator',
    'UserAgentRotator',
    'UserAgentStrategy',
    'UserAgentInfo',
    'UserAgentConfig',
    'create_user_agent_rotator',
    # FASE 3 - CRÍTICOS
    'LoadBalancer',
    'ProxyEndpoint',
    'LoadBalancerConfig',
    'create_load_balancer',
    'DiskSpaceMonitor',
    'DiskSpaceAlert',
    'get_disk_space_monitor',
    'DataIntegrityChecker',
    'IntegrityCheckResult',
    'DNSCacheCleaner',
    'get_dns_cache_cleaner',
    'MemoryManager',
    'MemoryStatus',
    'PersistentConnection',
    'ConnectionStatus',
    'MetadataHeaderValidator',
    'HeaderValidationResult',
    'AlarmSystem',
    'Alarm',
    'ExceptionHandler',
    'ExceptionRecord',
    'TCPOptimizer',
    # FASE 4 - ESENCIALES
    'NTPSynchronizer',
    'SyncStatus',
    'NTPResult',
    'NTPSynchronizerConfig',
    'create_ntp_synchronizer',
    'FallbackDNSResolver',
    'DNSResult',
    'FallbackDNSConfig',
    'create_fallback_dns',
    'CertificateChainValidator',
    'CertificateStatus',
    'CertificateInfo',
    'ChainValidationResult',
    'CertificateValidatorConfig',
    'create_cert_validator',
    'RequestPrioritizer',
    'RequestPriority',
    'RequestType',
    'PrioritizedRequest',
    'RequestPrioritizerConfig',
    'create_prioritizer',
    'ConfigPersister',
    'EncryptionMode',
    'PersistConfig',
    'create_persister',
    'Error429Handler',
    'RateLimitState',
    'RateLimitInfo',
    'Error429HandlerConfig',
    'create_429_handler',
    'URLValidator',
    'URLStatus',
    'URLValidationResult',
    'URLValidatorConfig',
    'create_url_validator',
    'StatusNotifier',
    'NotificationLevel',
    'Notification',
    'StatusNotifierConfig',
    'create_notifier',
    'get_global_notifier',
    'HotConfigReloader',
    'ConfigChange',
    'HotReloaderConfig',
    'create_hot_reloader',
    'ServiceAvailabilityValidator',
    'ServiceStatus',
    'ServiceCheck',
    'ServiceAvailabilityConfig',
    'create_service_validator',
    'ThreadStabilityMonitor',
    'ThreadStatus',
    'ThreadSnapshot',
    'ThreadMonitorConfig',
    'create_thread_monitor',
    'RotatingLogManager',
    'LogFile',
    'RotatingLogConfig',
    'create_log_manager',
    'PermissionValidator',
    'PermissionStatus',
    'PermissionCheck',
    'PermissionValidatorConfig',
    'create_permission_validator',
    # FASE 5 - IMPORTANTES
    'ConfigRollback',
    'ConfigSnapshot',
    'RollbackResult',
    'create_rollback_manager',
    'NetworkPerformanceGraph',
    'NetworkSample',
    'NetworkStats',
    'SimpleNetworkMonitor',
    'create_network_graph',
    'JSONResponseValidator',
    'JSONValidationStatus',
    'ValidationError',
    'JSONValidationResult',
    'JSONSchema',
    'create_json_validator',
    'ConfigBackup',
    'BackupInfo',
    'create_config_backup',
    'CPUUsageMonitor',
    'CPUSample',
    'create_cpu_monitor',
    'IOManager',
    'IOErrorType',
    'IOOperation',
    'IOManagerConfig',
    'create_io_manager',
    # FASE 6 - COMPLEMENTARIOS (4 módulos)
    'HTTPHeaderValidator',
    'HeaderStatus',
    'HeaderCheckResult',
    'HeaderValidatorConfig',
    'create_header_validator',
    'APILatencyMonitor',
    'LatencyLevel',
    'LatencySample',
    'EndpointStats',
    'APILatencyConfig',
    'create_latency_monitor',
    'ConnectionLimiter',
    'LimitAction',
    'ConnectionSlot',
    'LimiterStats',
    'ConnectionLimiterConfig',
    'create_connection_limiter',
    'AutoRestartSystem',
    'RestartPolicy',
    'ComponentStatus',
    'Component',
    'RestartEvent',
    'AutoRestartConfig',
    'create_auto_restart_system',
]

__all_modules__ = [
    # FASE 1 - Críticos (11 módulos)
    'latency_validator',
    'proxy_rotator',
    'backoff_manager',
    'network_drop_detector',
    'session_manager',
    'http_response_validator',
    'timeout_manager',
    'connection_validator',
    'dns_verifier',
    'ip_block_detector',
    'safe_disconnect',
    # FASE 2 - Esenciales (9 módulos)
    'ntp_client',
    'async_buffer',
    'resource_monitor',
    'tls_enforcer',
    'ssl_validator',
    'priority_queue',
    'thread_isolator',
    'format_validator',
    'user_agent_rotator',
    # FASE 3 - CRÍTICOS (10 módulos)
    'load_balancer',
    'disk_space_monitor',
    'data_integrity_checker',
    'dns_cache_cleaner',
    'memory_manager',
    'persistent_connection',
    'metadata_header_validator',
    'alarm_system',
    'exception_handler',
    'tcp_optimizer',
    # FASE 4 - ESENCIALES (13 módulos)
    'ntp_synchronizer',
    'fallback_dns',
    'certificate_chain_validator',
    'request_prioritizer',
    'config_persister',
    'error_429_handler',
    'url_validator',
    'status_notifier',
    'hot_config_reloader',
    'service_availability_validator',
    'thread_stability_monitor',
    'rotating_log_manager',
    'permission_validator',
    # FASE 5 - IMPORTANTES (6 módulos)
    'config_rollback',
    'network_performance_graph',
    'json_response_validator',
    'config_backup',
    'cpu_usage_monitor',
    'io_manager',
    # FASE 6 - COMPLEMENTARIOS (4 módulos)
    'http_header_validator',
    'api_latency_monitor',
    'connection_limiter',
    'auto_restart_system',
]