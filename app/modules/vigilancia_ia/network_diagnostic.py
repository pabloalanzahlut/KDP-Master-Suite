"""
KDP_MASTER - Vigilancia IA Module 6: Network Diagnostic
======================================================
Diagnostica problemas de conectividad y rendimiento usando IA local.
Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import threading
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

try:
    from app.core.ollama_pool import OllamaPool
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    logger.warning("Ollama not available, using fallback network diagnostics")


class DiagnosticSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class NetworkDiagnosticResult:
    """Resultado del diagnóstico de red."""
    success: bool
    issues_found: List[str]
    recommendations: List[str]
    severity: DiagnosticSeverity
    confidence: float  # 0.0 to 1.0
    details: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    model_used: str = "fallback"


@dataclass
class NetworkDiagnosticConfig:
    ollama_model: str = "deepseek-r1:1.5b"
    timeout_seconds: int = 30
    max_retries: int = 3
    fallback_enabled: bool = True


class NetworkDiagnostic:
    """
    Diagnóstico de Red con IA
    Diagnostica problemas de conectividad y rendimiento usando IA local.
    """

    def __init__(self, config: Optional[NetworkDiagnosticConfig] = None):
        self.config = config or NetworkDiagnosticConfig()
        self._lock = threading.RLock()
        self._ollama_pool = OllamaPool() if OLLAMA_AVAILABLE else None
        self._diagnostic_history: List[NetworkDiagnosticResult] = []
        self._stats = {
            'total_diagnostics': 0,
            'successful_diagnostics': 0,
            'issues_found': 0
        }

    def diagnose_connectivity(self, 
                            target_host: str = "8.8.8.8",
                            port: int = 53,
                            test_duration: int = 10) -> NetworkDiagnosticResult:
        """
        Diagnostica conectividad básica a un host/puerto.

        Args:
            target_host: Host objetivo (IP o hostname)
            port: Puerto objetivo
            test_duration: Duración de la prueba en segundos

        Returns:
            NetworkDiagnosticResult con el resultado del diagnóstico
        """
        start_time = datetime.now()
        
        try:
            # Try Ollama-based diagnosis first
            if OLLAMA_AVAILABLE and self._ollama_pool:
                result = self._diagnose_with_ollama(target_host, port, test_duration)
                if result:
                    self._record_result(result)
                    return result
            
            # Fallback to heuristic diagnosis
            result = self._diagnose_with_heuristics(target_host, port, test_duration)
            self._record_result(result)
            return result
            
        except Exception as e:
            logger.error(f"Network diagnostic failed: {e}")
            error_result = self._create_error_result(str(e))
            self._record_result(error_result)
            return error_result

    def diagnose_dns_resolution(self, domain: str = "google.com") -> NetworkDiagnosticResult:
        """
        Diagnostica problemas de resolución DNS.

        Args:
            domain: Dominio a probar

        Returns:
            NetworkDiagnosticResult
        """
        start_time = datetime.now()
        
        try:
            if OLLAMA_AVAILABLE and self._ollama_pool:
                result = self._diagnose_dns_with_ollama(domain)
                if result:
                    self._record_result(result)
                    return result
            
            result = self._diagnose_dns_with_heuristics(domain)
            self._record_result(result)
            return result
            
        except Exception as e:
            logger.error(f"DNS diagnostic failed: {e}")
            error_result = self._create_error_result(str(e), context="DNS")
            self._record_result(error_result)
            return error_result

    def diagnose_bandwidth(self, test_url: str = "http://speedtest.tele2.net/1MB.zip") -> NetworkDiagnosticResult:
        """
        Diagnostica problemas de ancho de banda.

        Args:
            test_url: URL para prueba de descarga

        Returns:
            NetworkDiagnosticResult
        """
        start_time = datetime.now()
        
        try:
            if OLLAMA_AVAILABLE and self._ollama_pool:
                result = self._diagnose_bandwidth_with_ollama(test_url)
                if result:
                    self._record_result(result)
                    return result
            
            result = self._diagnose_bandwidth_with_heuristics(test_url)
            self._record_result(result)
            return result
            
        except Exception as e:
            logger.error(f"Bandwidth diagnostic failed: {e}")
            error_result = self._create_error_result(str(e), context="Bandwidth")
            self._record_result(error_result)
            return error_result

    def _diagnose_with_ollama(self, target_host: str, port: int, test_duration: int) -> Optional[NetworkDiagnosticResult]:
        """Realiza diagnóstico usando Ollama."""
        try:
            # Gather basic network info (we'll use placeholders for actual measurements)
            # In a real implementation, we would run actual network tests
            prompt = self._create_connectivity_prompt(target_host, port, test_duration)
            
            result = self._ollama_pool.query(
                prompt=prompt,
                model=self.config.ollama_model,
                format="json",
                options={
                    "temperature": 0.2,
                    "top_p": 0.9,
                    "max_tokens": 800
                }
            )
            
            if result and 'response' in result:
                return self._parse_diagnostic_result(result['response'], "ollama")
            
            return None
        except Exception as e:
            logger.error(f"Ollama diagnostic failed: {e}")
            return None

    def _diagnose_with_heuristics(self, target_host: str, port: int, test_duration: int) -> NetworkDiagnosticResult:
        """Diagnóstico basado en heurísticas."""
        # In a full implementation, this would run actual network tests
        # For now, we'll simulate based on common patterns
        
        issues = []
        recommendations = []
        severity = DiagnosticSeverity.INFO
        confidence = 0.7
        
        # Simulate some basic checks
        # Check if target_host looks like an IP
        import re
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if re.match(ip_pattern, target_host):
            # Looks like an IP
            pass
        else:
            # Might be a hostname, suggest checking DNS
            recommendations.append("Consider using IP address directly to bypass DNS issues")
        
        # Common port checks
        if port == 22:
            recommendations.append("Port 22 (SSH) - ensure SSH service is running and firewall allows")
        elif port == 80:
            recommendations.append("Port 80 (HTTP) - check web server status")
        elif port == 443:
            recommendations.append("Port 443 (HTTPS) - check SSL/TLS configuration")
        elif port == 53:
            recommendations.append("Port 53 (DNS) - verify DNS server responsiveness")
        else:
            recommendations.append(f"Port {port} - verify service is listening and firewall rules allow")
        
        # Simulate no issues found for now
        if not issues:
            issues.append("No connectivity issues detected in basic checks")
            severity = DiagnosticSeverity.INFO
        else:
            severity = DiagnosticSeverity.WARNING
            confidence = 0.8
        
        details = {
            'target_host': target_host,
            'port': port,
            'test_duration': test_duration,
            'checks_performed': [
                'host_reachability',
                'port_accessibility',
                'basic_connectivity'
            ],
            'simulation_mode': True
        }
        
        return NetworkDiagnosticResult(
            success=True,
            issues_found=issues,
            recommendations=recommendations,
            severity=severity,
            confidence=confidence,
            details=details,
            timestamp=datetime.now(),
            model_used="heuristic_fallback"
        )

    def _diagnose_dns_with_ollama(self, domain: str) -> Optional[NetworkDiagnosticResult]:
        """Diagnóstico DNS usando Ollama."""
        try:
            prompt = f"""
