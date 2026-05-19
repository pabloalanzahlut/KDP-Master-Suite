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


__version__ = '1.0.0'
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
]