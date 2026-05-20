"""
KDP_MASTER - Vigilancia IA Module 1: IP Block Predictor
======================================================
Predice baneos por patrones de respuesta y sugiere acciones preventivas.
Usa Ollama local para análisis de patrones de respuestas HTTP.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import time
import logging
import threading
import json
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)

try:
    from app.core.ollama_pool import OllamaPool
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    logger.warning("Ollama not available, using fallback prediction")


class PredictionConfidence(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


@dataclass
class IPBlockPrediction:
    will_be_blocked: bool
    confidence: PredictionConfidence
    probability: float  # 0.0 to 1.0
    time_to_block_minutes: Optional[int]
    suggested_actions: List[str]
    risk_factors: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    model_used: str = "fallback"


@dataclass
class IPBlockPredictorConfig:
    ollama_model: str = "deepseek-r1:1.5b"
    prediction_window_minutes: int = 60
    min_samples_for_prediction: int = 10
    history_size: int = 100
    update_interval_seconds: int = 30
    fallback_enabled: bool = True


class IPBlockPredictor:
    """
    Predictor de Bloqueo de IP
    Predice baneos por patrones de respuesta usando IA local (Ollama).
    """

    def __init__(self, config: Optional[IPBlockPredictorConfig] = None):
        self.config = config or IPBlockPredictorConfig()
        self._lock = threading.RLock()
        self._response_history: List[Dict[str, Any]] = []
        self._block_history: List[Dict[str, Any]] = []
        self._last_prediction: Optional[IPBlockPrediction] = None
        self._last_prediction_time: Optional[datetime] = None
        self._is_analyzing = False
        self._ollama_pool = OllamaPool() if OLLAMA_AVAILABLE else None
        self._stats = {
            'total_predictions': 0,
            'accurate_predictions': 0,
            'false_positives': 0,
            'false_negatives': 0
        }

    def add_response_data(self, status_code: int, response_time_ms: float, 
                         url: str, headers: Optional[Dict[str, str]] = None) -> None:
        """
        Agrega datos de respuesta para análisis predictivo.

        Args:
            status_code: Código de estado HTTP
            response_time_ms: Tiempo de respuesta en milisegundos
            url: URL de la petición
            headers: Headers de respuesta (opcional)
        """
        data_point = {
            'timestamp': datetime.now(),
            'status_code': status_code,
            'response_time_ms': response_time_ms,
            'url': url,
            'headers': headers or {},
            'is_error': status_code >= 400,
            'is_block_candidate': status_code in [403, 429, 502, 503, 504]
        }

        with self._lock:
            self._response_history.append(data_point)
            
            # Keep history size manageable
            if len(self._response_history) > self.config.history_size:
                self._response_history.pop(0)
            
            # Track actual blocks for accuracy measurement
            if status_code in [403, 429]:
                block_event = {
                    'timestamp': datetime.now(),
                    'status_code': status_code,
                    'url': url
                }
                self._block_history.append(block_event)
                
                # Keep block history manageable
                if len(self._block_history) > 50:
                    self._block_history.pop(0)

    def predict_block_risk(self) -> IPBlockPrediction:
        """
        Predice el riesgo de bloqueo basado en patrones históricos.

        Returns:
            IPBlockPrediction con el análisis de riesgo
        """
        with self._lock:
            # Check if we have enough data
            if len(self._response_history) < self.config.min_samples_for_prediction:
                return self._create_insufficient_data_prediction()
            
            # Check if enough time has passed since last prediction
            if (self._last_prediction_time and 
                (datetime.now() - self._last_prediction_time).total_seconds() < 
                self.config.update_interval_seconds):
                return self._last_prediction or self._create_default_prediction()

            self._is_analyzing = True

        try:
            # Try Ollama prediction first
            if OLLAMA_AVAILABLE and self._ollama_pool:
                prediction = self._predict_with_ollama()
                if prediction:
                    self._update_stats(prediction, correct=None)  # Will be updated later
                    self._last_prediction = prediction
                    self._last_prediction_time = datetime.now()
                    return prediction
            
            # Fallback to heuristic prediction
            prediction = self._predict_with_heuristics()
            self._update_stats(prediction, correct=None)
            self._last_prediction = prediction
            self._last_prediction_time = datetime.now()
            
            return prediction
            
        except Exception as e:
            logger.error(f"Error in IP block prediction: {e}")
            fallback_pred = self._create_fallback_prediction(str(e))
            self._last_prediction = fallback_pred
            self._last_prediction_time = datetime.now()
            return fallback_pred
        finally:
            with self._lock:
                self._is_analyzing = False

    def _predict_with_ollama(self) -> Optional[IPBlockPrediction]:
        """Realiza predicción usando Ollama local."""
        try:
            # Prepare data for Ollama analysis
            recent_data = self._response_history[-20:]  # Last 20 samples
            block_rate = self._calculate_recent_block_rate()
            avg_response_time = self._calculate_avg_response_time()
            error_rate = self._calculate_error_rate()
            
            prompt = self._create_prediction_prompt(
                recent_data=recent_data,
                block_rate=block_rate,
                avg_response_time=avg_response_time,
                error_rate=error_rate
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
                        prediction_data = json.loads(json_str)
                        
                        return self._parse_ollama_prediction(prediction_data)
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    logger.warning(f"Failed to parse Ollama response: {e}")
            
            return None
            
        except Exception as e:
            logger.error(f"Ollama prediction failed: {e}")
            return None

    def _create_prediction_prompt(self, recent_data: List[Dict], 
                                 block_rate: float, avg_response_time: float, 
                                 error_rate: float) -> str:
        """Crea el prompt para Ollama basado en los datos recientes."""
        return f"""