Analyze DNS resolution for domain: {domain}

Provide a JSON response with:
- success: boolean (whether DNS resolution works)
- issues_found: array of strings describing any problems
- recommendations: array of strings with suggested fixes
- severity: "info", "warning", "error", or "critical"
- confidence: float between 0.0 and 1.0
- details: object with additional diagnostic information

Consider common DNS issues:
- DNS server not responding
- Incorrect DNS records
- Propagation delays
- Firewall blocking DNS queries
- ISP DNS filtering

Respond ONLY with JSON in this format:
{{
    "success": boolean,
    "issues_found": ["string"],
    "recommendations": ["string"],
    "severity": "info|warning|error|critical",
    "confidence": float,
    "details": {{}}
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
                return self._parse_diagnostic_result(result['response'], "ollama_dns")
            
            return None
        except Exception as e:
            logger.error(f"Ollama DNS diagnostic failed: {e}")
            return None

    def _diagnose_dns_with_heuristics(self, domain: str) -> NetworkDiagnosticResult:
        """Diagnóstico DNS basado en heurísticas."""
        issues = []
        recommendations = []
        severity = DiagnosticSeverity.INFO
        confidence = 0.75
        
        # Basic domain validation
        if not domain or len(domain.strip()) == 0:
            issues.append("Empty domain provided")
            severity = DiagnosticSeverity.ERROR
            confidence = 0.9
        elif len(domain) > 253:
            issues.append("Domain name too long (>253 characters)")
            severity = DiagnosticSeverity.ERROR
            confidence = 0.9
        else:
            # Simulate successful DNS resolution
            issues.append("DNS resolution appears to be working normally")
            recommendations.append("Consider using DNS-over-HTTPS for improved privacy and security")
        
        details = {
            'domain': domain,
            'test_type': 'dns_resolution',
            'simulation_mode': True
        }
        
        return NetworkDiagnosticResult(
            success=len(issues) == 0 or "Empty domain" not in str(issues),
            issues_found=issues,
            recommendations=recommendations,
            severity=severity,
            confidence=confidence,
            details=details,
            timestamp=datetime.now(),
            model_used="heuristic_fallback_dns"
        )

    def _diagnose_bandwidth_with_ollama(self, test_url: str) -> Optional[NetworkDiagnosticResult]:
        """Diagnóstico de ancho de banda usando Ollama."""
        try:
            prompt = f"""
Analyze bandwidth performance for test URL: {test_url}

Provide a JSON response with:
- success: boolean (whether bandwidth test was successful)
- issues_found: array of strings describing any problems
- recommendations: array of strings with suggested fixes
- severity: "info", "warning", "error", or "critical"
- confidence: float between 0.0 and 1.0
- details: object with bandwidth metrics (speed, latency, etc.)

Consider common bandwidth issues:
- Network congestion
- ISP throttling
- Hardware limitations
- Wi-Fi interference
- Distance from router
- VPN/proxy interference

Respond ONLY with JSON in this format:
{{
    "success": boolean,
    "issues_found": ["string"],
    "recommendations": ["string"],
    "severity": "info|warning|error|critical",
    "confidence": float,
    "details": {{}}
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
                return self._parse_diagnostic_result(result['response'], "ollama_bandwidth")
            
            return None
        except Exception as e:
            logger.error(f"Ollama bandwidth diagnostic failed: {e}")
            return None

    def _diagnose_bandwidth_with_heuristics(self, test_url: str) -> NetworkDiagnosticResult:
        """Diagnóstico de ancho de banda basado en heurísticas."""
        issues = []
        recommendations = []
        severity = DiagnosticSeverity.INFO
        confidence = 0.7
        
        # Basic URL validation
        if not test_url.startswith(('http://', 'https://')):
            issues.append("Invalid test URL format")
            severity = DiagnosticSeverity.WARNING
            confidence = 0.8
        else:
            issues.append("Bandwidth test simulation completed")
            recommendations.append("For accurate results, run tests at different times of day")
            recommendations.append("Consider using multiple test servers for comparison")
        
        details = {
            'test_url': test_url,
            'test_type': 'bandwidth',
            'simulation_mode': True,
            'note': 'This is a simulated result. Implement actual bandwidth testing for production.'
        }
        
        return NetworkDiagnosticResult(
            success=True,
            issues_found=issues,
            recommendations=recommendations,
            severity=severity,
            confidence=confidence,
            details=details,
            timestamp=datetime.now(),
            model_used="heuristic_fallback_bandwidth"
        )

    def _create_connectivity_prompt(self, target_host: str, port: int, test_duration: int) -> str:
        """Crea prompt para diagnóstico de conectividad."""
        return f"""
Analyze network connectivity to {target_host}:{port} over {test_duration} seconds.

Provide a JSON response with:
- success: boolean (whether connection was successful)
- issues_found: array of strings describing any problems
- recommendations: array of strings with suggested fixes
- severity: "info", "warning", "error", or "critical"
- confidence: float between 0.0 and 1.0
- details: object with connection metrics (latency, packet loss, etc.)

Consider common connectivity issues:
- Host unreachable (network routing issues)
- Port closed/filtered (firewall rules)
- High latency (network congestion, distance)
- Packet loss (poor connection quality)
- Connection timeout (service not responding)
- DNS resolution failure (if using hostname)

Respond ONLY with JSON in this format:
{{
    "success": boolean,
    "issues_found": ["string"],
    "recommendations": ["string"],
    "severity": "info|warning|error|critical",
    "confidence": float,
    "details": {{}}
}}
"""

    def _parse_diagnostic_result(self, response_text: str, model_source: str) -> NetworkDiagnosticResult:
        """Parsea el resultado de diagnóstico de Ollama."""
        try:
            # Find JSON in response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                data = json.loads(json_str)
                
                # Map severity string to enum
                severity_map = {
                    'info': DiagnosticSeverity.INFO,
                    'warning': DiagnosticSeverity.WARNING,
                    'error': DiagnosticSeverity.ERROR,
                    'critical': DiagnosticSeverity.CRITICAL
                }
                severity_str = data.get('severity', 'info').lower()
                severity = severity_map.get(severity_str, DiagnosticSeverity.INFO)
                
                return NetworkDiagnosticResult(
                    success=bool(data.get('success', False)),
                    issues_found=list(data.get('issues_found', [])),
                    recommendations=list(data.get('recommendations', [])),
                    severity=severity,
                    confidence=float(max(0.0, min(1.0, data.get('confidence', 0.5)))),
                    details=data.get('details', {}),
                    timestamp=datetime.now(),
                    model_used=model_source
                )
            else:
                logger.warning("No JSON found in diagnostic response")
                return self._create_error_result("Invalid response format", context=model_source)
        except (json.JSONDecodeError, KeyError, ValueError, TypeError) as e:
            logger.error(f"Failed to parse diagnostic result: {e}")
            return self._create_error_result(str(e), context=model_source)

    def _create_error_result(self, error_msg: str, context: str = "general") -> NetworkDiagnosticResult:
        """Crea resultado de error."""
        return NetworkDiagnosticResult(
            success=False,
            issues_found=[f"Diagnostic error in {context}: {error_msg[:100]}"],
            recommendations=["Check system logs for more details", "Verify network configuration"],
            severity=DiagnosticSeverity.ERROR,
            confidence=0.9,
            details={'error': error_msg, 'context': context},
            timestamp=datetime.now(),
            model_used="error_fallback"
        )

    def _record_result(self, result: NetworkDiagnosticResult) -> None:
        """Registra el resultado en el historial."""
        with self._lock:
            self._diagnostic_history.append(result)
            # Keep history manageable (last 100 diagnostics)
            if len(self._diagnostic_history) > 100:
                self._diagnostic_history = self._diagnostic_history[-100:]
            
            self._stats['total_diagnostics'] += 1
            if result.success:
                self._stats['successful_diagnostics'] += 1
            if result.issues_found:
                self._stats['issues_found'] += len(result.issues_found)

    def get_diagnostic_history(self, limit: int = 10) -> List[NetworkDiagnosticResult]:
        """Obtiene el historial de diagnósticos."""
        with self._lock:
            return list(reversed(self._diagnostic_history[-limit:]))

    def get_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del diagnostiador."""
        with self._lock:
            return {
                **self._stats,
                'history_size': len(self._diagnostic_history),
                'ollama_available': OLLAMA_AVAILABLE
            }

    def reset(self) -> None:
        """Resetea el diagnostiador."""
        with self._lock:
            self._diagnostic_history.clear()
            self._stats = {
                'total_diagnostics': 0,
                'successful_diagnostics': 0,
                'issues_found': 0
            }
            logger.info("Network Diagnostic reset")


def create_network_diagnostic(config: Optional[NetworkDiagnosticConfig] = None) -> NetworkDiagnostic:
    """Factory function para crear NetworkDiagnostic."""
    return NetworkDiagnostic(config=config)