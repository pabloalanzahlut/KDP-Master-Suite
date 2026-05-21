"""
KDP_MASTER - Vigilancia IA: Report Generator
============================================
Crea resumen diario de vigilancia usando IA.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


@dataclass
class DailyReport:
    date: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    peak_hours: List[str]
    issues_detected: List[str]
    recommendations: List[str]
    summary: str
    generated_at: datetime


@dataclass
class ReportConfig:
    include_graphs: bool = True
    include_recommendations: bool = True
    max_issues: int = 10
    ollama_model: str = "deepseek-r1:1.5b"


class ReportGenerator:
    """
    Genera reportes diarios de actividad de vigilancia.
    """

    def __init__(self, config: Optional[ReportConfig] = None):
        self.config = config or ReportConfig()
        self._history: List[DailyReport] = []

    def generate(
        self,
        metrics: Dict[str, Any],
        logs: List[str],
        issues: List[Dict]
    ) -> DailyReport:
        """Genera reporte diario."""
        total_requests = metrics.get('total_requests', 0)
        successful = metrics.get('successful_requests', 0)
        failed = metrics.get('failed_requests', 0)
        
        success_rate = (successful / total_requests * 100) if total_requests > 0 else 0
        
        peak_hours = self._analyze_peak_hours(metrics)
        issues_detected = [i.get('message', str(i)) for i in issues[:self.config.max_issues]]
        recommendations = self._generate_recommendations(metrics, issues)
        summary = self._create_summary(metrics, success_rate)
        
        report = DailyReport(
            date=datetime.now().strftime("%Y-%m-%d"),
            total_requests=total_requests,
            successful_requests=successful,
            failed_requests=failed,
            peak_hours=peak_hours,
            issues_detected=issues_detected,
            recommendations=recommendations,
            summary=summary,
            generated_at=datetime.now()
        )
        
        self._history.append(report)
        return report

    def _analyze_peak_hours(self, metrics: Dict) -> List[str]:
        """Analiza horas pico."""
        hourly = metrics.get('hourly_distribution', {})
        if not hourly:
            return []
        
        sorted_hours = sorted(hourly.items(), key=lambda x: x[1], reverse=True)
        return [f"{hour}:00" for hour, _ in sorted_hours[:3]]

    def _generate_recommendations(self, metrics: Dict, issues: List[Dict]) -> List[str]:
        """Genera recomendaciones basadas en métricas."""
        recommendations = []
        failed = metrics.get('failed_requests', 0)
        total = metrics.get('total_requests', 1)
        fail_rate = failed / total * 100 if total > 0 else 0
        
        if fail_rate > 10:
            recommendations.append("Tasa de fallos alta (>10%). Revisar configuración de proxies.")
        
        if metrics.get('avg_latency_ms', 0) > 1000:
            recommendations.append("Latencia elevada. Considerar optimizar timeouts.")
        
        if issues:
            recommendations.append(f"Se detectaron {len(issues)} problemas que requieren atención.")
        
        if not recommendations:
            recommendations.append("Sistema operando dentro de parámetros normales.")
        
        return recommendations

    def _create_summary(self, metrics: Dict, success_rate: float) -> str:
        """Crea resumen ejecutivo."""
        total = metrics.get('total_requests', 0)
        if total == 0:
            return "Sin actividad registrada en este período."
        
        return (
            f"Durante el día se procesaron {total} solicitudes con una "
            f"tasa de éxito del {success_rate:.1f}%. "
            f"Latencia promedio: {metrics.get('avg_latency_ms', 0):.0f}ms."
        )

    def format_markdown(self, report: DailyReport) -> str:
        """Formatea reporte como Markdown."""
        md = f"""# Reporte de Vigilancia - {report.date}

## Resumen Ejecutivo
{report.summary}

## Métricas
- **Total Requests**: {report.total_requests}
- **Exitosos**: {report.successful_requests}
- **Fallidos**: {report.failed_requests}

## Horas Pico
{', '.join(report.peak_hours) if report.peak_hours else 'Sin datos'}

## Problemas Detectados
"""
        if report.issues_detected:
            for issue in report.issues_detected:
                md += f"- {issue}\n"
        else:
            md += "Sin problemas detectados.\n"
        
        md += "\n## Recomendaciones\n"
        for rec in report.recommendations:
            md += f"- {rec}\n"
        
        return md

    def get_history(self, days: int = 7) -> List[DailyReport]:
        """Obtiene historial de reportes."""
        cutoff = datetime.now() - timedelta(days=days)
        return [r for r in self._history if r.generated_at >= cutoff]


def create_report_generator(**kwargs) -> ReportGenerator:
    return ReportGenerator(ReportConfig(**kwargs))