"""
KDP_MASTER - Vigilancia IA Module 7: Quality Classifier
======================================================
Clasifica la calidad del contenido, conexiones o fuentes usando IA local.
Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import threading
import re
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

try:
    from app.core.ollama_pool import OllamaPool
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    logger.warning("Ollama not available, using fallback quality classification")


class QualityGrade(Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    UNACCEPTABLE = "unacceptable"


@dataclass
class QualityClassificationResult:
    """Resultado de la clasificación de calidad."""
    item_id: str
    item_type: str  # 'content', 'connection', 'source', 'proxy', etc.
    grade: QualityGrade
    score: float  # 0.0 to 1.0
    confidence: float  # 0.0 to 1.0
    factors: Dict[str, float]  # Individual factor scores
    issues: List[str]
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    model_used: str = "fallback"


@dataclass
class QualityClassifierConfig:
    ollama_model: str = "deepseek-r1:1.5b"
    min_confidence_threshold: float = 0.6
    fallback_enabled: bool = True


class QualityClassifier:
    """
    Clasificador de Calidad con IA
    Clasifica la calidad del contenido, conexiones o fuentes usando IA local.
    """

    def __init__(self, config: Optional[QualityClassifierConfig] = None):
        self.config = config or QualityClassifierConfig()
        self._lock = threading.RLock()
        self._ollama_pool = OllamaPool() if OLLAMA_AVAILABLE else None
        self._classification_history: List[QualityClassificationResult] = []
        self._stats = {
            'total_classifications': 0,
            'high_quality': 0,
            'low_quality': 0
        }

    def classify_content_quality(self, 
                               content: str,
                               content_type: str = "text",
                               item_id: Optional[str] = None) -> QualityClassificationResult:
        """
        Clasifica la calidad del contenido de texto.

        Args:
            content: Texto a evaluar
            content_type: Tipo de contenido ('text', 'html', 'markdown', etc.)
            item_id: Identificador opcional del contenido

        Returns:
            QualityClassificationResult
        """
        if item_id is None:
            item_id = f"content_{hash(content) % 10000}"
        
        start_time = datetime.now()
        
        try:
            # Try Ollama-based classification first
            if OLLAMA_AVAILABLE and self._ollama_pool:
                result = self._classify_with_ollama(content, content_type, item_id)
                if result:
                    self._record_result(result)
                    return result
            
            # Fallback to heuristic classification
            result = self._classify_with_heuristics(content, content_type, item_id)
            self._record_result(result)
            return result
            
        except Exception as e:
            logger.error(f"Content quality classification failed: {e}")
            error_result = self._create_error_result(str(e), item_id, content_type)
            self._record_result(error_result)
            return error_result

    def classify_connection_quality(self, 
                                  latency_ms: float,
                                  packet_loss_percent: float,
                                  bandwidth_mbps: float,
                                  jitter_ms: float = 0.0,
                                  item_id: Optional[str] = None) -> QualityClassificationResult:
        """
        Clasifica la calidad de una conexión de red.

        Args:
            latency_ms: Latencia en milisegundos
            packet_loss_percent: Porcentaje de pérdida de paquetes
            bandwidth_mbps: Ancho de banda disponible en Mbps
            jitter_ms: Variación de latencia (jitter) en ms
            item_id: Identificador opcional de la conexión

        Returns:
            QualityClassificationResult
        """
        if item_id is None:
            item_id = f"connection_{hash(str(latency_ms)+str(packet_loss_percent)) % 10000}"
        
        start_time = datetime.now()
        
        try:
            # Try Ollama-based classification first
            if OLLAMA_AVAILABLE and self._ollama_pool:
                result = self._classify_connection_with_ollama(
                    latency_ms, packet_loss_percent, bandwidth_mbps, jitter_ms, item_id
                )
                if result:
                    self._record_result(result)
                    return result
            
            # Fallback to heuristic classification
            result = self._classify_connection_with_heuristics(
                latency_ms, packet_loss_percent, bandwidth_mbps, jitter_ms, item_id
            )
            self._record_result(result)
            return result
            
        except Exception as e:
            logger.error(f"Connection quality classification failed: {e}")
            error_result = self._create_error_result(str(e), item_id, "connection")
            self._record_result(error_result)
            return error_result

    def classify_source_quality(self, 
                              source_metadata: Dict[str, Any],
                              item_id: Optional[str] = None) -> QualityClassificationResult:
        """
        Clasifica la calidad de una fuente de datos o contenido.

        Args:
            source_metadata: Metadatos de la fuente (reliability, update_frequency, etc.)
            item_id: Identificador opcional de la fuente

        Returns:
            QualityClassificationResult
        """
        if item_id is None:
            item_id = f"source_{hash(str(sorted(source_metadata.items()))) % 10000}"
        
        start_time = datetime.now()
        
        try:
            # Try Ollama-based classification first
            if OLLAMA_AVAILABLE and self._ollama_pool:
                result = self._classify_source_with_ollama(source_metadata, item_id)
                if result:
                    self._record_result(result)
                    return result
            
            # Fallback to heuristic classification
            result = self._classify_source_with_heuristics(source_metadata, item_id)
            self._record_result(result)
            return result
            
        except Exception as e:
            logger.error(f"Source quality classification failed: {e}")
            error_result = self._create_error_result(str(e), item_id, "source")
            self._record_result(error_result)
            return error_result

    def _classify_with_ollama(self, content: str, content_type: str, item_id: str) -> Optional[QualityClassificationResult]:
        """Clasifica calidad de contenido usando Ollama."""
        try:
            # Truncate content if too long
            max_content_length = 2000
            truncated_content = content[:max_content_length] + ("..." if len(content) > max_content_length else "")
            
            prompt = f"""
