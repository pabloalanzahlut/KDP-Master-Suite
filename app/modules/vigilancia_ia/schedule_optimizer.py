"""
KDP_MASTER - Vigilancia IA Module 2: Schedule Optimizer
======================================================
Sugiere mejores horas para vigilar basándose en historial de éxito.
Usa Ollama local para análisis de patrones temporales de disponibilidad.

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
    logger.warning("Ollama not available, using fallback optimization")


class OptimizationConfidence(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class ScheduleRecommendation:
    recommended_hours: List[int]  # 0-23 hours of day
    recommended_days: List[int]   # 0-6 (Monday=0)
    confidence: OptimizationConfidence
    success_rate_improvement: float  # Expected improvement %
    reasoning: str
    timestamp: datetime = field(default_factory=datetime.now)
    model_used: str = "fallback"


@dataclass
class ScheduleOptimizerConfig:
    ollama_model: str = "deepseek-r1:1.5b"
    analysis_window_days: int = 7
    min_samples_per_hour: int = 5
    update_interval_hours: int = 6
    fallback_enabled: bool = True


class ScheduleOptimizer:
    """
    Optimizador de Horario de Vigilancia
    Sugiere mejores horas para vigilar basándose en historial de éxito.
    """

    def __init__(self, config: Optional[ScheduleOptimizerConfig] = None):
        self.config = config or ScheduleOptimizerConfig()
        self._lock = threading.RLock()
        self._success_history: List[Dict[str, Any]] = []  # Successful vigilance periods
        self._failure_history: List[Dict[str, Any]] = []  # Failed vigilance periods
        self._hourly_stats: Dict[int, Dict[str, Any]] = {}  # hour -> stats
        self._daily_stats: Dict[int, Dict[str, Any]] = {}   # day of week -> stats
        self._last_optimization: Optional[datetime] = None
        self._last_recommendation: Optional[ScheduleRecommendation] = None
        self._is_analyzing = False
        self._ollama_pool = OllamaPool() if OLLAMA_AVAILABLE else None
        self._stats = {
            'total_optimizations': 0,
            'recommendations_applied': 0,
            'avg_improvement': 0.0
        }

    def record_vigilance_result(self, start_time: datetime, end_time: datetime,
                               success: bool, metrics: Optional[Dict[str, Any]] = None) -> None:
        """
        Registra el resultado de un período de vigilancia para análisis.

        Args:
            start_time: Cuando comenzó la vigilancia
            end_time: Cuando terminó la vigilancia
            success: Si la vigilancia fue exitosa
            metrics: Métricas adicionales (opcional)
        """
        record = {
            'start_time': start_time,
            'end_time': end_time,
            'duration_minutes': (end_time - start_time).total_seconds() / 60,
            'success': success,
            'start_hour': start_time.hour,
            'start_weekday': start_time.weekday(),  # Monday=0
            'metrics': metrics or {}
        }

        with self._lock:
            if success:
                self._success_history.append(record)
            else:
                self._failure_history.append(record)
            
            # Update hourly stats
            hour = start_time.hour
            if hour not in self._hourly_stats:
                self._hourly_stats[hour] = {
                    'success_count': 0,
                    'total_count': 0,
                    'total_duration': 0.0,
                    'success_rate': 0.0
                }
            
            stats = self._hourly_stats[hour]
            stats['total_count'] += 1
            stats['total_duration'] += record['duration_minutes']
            if success:
                stats['success_count'] += 1
            stats['success_rate'] = stats['success_count'] / stats['total_count']
            
            # Update daily stats
            weekday = start_time.weekday()
            if weekday not in self._daily_stats:
                self._daily_stats[weekday] = {
                    'success_count': 0,
                    'total_count': 0,
                    'total_duration': 0.0,
                    'success_rate': 0.0
                }
            
            day_stats = self._daily_stats[weekday]
            day_stats['total_count'] += 1
            day_stats['total_duration'] += record['duration_minutes']
            if success:
                day_stats['success_count'] += 1
            day_stats['success_rate'] = day_stats['success_count'] / day_stats['total_count']
            
            # Keep history manageable
            max_history = 1000
            if len(self._success_history) > max_history:
                self._success_history = self._success_history[-max_history:]
            if len(self._failure_history) > max_history:
                self._failure_history = self._failure_history[-max_history:]

    def get_optimal_schedule(self) -> ScheduleRecommendation:
        """
        Obtiene la recomendación de horario óptimo basada en análisis histórico.

        Returns:
            ScheduleRecommendation con el horario óptimo sugerido
        """
        with self._lock:
            # Check if we have enough data
            total_samples = len(self._success_history) + len(self._failure_history)
            if total_samples < 10:  # Minimum samples for meaningful analysis
                return self._create_insufficient_data_recommendation()
            
            # Check if enough time has passed since last optimization
            if (self._last_optimization and 
                (datetime.now() - self._last_optimization).total_seconds() < 
                self.config.update_interval_hours * 3600):
                return self._last_recommendation or self._create_default_recommendation()

            self._is_analyzing = True

        try:
            # Try Ollama optimization first
            if OLLAMA_AVAILABLE and self._ollama_pool:
                recommendation = self._optimize_with_ollama()
                if recommendation:
                    self._stats['total_optimizations'] += 1
                    self._last_recommendation = recommendation
                    self._last_optimization = datetime.now()
                    return recommendation
            
            # Fallback to heuristic optimization
            recommendation = self._optimize_with_heuristics()
            self._stats['total_optimizations'] += 1
            self._last_recommendation = recommendation
            self._last_optimization = datetime.now()
            
            return recommendation
            
        except Exception as e:
            logger.error(f"Error in schedule optimization: {e}")
            fallback_rec = self._create_fallback_recommendation(str(e))
            self._last_recommendation = fallback_rec
            self._last_optimization = datetime.now()
            return fallback_rec
        finally:
            with self._lock:
                self._is_analyzing = False

    def _optimize_with_ollama(self) -> Optional[ScheduleRecommendation]:
        """Realiza optimización usando Ollama local."""
        try:
            # Prepare data for Ollama analysis
            hourly_success_rates = {hour: stats['success_rate'] 
                                  for hour, stats in self._hourly_stats.items()
                                  if stats['total_count'] >= self.config.min_samples_per_hour}
            
            daily_success_rates = {day: stats['success_rate'] 
                                 for day, stats in self._daily_stats.items()
                                 if stats['total_count'] >= self.config.min_samples_per_hour}
            
            # Get recent trends
            recent_success = self._success_history[-20:] if len(self._success_history) >= 20 else self._success_history
            recent_failures = self._failure_history[-20:] if len(self._failure_history) >= 20 else self._failure_history
            
            prompt = self._create_optimization_prompt(
                hourly_success_rates=hourly_success_rates,
                daily_success_rates=daily_success_rates,
                recent_success_count=len(recent_success),
                recent_failure_count=len(recent_failures)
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
                        optimization_data = json.loads(json_str)
                        
                        return self._parse_ollama_optimization(optimization_data)
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    logger.warning(f"Failed to parse Ollama optimization response: {e}")
            
            return None
            
        except Exception as e:
            logger.error(f"Ollama optimization failed: {e}")
            return None

    def _create_optimization_prompt(self, hourly_success_rates: Dict[int, float],
                                   daily_success_rates: Dict[int, float],
                                   recent_success_count: int,
                                   recent_failure_count: int) -> str:
        """Crea el prompt para Ollama basado en los datos históricos."""
        # Format hourly data
        hourly_text = []
        for hour in range(24):
            rate = hourly_success_rates.get(hour, 0.0)
            count = self._hourly_stats.get(hour, {}).get('total_count', 0)
            hourly_text.append(f"  {hour:02d}:00 - {rate:.1%} success ({count} samples)")
        
        # Format daily data
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_text = []
        for day in range(7):
            rate = daily_success_rates.get(day, 0.0)
            count = self._daily_stats.get(day, {}).get('total_count', 0)
            daily_text.append(f"  {day_names[day]} - {rate:.1%} success ({count} samples)")
        
        return f"""
