"""
KDP_MASTER - Vigilancia IA Module 5: Traffic Anomaly Detector
=============================================================
Alerta si el consumo de red es inusual para el tipo de fuente.
Usa Ollama local para análisis de patrones de tráfico de red.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import time
import logging
import threading
import json
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)

try:
    from app.core.ollama_pool import OllamaPool
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    logger.warning("Ollama not available, using fallback anomaly detection")


class AnomalyConfidence(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


@dataclass
class TrafficAnomalyAlert:
    is_anomaly: bool
    confidence: AnomalyConfidence
    anomaly_type: str  # 'volume', 'timing', 'pattern', 'protocol'
    severity: str      # 'low', 'medium', 'high', 'critical'
    description: str
    expected_value: Optional[float]
    actual_value: Optional[float]
    deviation_percent: float
    timestamp: datetime = field(default_factory=datetime.now)
    model_used: str = "fallback"


@dataclass
class TrafficAnomalyConfig:
    ollama_model: str = "deepseek-r1:1.5b"
    min_samples_for_baseline: int = 50
    baseline_update_hours: int = 6
    anomaly_threshold_sigma: float = 2.0  # Number of standard deviations for anomaly
    check_interval_minutes: int = 5
    fallback_enabled: bool = True


class TrafficAnomalyDetector:
    """
    Detective de Anomalías de Tráfico
    Alerta si el consumo de red es inusual para el tipo de fuente.
    """

    def __init__(self, config: Optional[TrafficAnomalyConfig] = None):
        self.config = config or TrafficAnomalyConfig()
        self._lock = threading.RLock()
        self._traffic_history: List[Dict[str, Any]] = []  # Traffic measurements over time
        self._baseline_stats: Dict[str, Any] = {}         # Calculated baseline statistics
        self._last_analysis: Optional[datetime] = None
        self._last_alert: Optional[TrafficAnomalyAlert] = None
        self._is_analyzing = False
        self._ollama_pool = OllamaPool() if OLLAMA_AVAILABLE else None
        self._stats = {
            'total_checks': 0,
            'anomalies_detected': 0,
            'false_alarms': 0
        }

    def add_traffic_measurement(self, 
                               bytes_sent: int, 
                               bytes_received: int,
                               timestamp: Optional[datetime] = None,
                               connection_count: int = 0,
                               packet_count: int = 0) -> None:
        """
        Agrega una medición de tráfico para análisis.

        Args:
            bytes_sent: Bytes enviados en el intervalo
            bytes_received: Bytes recibidos en el intervalo
            timestamp: Momento de la medición (default: ahora)
            connection_count: Número de conexiones activas
            packet_count: Número de paquetes transmitidos
        """
        if timestamp is None:
            timestamp = datetime.now()

        total_bytes = bytes_sent + bytes_received
        kbps = (total_bytes * 8) / (1024)  # Convert to kilobits per second (assuming per second measurement)

        measurement = {
            'timestamp': timestamp,
            'bytes_sent': bytes_sent,
            'bytes_received': bytes_received,
            'total_bytes': total_bytes,
            'kbps': kbps,
            'connection_count': connection_count,
            'packet_count': packet_count
        }

        with self._lock:
            self._traffic_history.append(measurement)
            
            # Keep history manageable (last 7 days at 5-minute intervals = 2016 samples)
            cutoff = datetime.now() - timedelta(days=7)
            self._traffic_history = [
                m for m in self._traffic_history 
                if m['timestamp'] > cutoff
            ]

    def check_for_anomalies(self) -> TrafficAnomalyAlert:
        """
        Verifica si hay anomalías en el tráfico de red reciente.

        Returns:
            TrafficAnomalyAlert con el resultado del análisis
        """
        with self._lock:
            # Check if we have enough data for baseline
            if len(self._traffic_history) < self.config.min_samples_for_baseline:
                return self._create_insufficient_data_alert()
            
            # Check if enough time has passed since last analysis
            if (self._last_analysis and 
                (datetime.now() - self._last_analysis).total_seconds() < 
                self.config.baseline_update_hours * 3600):
                # Return last alert if it's recent, otherwise create a new check
                if self._last_alert and (datetime.now() - self._last_alert.timestamp).total_seconds() < 300:  # 5 minutes
                    return self._last_alert
                # Otherwise, we'll do a quick check with current baseline

            self._is_analyzing = True

        try:
            # Try Ollama analysis first
            if OLLAMA_AVAILABLE and self._ollama_pool:
                alert = self._detect_with_ollama()
                if alert:
                    self._stats['total_checks'] += 1
                    if alert.is_anomaly:
                        self._stats['anomalies_detected'] += 1
                    self._last_alert = alert
                    self._last_analysis = datetime.now()
                    return alert
            
            # Fallback to heuristic detection
            alert = self._detect_with_heuristics()
            self._stats['total_checks'] += 1
            if alert.is_anomaly:
                self._stats['anomalies_detected'] += 1
            self._last_alert = alert
            self._last_analysis = datetime.now()
            
            return alert
            
        except Exception as e:
            logger.error(f"Error in traffic anomaly detection: {e}")
            fallback_alert = self._create_error_alert(str(e))
            self._last_alert = fallback_alert
            self._last_analysis = datetime.now()
            return fallback_alert
        finally:
            with self._lock:
                self._is_analyzing = False

    def _detect_with_ollama(self) -> Optional[TrafficAnomalyAlert]:
        """Detecta anomalías usando Ollama local."""
        try:
            # Prepare data for Ollama analysis
            recent_measurements = self._traffic_history[-20:]  # Last 20 measurements
            if not recent_measurements:
                return None
            
            # Calculate recent statistics
            recent_kbps = [m['kbps'] for m in recent_measurements]
            recent_conns = [m['connection_count'] for m in recent_measurements]
            recent_packets = [m['packet_count'] for m in recent_measurements]
            
            avg_kbps = sum(recent_kbps) / len(recent_kbps)
            avg_conns = sum(recent_conns) / len(recent_conns)
            avg_packets = sum(recent_packets) / len(recent_packets)
            
            # Calculate standard deviations
            import math
            if len(recent_kbps) > 1:
                kbps_variance = sum((x - avg_kbps) ** 2 for x in recent_kbps) / len(recent_kbps)
                kbps_std = math.sqrt(kbps_variance)
            else:
                kbps_std = 0.0
            
            if len(recent_conns) > 1:
                conns_variance = sum((x - avg_conns) ** 2 for x in recent_conns) / len(recent_conns)
                conns_std = math.sqrt(conns_variance)
            else:
                conns_std = 0.0
            
            prompt = self._create_detection_prompt(
                measurement_count=len(recent_measurements),
                time_range_hours=(recent_measurements[-1]['timestamp'] - recent_measurements[0]['timestamp']).total_seconds() / 3600,
                avg_kbps=avg_kbps,
                kbps_std=kbps_std,
                avg_conns=avg_conns,
                conns_std=conns_std,
                latest_kbps=recent_measurements[-1]['kbps'],
                latest_conns=recent_measurements[-1]['connection_count'],
                latest_packets=recent_measurements[-1]['packet_count']
            )
            
            # Query Ollama
            result = self._ollama_pool.query(
                prompt=prompt,
                model=self.config.ollama_model,
                format="json",
                options={
                    "temperature": 0.3,
                    "top_p": 0.9,
                    "max_tokens": 500
                }
            )
            
            if result and 'response' in result:
                try:
                    # Parse JSON response from Ollama
                    response_text = result['response'].strip()
                    # Find JSON in response
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    if json_start >= 0 and json_end > json_start:
                        json_str = response_text[json_start:json_end]
                        alert_data = json.loads(json_str)
                        
                        return self._parse_ollama_alert(alert_data)
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    logger.warning(f"Failed to parse Ollama alert response: {e}")
            
            return None
            
        except Exception as e:
            logger.error(f"Ollama anomaly detection failed: {e}")
            return None

    def _create_detection_prompt(self, measurement_count: int, time_range_hours: float,
                                avg_kbps: float, kbps_std: float,
                                avg_conns: float, conns_std: float,
                                latest_kbps: float, latest_conns: int, latest_packets: int) -> str:
        """Crea el prompt para Ollama basado en los datos de tráfico."""
        return f"""