Evaluate the quality of the following {content_type} content:

CONTENT:
{truncated_content}

Provide a JSON response with:
- item_id: string (should be "{item_id}")
- item_type: "{content_type}"
- grade: "excellent", "good", "fair", "poor", or "unacceptable"
- score: float between 0.0 and 1.0 (where 1.0 is perfect quality)
- confidence: float between 0.0 and 1.0 (confidence in this assessment)
- factors: object with individual factor scores (e.g., {{"readability": 0.8, "accuracy": 0.7, ...}})
- issues: array of strings describing any problems found
- recommendations: array of strings with suggested improvements

Consider these quality aspects:
- Readability and clarity
- Accuracy and factual correctness
- Completeness and depth
- Relevance and usefulness
- Originality and uniqueness
- Professionalism and tone
- Format and structure (if applicable)
- Absence of spam, ads, or malicious content

Respond ONLY with JSON in this format:
{{
    "item_id": "string",
    "item_type": "string",
    "grade": "excellent|good|fair|poor|unacceptable",
    "score": float,
    "confidence": float,
    "factors": {{}},
    "issues": ["string"],
    "recommendations": ["string"]
}}
"""
            
            result = self._ollama_pool.query(
                prompt=prompt,
                model=self.config.ollama_model,
                format="json",
                options={
                    "temperature": 0.3,
                    "top_p": 0.9,
                    "max_tokens": 800
                }
            )
            
            if result and 'response' in result:
                return self._parse_quality_result(result['response'], item_id, content_type)
            
            return None
        except Exception as e:
            logger.error(f"Ollama content classification failed: {e}")
            return None

    def _classify_with_heuristics(self, content: str, content_type: str, item_id: str) -> QualityClassificationResult:
        """Clasificación basada en heurísticas para contenido."""
        # Basic heuristic factors
        factors = {}
        issues = []
        recommendations = []
        
        # Length factor
        word_count = len(content.split())
        if word_count < 50:
            factors['length'] = 0.3
            issues.append("Content is very short (<50 words)")
            recommendations.append("Consider expanding the content with more details")
        elif word_count < 200:
            factors['length'] = 0.6
            issues.append("Content is relatively short (<200 words)")
            recommendations.append("Could benefit from additional elaboration")
        else:
            factors['length'] = min(1.0, word_count / 1000.0)  # Cap at 1.0 for 1000+ words
        
        # Readability: average sentence length
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]
        if sentences:
            avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
            if avg_sentence_length > 30:
                factors['readability'] = 0.4
                issues.append("Average sentence length is very long (>30 words)")
                recommendations.append("Consider breaking long sentences for better readability")
            elif avg_sentence_length > 20:
                factors['readability'] = 0.7
                issues.append("Average sentence length is somewhat long (>20 words)")
            else:
                factors['readability'] = 0.9
        else:
            factors['readability'] = 0.5
            issues.append("No clear sentence structure detected")
        
        # Basic grammar: check for excessive capitalization or punctuation
        upper_ratio = sum(1 for c in content if c.isupper()) / len(content) if content else 0
        if upper_ratio > 0.3:
            factors['grammar'] = 0.5
            issues.append("Excessive use of uppercase letters")
            recommendations.append("Use standard sentence case for better readability")
        else:
            factors['grammar'] = 0.8
        
        # Repetition: check for repeated phrases
        words = content.lower().split()
        if len(words) > 10:
            unique_words = set(words)
            repetition_ratio = 1.0 - (len(unique_words) / len(words))
            if repetition_ratio > 0.5:
                factors['originality'] = 0.3
                issues.append("High repetition of words/phrases detected")
                recommendations.append("Increase lexical diversity and avoid redundant phrasing")
            else:
                factors['originality'] = 0.8
        else:
            factors['originality'] = 0.7
        
        # Calculate overall score (weighted average)
        weights = {
            'length': 0.2,
            'readability': 0.25,
            'grammar': 0.2,
            'originality': 0.2,
            'relevance': 0.15  # Placeholder - in real implementation would analyze topic relevance
        }
        
        # Add placeholder for relevance (would need topic analysis)
        factors['relevance'] = 0.7
        
        score = sum(factors.get(k, 0.0) * w for k, w in weights.items())
        score = max(0.0, min(1.0, score))
        
        # Determine grade
        if score >= 0.9:
            grade = QualityGrade.EXCELLENT
        elif score >= 0.75:
            grade = QualityGrade.GOOD
        elif score >= 0.6:
            grade = QualityGrade.FAIR
        elif score >= 0.4:
            grade = QualityGrade.POOR
        else:
            grade = QualityGrade.UNACCEPTABLE
        
        # Confidence based on amount of data
        confidence = min(0.9, 0.5 + (len(content) / 2000.0))  # Increases with content length
        
        # Add general recommendations if score is low
        if score < 0.6:
            recommendations.append("Consider reviewing and improving the overall content quality")
            recommendations.append("Check for clarity, accuracy, and completeness")
        
        # Remove duplicates from issues and recommendations
        issues = list(dict.fromkeys(issues))
        recommendations = list(dict.fromkeys(recommendations))
        
        return QualityClassificationResult(
            item_id=item_id,
            item_type=content_type,
            grade=grade,
            score=score,
            confidence=confidence,
            factors=factors,
            issues=issues,
            recommendations=recommendations,
            timestamp=datetime.now(),
            model_used="heuristic_fallback"
        )

    def _classify_connection_with_ollama(self, latency_ms: float, packet_loss_percent: float, 
                                       bandwidth_mbps: float, jitter_ms: float, item_id: str) -> Optional[QualityClassificationResult]:
        """Clasifica calidad de conexión usando Ollama."""
        try:
            prompt = f"""
