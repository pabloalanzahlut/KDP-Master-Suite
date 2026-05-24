"""
Tests para ConfigRepairEngine y sus 12 módulos F1 de infraestructura.
"""

import os
import sys
import json
import time
import pytest
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.config_repair_engine import (
    ConfigRepairEngine,
    ProcessSandbox,
    ResourceQuotaController,
    ProcessPrioritizer,
    PlatformValidator,
    EnvScopedController,
    SecureConfigInjector,
    DependencyIntegrityValidator,
    EnvironmentVersionController,
    ConfigDriftDetector,
    PolicyValidator,
    CredentialRotator,
    ConfigChangeAuditor,
    Priority
)


class TestProcessSandbox:
    def test_create_and_cleanup(self):
        sb = ProcessSandbox()
        task_id = "test_task_1"
        path = sb.create_sandbox(task_id)
        assert os.path.isdir(path)
        assert task_id in sb.get_active_sandboxes()

        sb.cleanup_sandbox(task_id)
        assert not os.path.exists(path)
        assert task_id not in sb.get_active_sandboxes()

    def test_execute_in_sandbox(self):
        sb = ProcessSandbox()
        task_id = "exec_test"
        sb.create_sandbox(task_id)

        result = sb.execute_in_sandbox(task_id, lambda x: x * 2, 21)
        assert result == 42

        sb.cleanup_sandbox(task_id)

    def test_execute_invalid_task(self):
        sb = ProcessSandbox()
        with pytest.raises(ValueError, match="No existe sandbox"):
            sb.execute_in_sandbox("nonexistent", lambda: 1)


class TestResourceQuotaController:
    def test_set_and_check_quota(self):
        rqc = ResourceQuotaController()
        rqc.set_quota("transcription", cpu_max=90.0, ram_max_mb=2048, disk_max_mb=1000)
        rqc.report_usage("transcription", cpu=50, ram_mb=1024, disk_mb=200)
        result = rqc.check_quota("transcription")
        assert result["allowed"] is True

    def test_quota_violation(self):
        rqc = ResourceQuotaController()
        rqc.set_quota("heavy_task", cpu_max=50.0, ram_max_mb=512, disk_max_mb=100)
        rqc.report_usage("heavy_task", cpu=95, ram_mb=1024, disk_mb=500)
        result = rqc.check_quota("heavy_task")
        assert result["allowed"] is False
        assert len(result["violations"]) >= 2

    def test_usage_stats(self):
        rqc = ResourceQuotaController()
        rqc.set_quota("op1", cpu_max=80, ram_max_mb=1024, disk_max_mb=500)
        rqc.report_usage("op1", cpu=30, ram_mb=512, disk_mb=100)
        stats = rqc.get_usage_stats()
        assert "op1" in stats
        assert stats["op1"]["within_bounds"] is True


class TestProcessPrioritizer:
    def test_priority_order(self):
        pp = ProcessPrioritizer()
        pp.set_priority("low_task", 3)
        pp.set_priority("crit_task", 0)
        pp.set_priority("high_task", 1)

        first = pp.get_next_task()
        assert first["task_id"] == "crit_task"

        second = pp.get_next_task()
        assert second["task_id"] == "high_task"

        third = pp.get_next_task()
        assert third["task_id"] == "low_task"

    def test_empty_queue(self):
        pp = ProcessPrioritizer()
        assert pp.get_next_task() is None

    def test_reorder_queue(self):
        pp = ProcessPrioritizer()
        queue = [
            {"task_id": "a", "priority": 3, "created_at": 1},
            {"task_id": "b", "priority": 0, "created_at": 2},
            {"task_id": "c", "priority": 1, "created_at": 3},
        ]
        reordered = pp.reorder_queue(queue)
        assert reordered[0]["task_id"] == "b"
        assert reordered[1]["task_id"] == "c"
        assert reordered[2]["task_id"] == "a"


class TestPlatformValidator:
    def test_check_platform(self):
        platform = PlatformValidator.check_platform()
        assert platform in ("windows", "linux", "macos")

    def test_get_platform_info(self):
        info = PlatformValidator.get_platform_info()
        assert "platform" in info
        assert "python_version" in info
        assert "architecture" in info


