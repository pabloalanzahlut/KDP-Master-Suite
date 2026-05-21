"""
CC Schema Monitor - Módulo 52: Post-Batch Hook Executor
======================================================
Interfaz para definir acciones automáticas tras finalizar la cola:
apagar equipo, mover archivos a NAS, ejecutar script de limpieza
personalizado, o enviar webhook.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import subprocess
import logging
import threading
import json
import time
from typing import Optional, List, Dict, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class HookType(Enum):
    SHUTDOWN = "shutdown"
    MOVE_TO_NAS = "move_to_nas"
    CLEANUP = "cleanup"
    WEBHOOK = "webhook"
    CUSTOM_SCRIPT = "custom_script"
    NOTIFICATION = "notification"


class HookStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class HookConfig:
    hook_type: HookType
    enabled: bool = True
    params: Dict[str, Any] = field(default_factory=dict)
    timeout_seconds: int = 300


@dataclass
class HookResult:
    hook_type: HookType
    status: HookStatus
    execution_time_ms: int = 0
    output: Optional[str] = None
    error: Optional[str] = None


class PostBatchHookExecutor:
    """
    Executor de Hooks Post-Lote
    Ejecuta acciones automáticas tras finalizar un lote.
    """

    def __init__(self):
        self._hooks: List[HookConfig] = []
        self._lock = threading.Lock()
        self._results: List[HookResult] = []
        self._custom_handlers: Dict[str, Callable] = {}

    def add_hook(self, config: HookConfig) -> bool:
        """Añade un hook a la lista."""
        with self._lock:
            self._hooks.append(config)
            logger.info(f"Hook added: {config.hook_type.value}")
            return True

    def remove_hook(self, hook_type: HookType) -> bool:
        """Elimina un hook."""
        with self._lock:
            original_len = len(self._hooks)
            self._hooks = [h for h in self._hooks if h.hook_type != hook_type]
            return len(self._hooks) < original_len

    def register_custom_handler(self, name: str, handler: Callable) -> None:
        """Registra un handler personalizado."""
        self._custom_handlers[name] = handler

    def execute_all(self, context: Optional[Dict[str, Any]] = None) -> List[HookResult]:
        """
        Ejecuta todos los hooks configurados.

        Args:
            context: Contexto opcional con información del lote

        Returns:
            Lista de HookResult
        """
        results = []
        context = context or {}

        for hook in self._hooks:
            if not hook.enabled:
                results.append(HookResult(
                    hook_type=hook.hook_type,
                    status=HookStatus.SKIPPED,
                    output="Hook disabled"
                ))
                continue

            result = self._execute_hook(hook, context)
            results.append(result)

        with self._lock:
            self._results.extend(results)

        return results

    def _execute_hook(self, hook: HookConfig, context: Dict[str, Any]) -> HookResult:
        """Ejecuta un hook individual."""
        start_time = time.time()

        try:
            if hook.hook_type == HookType.SHUTDOWN:
                return self._execute_shutdown(hook, context)
            elif hook.hook_type == HookType.MOVE_TO_NAS:
                return self._execute_move_to_nas(hook, context)
            elif hook.hook_type == HookType.CLEANUP:
                return self._execute_cleanup(hook, context)
            elif hook.hook_type == HookType.WEBHOOK:
                return self._execute_webhook(hook, context)
            elif hook.hook_type == HookType.CUSTOM_SCRIPT:
                return self._execute_custom_script(hook, context)
            elif hook.hook_type == HookType.NOTIFICATION:
                return self._execute_notification(hook, context)
            else:
                return HookResult(
                    hook_type=hook.hook_type,
                    status=HookStatus.FAILED,
                    error=f"Unknown hook type: {hook.hook_type.value}"
                )
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            return HookResult(
                hook_type=hook.hook_type,
                status=HookStatus.FAILED,
                execution_time_ms=execution_time,
                error=str(e)
            )

    def _execute_shutdown(self, hook: HookConfig, context: Dict) -> HookResult:
        """Ejecuta el hook de apagado."""
        start_time = time.time()
        delay = hook.params.get("delay_seconds", 0)

        if delay > 0:
            time.sleep(delay)

        try:
            if os.name == "nt":
                subprocess.run(["shutdown", "/s", "/t", "0"], check=True)
            else:
                subprocess.run(["shutdown", "-h", "now"], check=True)

            return HookResult(
                hook_type=HookType.SHUTDOWN,
                status=HookStatus.COMPLETED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                output="System shutdown initiated"
            )
        except Exception as e:
            return HookResult(
                hook_type=HookType.SHUTDOWN,
                status=HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                error=f"Shutdown failed: {e}"
            )

    def _execute_move_to_nas(self, hook: HookConfig, context: Dict) -> HookResult:
        """Mueve archivos a un NAS."""
        start_time = time.time()
        source_dir = hook.params.get("source_dir", context.get("output_dir", ""))
        dest_dir = hook.params.get("dest_dir", "")

        if not source_dir or not dest_dir:
            return HookResult(
                hook_type=HookType.MOVE_TO_NAS,
                status=HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                error="Missing source or destination directory"
            )

        try:
            os.makedirs(dest_dir, exist_ok=True)
            moved_count = 0

            for filename in os.listdir(source_dir):
                src = os.path.join(source_dir, filename)
                dst = os.path.join(dest_dir, filename)
                if os.path.isfile(src):
                    import shutil
                    shutil.move(src, dst)
                    moved_count += 1

            return HookResult(
                hook_type=HookType.MOVE_TO_NAS,
                status=HookStatus.COMPLETED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                output=f"Moved {moved_count} files to {dest_dir}"
            )
        except Exception as e:
            return HookResult(
                hook_type=HookType.MOVE_TO_NAS,
                status=HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                error=f"Move to NAS failed: {e}"
            )

    def _execute_cleanup(self, hook: HookConfig, context: Dict) -> HookResult:
        """Ejecuta limpieza de archivos temporales."""
        start_time = time.time()
        target_dir = hook.params.get("target_dir", context.get("output_dir", ""))
        patterns = hook.params.get("patterns", [".tmp", ".log", ".cache"])
        max_age_days = hook.params.get("max_age_days", 7)

        try:
            cleaned_count = 0
            if not os.path.exists(target_dir):
                return HookResult(
                    hook_type=HookType.CLEANUP,
                    status=HookStatus.COMPLETED,
                    execution_time_ms=int((time.time() - start_time) * 1000),
                    output="Target directory not found, nothing to clean"
                )

            for root, dirs, files in os.walk(target_dir):
                for filename in files:
                    if any(filename.endswith(p) for p in patterns):
                        file_path = os.path.join(root, filename)
                        file_age = time.time() - os.path.getmtime(file_path)
                        if file_age > max_age_days * 86400:
                            os.remove(file_path)
                            cleaned_count += 1

            return HookResult(
                hook_type=HookType.CLEANUP,
                status=HookStatus.COMPLETED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                output=f"Cleaned {cleaned_count} files"
            )
        except Exception as e:
            return HookResult(
                hook_type=HookType.CLEANUP,
                status=HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                error=f"Cleanup failed: {e}"
            )

    def _execute_webhook(self, hook: HookConfig, context: Dict) -> HookResult:
        """Envía un webhook."""
        start_time = time.time()
        url = hook.params.get("url", "")
        payload = hook.params.get("payload", {})

        if not url:
            return HookResult(
                hook_type=HookType.WEBHOOK,
                status=HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                error="Webhook URL not provided"
            )

        try:
            import requests
            payload.update({
                "timestamp": datetime.now().isoformat(),
                "context": context
            })

            response = requests.post(
                url,
                json=payload,
                timeout=hook.timeout_seconds
            )

            return HookResult(
                hook_type=HookType.WEBHOOK,
                status=HookStatus.COMPLETED if response.status_code == 200 else HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                output=f"Webhook sent: {response.status_code}"
            )
        except Exception as e:
            return HookResult(
                hook_type=HookType.WEBHOOK,
                status=HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                error=f"Webhook failed: {e}"
            )

    def _execute_custom_script(self, hook: HookConfig, context: Dict) -> HookResult:
        """Ejecuta un script personalizado."""
        start_time = time.time()
        script_path = hook.params.get("script_path", "")
        args = hook.params.get("args", [])

        if not script_path or not os.path.exists(script_path):
            return HookResult(
                hook_type=HookType.CUSTOM_SCRIPT,
                status=HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                error=f"Script not found: {script_path}"
            )

        try:
            result = subprocess.run(
                [script_path] + args,
                capture_output=True,
                text=True,
                timeout=hook.timeout_seconds
            )

            return HookResult(
                hook_type=HookType.CUSTOM_SCRIPT,
                status=HookStatus.COMPLETED if result.returncode == 0 else HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                output=result.stdout if result.returncode == 0 else result.stderr
            )
        except Exception as e:
            return HookResult(
                hook_type=HookType.CUSTOM_SCRIPT,
                status=HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                error=f"Script execution failed: {e}"
            )

    def _execute_notification(self, hook: HookConfig, context: Dict) -> HookResult:
        """Envía una notificación."""
        start_time = time.time()
        message = hook.params.get("message", "Batch processing completed")
        title = hook.params.get("title", "KDP Master Suite")

        try:
            if os.name == "nt":
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, message, title, 0x40)
            else:
                subprocess.run(["notify-send", title, message])

            return HookResult(
                hook_type=HookType.NOTIFICATION,
                status=HookStatus.COMPLETED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                output="Notification sent"
            )
        except Exception as e:
            return HookResult(
                hook_type=HookType.NOTIFICATION,
                status=HookStatus.FAILED,
                execution_time_ms=int((time.time() - start_time) * 1000),
                error=f"Notification failed: {e}"
            )

    def get_results(self) -> List[HookResult]:
        """Obtiene los resultados de ejecución."""
        with self._lock:
            return self._results.copy()

    def clear_results(self) -> None:
        """Limpia los resultados."""
        with self._lock:
            self._results.clear()


def create_hook_executor() -> PostBatchHookExecutor:
    """Factory function para crear el executor de hooks."""
    return PostBatchHookExecutor()


def create_shutdown_hook(delay_seconds: int = 0) -> HookConfig:
    """Factory para hook de apagado."""
    return HookConfig(
        hook_type=HookType.SHUTDOWN,
        params={"delay_seconds": delay_seconds}
    )


def create_nas_hook(source_dir: str, dest_dir: str) -> HookConfig:
    """Factory para hook de mover a NAS."""
    return HookConfig(
        hook_type=HookType.MOVE_TO_NAS,
        params={"source_dir": source_dir, "dest_dir": dest_dir}
    )


def create_cleanup_hook(target_dir: str, patterns: Optional[List[str]] = None) -> HookConfig:
    """Factory para hook de limpieza."""
    return HookConfig(
        hook_type=HookType.CLEANUP,
        params={
            "target_dir": target_dir,
            "patterns": patterns or [".tmp", ".log", ".cache"],
            "max_age_days": 7
        }
    )


def create_webhook_hook(url: str, payload: Optional[Dict] = None) -> HookConfig:
    """Factory para hook de webhook."""
    return HookConfig(
        hook_type=HookType.WEBHOOK,
        params={"url": url, "payload": payload or {}}
    )


__all__ = [
    'PostBatchHookExecutor',
    'HookType',
    'HookStatus',
    'HookConfig',
    'HookResult',
    'create_hook_executor',
    'create_shutdown_hook',
    'create_nas_hook',
    'create_cleanup_hook',
    'create_webhook_hook'
]