Analyze the following network traffic measurements to detect if the current traffic is anomalous.

TRAFFIC DATA (Last {measurement_count} measurements over {time_range_hours:.1f} hours):
- Average bandwidth: {avg_kbps:.1f} kbps
- Bandwidth standard deviation: {kbps_std:.1f} kbps
- Average connections: {avg_conns:.1f}
- Connections standard deviation: {conns_std:.1f}
- Latest measurement:
  * Bandwidth: {latest_kbps:.1f} kbps
  * Connections: {latest_conns}
  * Packets: {latest_packets}

DETECTION TASK:
Based on this data, determine:
1. Is the latest traffic measurement anomalous? (true/false)
2. Confidence in the detection (low/medium/high/very_high)
3. Type of anomaly ('volume', 'timing', 'pattern', 'protocol', or 'none')
4. Severity ('low', 'medium', 'high', 'critical')
5. Description of the anomaly
6. Expected value for the anomalous metric
7. Actual value observed
8. Deviation percentage from expected

Respond ONLY with a JSON object in this exact format:
{{
    "is_anomaly": boolean,
    "confidence": "low|medium|high|very_high",
    "anomaly_type": "string",
    "severity": "string",
    "description": "string",
    "expected_value": float or null,
    "actual_value": float or null,
    "deviation_percent": float
}}