Evaluate the quality of a network connection with the following metrics:

CONNECTION METRICS:
- Latency: {latency_ms} ms
- Packet Loss: {packet_loss_percent} %
- Bandwidth: {bandwidth_mbps} Mbps
- Jitter: {jitter_ms} ms

Provide a JSON response with:
- item_id: string (should be "{item_id}")
- item_type: "connection"
- grade: "excellent", "good", "fair", "poor", or "unacceptable"
- score: float between 0.0 and 1.0 (where 1.0 is perfect quality)
- confidence: float between 0.0 and 1.0 (confidence in this assessment)
- factors: object with individual factor scores for latency, packet_loss, bandwidth, jitter
- issues: array of strings describing any problems found
- recommendations: array of strings with suggested improvements

Consider these quality thresholds:
- Latency: <50ms excellent, 50-100ms good, 100-200ms fair, 200-400ms poor, >400ms unacceptable
- Packet Loss: 0% excellent, <1% good, 1-3% fair, 3-5% poor, >5% unacceptable
- Bandwidth: >100Mbps excellent, 50-100Mbps good, 20-50Mbps fair, 5-20Mbps poor, <5Mbps unacceptable
- Jitter: <10ms excellent, 10-20ms good, 20-50ms fair, 50-100ms poor, >100ms unacceptable

