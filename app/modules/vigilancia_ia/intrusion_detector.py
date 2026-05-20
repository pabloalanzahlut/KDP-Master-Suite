"""
KDP_MASTER - Vigilancia IA: Intrusion Detector
============================================
Detecta accesos no autorizados y anomalías de seguridad.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import hashlib
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class ThreatLevel(Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ThreatType(Enum):
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    BRUTE_FORCE = "brute_force"
    SUSPICIOUS_PATTERN = "suspicious_pattern"
    ANOMALY = "anomaly"
    CONFIG_CHANGE = "config_change"


@dataclass
class SecurityEvent:
    event_id: str
    threat_type: ThreatType
    threat_level: ThreatLevel
    source: str
    description: str
    timestamp: datetime
    raw_data: Dict = field(default_factory=dict)


@dataclass
class IntrusionDetectionResult:
    threat_detected: bool
    threat_level: ThreatLevel
    events: List[SecurityEvent]
    recommendations: List[str]


@dataclass
class IntrusionDetectorConfig:
    max_login_attempts: int = 5
    window_minutes: int = 10
    anomaly_threshold: float = 0.8
    log_config_changes: bool = True


from enum import Enum


class IntrusionDetector:
    """
    Detector de intrusiones y accesos no autorizados.
    """

    SUSPICIOUS_PATTERNS = [
        r"(?i)(admin|root|administrator).*(fail|denied|invalid)",
        r"(?i)(sql|injection|xss|script).*(attempt|detected)",
        r"(?i)(unauthorized|forbidden|access denied)",
        r"\.\./|\.\.\\|%2e%2e",
        r"union.*select|select.*from.*where",
    ]

    def __init__(self, config: Optional[IntrusionDetectorConfig] = None):
        self.config = config or IntrusionDetectorConfig()
        self._known_ips: Set[str] = set()
        self._login_attempts: Dict[str, List[datetime]] = {}
        self._events: List[SecurityEvent] = []
        self._config_hashes: Dict[str, str] = {}
        import re
        self._patterns = [re.compile(p) for p in self.SUSPICIOUS_PATTERNS]

    def register_ip(self, ip: str) -> None:
        """Registra IP conocida."""
        self._known_ips.add(ip)

    def detect_login_brute_force(self, ip: str, success: bool) -> Optional[SecurityEvent]:
        """Detecta ataques de fuerza bruta."""
        if ip not in self._login_attempts:
            self._login_attempts[ip] = []
        
        now = datetime.now()
        window_start = now - timedelta(minutes=self.config.window_minutes)
        
        self._login_attempts[ip] = [
            t for t in self._login_attempts[ip] if t > window_start
        ]
        
        if not success:
            self._login_attempts[ip].append(now)
        
        failed_count = len(self._login_attempts[ip])
        
        if failed_count >= self.config.max_login_attempts:
            return SecurityEvent(
                event_id=f"brute_{ip}_{now.timestamp()}",
                threat_type=ThreatType.BRUTE_FORCE,
                threat_level=ThreatLevel.HIGH,
                source=ip,
                description=f"Posible brute force: {failed_count} intentos fallidos",
                timestamp=now
            )
        
        return None

    def detect_suspicious_pattern(self, log_line: str) -> Optional[SecurityEvent]:
        """Detecta patrones sospechosos en logs."""
        for pattern in self._patterns:
            if pattern.search(log_line):
                return SecurityEvent(
                    event_id=f"pattern_{datetime.now().timestamp()}",
                    threat_type=ThreatType.SUSPICIOUS_PATTERN,
                    threat_level=ThreatLevel.HIGH,
                    source="log_analysis",
                    description=f"Patrón malicioso detectado: {pattern.pattern[:50]}",
                    timestamp=datetime.now(),
                    raw_data={"log_line": log_line}
                )
        return None

    def detect_new_ip(self, ip: str) -> Optional[SecurityEvent]:
        """Detecta IPs no registradas."""
        if ip not in self._known_ips:
            self._known_ips.add(ip)
            return SecurityEvent(
                event_id=f"newip_{ip}_{datetime.now().timestamp()}",
                threat_type=ThreatType.UNAUTHORIZED_ACCESS,
                threat_level=ThreatLevel.MEDIUM,
                source=ip,
                description=f"Nueva IP detectada: {ip}",
                timestamp=datetime.now()
            )
        return None

    def detect_config_change(self, config_name: str, new_content: str) -> Optional[SecurityEvent]:
        """Detecta cambios en configuración."""
        content_hash = hashlib.md5(new_content.encode()).hexdigest()
        
        if config_name in self._config_hashes:
            if self._config_hashes[config_name] != content_hash:
                self._config_hashes[config_name] = content_hash
                return SecurityEvent(
                    event_id=f"config_{config_name}_{datetime.now().timestamp()}",
                    threat_type=ThreatType.CONFIG_CHANGE,
                    threat_level=ThreatLevel.INFO,
                    source="config_manager",
                    description=f"Cambio detectado en configuración: {config_name}",
                    timestamp=datetime.now()
                )
        else:
            self._config_hashes[config_name] = content_hash
        
        return None

    def analyze_batch(self, logs: List[str], ips: List[str]) -> IntrusionDetectionResult:
        """Analiza múltiples fuentes."""
        events = []
        
        for ip in ips:
            new_ip_event = self.detect_new_ip(ip)
            if new_ip_event:
                events.append(new_ip_event)
        
        for log in logs:
            pattern_event = self.detect_suspicious_pattern(log)
            if pattern_event:
                events.append(pattern_event)
        
        max_level = ThreatLevel.INFO
        for event in events:
            if event.threat_level.value > max_level.value:
                max_level = event.threat_level
        
        recommendations = self._generate_recommendations(events)
        
        self._events.extend(events)
        
        return IntrusionDetectionResult(
            threat_detected=len(events) > 0,
            threat_level=max_level,
            events=events,
            recommendations=recommendations
        )

    def _generate_recommendations(self, events: List[SecurityEvent]) -> List[str]:
        """Genera recomendaciones de seguridad."""
        recs = []
        
        threat_types = [e.threat_type for e in events]
        
        if ThreatType.BRUTE_FORCE in threat_types:
            recs.append("Bloquear IPs con múltiples intentos fallidos")
        
        if ThreatType.SUSPICIOUS_PATTERN in threat_types:
            recs.append("Revisar logs de aplicación para patrones de ataque")
        
        if ThreatType.UNAUTHORIZED_ACCESS in threat_types:
            recs.append("Verificar si la IP es legítima")
        
        if ThreatType.CONFIG_CHANGE in threat_types:
            recs.append("Auditar cambios recientes en configuración")
        
        if not recs:
            recs.append("Continuar monitoreo de seguridad")
        
        return recs

    def get_security_summary(self) -> Dict:
        """Obtiene resumen de seguridad."""
        if not self._events:
            return {"status": "healthy", "events_today": 0}
        
        by_level = {}
        for event in self._events:
            level = event.threat_level.value
            by_level[level] = by_level.get(level, 0) + 1
        
        critical_count = by_level.get('critical', 0) + by_level.get('high', 0)
        
        return {
            "status": "alert" if critical_count > 0 else "healthy",
            "events_today": len(self._events),
            "by_level": by_level,
            "known_ips": len(self._known_ips),
            "recent_events": [
                {"type": e.threat_type.value, "level": e.threat_level.value}
                for e in self._events[-5:]
            ]
        }


def create_intrusion_detector(**kwargs) -> IntrusionDetector:
    return IntrusionDetector(IntrusionDetectorConfig(**kwargs))