Consider these anomaly types:
- volume: Unusual bandwidth usage (too high or too low)
- timing: Unusual timing of traffic (e.g., bursts at odd hours)
- pattern: Deviation from normal traffic patterns
- protocol: Unusual protocol distribution or packet sizes

For severity:
- low: Minor deviation, worth noting
- medium: Notable deviation, may affect performance
- high: Significant deviation, likely indicates issue
- critical: Severe deviation, probable attack or major problem

If not an anomaly, set is_anomaly to false and provide reasonable expected/actual values.
"""

    def _parse_ollama_alert(self, data: Dict[str, Any]) -> TrafficAnomalyAlert:
        """Parsea la alerta de Ollama a nuestro formato."""
        try:
            confidence_map = {
                'low': AnomalyConfidence.LOW,
                'medium': AnomalyConfidence.MEDIUM,
                'high': AnomalyConfidence.HIGH,
                'very_high': AnomalyConfidence.VERY_HIGH
            }
            
            confidence_str = data.get('confidence', 'low').lower()
            confidence = confidence_map.get(confidence_str, AnomalyConfidence.LOW)
            
            severity_map = {
                'low': 'low',
                'medium': 'medium',
                'high': 'high',
                'critical': 'critical'
            }
            severity_str = data.get('severity', 'low').lower()
            severity = severity_map.get(severity_str, 'low')
            
            return TrafficAnomalyAlert(
                is_anomaly=bool(data.get('is_anomaly', False)),
                confidence=confidence,
                anomaly_type=str(data.get('anomaly_type', 'none')),
                severity=severity,
                description=str(data.get('description', 'No description provided'))[:200],
                expected_value=float(data.get('expected_value')) if data.get('expected_value') is not None else None,
                actual_value=float(data.get('actual_value')) if data.get('actual_value') is not None else None,
                deviation_percent=float(max(0.0, data.get('deviation_percent', 0.0))),
                timestamp=datetime.now(),
                model_used=self.config.ollama_model
            )
        except Exception as e:
            logger.error(f"Error parsing Ollama alert: {e}")
            return self._create_error_alert(str(e))

    def _detect_with_heuristics(self) -> TrafficAnomalyAlert:
        """Detección basada en heurísticas cuando Ollama no está disponible."""
        if not self._traffic_history:
            return self._create_insufficient_data_alert()
        
        # Get the latest measurement
        latest = self._traffic_history[-1]
        latest_kbps = latest['kbps']
        latest_conns = latest['connection_count']
        latest_packets = latest['packet_count']
        
        # Calculate baseline from recent history (excluding latest to avoid bias)
        baseline_data = self._traffic_history[-21:-1] if len(self._traffic_history) >= 21 else self._traffic_history[:-1]
        if not baseline_data:
            # Not enough data for baseline, use all but latest
            baseline_data = self._traffic_history[:-1] if len(self._traffic_history) > 1 else []
        
        if not baseline_data:
            return self._create_insufficient_data_alert()
        
        # Calculate baseline statistics
        baseline_kbps = [m['kbps'] for m in baseline_data]
        baseline_conns = [m['connection_count'] for m in baseline_data]
        baseline_packets = [m['packet_count'] for m in baseline_data]
        
        avg_kbps = sum(baseline_kbps) / len(baseline_kbps) if baseline_kbps else 0.0
        avg_conns = sum(baseline_conns) / len(baseline_conns) if baseline_conns else 0.0
        avg_packets = sum(baseline_packets) / len(baseline_packets) if baseline_packets else 0.0
        
        # Calculate standard deviations
        import math
        def calculate_std(values, avg):
            if len(values) < 2:
                return 0.0
            variance = sum((x - avg) ** 2 for x in values) / len(values)
            return math.sqrt(variance)
        
        kbps_std = calculate_std(baseline_kbps, avg_kbps)
        conns_std = calculate_std(baseline_conns, avg_conns)
        packets_std = calculate_std(baseline_packets, avg_packets)
        
        # Check for anomalies in each metric
        anomalies = []
        
        # Check bandwidth anomaly
        if kbps_std > 0:
            kbps_deviation = abs(latest_kbps - avg_kbps) / kbps_std
            if kbps_deviation > self.config.anomaly_threshold_sigma:
                anomalies.append({
                    'type': 'volume',
                    'metric': 'kbps',
                    'expected': avg_kbps,
                    'actual': latest_kbps,
                    'deviation_sigma': kbps_deviation,
                    'description': f"Bandwidth usage {kbps_deviation:.1f}σ from mean ({latest_kbps:.1f} vs {avg_kbps:.1f} kbps)"
                })
        
        # Check connection count anomaly
        if conns_std > 0:
            conns_deviation = abs(latest_conns - avg_conns) / conns_std
            if conns_deviation > self.config.anomaly_threshold_sigma:
                anomalies.append({
                    'type': 'volume',
                    'metric': 'connections',
                    'expected': avg_conns,
                    'actual': latest_conns,
                    'deviation_sigma': conns_deviation,
                    'description': f"Connection count {conns_deviation:.1f}σ from mean ({latest_conns} vs {avg_conns:.1f})"
                })
        
        # Check packet count anomaly
        if packets_std > 0:
            packets_deviation = abs(latest_packets - avg_packets) / packets_std
            if packets_deviation > self.config.anomaly_threshold_sigma:
                anomalies.append({
                    'type': 'volume',
                    'metric': 'packets',
                    'expected': avg_packets,
                    'actual': latest_packets,
                    'deviation_sigma': packets_deviation,
                    'description': f"Packet count {packets_deviation:.1f}σ from mean ({latest_packets} vs {avg_packets:.1f})"
                })
        
        # Determine if any anomaly was found
        is_anomaly = len(anomalies) > 0
        
        if not is_anomaly:
            return TrafficAnomalyAlert(
                is_anomaly=False,
                confidence=AnomalyConfidence.LOW,
                anomaly_type='none',
                severity='low',
                description="Traffic within normal parameters",
                expected_value=None,
                actual_value=None,
                deviation_percent=0.0,
                timestamp=datetime.now(),
                model_used="heuristic_fallback"
            )
        
        # Use the most significant anomaly (highest deviation sigma)
        primary_anomaly = max(anomalies, key=lambda x: x['deviation_sigma'])
        
        # Determine confidence based on deviation and data quality
        deviation_sigma = primary_anomaly['deviation_sigma']
        if deviation_sigma >= 4.0:
            confidence = AnomalyConfidence.VERY_HIGH
        elif deviation_sigma >= 3.0:
            confidence = AnomalyConfidence.HIGH
        elif deviation_sigma >= 2.0:
            confidence = AnomalyConfidence.MEDIUM
        else:
            confidence = AnomalyConfidence.LOW
        
        # Determine severity based on deviation and type
        if deviation_sigma >= 4.0:
            severity = 'critical'
        elif deviation_sigma >= 3.0:
            severity = 'high'
        elif deviation_sigma >= 2.0:
            severity = 'medium'
        else:
            severity = 'low'
        
        # Calculate deviation percentage
        expected = primary_anomaly['expected']
        actual = primary_anomaly['actual']
        if expected != 0:
            deviation_percent = abs(actual - expected) / abs(expected) * 100.0
        else:
            deviation_percent = 0.0 if actual == 0 else 100.0
        
        return TrafficAnomalyAlert(
            is_anomaly=True,
            confidence=confidence,
            anomaly_type=primary_anomaly['type'],
            severity=severity,
            description=primary_anomaly['description'],
            expected_value=expected,
            actual_value=actual,
            deviation_percent=deviation_percent,
            timestamp=datetime.now(),
            model_used="heuristic_fallback"
        )

    def _create_insufficient_data_alert(self) -> TrafficAnomalyAlert:
        """Crea alerta cuando hay datos insuficientes."""
        return TrafficAnomalyAlert(
            is_anomaly=False,
            confidence=AnomalyConfidence.LOW,
            anomaly_type='insufficient_data',
            severity='low',
            description="Insufficient traffic data for anomaly detection",
            expected_value=None,
            actual_value=None,
            deviation_percent=0.0,
            timestamp=datetime.now(),
            model_used="insufficient_data_fallback"
        )

    def _create_error_alert(self, error_msg: str) -> TrafficAnomalyAlert:
        """Crea alerta de error cuando ocurre una excepción."""
        return TrafficAnomalyAlert(
            is_anomaly=False,
            confidence=AnomalyConfidence.LOW,
            anomaly_type='error',
            severity='low',
            description=f"Error in anomaly detection: {error_msg[:50]}...",
            expected_value=None,
            actual_value=None,
            deviation_percent=0.0,
            timestamp=datetime.now(),
            model_used="error_fallback"
        )

    def get_baseline_stats(self) -> Dict[str, Any]:
        """Obtiene las estadísticas de línea de base calculadas."""
        with self._lock:
            if not self._traffic_history:
                return {}
            
            # Use last 50 measurements for baseline
            recent = self._traffic_history[-50:] if len(self._traffic_history) >= 50 else self._traffic_history
            if not recent:
                return {}
            
            kbps_vals = [m['kbps'] for m in recent]
            conns_vals = [m['connection_count'] for m in recent]
            packets_vals = [m['packet_count'] for m in recent]
            
            import math
            def avg_std(values):
                if not values:
                    return 0.0, 0.0
                avg = sum(values) / len(values)
                if len(values) < 2:
                    return avg, 0.0
                variance = sum((x - avg) ** 2 for x in values) / len(values)
                std = math.sqrt(variance)
                return avg, std
            
            kbps_avg, kbps_std = avg_std(kbps_vals)
            conns_avg, conns_std = avg_std(conns_vals)
            packets_avg, packets_std = avg_std(packets_vals)
            
            return {
                'sample_size': len(recent),
                'kbps': {'mean': kbps_avg, 'std': kbps_std},
                'connections': {'mean': conns_avg, 'std': conns_std},
                'packets': {'mean': packets_avg, 'std': packets_std},
                'oldest_sample': min(m['timestamp'] for m in self._traffic_history).isoformat() if self._traffic_history else None,
                'newest_sample': max(m['timestamp'] for m in self._traffic_history).isoformat() if self._traffic_history else None
            }

    def get_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del detector."""
        with self._lock:
            return {
                **self._stats,
                'measurement_history_size': len(self._traffic_history),
                'baseline_stats': self.get_baseline_stats(),
                'last_analysis': self._last_analysis.isoformat() if self._last_analysis else None,
                'last_alert': self._last_alert.__dict__ if self._last_alert else None,
                'is_analyzing': self._is_analyzing
            }

    def reset(self) -> None:
        """Resetea el detector."""
        with self._lock:
            self._traffic_history.clear()
            self._baseline_stats.clear()
            self._last_analysis = None
            self._last_alert = None
            self._stats = {
                'total_checks': 0,
                'anomalies_detected': 0,
                'false_alarms': 0
            }
            logger.info("Traffic Anomaly Detector reset")


def create_traffic_anomaly_detector(config: Optional[TrafficAnomalyConfig] = None) -> TrafficAnomalyDetector:
    """Factory function para crear TrafficAnomalyDetector."""
    return TrafficAnomalyDetector(config=config)