Respond ONLY with JSON in this format:
{{
    "item_id": "string",
    "item_type": "string",
    "grade": "excellent|good|fair|poor|unacceptable",
    "score": float,
    "confidence": float,
    "factors": {{}},
    "issues": ["string"],
    "recommendations": ["string"]
}}
"""
            
            result = self._ollama_pool.query(
                prompt=prompt,
                model=self.config.ollama_model,
                format="json",
                options={
                    "temperature": 0.2,
                    "top_p": 0.9,
                    "max_tokens": 600
                }
            )
            
            if result and 'response' in result:
                return self._parse_quality_result(result['response'], item_id, "connection")
            
            return None
        except Exception as e:
            logger.error(f"Ollama connection classification failed: {e}")
            return None

    def _classify_connection_with_heuristics(self, latency_ms: float, packet_loss_percent: float, 
                                           bandwidth_mbps: float, jitter_ms: float, item_id: str) -> QualityClassificationResult:
        """Clasificación basada en heurísticas para conexión."""
        # Calculate individual factor scores (0.0 to 1.0)
        # Latency score
        if latency_ms < 50:
            latency_score = 1.0
        elif latency_ms < 100:
            latency_score = 0.8
        elif latency_ms < 200:
            latency_score = 0.6
        elif latency_ms < 400:
            latency_score = 0.3
        else:
            latency_score = 0.1
        
        # Packet loss score
        if packet_loss_percent == 0:
            loss_score = 1.0
        elif packet_loss_percent < 1:
            loss_score = 0.9
        elif packet_loss_percent < 3:
            loss_score = 0.7
        elif packet_loss_percent < 5:
            loss_score = 0.4
        else:
            loss_score = 0.1
        
        # Bandwidth score
        if bandwidth_mbps > 100:
            bw_score = 1.0
        elif bandwidth_mbps > 50:
            bw_score = 0.8
        elif bandwidth_mbps > 20:
            bw_score = 0.6
        elif bandwidth_mbps > 5:
            bw_score = 0.4
        else:
            bw_score = 0.2
        
        # Jitter score
        if jitter_ms < 10:
            jitter_score = 1.0
        elif jitter_ms < 20:
            jitter_score = 0.8
        elif jitter_ms < 50:
            jitter_score = 0.6
        elif jitter_ms < 100:
            jitter_score = 0.3
        else:
            jitter_score = 0.1
        
        factors = {
            'latency': latency_score,
            'packet_loss': loss_score,
            'bandwidth': bw_score,
            'jitter': jitter_score
        }
        
        # Weighted average (equal weights for simplicity)
        score = sum(factors.values()) / len(factors)
        
        # Determine grade
        if score >= 0.9:
            grade = QualityGrade.EXCELLENT
        elif score >= 0.75:
            grade = QualityGrade.GOOD
        elif score >= 0.6:
            grade = QualityGrade.FAIR
        elif score >= 0.4:
            grade = QualityGrade.POOR
        else:
            grade = QualityGrade.UNACCEPTABLE
        
        # Generate issues and recommendations
        issues = []
        recommendations = []
        
        if latency_score < 0.6:
            issues.append(f"High latency ({latency_ms} ms)")
            recommendations.append("Consider using a closer server or optimizing network routing")
        
        if loss_score < 0.6:
            issues.append(f"Packet loss ({packet_loss_percent}%)")
            recommendations.append("Check for network congestion or faulty hardware")
        
        if bw_score < 0.6:
            issues.append(f"Low bandwidth ({bandwidth_mbps} Mbps)")
            recommendations.append("Consider upgrading internet plan or checking for bandwidth throttling")
        
        if jitter_score < 0.6:
            issues.append(f"High jitter ({jitter_ms} ms)")
            recommendations.append("Check for network instability or interference")
        
        if not issues:
            issues.append("Connection quality is within acceptable parameters")
        
        confidence = 0.85  # Heuristic method has moderate confidence
        
        return QualityClassificationResult(
            item_id=item_id,
            item_type="connection",
            grade=grade,
            score=score,
            confidence=confidence,
            factors=factors,
            issues=issues,
            recommendations=recommendations,
            timestamp=datetime.now(),
            model_used="heuristic_fallback"
        )

    def _classify_source_with_ollama(self, source_metadata: Dict[str, Any], item_id: str) -> Optional[QualityClassificationResult]:
        """Clasifica calidad de fuente usando Ollama."""
        try:
            prompt = f"""
