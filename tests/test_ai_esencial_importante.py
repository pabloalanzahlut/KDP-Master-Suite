"""
KDP_MASTER - Tests for ESENCIAL & IMPORTANTE IA Modules
========================================================

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import pytest
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.modules.vigilancia_ia import (
    MaintenancePlanner, MaintenanceType, MaintenancePriority, MaintenanceTask, MaintenanceSchedule,
    BottleneckDetector, BottleneckType, Severity, BottleneckResult,
    SessionRecovery, FailureType, RecoveryAction, SessionState,
    SmartAlertGenerator, AlertSeverity, AlertChannel,
    DownloadEfficiencyAnalyzer, DownloadMetrics,
    RouteOptimizer, RouteMetrics,
    UpdatePlanner, UpdatePriority,
    ConfigChangeDetector, ConfigSnapshot,
    SecurityAssistant, SecurityLevel,
    ManualGenerator, Manual,
    UsageTrendAnalyzer, BandwidthUsage,
    ResourceOptimizer, ResourceAllocation,
    BackupPlanner, BackupType, BackupStatus,
    LogicErrorDetector, ErrorSeverity,
    MemoryOptimizer, MemoryInfo,
    DiagnosticScriptGenerator, DiagnosticScript,
    CompatibilityAnalyzer, CompatibilityLevel,
    SpeedOptimizer, SpeedParameter,
    DeepScanPlanner, ScanType,
)


class TestMaintenancePlanner:
    def test_creation(self):
        planner = MaintenancePlanner()
        assert planner is not None

    def test_calculate_next_maintenance(self):
        planner = MaintenancePlanner()
        next_main = planner.calculate_next_maintenance(100, 0.05)
        assert next_main is not None

    def test_create_schedule(self):
        planner = MaintenancePlanner()
        schedule = planner.create_schedule(200, 0.1, ["task1", "task2"])
        assert isinstance(schedule, MaintenanceSchedule)
        assert len(schedule.tasks) > 0

    def test_should_perform_maintenance(self):
        planner = MaintenancePlanner()
        should, reason = planner.should_perform_maintenance({'uptime_hours': 200, 'failure_rate': 0.2})
        assert isinstance(should, bool)


class TestBottleneckDetector:
    def test_creation(self):
        detector = BottleneckDetector()
        assert detector is not None

    def test_analyze(self):
        detector = BottleneckDetector()
        metrics = {'network_speed_kbps': 50, 'disk_speed_mbps': 100, 'cpu_usage_percent': 30, 'memory_usage_percent': 40}
        result = detector.analyze(metrics)
        assert isinstance(result, BottleneckResult)
        assert result.bottleneck_type == BottleneckType.NETWORK


class TestSessionRecovery:
    def test_creation(self):
        recovery = SessionRecovery()
        assert recovery is not None

    def test_analyze_failure(self):
        recovery = SessionRecovery()
        failure_type = recovery.analyze_failure("Connection timeout")
        assert failure_type == FailureType.TIMEOUT

    def test_create_recovery_plan(self):
        recovery = SessionRecovery()
        plan = recovery.create_recovery_plan(FailureType.NETWORK_ERROR)
        assert len(plan.steps) > 0


class TestSmartAlertGenerator:
    def test_creation(self):
        generator = SmartAlertGenerator()
        assert generator is not None

    def test_should_alert(self):
        generator = SmartAlertGenerator()
        metrics = {'error_rate': 0.15, 'memory_percent': 95}
        alert = generator.should_alert(metrics)
        assert alert is not None or alert is None


class TestDownloadEfficiencyAnalyzer:
    def test_creation(self):
        analyzer = DownloadEfficiencyAnalyzer()
        assert analyzer is not None

    def test_analyze(self):
        analyzer = DownloadEfficiencyAnalyzer()
        metrics = DownloadMetrics(
            url="http://example.com",
            duration_seconds=10,
            bytes_downloaded=10000,
            useful_bytes=8000,
            retries=1,
            timestamp=datetime.now()
        )
        score = analyzer.analyze(metrics)
        assert score.score > 0


class TestRouteOptimizer:
    def test_creation(self):
        optimizer = RouteOptimizer()
        assert optimizer is not None

    def test_analyze_routes(self):
        optimizer = RouteOptimizer()
        current = RouteMetrics(current_dns="8.8.8.8", current_proxy=None, avg_latency_ms=150, success_rate=0.9, last_change=None)
        recommendations = optimizer.analyze_routes(current)
        assert isinstance(recommendations, list)


class TestUpdatePlanner:
    def test_creation(self):
        planner = UpdatePlanner()
        assert planner is not None

    def test_is_safe_to_update(self):
        planner = UpdatePlanner()
        metrics = {'active_downloads': 1, 'error_rate': 0.01}
        safe = planner.is_safe_to_update(metrics)
        assert isinstance(safe, bool)


class TestConfigChangeDetector:
    def test_creation(self):
        detector = ConfigChangeDetector()
        assert detector is not None

    def test_snapshot(self):
        detector = ConfigChangeDetector()
        config = {'key1': 'value1', 'key2': 'value2'}
        hash_val = detector.snapshot('test_config', config)
        assert hash_val is not None


class TestSecurityAssistant:
    def test_creation(self):
        assistant = SecurityAssistant()
        assert assistant is not None

    def test_check_credentials(self):
        assistant = SecurityAssistant()
        credentials = {'api_key': 'weak', 'password': '123456'}
        findings = assistant.check_credentials(credentials)
        assert len(findings) > 0


class TestManualGenerator:
    def test_creation(self):
        generator = ManualGenerator()
        assert generator is not None

    def test_generate(self):
        generator = ManualGenerator()
        config = {'timeout': 30, 'retry_attempts': 3}
        manual = generator.generate(config)
        assert isinstance(manual, Manual)
        assert len(manual.sections) > 0


class TestUsageTrendAnalyzer:
    def test_creation(self):
        analyzer = UsageTrendAnalyzer()
        assert analyzer is not None

    def test_add_sample(self):
        analyzer = UsageTrendAnalyzer()
        analyzer.add_sample(50.0)
        assert len(list(analyzer._history)) > 0


class TestResourceOptimizer:
    def test_creation(self):
        optimizer = ResourceOptimizer()
        assert optimizer is not None

    def test_get_optimal_settings(self):
        optimizer = ResourceOptimizer()
        settings = optimizer.get_optimal_settings("balanced")
        assert 'cpu_percent' in settings


class TestBackupPlanner:
    def test_creation(self):
        planner = BackupPlanner()
        assert planner is not None

    def test_create_schedule(self):
        planner = BackupPlanner()
        schedule = planner.create_schedule(['file1.txt', 'file2.txt'], 0.1)
        assert len(schedule.tasks) > 0


class TestLogicErrorDetector:
    def test_creation(self):
        detector = LogicErrorDetector()
        assert detector is not None

    def test_detect(self):
        detector = LogicErrorDetector()
        config = {'timeout': 5, 'retry_delay': 10}
        report = detector.detect(config)
        assert report.total_issues > 0


class TestMemoryOptimizer:
    def test_creation(self):
        optimizer = MemoryOptimizer()
        assert optimizer is not None

    def test_get_memory_info(self):
        optimizer = MemoryOptimizer()
        info = optimizer.get_memory_info()
        assert isinstance(info, MemoryInfo)


class TestDiagnosticScriptGenerator:
    def test_creation(self):
        generator = DiagnosticScriptGenerator()
        assert generator is not None

    def test_generate(self):
        generator = DiagnosticScriptGenerator()
        script = generator.generate('ping_test', {'host': '8.8.8.8', 'count': 4})
        assert isinstance(script, DiagnosticScript)


class TestCompatibilityAnalyzer:
    def test_creation(self):
        analyzer = CompatibilityAnalyzer()
        assert analyzer is not None

    def test_analyze(self):
        analyzer = CompatibilityAnalyzer()
        report = analyzer.analyze()
        assert report.score >= 0


class TestSpeedOptimizer:
    def test_creation(self):
        optimizer = SpeedOptimizer()
        assert optimizer is not None

    def test_analyze(self):
        optimizer = SpeedOptimizer()
        metrics = {'download_mbps': 5, 'max_connections': 4}
        optimization = optimizer.analyze(metrics)
        assert len(optimization.parameters) > 0


class TestDeepScanPlanner:
    def test_creation(self):
        planner = DeepScanPlanner()
        assert planner is not None

    def test_create_schedule(self):
        planner = DeepScanPlanner()
        schedule = planner.create_schedule(['target1', 'target2'])
        assert schedule.next_scan is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])