class TestEnvScopedController:
    def test_scoped_vars(self):
        esc = EnvScopedController()
        esc.set_scoped_var("ctx1", "API_KEY", "secret123")
        esc.set_scoped_var("ctx1", "URL", "http://example.com")
        esc.set_scoped_var("ctx2", "API_KEY", "other_secret")

        assert esc.get_scoped_var("ctx1", "API_KEY") == "secret123"
        assert esc.get_scoped_var("ctx2", "API_KEY") == "other_secret"
        assert esc.get_scoped_var("ctx1", "URL") == "http://example.com"

    def test_no_cross_contamination(self):
        esc = EnvScopedController()
        esc.set_scoped_var("ctx_a", "TOKEN", "aaa")
        esc.set_scoped_var("ctx_b", "TOKEN", "bbb")
        assert esc.get_scoped_var("ctx_a", "TOKEN") == "aaa"
        assert esc.get_scoped_var("ctx_b", "TOKEN") == "bbb"

    def test_clear_context(self):
        esc = EnvScopedController()
        esc.set_scoped_var("temp", "KEY", "val")
        esc.clear_context("temp")
        assert esc.get_scoped_var("temp", "KEY") is None


class TestSecureConfigInjector:
    def test_inject_config(self):
        template = {
            "host": "localhost",
            "port": 8080,
            "api_key": "${API_KEY}",
            "nested": {
                "token": "${TOKEN}",
                "static": "hello"
            }
        }
        secrets = {"API_KEY": "sk-abc123", "TOKEN": "tok-xyz"}
        result = SecureConfigInjector.inject_config(template, secrets)
        assert result["api_key"] == "sk-abc123"
        assert result["nested"]["token"] == "tok-xyz"
        assert result["nested"]["static"] == "hello"
        assert result["host"] == "localhost"

    def test_detect_hardcoded_secrets(self):
        config = {
            "api_key": "sk-123456789012345678901234567890",
            "password": "supersecret123",
            "normal": "hello world"
        }
        result = SecureConfigInjector.validate_no_hardcoded_secrets(config)
        assert result["safe"] is False
        assert result["total_issues"] > 0

    def test_clean_config(self):
        config = {"name": "test", "enabled": True, "host": "localhost"}
        result = SecureConfigInjector.validate_no_hardcoded_secrets(config)
        assert result["safe"] is True


class TestDependencyIntegrityValidator:
    def test_python_version(self):
        result = DependencyIntegrityValidator.check_python_version()
        assert result["valid"] is True
        assert result["major"] >= 3

    def test_check_module(self):
        result = DependencyIntegrityValidator.check_module("os")
        assert result["installed"] is True

    def test_check_module_missing(self):
        result = DependencyIntegrityValidator.check_module("nonexistent_module_xyz")
        assert result["installed"] is False
        assert result["valid"] is False


class TestEnvironmentVersionController:
    def test_snapshot_and_compare(self):
        evc = EnvironmentVersionController()
        snap1 = evc.snapshot_environment(label="test_before")
        snap2 = evc.snapshot_environment(label="test_after")
        assert snap1["label"] == "test_before"
        assert snap2["label"] == "test_after"
        assert snap1["id"] != snap2["id"]
        diff = EnvironmentVersionController.compare_environments(snap1, snap2)
        assert "total_differences" in diff

    def test_detect_drift(self):
        evc = EnvironmentVersionController()
        drift = evc.detect_drift()
        assert "drift_detected" in drift


class TestConfigDriftDetector:
    def test_baseline_and_drift(self):
        cdd = ConfigDriftDetector()
        config = {"key1": "val1", "key2": 42, "nested": {"sub": True}}
        cdd.take_baseline(config)

        changed = {"key1": "val1_changed", "key2": 99, "nested": {"sub": False}}
        drift = cdd.check_for_drift(changed)
        assert drift["drift_detected"] is True
        assert drift["total_changes"] > 0

    def test_no_drift(self):
        cdd = ConfigDriftDetector()
        config = {"a": 1, "b": 2}
        cdd.take_baseline(config, label="no_drift_test")
        drift = cdd.check_for_drift({"a": 1, "b": 2})
        assert drift["drift_detected"] is False

    def test_drift_report(self):
        cdd = ConfigDriftDetector()
        report = cdd.get_drift_report()
        assert "available_baselines" in report
        assert "baseline_count" in report