Evaluate the quality of a data/source with the following metadata:

SOURCE METADATA:
{json.dumps(source_metadata, indent=2)}

Provide a JSON response with:
- item_id: string (should be "{item_id}")
- item_type: "source"
- grade: "excellent", "good", "fair", "poor", or "unacceptable"
- score: float between 0.0 and 1.0 (where 1.0 is perfect quality)
- confidence: float between 0.0 and 1.0 (confidence in this assessment)
- factors: object with individual factor scores (e.g., {{"reliability": 0.8, "update_frequency": 0.7, ...}})
- issues: array of strings describing any problems found
- recommendations: array of strings with suggested improvements

Consider these quality aspects:
- Reliability and uptime
- Update frequency and freshness
- Accuracy and correctness of data
- Completeness and coverage
- Authority and trustworthiness
- Accessibility and ease of use
- Licensing and usage rights
- Performance and response time

Respond ONLY with JSON in this format:
{{
    "item_id": "string",
    "item_type": "string",
    "grade": "excellent|good|fair|poor|unacceptable",
    "score": float,
    "confidence": float,
    "factors": {{}},
    "issues": ["string"],
    "recommendations": ["string"]
}}
"""
            
            result = self._ollama_pool.query(
                prompt=prompt,
                model=self.config.ollama_model,
                format="json",
                options={
                    "temperature": 0.3,
                    "top_p": 0.9,
                    "max_tokens": 700
                }
            )
            
            if result and 'response' in result:
                return self._parse_quality_result(result['response'], item_id, "source")
            
            return None
        except Exception as e:
            logger.error(f"Ollama source classification failed: {e}")
            return None

    def _classify_source_with_heuristics(self, source_metadata: Dict[str, Any], item_id: str) -> QualityClassificationResult:
        """Clasificación basada en heurísticas para fuente."""
        factors = {}
        issues = []
        recommendations = []
        
        # Reliability/uplift
        uptime = source_metadata.get('uptime_percent', source_metadata.get('reliability', 95.0))
        if uptime >= 99.9:
            factors['reliability'] = 1.0
        elif uptime >= 99.0:
            factors['reliability'] = 0.8
        elif uptime >= 95.0:
            factors['reliability'] = 0.6
        elif uptime >= 90.0:
            factors['reliability'] = 0.4
        else:
            factors['reliability'] = 0.2
        
        if uptime < 95.0:
            issues.append(f"Low reliability/uptime ({uptime}%)")
            recommendations.append("Consider finding a more reliable source or implementing fallback mechanisms")
        
        # Update frequency
        update_freq = source_metadata.get('update_frequency_hours', source_metadata.get('update_frequency', 24.0))
        if update_freq <= 1:
            factors['update_frequency'] = 1.0
        elif update_freq <= 6:
            factors['update_frequency'] = 0.8
        elif update_freq <= 24:
            factors['update_frequency'] = 0.6
        elif update_freq <= 168:  # Weekly
            factors['update_frequency'] = 0.4
        else:
            factors['update_frequency'] = 0.2
        
        if update_freq > 24:
            issues.append(f"Infrequent updates (every {update_freq} hours)")
            recommendations.append("Look for sources with more frequent updates for time-sensitive data")
        
        # Accuracy (if provided)
        accuracy = source_metadata.get('accuracy_percent', source_metadata.get('accuracy', 90.0))
        if accuracy >= 98:
            factors['accuracy'] = 1.0
        elif accuracy >= 95:
            factors['accuracy'] = 0.8
        elif accuracy >= 90:
            factors['accuracy'] = 0.6
        elif accuracy >= 80:
            factors['accuracy'] = 0.4
        else:
            factors['accuracy'] = 0.2
        
        if accuracy < 90:
            issues.append(f"Questionable accuracy ({accuracy}%)")
            recommendations.append("Verify information from this source with additional references")
        
        # Authority/trustworthiness
        authority = source_metadata.get('authority_score', source_metadata.get('trustworthiness', 0.7))  # 0-1 scale
        if isinstance(authority, (int, float)):
            if authority >= 0.9:
                factors['authority'] = 1.0
            elif authority >= 0.8:
                factors['authority'] = 0.8
            elif authority >= 0.6:
                factors['authority'] = 0.6
            elif authority >= 0.4:
                factors['authority'] = 0.4
            else:
                factors['authority'] = 0.2
        else:
            factors['authority'] = 0.5  # Default if not provided
        
        # Accessibility
        accessibility = source_metadata.get('accessibility_score', 0.8)  # 0-1 scale
        if isinstance(accessibility, (int, float)):
            if accessibility >= 0.9:
                factors['accessibility'] = 1.0
            elif accessibility >= 0.8:
                factors['accessibility'] = 0.8
            elif accessibility >= 0.6:
                factors['accessibility'] = 0.6
            elif accessibility >= 0.4:
                factors['accessibility'] = 0.4
            else:
                factors['accessibility'] = 0.2
        else:
            factors['accessibility'] = 0.5
        
        # Calculate overall score (equal weights for simplicity)
        score = sum(factors.values()) / len(factors) if factors else 0.5
        
        # Determine grade
        if score >= 0.9:
            grade = QualityGrade.EXCELLENT
        elif score >= 0.75:
            grade = QualityGrade.GOOD
        elif score >= 0.6:
            grade = QualityGrade.FAIR
        elif score >= 0.4:
            grade = QualityGrade.POOR
        else:
            grade = QualityGrade.UNACCEPTABLE
        
        # Generate recommendations based on lowest scores
        if factors:
            weakest_factor = min(factors, key=factors.get)
            if factors[weakest_factor] < 0.6:
                recommendations.append(f"Focus on improving {weakest_factor.replace('_', ' ')}")
        
        if not issues:
            issues.append("Source quality appears adequate for most use cases")
        
        confidence = 0.75  # Heuristic method has moderate confidence
        
        return QualityClassificationResult(
            item_id=item_id,
            item_type="source",
            grade=grade,
            score=score,
            confidence=confidence,
            factors=factors,
            issues=issues,
            recommendations=recommendations,
            timestamp=datetime.now(),
            model_used="heuristic_fallback"
        )

    def _parse_quality_result(self, response_text: str, item_id: str, item_type: str) -> QualityClassificationResult:
        """Parsea el resultado de clasificación de calidad de Ollama."""
        try:
            # Find JSON in response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                data = json.loads(json_str)
                
                # Map grade string to enum
                grade_map = {
                    'excellent': QualityGrade.EXCELLENT,
                    'good': QualityGrade.GOOD,
                    'fair': QualityGrade.FAIR,
                    'poor': QualityGrade.POOR,
                    'unacceptable': QualityGrade.UNACCEPTABLE
                }
                grade_str = data.get('grade', 'fair').lower()
                grade = grade_map.get(grade_str, QualityGrade.FAIR)
                
                return QualityClassificationResult(
                    item_id=str(data.get('item_id', item_id)),
                    item_type=str(data.get('item_type', item_type)),
                    grade=grade,
                    score=float(max(0.0, min(1.0, data.get('score', 0.5)))),
                    confidence=float(max(0.0, min(1.0, data.get('confidence', 0.5)))),
                    factors=data.get('factors', {}),
                    issues=list(data.get('issues', []))[:10],  # Limit to 10 issues
                    recommendations=list(data.get('recommendations', []))[:10],  # Limit to 10 recommendations
                    timestamp=datetime.now(),
                    model_used="ollama"
                )
            else:
                logger.warning("No JSON found in quality classification response")
                return self._create_error_result("Invalid response format", item_id, item_type)
        except (json.JSONDecodeError, KeyError, ValueError, TypeError) as e:
            logger.error(f"Failed to parse quality classification result: {e}")
            return self._create_error_result(str(e), item_id, item_type)

    def _create_error_result(self, error_msg: str, item_id: str, item_type: str) -> QualityClassificationResult:
        """Crea resultado de error."""
        return QualityClassificationResult(
            item_id=item_id,
            item_type=item_type,
            grade=QualityGrade.FAIR,  # Default to fair on error
            score=0.5,
            confidence=0.3,
            factors={},
            issues=[f"Classification error: {error_msg[:100]}"],
            recommendations=["Check system logs", "Verify input data"],
            timestamp=datetime.now(),
            model_used="error_fallback"
        )

    def _record_result(self, result: QualityClassificationResult) -> None:
        """Registra el resultado en el historial."""
        with self._lock:
            self._classification_history.append(result)
            # Keep history manageable (last 100 classifications)
            if len(self._classification_history) > 100:
                self._classification_history = self._classification_history[-100:]
            
            self._stats['total_classifications'] += 1
            if result.grade in [QualityGrade.EXCELLENT, QualityGrade.GOOD]:
                self._stats['high_quality'] += 1
            if result.grade in [QualityGrade.POOR, QualityGrade.UNACCEPTABLE]:
                self._stats['low_quality'] += 1

    def get_classification_history(self, limit: int = 10) -> List[QualityClassificationResult]:
        """Obtiene el historial de clasificaciones."""
        with self._lock:
            return list(reversed(self._classification_history[-limit:]))

    def get_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del clasificador."""
        with self._lock:
            return {
                **self._stats,
                'history_size': len(self._classification_history),
                'ollama_available': OLLAMA_AVAILABLE
            }

    def reset(self) -> None:
        """Resetea el clasificador."""
        with self._lock:
            self._classification_history.clear()
            self._stats = {
                'total_classifications': 0,
                'high_quality': 0,
                'low_quality': 0
            }
            logger.info("Quality Classifier reset")


def create_quality_classifier(config: Optional[QualityClassifierConfig] = None) -> QualityClassifier:
    """Factory function para crear QualityClassifier."""
    return QualityClassifier(config=config)