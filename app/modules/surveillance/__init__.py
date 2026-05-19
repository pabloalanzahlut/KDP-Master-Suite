"""
KDP_MASTER - Surveillance Package
=================================
Paquete de módulos para el Modo Vigilancia 24h.
Contiene los 11 módulos críticos de la FASE 1.

Módulos FASE 1 (Críticos):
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

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
Versión: 1.0.0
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


__version__ = '1.0.0'
__all__ = [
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
]

__all_modules__ = [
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
]