"""
KDP_MASTER - Vigilancia IA Module 3: Pattern Analyzer
=====================================================
Detecta si un canal tiene ciclos de publicación predecibles.
Usa Ollama local para análisis de patrones temporales de publicación.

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
    logger.warning("Ollama not available, using fallback pattern analysis")


class PatternConfidence(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


@dataclass
class PatternAnalysisResult:
    has_pattern: bool
    confidence: PatternConfidence
    pattern_type: str  # 'hourly', 'daily', 'weekly', 'custom'
    pattern_details: Dict[str, Any]
    next_predictions: List[datetime]  # Predicted next publication times
    timestamp: datetime = field(default_factory=datetime.now)
    model_used: str = "fallback"


@dataclass
class PatternAnalyzerConfig:
    ollama_model: str = "deepseek-r1:1.5b"
    min_samples_for_analysis: int = 20
    analysis_window_days: int = 30
    prediction_horizon_hours: int = 24
    update_interval_hours: int = 6
    fallback_enabled: bool = True


class PatternAnalyzer:
    """
    Analista de Patrones de Red
    Detecta si un canal tiene ciclos de publicación predecibles.
    """

    def __init__(self, config: Optional[PatternAnalyzerConfig] = None):
        self.config = config or PatternAnalyzerConfig()
        self._lock = threading.RLock()
        self._publication_history: List[Dict[str, Any]] = []  # Times of publications
        self._last_analysis: Optional[datetime] = None
        self._last_result: Optional[PatternAnalysisResult] = None
        self._is_analyzing = False
        self._ollama_pool = OllamaPool() if OLLAMA_AVAILABLE else None
        self._stats = {
            'total_analyses': 0,
            'patterns_detected': 0,
            'avg_confidence': 0.0
        }

    def add_publication(self, publication_time: datetime, 
                       metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Agrega una publicación al historial para análisis de patrones.

        Args:
            publication_time: Cuando se publicó el contenido
            metadata: Metadatos adicionales (opcional)
        """
        record = {
            'timestamp': publication_time,
            'hour': publication_time.hour,
            'weekday': publication_time.weekday(),  # Monday=0
            'day_of_month': publication_time.day,
            'metadata': metadata or {}
        }

        with self._lock:
            self._publication_history.append(record)
            
            # Keep history manageable
            cutoff = datetime.now() - timedelta(days=self.config.analysis_window_days)
            self._publication_history = [
                p for p in self._publication_history 
                if p['timestamp'] > cutoff
            ]

    def analyze_patterns(self) -> PatternAnalysisResult:
        """
        Analiza el historial de publicaciones para detectar patrones.

        Returns:
            PatternAnalysisResult con el análisis de patrones
        """
        with self._lock:
            # Check if we have enough data
            if len(self._publication_history) < self.config.min_samples_for_analysis:
                return self._create_insufficient_data_result()
            
            # Check if enough time has passed since last analysis
            if (self._last_analysis and 
                (datetime.now() - self._last_analysis).total_seconds() < 
                self.config.update_interval_hours * 3600):
                return self._last_result or self._create_default_result()

            self._is_analyzing = True

        try:
            # Try Ollama analysis first
            if OLLAMA_AVAILABLE and self._ollama_pool:
                result = self._analyze_with_ollama()
                if result:
                    self._update_stats(result)
                    self._last_result = result
                    self._last_analysis = datetime.now()
                    return result
            
            # Fallback to heuristic analysis
            result = self._analyze_with_heuristics()
            self._update_stats(result)
            self._last_result = result
            self._last_analysis = datetime.now()
            
            return result
            
        except Exception as e:
            logger.error(f"Error in pattern analysis: {e}")
            fallback_result = self._create_fallback_result(str(e))
            self._last_result = fallback_result
            self._last_analysis = datetime.now()
            return fallback_result
        finally:
            with self._lock:
                self._is_analyzing = False

    def _analyze_with_ollama(self) -> Optional[PatternAnalysisResult]:
        """Realiza análisis de patrones usando Ollama local."""
        try:
            # Prepare data for Ollama analysis
            # Convert publication times to a format suitable for analysis
            times = [p['timestamp'] for p in self._publication_history]
            
            # Prepare summary statistics
            hours = [p['hour'] for p in self._publication_history]
            weekdays = [p['weekday'] for p in self._publication_history]
            
            from collections import Counter
            hour_counts = Counter(hours)
            weekday_counts = Counter(weekdays)
            
            # Find most common hours and weekdays
            top_hours = [hour for hour, _ in hour_counts.most_common(5)]
            top_weekdays = [weekday for weekday, _ in weekday_counts.most_common(5)]
            
            # Calculate time differences between consecutive publications
            if len(times) >= 2:
                sorted_times = sorted(times)
                diffs = []
                for i in range(1, len(sorted_times)):
                    diff = (sorted_times[i] - sorted_times[i-1]).total_seconds() / 3600  # hours
                    diffs.append(diff)
                avg_diff = sum(diffs) / len(diffs) if diffs else 0
                diff_std = (sum((d - avg_diff) ** 2 for d in diffs) / len(diffs)) ** 0.5 if len(diffs) > 1 else 0
            else:
                avg_diff = 0
                diff_std = 0
            
            prompt = self._create_analysis_prompt(
                publication_count=len(self._publication_history),
                time_range_days=self.config.analysis_window_days,
                top_hours=top_hours,
                top_weekdays=top_weekdays,
                avg_diff_hours=avg_diff,
                diff_std=diff_std,
                recent_publications=[p['timestamp'] for p in self._publication_history[-10:]]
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
                        analysis_data = json.loads(json_str)
                        
                        return self._parse_ollama_analysis(analysis_data)
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    logger.warning(f"Failed to parse Ollama analysis response: {e}")
            
            return None
            
        except Exception as e:
            logger.error(f"Ollama analysis failed: {e}")
            return None

    def _create_analysis_prompt(self, publication_count: int, time_range_days: int,
                               top_hours: List[int], top_weekdays: List[int],
                               avg_diff_hours: float, diff_std: float,
                               recent_publications: List[datetime]) -> str:
        """Crea el prompt para Ollama basado en los datos de publicación."""
        # Format recent publications
        recent_times_str = ", ".join([
            dt.strftime("%Y-%m-%d %H:%M") for dt in recent_publications[-5:]
        ])
        
        return f"""
Analyze the following publication history to detect if there are predictable patterns in content publication.

PUBLICATION DATA:
- Total publications in last {time_range_days} days: {publication_count}
- Most common hours of day: {top_hours} (0-23)
- Most common days of week: {top_weekdays} (0-6 where Monday=0)
- Average time between publications: {avg_diff_hours:.1f} hours
- Standard deviation of intervals: {diff_std:.1f} hours
- Recent publication times: {recent_times_str}

ANALYSIS TASK:
Based on this data, determine:
1. Is there a predictable pattern in publication times? (true/false)
2. Confidence in the analysis (low/medium/high/very_high)
3. Type of pattern detected ('hourly', 'daily', 'weekly', 'custom', or 'none')
4. Details of the pattern (if any)
5. Predicted next publication times (up to 5 predictions in the next {self.config.prediction_horizon_hours} hours)

Respond ONLY with a JSON object in this exact format:
{{
    "has_pattern": boolean,
    "confidence": "low|medium|high|very_high",
    "pattern_type": "string",
    "pattern_details": {{
        "description": "string",
        "interval_hours": float or null,
        "preferred_hours": [integer, ...],
        "preferred_weekdays": [integer, ...],
        "cycle_length": "string description"
    }},
    "next_predictions": ["ISO 8601 timestamp strings", ...],
    "model_used": "ollama"
}}

Consider these pattern types:
- Hourly: Publications every N hours (e.g., every 6 hours)
- Daily: Publications at specific times each day
- Weekly: Publications on specific days/times each week
- Custom: More complex patterns (e.g., every Monday and Thursday at 9am)
- No pattern: Publications appear random

For next_predictions, provide up to 5 predicted publication times in ISO 8601 format.
"""

    def _parse_ollama_analysis(self, data: Dict[str, Any]) -> PatternAnalysisResult:
        """Parsea el análisis de Ollama a nuestro formato."""
        try:
            confidence_map = {
                'low': PatternConfidence.LOW,
                'medium': PatternConfidence.MEDIUM,
                'high': PatternConfidence.HIGH,
                'very_high': PatternConfidence.VERY_HIGH
            }
            
            confidence_str = data.get('confidence', 'low').lower()
            confidence = confidence_map.get(confidence_str, PatternConfidence.LOW)
            
            # Parse next_predictions if provided
            next_predictions = []
            for pred_str in data.get('next_predictions', []):
                try:
                    # Try to parse ISO format
                    dt = datetime.fromisoformat(pred_str.replace('Z', '+00:00'))
                    next_predictions.append(dt)
                except Exception:
                    # Skip invalid dates
                    pass
            
            return PatternAnalysisResult(
                has_pattern=bool(data.get('has_pattern', False)),
                confidence=confidence,
                pattern_type=str(data.get('pattern_type', 'none')),
                pattern_details=data.get('pattern_details', {}),
                next_predictions=next_predictions[:5],  # Max 5 predictions
                timestamp=datetime.now(),
                model_used=self.config.ollama_model
            )
        except Exception as e:
            logger.error(f"Error parsing Ollama analysis: {e}")
            return self._create_fallback_analysis(str(e))

    def _analyze_with_heuristics(self) -> PatternAnalysisResult:
        """Análisis basado en heurísticas cuando Ollama no está disponible."""
        # Analyze hourly patterns
        hours = [p['hour'] for p in self._publication_history]
        from collections import Counter
        hour_counts = Counter(hours)
        peak_hours = [hour for hour, count in hour_counts.items() 
                     if count >= max(1, len(self._publication_history) * 0.1)]  # At least 10% of publications
        
        # Analyze weekly patterns
        weekdays = [p['weekday'] for p in self._publication_history]
        weekday_counts = Counter(weekdays)
        peak_weekdays = [day for day, count in weekday_counts.items() 
                        if count >= max(1, len(self._publication_history) * 0.1)]
        
        # Analyze time intervals
        if len(self._publication_history) >= 2:
            sorted_times = sorted([p['timestamp'] for p in self._publication_history])
            diffs = []
            for i in range(1, len(sorted_times)):
                diff = (sorted_times[i] - sorted_times[i-1]).total_seconds() / 3600  # hours
                diffs.append(diff)
            
            if diffs:
                avg_diff = sum(diffs) / len(diffs)
                # Check if intervals are consistent (low standard deviation)
                if len(diffs) > 1:
                    import math
                    variance = sum((d - avg_diff) ** 2 for d in diffs) / len(diffs)
                    std_dev = math.sqrt(variance)
                    is_regular = std_diff < (avg_diff * 0.3)  # Less than 30% variation
                else:
                    is_regular = True
                    std_dev = 0
            else:
                avg_diff = 0
                std_dev = 0
                is_regular = False
        else:
            avg_diff = 0
            std_dev = 0
            is_regular = False
        
        # Determine if there's a pattern
        has_pattern = (
            len(peak_hours) > 0 or 
            len(peak_weekdays) > 0 or 
            is_regular
        )
        
        # Determine pattern type
        pattern_type = 'none'
        pattern_details = {}
        
        if is_regular and avg_diff > 0:
            pattern_type = 'hourly'
            pattern_details = {
                'description': f'Publications approximately every {avg_diff:.1f} hours',
                'interval_hours': avg_diff,
                'std_dev_hours': std_dev
            }
        elif len(peak_hours) > 0:
            pattern_type = 'daily'
            pattern_details = {
                'description': f'Publications peak at hours: {sorted(peak_hours)}',
                'preferred_hours': sorted(peak_hours)
            }
        elif len(peak_weekdays) > 0:
            pattern_type = 'weekly'
            day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            pattern_details = {
                'description': f'Publications peak on weekdays: {[day_names[d] for d in sorted(peak_weekdays)]}',
                'preferred_weekdays': sorted(peak_weekdays)
            }
        else:
            pattern_type = 'custom'
            pattern_details = {
                'description': 'Complex temporal pattern detected',
                'peak_hours': sorted(peak_hours),
                'peak_weekdays': sorted(peak_weekdays)
            }
        
        # Generate next predictions based on pattern
        next_predictions = self._generate_heuristic_predictions(
            pattern_type, pattern_details, 
            sorted([p['timestamp'] for p in self._publication_history])[-5:] if self._publication_history else []
        )
        
        # Determine confidence
        if len(self._publication_history) >= 50:
            confidence = PatternConfidence.HIGH
        elif len(self._publication_history) >= 20:
            confidence = PatternConfidence.MEDIUM
        else:
            confidence = PatternConfidence.LOW
        
        # Adjust confidence based on pattern strength
        if pattern_type == 'none':
            confidence = PatternConfidence.LOW
        elif is_regular and std_dev < (avg_diff * 0.2):  # Very regular
            confidence = PatternConfidence.VERY_HIGH
        elif len(peak_hours) >= 3 or len(peak_weekdays) >= 3:
            confidence = PatternConfidence.HIGH
        
        return PatternAnalysisResult(
            has_pattern=has_pattern,
            confidence=confidence,
            pattern_type=pattern_type,
            pattern_details=pattern_details,
            next_predictions=next_predictions,
            timestamp=datetime.now(),
            model_used="heuristic_fallback"
        )

    def _generate_heuristic_predictions(self, pattern_type: str, 
                                      pattern_details: Dict[str, Any],
                                      recent_times: List[datetime]) -> List[datetime]:
        """Genera predicciones de próximas publicaciones basado en el patrón."""
        predictions = []
        now = datetime.now()
        
        if not recent_times:
            # Default predictions: next few hours
            for i in range(1, 6):
                predictions.append(now + timedelta(hours=i))
            return predictions
        
        last_time = recent_times[-1]
        
        if pattern_type == 'hourly':
            interval = pattern_details.get('interval_hours', 1.0)
            for i in range(1, 6):
                predictions.append(last_time + timedelta(hours=interval * i))
        
        elif pattern_type == 'daily':
            preferred_hours = pattern_details.get('preferred_hours', [last_time.hour])
            # Generate predictions for the next few days at preferred hours
            days_ahead = 0
            while len(predictions) < 5 and days_ahead < 7:
                for hour in preferred_hours:
                    pred_time = (last_time + timedelta(days=days_ahead)).replace(
                        hour=hour, minute=0, second=0, microsecond=0
                    )
                    if pred_time > now:
                        predictions.append(pred_time)
                days_ahead += 1
        
        elif pattern_type == 'weekly':
            preferred_weekdays = pattern_details.get('preferred_weekdays', [last_time.weekday()])
            preferred_hours = pattern_details.get('preferred_hours', [last_time.hour])
            # Generate predictions for the next few weeks
            days_ahead = 0
            while len(predictions) < 5 and days_ahead < 30:
                current_date = last_time + timedelta(days=days_ahead)
                if current_date.weekday() in preferred_weekdays:
                    for hour in preferred_hours:
                        pred_time = current_date.replace(
                            hour=hour, minute=0, second=0, microsecond=0
                        )
                        if pred_time > now:
                            predictions.append(pred_time)
                days_ahead += 1
        
        else:  # custom or none
            # Simple fallback: predict next few hours
            for i in range(1, 6):
                predictions.append(last_time + timedelta(hours=i))
        
        # Ensure predictions are in the future and sorted
        predictions = [p for p in predictions if p > now]
        predictions.sort()
        return predictions[:5]  # Max 5 predictions

    def _update_stats(self, result: PatternAnalysisResult) -> None:
        """Actualiza estadísticas internas."""
        with self._lock:
            self._stats['total_analyses'] += 1
            if result.has_pattern:
                self._stats['patterns_detected'] += 1
            
            # Update average confidence
            confidence_values = {
                PatternConfidence.LOW: 1,
                PatternConfidence.MEDIUM: 2,
                PatternConfidence.HIGH: 3,
                PatternConfidence.VERY_HIGH: 4
            }
            current_confidence_val = confidence_values.get(result.confidence, 1)
            total = self._stats['total_analyses']
            current_avg = self._stats['avg_confidence']
            self._stats['avg_confidence'] = (
                (current_avg * (total - 1) + current_confidence_val) / total
            )

    def _create_insufficient_data_result(self) -> PatternAnalysisResult:
        """Crea resultado cuando hay datos insuficientes."""
        return PatternAnalysisResult(
            has_pattern=False,
            confidence=PatternConfidence.LOW,
            pattern_type='none',
            pattern_details={'description': 'Insufficient data for pattern analysis'},
            next_predictions=[],
            timestamp=datetime.now(),
            model_used='insufficient_data_fallback'
        )

    def _create_default_result(self) -> PatternAnalysisResult:
        """Crea resultado por defecto."""
        return PatternAnalysisResult(
            has_pattern=False,
            confidence=PatternConfidence.LOW,
            pattern_type='none',
            pattern_details={'description': 'No significant pattern detected'},
            next_predictions=[],
            timestamp=datetime.now(),
            model_used='default_fallback'
        )

    def _create_fallback_result(self, error_msg: str) -> PatternAnalysisResult:
        """Crea resultado de fallback cuando hay errores."""
        return PatternAnalysisResult(
            has_pattern=False,
            confidence=PatternConfidence.LOW,
            pattern_type='error',
            pattern_details={'description': f'Analysis error: {error_msg[:50]}...'},
            next_predictions=[],
            timestamp=datetime.now(),
            model_used='error_fallback'
        )

    def get_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del analizador."""
        with self._lock:
            return {
                **self._stats,
                'publication_history_size': len(self._publication_history),
                'last_analysis': self._last_analysis.isoformat() if self._last_analysis else None,
                'last_result': self._last_result.__dict__ if self._last_result else None,
                'is_analyzing': self._is_analyzing
            }

    def reset(self) -> None:
        """Resetea el analizador."""
        with self._lock:
            self._publication_history.clear()
            self._last_analysis = None
            self._last_result = None
            self._stats = {
                'total_analyses': 0,
                'patterns_detected': 0,
                'avg_confidence': 0.0
            }
            logger.info("Pattern Analyzer reset")


def create_pattern_analyzer(config: Optional[PatternAnalyzerConfig] = None) -> PatternAnalyzer:
    """Factory function para crear PatternAnalyzer."""
    return PatternAnalyzer(config=config)