Analyze the following HTTP response patterns to predict if an IP address will be blocked (403/429) in the next {self.config.prediction_window_minutes} minutes.

RECENT DATA ({len(recent_data)} samples):
- Block rate (403/429): {block_rate:.2%}
- Average response time: {avg_response_time:.1f}ms
- Error rate (4xx/5xx): {error_rate:.2%}
- Recent status codes: {[d['status_code'] for d in recent_data[-10:]]}
- Recent response times: {[f"{d['response_time_ms']:.0f}ms" for d in recent_data[-5:]]}

PREDICTION TASK:
Based on these patterns, predict:
1. Will the IP be blocked in the next {self.config.prediction_window_minutes} minutes? (true/false)
2. Confidence level (low/medium/high/very_high)
3. Probability (0.0 to 1.0)
4. Estimated time to block in minutes (if likely)
3. Top 3 risk factors observed
4. Suggested preventive actions (max 3)

Respond ONLY with a JSON object in this exact format:
{{
    "will_be_blocked": boolean,
    "confidence": "low|medium|high|very_high",
    "probability": float,
    "time_to_block_minutes": integer or null,
    "risk_factors": ["string", "string", "string"],
    "suggested_actions": ["string", "string", "string"]
}}

Consider these indicators:
- Increasing 429/403 rates
- Rising response times
- Patterns of rate limiting
- Unusual response patterns
- Header patterns suggesting blocking
"""

    def _parse_ollama_prediction(self, data: Dict[str, Any]) -> IPBlockPrediction:
        """Parsea la predicción de Ollama a nuestro formato."""
        try:
            confidence_map = {
                'low': PredictionConfidence.LOW,
                'medium': PredictionConfidence.MEDIUM,
                'high': PredictionConfidence.HIGH,
                'very_high': PredictionConfidence.VERY_HIGH
            }
            
            confidence_str = data.get('confidence', 'low').lower()
            confidence = confidence_map.get(confidence_str, PredictionConfidence.LOW)
            
            return IPBlockPrediction(
                will_be_blocked=bool(data.get('will_be_blocked', False)),
                confidence=confidence,
                probability=float(max(0.0, min(1.0, data.get('probability', 0.0)))),
                time_to_block_minutes=int(data.get('time_to_block_minutes')) if data.get('time_to_block_minutes') is not None else None,
                suggested_actions=list(data.get('suggested_actions', []))[:3],  # Max 3
                risk_factors=list(data.get('risk_factors', []))[:3],  # Max 3
                timestamp=datetime.now(),
                model_used=self.config.ollama_model
            )
        except Exception as e:
            logger.error(f"Error parsing Ollama prediction: {e}")
            return self._create_fallback_prediction(str(e))

    def _predict_with_heuristics(self) -> IPBlockPrediction:
        """Predicción basada en heurísticas cuando Ollama no está disponible."""
        block_rate = self._calculate_recent_block_rate()
        avg_response_time = self._calculate_avg_response_time()
        error_rate = self._calculate_error_rate()
        time_pattern = self._analyze_time_patterns()
        
        # Heuristic scoring
        score = 0.0
        risk_factors = []
        
        # Block rate factor
        if block_rate > 0.1:  # More than 10% block rate
            score += 0.3
            risk_factors.append(f"High block rate: {block_rate:.1%}")
        elif block_rate > 0.05:  # More than 5%
            score += 0.15
            risk_factors.append(f"Elevated block rate: {block_rate:.1%}")
        
        # Response time factor
        if avg_response_time > 5000:  # >5 seconds
            score += 0.25
            risk_factors.append(f"Very slow responses: {avg_response_time:.0f}ms")
        elif avg_response_time > 2000:  # >2 seconds
            score += 0.1
            risk_factors.append(f"Slow responses: {avg_response_time:.0f}ms")
        
        # Error rate factor
        if error_rate > 0.3:  # >30% errors
            score += 0.2
            risk_factors.append(f"High error rate: {error_rate:.1%}")
        elif error_rate > 0.15:  # >15%
            score += 0.1
            risk_factors.append(f"Elevated error rate: {error_rate:.1%}")
        
        # Time pattern factor
        if time_pattern.get('increasing_blocks', False):
            score += 0.2
            risk_factors.append("Increasing block pattern detected")
        
        if time_pattern.get('response_time_spiking', False):
            score += 0.15
            risk_factors.append("Response time spiking pattern")
        
        # Determine prediction
        will_be_blocked = score > 0.4
        probability = min(0.95, max(0.05, score))
        
        if probability >= 0.8:
            confidence = PredictionConfidence.VERY_HIGH
        elif probability >= 0.6:
            confidence = PredictionConfidence.HIGH
        elif probability >= 0.4:
            confidence = PredictionConfidence.MEDIUM
        else:
            confidence = PredictionConfidence.LOW
        
        # Suggested actions based on risk factors
        suggested_actions = self._generate_heuristic_suggestions(risk_factors, score)
        
        # Time to block estimation
        time_to_block = None
        if will_be_blocked and probability > 0.5:
            # Simple estimation: higher probability = sooner block
            time_to_block = max(5, int((1.0 - probability) * 120))  # 5-120 minutes
        
        return IPBlockPrediction(
            will_be_blocked=will_be_blocked,
            confidence=confidence,
            probability=probability,
            time_to_block_minutes=time_to_block,
            suggested_actions=suggested_actions,
            risk_factors=risk_factors,
            timestamp=datetime.now(),
            model_used="heuristic_fallback"
        )

    def _calculate_recent_block_rate(self) -> float:
        """Calcula la tasa de bloqueo reciente."""
        if not self._response_history:
            return 0.0
        
        recent = self._response_history[-20:] if len(self._response_history) >= 20 else self._response_history
        blocks = sum(1 for d in recent if d['is_block_candidate'])
        return blocks / len(recent)

    def _calculate_avg_response_time(self) -> float:
        """Calcula el tiempo promedio de respuesta reciente."""
        if not self._response_history:
            return 0.0
        
        recent = self._response_history[-20:] if len(self._response_history) >= 20 else self._response_history
        times = [d['response_time_ms'] for d in recent if d['response_time_ms'] > 0]
        return sum(times) / len(times) if times else 0.0

    def _calculate_error_rate(self) -> float:
        """Calcula la tasa de errores reciente."""
        if not self._response_history:
            return 0.0
        
        recent = self._response_history[-20:] if len(self._response_history) >= 20 else self._response_history
        errors = sum(1 for d in recent if d['is_error'])
        return errors / len(recent)

    def _analyze_time_patterns(self) -> Dict[str, bool]:
        """Analiza patrones temporales en los datos."""
        if len(self._response_history) < 10:
            return {'increasing_blocks': False, 'response_time_spiking': False}
        
        recent = self._response_history[-10:]
        older = self._response_history[-20:-10] if len(self._response_history) >= 20 else []
        
        if not older:
            return {'increasing_blocks': False, 'response_time_spiking': False}
        
        # Check for increasing block rate
        recent_blocks = sum(1 for d in recent if d['is_block_candidate'])
        older_blocks = sum(1 for d in older if d['is_block_candidate'])
        recent_rate = recent_blocks / len(recent)
        older_rate = older_blocks / len(older)
        increasing_blocks = recent_rate > older_rate * 1.5  # 50% increase
        
        # Check for response time spiking
        recent_times = [d['response_time_ms'] for d in recent if d['response_time_ms'] > 0]
        older_times = [d['response_time_ms'] for d in older if d['response_time_ms'] > 0]
        
        if recent_times and older_times:
            recent_avg = sum(recent_times) / len(recent_times)
            older_avg = sum(older_times) / len(older_times)
            spiking = recent_avg > older_avg * 2.0  # 100% increase
        else:
            spiking = False
        
        return {
            'increasing_blocks': increasing_blocks,
            'response_time_spiking': spiking
        }

    def _generate_heuristic_suggestions(self, risk_factors: List[str], score: float) -> List[str]:
        """Genera sugerencias basadas en los factores de riesgo."""
        suggestions = []
        
        if any('block rate' in rf.lower() for rf in risk_factors):
            suggestions.append("Increase delay between requests")
            suggestions.append("Rotate proxy or IP address")
        
        if any('response time' in rf.lower() for rf in risk_factors):
            suggestions.append("Implement exponential backoff")
            suggestions.append("Reduce request frequency")
        
        if any('error rate' in rf.lower() for rf in risk_factors):
            suggestions.append("Implement retry logic with jitter")
            suggestions.append("Validate requests before sending")
        
        if not suggestions:
            suggestions.append("Monitor response patterns closely")
            suggestions.append("Prepare for potential IP rotation")
            if score > 0.3:
                suggestions.append("Consider preventive IP rotation")
        
        return suggestions[:3]  # Max 3 suggestions

    def _create_insufficient_data_prediction(self) -> IPBlockPrediction:
        """Crea predicción cuando hay datos insuficientes."""
        return IPBlockPrediction(
            will_be_blocked=False,
            confidence=PredictionConfidence.LOW,
            probability=0.1,
            time_to_block_minutes=None,
            suggested_actions=["Collect more response data for accurate prediction"],
            risk_factors=["Insufficient historical data"],
            timestamp=datetime.now(),
            model_used="insufficient_data_fallback"
        )

    def _create_default_prediction(self) -> IPBlockPrediction:
        """Crea predicción por defecto."""
        return IPBlockPrediction(
            will_be_blocked=False,
            confidence=PredictionConfidence.LOW,
            probability=0.05,
            time_to_block_minutes=None,
            suggested_actions=["Continue normal monitoring"],
            risk_factors=["No significant risk indicators"],
            timestamp=datetime.now(),
            model_used="default_fallback"
        )

    def _create_fallback_prediction(self, error_msg: str) -> IPBlockPrediction:
        """Crea predicción de fallback cuando hay errores."""
        return IPBlockPrediction(
            will_be_blocked=False,
            confidence=PredictionConfidence.LOW,
            probability=0.0,
            time_to_block_minutes=None,
            suggested_actions=["Check system logs for prediction errors"],
            risk_factors=[f"Prediction system error: {error_msg[:50]}..."],
            timestamp=datetime.now(),
            model_used="error_fallback"
        )

    def update_prediction_accuracy(self, actual_blocked: bool) -> None:
        """
        Actualiza la precisión de la predicción basada en lo que realmente sucedió.

        Args:
            actual_blocked: Si la IP fue realmente bloqueada
        """
        with self._lock:
            if self._last_prediction is None:
                return
            
            predicted = self._last_prediction.will_be_blocked
            
            self._stats['total_predictions'] += 1
            
            if predicted == actual_blocked:
                self._stats['accurate_predictions'] += 1
            else:
                if predicted and not actual_blocked:
                    self._stats['false_positives'] += 1
                elif not predicted and actual_blocked:
                    self._stats['false_negatives'] += 1
            
            logger.debug(f"Updated prediction accuracy: predicted={predicted}, actual={actual_blocked}")

    def get_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del predictor."""
        with self._lock:
            total = self._stats['total_predictions']
            accuracy = self._stats['accurate_predictions'] / total if total > 0 else 0
            return {
                **self._stats,
                'accuracy_rate': accuracy,
                'history_size': len(self._response_history),
                'block_history_size': len(self._block_history),
                'last_prediction': self._last_prediction.__dict__ if self._last_prediction else None,
                'is_analyzing': self._is_analyzing
            }

    def reset(self) -> None:
        """Resetea el predictor."""
        with self._lock:
            self._response_history.clear()
            self._block_history.clear()
            self._last_prediction = None
            self._last_prediction_time = None
            self._stats = {
                'total_predictions': 0,
                'accurate_predictions': 0,
                'false_positives': 0,
                'false_negatives': 0
            }
            logger.info("IP Block Predictor reset")


def create_ip_block_predictor(config: Optional[IPBlockPredictorConfig] = None) -> IPBlockPredictor:
    """Factory function para crear IPBlockPredictor."""
    return IPBlockPredictor(config=config)