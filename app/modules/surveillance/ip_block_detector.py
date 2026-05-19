"""
KDP_MASTER - Surveillance Module 10: IP Block Detector
======================================================
Detecta respuestas 403/429 y sugiere cambio de IP automáticamente.
Monitorea patrones de bloqueo y toma acciones preventivas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import time
import logging
import threading
from typing import Optional, Dict, List, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class BlockType(Enum):
    HTTP_403 = "403_forbidden"
    HTTP_429 = "429_rate_limit"
    HTTP_503 = "503_unavailable"
    CAPTCHA = "captcha"
    SUSPICIOUS = "suspicious"
    UNKNOWN = "unknown"


class BlockSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class BlockEvent:
    block_type: BlockType
    severity: BlockSeverity
    timestamp: datetime
    url: str
    response_code: int
    message: Optional[str] = None


@dataclass
class IPBlockConfig:
    warning_threshold: int = 2
    critical_threshold: int = 5
    time_window_minutes: int = 60
    auto_rotation_enabled: bool = True
    block_codes: List[int] = None
    cooldown_seconds: int = 300


class IPBlockDetector:
    """
    Detector de Bloqueo de IP
    Detecta respuestas 403/429 y gestiona la recuperación.
    """

    DEFAULT_CONFIG = IPBlockConfig(
        block_codes=[403, 429, 503]
    )

    def __init__(self, config: Optional[IPBlockConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        if self.config.block_codes is None:
            self.config.block_codes = [403, 429, 503]
        
        self._lock = threading.Lock()
        self._block_history: List[BlockEvent] = []
        self._current_severity = BlockSeverity.LOW
        self._is_blocked = False
        self._last_block: Optional[datetime] = None
        self._rotation_callback: Optional[Callable] = None
        self._alert_callbacks: List[Callable] = []
        self._stats = {
            'total_blocks': 0,
            'by_type': {},
            'rotations_triggered': 0
        }

    def check_response(self, url: str, status_code: int, 
                       message: Optional[str] = None) -> Optional[BlockEvent]:
        """
        Analiza una respuesta HTTP para detectar bloqueo.

        Args:
            url: URL de la petición
            status_code: Código de estado HTTP
            message: Mensaje de error opcional

        Returns:
            BlockEvent si se detecta bloqueo, None si no
        """
        if status_code not in self.config.block_codes:
            return None

        block_type = self._get_block_type(status_code)
        severity = self._calculate_severity(block_type)
        
        event = BlockEvent(
            block_type=block_type,
            severity=severity,
            timestamp=datetime.now(),
            url=url,
            response_code=status_code,
            message=message
        )

        self._register_block(event)
        
        if severity in [BlockSeverity.HIGH, BlockSeverity.CRITICAL]:
            self._trigger_alerts(event)
        
        return event

    def _get_block_type(self, status_code: int) -> BlockType:
        """Determina el tipo de bloqueo."""
        type_map = {
            403: BlockType.HTTP_403,
            429: BlockType.HTTP_429,
            503: BlockType.HTTP_503
        }
        return type_map.get(status_code, BlockType.UNKNOWN)

    def _calculate_severity(self, block_type: BlockType) -> BlockSeverity:
        """Calcula la severidad basada en el tipo y frecuencia."""
        with self._lock:
            recent_blocks = self._get_recent_blocks()
            count = len(recent_blocks)
            
            if block_type == BlockType.HTTP_429:
                return BlockSeverity.HIGH
            elif block_type == BlockType.HTTP_403:
                return BlockSeverity.MEDIUM if count < self.config.warning_threshold else BlockSeverity.HIGH
            elif block_type == BlockType.HTTP_503:
                return BlockSeverity.CRITICAL
            
            return BlockSeverity.LOW

    def _register_block(self, event: BlockEvent) -> None:
        """Registra un evento de bloqueo."""
        with self._lock:
            self._block_history.append(event)
            self._stats['total_blocks'] += 1
            
            type_key = event.block_type.value
            self._stats['by_type'][type_key] = self._stats['by_type'].get(type_key, 0) + 1
            
            self._update_block_status()
            
            self._cleanup_old_blocks()

    def _update_block_status(self) -> None:
        """Actualiza el estado de bloqueo."""
        recent_blocks = self._get_recent_blocks()
        count = len(recent_blocks)
        
        if count >= self.config.critical_threshold:
            self._is_blocked = True
            self._current_severity = BlockSeverity.CRITICAL
            logger.warning(f"IP BLOCKED: {count} blocks in last {self.config.time_window_minutes} minutes")
            
            if self.config.auto_rotation_enabled and self._rotation_callback:
                logger.info("Triggering IP rotation due to block detection")
                try:
                    self._rotation_callback()
                    self._stats['rotations_triggered'] += 1
                except Exception as e:
                    logger.error(f"Error in rotation callback: {e}")
        
        elif count >= self.config.warning_threshold:
            self._current_severity = BlockSeverity.HIGH
            self._is_blocked = False
        
        else:
            self._current_severity = BlockSeverity.LOW
            self._is_blocked = False
        
        self._last_block = datetime.now()

    def _get_recent_blocks(self) -> List[BlockEvent]:
        """Obtiene los bloqueos recientes dentro de la ventana de tiempo."""
        cutoff = datetime.now() - timedelta(minutes=self.config.time_window_minutes)
        return [b for b in self._block_history if b.timestamp > cutoff]

    def _cleanup_old_blocks(self) -> None:
        """Limpia eventos antiguos."""
        cutoff = datetime.now() - timedelta(hours=24)
        self._block_history = [b for b in self._block_history if b.timestamp > cutoff]

    def _trigger_alerts(self, event: BlockEvent) -> None:
        """Dispara alertas a los callbacks registrados."""
        for callback in self._alert_callbacks:
            try:
                callback(event)
            except Exception as e:
                logger.error(f"Error in alert callback: {e}")

    def is_blocked(self) -> bool:
        """Retorna si la IP está actualmente bloqueada."""
        with self._lock:
            return self._is_blocked

    def get_severity(self) -> BlockSeverity:
        """Retorna la severidad actual."""
        with self._lock:
            return self._current_severity

    def set_rotation_callback(self, callback: Callable) -> None:
        """Configura callback para rotación de IP."""
        self._rotation_callback = callback

    def add_alert_callback(self, callback: Callable) -> None:
        """Agrega callback para alertas de bloqueo."""
        self._alert_callbacks.append(callback)

    def force_rotation(self) -> bool:
        """Fuerza una rotación de IP."""
        if self._rotation_callback:
            try:
                self._rotation_callback()
                self._stats['rotations_triggered'] += 1
                logger.info("Forced IP rotation")
                return True
            except Exception as e:
                logger.error(f"Error in forced rotation: {e}")
                return False
        return False

    def reset(self) -> None:
        """Resetea el detector."""
        with self._lock:
            self._block_history.clear()
            self._is_blocked = False
            self._current_severity = BlockSeverity.LOW
            logger.info("IP block detector reset")

    def get_status_summary(self) -> Dict:
        """Retorna resumen del estado."""
        with self._lock:
            return {
                "is_blocked": self._is_blocked,
                "severity": self._current_severity.value,
                "recent_blocks": len(self._get_recent_blocks()),
                "total_blocks": self._stats['total_blocks'],
                "last_block": self._last_block.isoformat() if self._last_block else None,
                "rotations_triggered": self._stats['rotations_triggered'],
                "blocks_by_type": self._stats['by_type']
            }


def create_ip_block_detector(config: Optional[IPBlockConfig] = None) -> IPBlockDetector:
    """Factory function para crear IPBlockDetector."""
    return IPBlockDetector(config=config)