Analyze the following vigilance success patterns to recommend optimal times for future vigilance operations.

HISTORICAL DATA (Last {self.config.analysis_window_days} days):
Total samples: {len(self._success_history) + len(self._failure_history)}
Successful vigilance periods: {len(self._success_history)}
Failed vigilance periods: {len(self._failure_history)}

HOURLY SUCCESS RATES:
{chr(10).join(hourly_text)}

DAILY SUCCESS RATES:
{chr(10).join(daily_text)}

RECENT TRENDS:
- Recent successful periods: {recent_success_count}
- Recent failed periods: {recent_failure_count}

OPTIMIZATION TASK:
Based on these patterns, recommend:
1. Best hours of day for vigilance (0-23, select top 3-6 hours)
2. Best days of week for vigilance (0-6 where Monday=0, select top 3-5 days)
3. Confidence in recommendations (low/medium/high)
4. Expected success rate improvement (%) compared to random timing
5. Reasoning behind the recommendations

Respond ONLY with a JSON object in this exact format:
{{
    "recommended_hours": [integer, integer, ...],
    "recommended_days": [integer, integer, ...],
    "confidence": "low|medium|high",
    "success_rate_improvement": float,
    "reasoning": "string explanation"
}}

Consider these factors:
- Hours with consistently high success rates
- Days with better availability or lower network congestion
- Patterns of success/failure over time
- Balance between opportunity and risk
- Avoid hours with known maintenance or high traffic periods
"""

    def _parse_ollama_optimization(self, data: Dict[str, Any]) -> ScheduleRecommendation:
        """Parsea la optimización de Ollama a nuestro formato."""
        try:
            confidence_map = {
                'low': OptimizationConfidence.LOW,
                'medium': OptimizationConfidence.MEDIUM,
                'high': OptimizationConfidence.HIGH
            }
            
            confidence_str = data.get('confidence', 'low').lower()
            confidence = confidence_map.get(confidence_str, OptimizationConfidence.LOW)
            
            # Validate and clean recommended hours/days
            hours = [max(0, min(23, int(h))) for h in data.get('recommended_hours', []) if isinstance(h, (int, float))]
            days = [max(0, min(6, int(d))) for d in data.get('recommended_days', []) if isinstance(d, (int, float))]
            
            # Remove duplicates and sort
            hours = sorted(list(set(hours)))
            days = sorted(list(set(days)))
            
            # Ensure we have reasonable recommendations
            if not hours:
                hours = [2, 3, 4, 20, 21, 22]  # Default to low-traffic hours
            if not days:
                days = [0, 1, 2, 3, 4]  # Default to weekdays
            
            return ScheduleRecommendation(
                recommended_hours=hours,
                recommended_days=days,
                confidence=confidence,
                success_rate_improvement=float(max(0.0, min(50.0, data.get('success_rate_improvement', 0.0)))),
                reasoning=str(data.get('reasoning', 'Based on historical success patterns'))[:200],
                timestamp=datetime.now(),
                model_used=self.config.ollama_model
            )
        except Exception as e:
            logger.error(f"Error parsing Ollama optimization: {e}")
            return self._create_fallback_optimization(str(e))

    def _optimize_with_heuristics(self) -> ScheduleRecommendation:
        """Optimización basada en heurísticas cuando Ollama no está disponible."""
        # Calculate best hours based on success rate and sample size
        hour_scores = []
        for hour in range(24):
            if hour in self._hourly_stats:
                stats = self._hourly_stats[hour]
                if stats['total_count'] >= self.config.min_samples_per_hour:
                    # Weighted score: success rate * log(sample size) to favor both high rate and good sample size
                    import math
                    score = stats['success_rate'] * math.log(max(1, stats['total_count']))
                    hour_scores.append((hour, score, stats['success_rate'], stats['total_count']))
        
        # Sort by score descending
        hour_scores.sort(key=lambda x: x[1], reverse=True)
        recommended_hours = [hour for hour, _, _, _ in hour_scores[:6]]  # Top 6 hours
        
        # Calculate best days based on success rate and sample size
        day_scores = []
        for day in range(7):
            if day in self._daily_stats:
                stats = self._daily_stats[day]
                if stats['total_count'] >= self.config.min_samples_per_hour:
                    import math
                    score = stats['success_rate'] * math.log(max(1, stats['total_count']))
                    day_scores.append((day, score, stats['success_rate'], stats['total_count']))
        
        # Sort by score descending
        day_scores.sort(key=lambda x: x[1], reverse=True)
        recommended_days = [day for day, _, _, _ in day_scores[:5]]  # Top 5 days
        
        # Calculate expected improvement
        avg_success_rate = sum(s['success_rate'] for s in self._hourly_stats.values()) / len(self._hourly_stats) if self._hourly_stats else 0.0
        best_hour_success_rate = sum(s[2] for s in hour_scores[:3]) / 3 if len(hour_scores) >= 3 else avg_success_rate
        improvement = ((best_hour_success_rate - avg_success_rate) / max(avg_success_rate, 0.01)) * 100 if avg_success_rate > 0 else 0.0
        improvement = min(30.0, max(0.0, improvement))  # Cap at 30% improvement
        
        # Determine confidence based on data quality
        total_samples = len(self._success_history) + len(self._failure_history)
        if total_samples >= 100:
            confidence = OptimizationConfidence.HIGH
        elif total_samples >= 50:
            confidence = OptimizationConfidence.MEDIUM
        else:
            confidence = OptimizationConfidence.LOW
        
        # Generate reasoning
        reasoning = self._generate_heuristic_reasoning(recommended_hours, recommended_days, hour_scores, day_scores)
        
        return ScheduleRecommendation(
            recommended_hours=recommended_hours,
            recommended_days=recommended_days,
            confidence=confidence,
            success_rate_improvement=improvement,
            reasoning=reasoning,
            timestamp=datetime.now(),
            model_used="heuristic_fallback"
        )

    def _generate_heuristic_reasoning(self, hours: List[int], days: List[int],
                                    hour_scores: List[Tuple], day_scores: List[Tuple]) -> str:
        """Genera explicación para las recomendaciones heurísticas."""
        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        hour_text = ", ".join([f"{h:02d}:00" for h in hours])
        day_text = ", ".join([day_names[d] for d in days])
        
        reasoning = f"Recommending vigilance during hours [{hour_text}] and days [{day_text}] based on historical success analysis. "
        
        if hour_scores:
            best_hour = hour_scores[0]
            reasoning += f"Best performing hour is {best_hour[0]:02d}:00 with {best_hour[2]:.1%} success rate ({best_hour[3]} samples). "
        
        if day_scores:
            best_day = day_scores[0]
            reasoning += f"Best performing day is {day_names[best_day[0]]} with {best_day[2]:.1%} success rate ({best_day[3]} samples). "
        
        total_samples = len(self._success_history) + len(self._failure_history)
        reasoning += f"Based on {total_samples} total vigilance samples."
        
        return reasoning

    def _create_insufficient_data_recommendation(self) -> ScheduleRecommendation:
        """Crea recomendación cuando hay datos insuficientes."""
        return ScheduleRecommendation(
            recommended_hours=[2, 3, 4, 20, 21, 22],  # Default low-traffic hours
            recommended_days=[0, 1, 2, 3, 4],         # Weekdays
            confidence=OptimizationConfidence.LOW,
            success_rate_improvement=0.0,
            reasoning="Insufficient historical data for optimization. Using default low-traffic hours.",
            timestamp=datetime.now(),
            model_used="insufficient_data_fallback"
        )

    def _create_default_recommendation(self) -> ScheduleRecommendation:
        """Crea recomendación por defecto."""
        return ScheduleRecommendation(
            recommended_hours=[2, 3, 4, 20, 21, 22],
            recommended_days=[0, 1, 2, 3, 4],
            confidence=OptimizationConfidence.LOW,
            success_rate_improvement=0.0,
            reasoning="Using default schedule recommendations.",
            timestamp=datetime.now(),
            model_used="default_fallback"
        )

    def _create_fallback_recommendation(self, error_msg: str) -> ScheduleRecommendation:
        """Crea recomendación de fallback cuando hay errores."""
        return ScheduleRecommendation(
            recommended_hours=[2, 3, 4, 20, 21, 22],
            recommended_days=[0, 1, 2, 3, 4],
            confidence=OptimizationConfidence.LOW,
            success_rate_improvement=0.0,
            reasoning=f"Error in optimization: {error_msg[:50]}... Using default schedule.",
            timestamp=datetime.now(),
            model_used="error_fallback"
        )

    def get_hourly_success_rates(self) -> Dict[int, float]:
        """Obtiene las tasas de éxito por hora."""
        with self._lock:
            return {hour: stats['success_rate'] 
                   for hour, stats in self._hourly_stats.items()}

    def get_daily_success_rates(self) -> Dict[int, float]:
        """Obtiene las tasas de éxito por día de semana."""
        with self._lock:
            return {day: stats['success_rate'] 
                   for day, stats in self._daily_stats.items()}

    def get_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del optimizador."""
        with self._lock:
            return {
                **self._stats,
                'success_history_size': len(self._success_history),
                'failure_history_size': len(self._failure_history),
                'hours_analyzed': len(self._hourly_stats),
                'days_analyzed': len(self._daily_stats),
                'last_optimization': self._last_optimization.isoformat() if self._last_optimization else None,
                'last_recommendation': self._last_recommendation.__dict__ if self._last_recommendation else None,
                'is_analyzing': self._is_analyzing
            }

    def reset(self) -> None:
        """Resetea el optimizador."""
        with self._lock:
            self._success_history.clear()
            self._failure_history.clear()
            self._hourly_stats.clear()
            self._daily_stats.clear()
            self._last_optimization = None
            self._last_recommendation = None
            self._stats = {
                'total_optimizations': 0,
                'recommendations_applied': 0,
                'avg_improvement': 0.0
            }
            logger.info("Schedule Optimizer reset")


def create_schedule_optimizer(config: Optional[ScheduleOptimizerConfig] = None) -> ScheduleOptimizer:
    """Factory function para crear ScheduleOptimizer."""
    return ScheduleOptimizer(config=config)