class TestPolicyValidator:
    def test_validate_with_rules(self):
        pv = PolicyValidator()
        policies = {
            "rules": [
                {"id": "R1", "field": "host", "operator": "exists", "severity": "high"},
                {"id": "R2", "field": "port", "operator": "min_value", "value": 1024, "severity": "medium"},
                {"id": "R3", "field": "name", "operator": "regex", "value": "^[a-z]+$", "severity": "low"}
            ]
        }
        pv.load_policy_dict(policies)
        config = {"host": "localhost", "port": 8080, "name": "test"}
        result = pv.validate_against_policy(config)
        assert result["compliant"] is True

    def test_validation_failure(self):
        pv = PolicyValidator()
        policies = {
            "rules": [
                {"id": "R1", "field": "host", "operator": "exists", "severity": "high"},
                {"id": "R2", "field": "port", "operator": "min_value", "value": 1024, "severity": "high"},
            ]
        }
        pv.load_policy_dict(policies)
        config = {"port": 80}
        result = pv.validate_against_policy(config)
        assert result["compliant"] is False
        assert result["violation_count"] == 2

    def test_get_violations(self):
        pv = PolicyValidator()
        pv.load_policy_dict({"rules": [{"id": "X", "field": "missing", "operator": "exists"}]})
        pv.validate_against_policy({})
        violations = pv.get_policy_violations()
        assert len(violations) == 1


class TestCredentialRotator:
    def test_schedule_and_rotate(self):
        cr = CredentialRotator()
        cr.schedule_rotation("test_api_key", interval_days=90)
        result = cr.rotate_now("test_api_key")
        assert result["credential"] == "test_api_key"
        assert result["interval_days"] == 90
        assert result["rotated_at"] is not None
        assert result["next_rotation"] is not None

    def test_rotation_status(self):
        cr = CredentialRotator()
        cr.schedule_rotation("status_key", 30)
        status = cr.get_rotation_status()
        assert "status_key" in status["credentials"]
        assert status["total"] >= 1


class TestConfigChangeAuditor:
    def test_log_and_history(self):
        ca = ConfigChangeAuditor()
        ca.log_change("admin", "update", "config.json",
                       old_value="host=old", new_value="host=new")
        ca.log_change("user1", "create", "settings.yaml",
                       old_value=None, new_value="version=2")
        history = ca.get_change_history("config.json")
        assert len(history) == 1
        assert history[0]["user"] == "admin"
        assert history[0]["action"] == "update"

    def test_export_audit_log(self):
        ca = ConfigChangeAuditor()
        ca.log_change("test", "export_test", "test_resource", old_value="a", new_value="b")
        export_path = ca.export_audit_log()
        assert os.path.exists(export_path)
        with open(export_path, "r") as f:
            entries = json.load(f)
        assert len(entries) >= 1
        assert entries[-1]["user"] == "test"

    def test_get_stats(self):
        ca = ConfigChangeAuditor()
        ca.log_change("u1", "update", "r1", old_value="x", new_value="y")
        ca.log_change("u2", "delete", "r2", old_value="z", new_value=None)
        stats = ca.get_stats()
        assert stats["total_entries"] >= 2
        assert "update" in stats["actions"]
        assert "delete" in stats["actions"]


class TestConfigRepairEngine:
    def test_engine_initialization(self):
        engine = ConfigRepairEngine()
        assert engine.sandbox is not None
        assert engine.quota_controller is not None
        assert engine.prioritizer is not None
        assert engine.platform_validator is not None
        assert engine.env_controller is not None
        assert engine.config_injector is not None
        assert engine.dependency_validator is not None
        assert engine.env_version_controller is not None
        assert engine.config_drift_detector is not None
        assert engine.policy_validator is not None
        assert engine.credential_rotator is not None
        assert engine.config_auditor is not None

    def test_full_health_check(self):
        engine = ConfigRepairEngine()
        health = engine.full_health_check()
        assert "status" in health
        assert "platform" in health
        assert "dependencies" in health
        assert "credential_status" in health
        assert "audit_stats" in health
        assert "timestamp" in health

    def test_run_diagnostics(self):
        engine = ConfigRepairEngine()
        diag = engine.run_diagnostics()
        assert "sandbox_active" in diag
        assert "quotas_defined" in diag
        assert "prioritizer_pending" in diag
        assert "env_contexts" in diag

    def test_end_to_end_workflow(self):
        engine = ConfigRepairEngine()
        task_id = "e2e_test"
        engine.sandbox.create_sandbox(task_id)
        engine.prioritizer.set_priority(task_id, 0)
        engine.quota_controller.set_quota("e2e", cpu_max=80, ram_max_mb=1024, disk_max_mb=500)
        engine.quota_controller.report_usage("e2e", cpu=10, ram_mb=128, disk_mb=50)
        engine.env_controller.set_scoped_var("e2e_ctx", "MODE", "test")
        engine.config_auditor.log_change("e2e_test", "create", task_id)
        assert engine.sandbox.get_active_sandboxes() == [task_id]
        assert engine.env_controller.get_scoped_var("e2e_ctx", "MODE") == "test"
        engine.sandbox.cleanup_sandbox(task_id)
        assert engine.sandbox.get_active_sandboxes() == []
