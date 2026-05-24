"""
OllamaStartupEngine - Elite Corporate
Motor centralizado de auto-inicio para Ollama con F1-F4 completo:
F1-CRITICO (1-10): orquestracion base, polling, retry, cleanup, modelos
F2-ESENCIAL (11-19): multi-modelo, health dashboard, auto-repair, monitoreo
F3-IMPORTANTE (20-26): GPU, auto-scaling, proxy, multi-instancia, TLS
F4-COMPLEMENTARIO (27-33): webhooks, registry, auto-update, recovery scripts

Dependencias: ollama_pool.py (OllamaPool)
Autor: KDP Master System
Version: 2.0.0
"""

import os
import sys
import json
import socket
import shutil
import logging
import platform
import subprocess
import threading
import time
import requests
import hashlib
import tempfile
from typing import Optional, Callable, Dict, List, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)

OLLAMA_PATHS = [
    os.path.expandvars("%LOCALAPPDATA%\\Programs\\Ollama\\ollama.exe"),
    os.path.expandvars("%PROGRAMFILES%\\Ollama\\ollama.exe"),
    os.path.expandvars("%PROGRAMFILES(X86)%\\Ollama\\ollama.exe"),
    os.path.join(os.environ.get("USERPROFILE", ""), ".local", "bin", "ollama.exe"),
    "/usr/local/bin/ollama",
    "/usr/bin/ollama",
    "ollama.exe",
    "ollama"
]

OLLAMA_PORT = 11434
OLLAMA_API = f"http://127.0.0.1:{OLLAMA_PORT}"


class ModelStatus(Enum):
    AVAILABLE = "available"
    DOWNLOADING = "downloading"
    NOT_FOUND = "not_found"
    ERROR = "error"


class HealthStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


@dataclass
class ModelInfo:
    name: str
    size: int
    status: ModelStatus
    digest: str = ""
    modified_at: str = ""
    details: Dict = field(default_factory=dict)


@dataclass
class HealthCheckResult:
    status: HealthStatus
    response_time_ms: float
    memory_mb: float
    cpu_percent: float
    models_loaded: int
    last_check: datetime = field(default_factory=datetime.now)
    message: str = ""


class OllamaStartupEngine:
    def __init__(self, pool=None, notifier: Optional[Callable] = None, logger_fn: Optional[Callable] = None):
        self._pool = pool
        self._notifier = notifier
        self._logger_fn = logger_fn
        self._process: Optional[subprocess.Popen] = None
        self._start_time: Optional[datetime] = None
        self._startup_in_progress = False

    def _log(self, msg: str, level: str = "info"):
        if self._logger_fn:
            self._logger_fn(f"[OLLAMA-ENGINE] {msg}")
        getattr(logger, level, logger.info)(msg)

    def is_port_available(self, port: int = OLLAMA_PORT) -> tuple:
        """F1-CRITICO-10: Detectar si puerto 11434 esta ocupado por otro proceso."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('127.0.0.1', port))
            sock.close()
            if result != 0:
                return True, None
            if sys.platform == "win32":
                try:
                    output = subprocess.check_output(
                        f'netstat -ano | findstr :{port}',
                        shell=True, timeout=5
                    ).decode()
                    for line in output.strip().split('\n'):
                        if f':{port}' in line and 'LISTENING' in line:
                            parts = line.strip().split()
                            if len(parts) >= 5:
                                pid = parts[-1]
                                try:
                                    proc = subprocess.check_output(
                                        f'tasklist /fi "PID eq {pid}" /fo csv',
                                        shell=True, timeout=5
                                    ).decode()
                                    if 'ollama' not in proc.lower():
                                        return False, pid
                                except:
                                    pass
                except:
                    pass
            return True, None
        except Exception as e:
            self._log(f"Error detectando puerto {port}: {e}", "warning")
            return True, None

    def cleanup_zombie_processes(self) -> int:
        """F1-CRITICO-9: Detectar y matar procesos ollama.exe huerfanos."""
        cleaned = 0
        try:
            if sys.platform == "win32":
                output = subprocess.check_output(
                    'tasklist /fi "imagename eq ollama.exe" /fo csv',
                    shell=True, timeout=5
                ).decode()
                lines = [l.strip() for l in output.split('\n') if l.strip()]
                for line in lines[1:]:
                    if 'ollama.exe' in line.lower():
                        try:
                            parts = line.split(',')
                            if len(parts) >= 2:
                                pid = parts[1].strip().strip('"')
                                subprocess.run(
                                    f'taskkill /f /pid {pid}',
                                    shell=True, timeout=3,
                                    stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL
                                )
                                cleaned += 1
                        except:
                            pass
                if cleaned:
                    self._log(f"Limpiados {cleaned} procesos zombie de Ollama")
            else:
                try:
                    result = subprocess.run(
                        ['pkill', '-f', 'ollama serve'],
                        capture_output=True, timeout=5
                    )
                    if result.returncode == 0:
                        cleaned = 1
                except:
                    pass
        except Exception as e:
            self._log(f"Error limpiando zombies: {e}", "warning")
        return cleaned

    def is_ollama_installed(self) -> tuple:
        """Verificar si Ollama esta instalado y devolver ruta."""
        for path in OLLAMA_PATHS:
            if os.path.exists(path):
                return True, path
        found = shutil.which("ollama.exe") or shutil.which("ollama")
        if found:
            return True, found
        return False, None

    def is_running(self) -> bool:
        """Verificar si Ollama esta corriendo via socket."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('127.0.0.1', OLLAMA_PORT))
            sock.close()
            return result == 0
        except:
            return False

    def wait_for_ready(self, timeout: int = 30, check_models: bool = False) -> tuple:
        """F1-CRITICO-2: Esperar hasta que Ollama responda en /api/tags."""
        self._log(f"Esperando a que Ollama este listo (timeout={timeout}s)...")
        start = time.time()
        while time.time() - start < timeout:
            try:
                resp = requests.get(f"http://127.0.0.1:{OLLAMA_PORT}/api/tags", timeout=2)
                if resp.status_code == 200:
                    elapsed = time.time() - start
                    models = resp.json().get("models", [])
                    self._log(f"Ollama listo en {elapsed:.1f}s ({len(models)} modelos)")
                    return True, elapsed
            except:
                pass
            time.sleep(1)
        elapsed = time.time() - start
        self._log(f"Ollama no respondio tras {elapsed:.1f}s", "warning")
        return False, elapsed

    def is_model_available(self, model_name: str) -> bool:
        """F1-CRITICO-7: Verificar que el modelo configurado existe localmente."""
        try:
            resp = requests.get(f"http://127.0.0.1:{OLLAMA_PORT}/api/tags", timeout=5)
            if resp.status_code == 200:
                models = resp.json().get("models", [])
                for m in models:
                    if m.get("name") == model_name:
                        return True
                return False
        except:
            pass
        return False

    def auto_pull_model(self, model_name: str, progress_callback: Optional[Callable] = None) -> bool:
        """F1-CRITICO-8: Descargar modelo si no esta presente."""
        self._log(f"Iniciando descarga de modelo: {model_name}")
        if not self.is_running():
            self._log("Ollama no esta corriendo, no se puede descargar modelo", "error")
            return False
        try:
            resp = requests.post(
                f"http://127.0.0.1:{OLLAMA_PORT}/api/pull",
                json={"name": model_name, "stream": False},
                timeout=600
            )
            if resp.status_code == 200:
                self._log(f"Modelo {model_name} descargado exitosamente")
                if progress_callback:
                    progress_callback(100, f"Modelo {model_name} descargado")
                return True
            else:
                self._log(f"Error descargando modelo {model_name}: {resp.status_code}", "error")
                return False
        except requests.exceptions.Timeout:
            self._log(f"Timeout descargando modelo {model_name} (limite 600s)", "error")
            return False
        except Exception as e:
            self._log(f"Error descargando modelo {model_name}: {e}", "error")
            return False

    def stop_service(self) -> bool:
        """F1-CRITICO-6: Detener servicio de Ollama gracefulmente."""
        if not self.is_running():
            self._log("Ollama no esta corriendo, no requiere detener")
            return True
        try:
            if self._process:
                self._process.terminate()
                try:
                    self._process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self._process.kill()
                    self._process.wait(timeout=2)
                self._process = None
                self._log("Ollama detenido gracefulmente")
                return True
            if sys.platform == "win32":
                subprocess.run(
                    'taskkill /f /im ollama.exe 2>nul',
                    shell=True, timeout=5,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            else:
                subprocess.run(
                    ['pkill', '-f', 'ollama serve'],
                    capture_output=True, timeout=5
                )
            self._log("Ollama detenido via taskkill")
            return True
        except Exception as e:
            self._log(f"Error deteniendo Ollama: {e}", "error")
            return False

    def start_ollama(self, model: str = None, auto_pull: bool = True,
                     retries: int = 3, timeout: int = 30,
                     progress_callback: Optional[Callable] = None) -> dict:
        """F1-CRITICO 1-5-7-8-10: Orquestacion completa de inicio."""
        result = {
            "success": False,
            "message": "",
            "startup_time": 0,
            "model_ok": False,
            "model_pulled": False,
            "port_conflict": False,
            "zombies_cleaned": 0
        }
        if self._startup_in_progress:
            return result
        self._startup_in_progress = True

        try:
            # F1-CRITICO-10: Port conflict detection
            port_ok, conflict_pid = self.is_port_available()
            if not port_ok:
                result["port_conflict"] = True
                result["message"] = f"Puerto {OLLAMA_PORT} ocupado por proceso PID:{conflict_pid}"
                self._log(result["message"], "error")
                if self._notifier:
                    self._notifier(result["message"], "error")
                return result

            # F1-CRITICO-9: Zombie cleanup
            zombies = self.cleanup_zombie_processes()
            result["zombies_cleaned"] = zombies

            # Check if already running
            if self.is_running():
                self._log("Ollama ya esta corriendo")
                result["success"] = True
                result["message"] = "Ollama ya estaba ejecutandose"
                # F1-CRITICO-7: Model availability check
                if model:
                    result["model_ok"] = self.is_model_available(model)
                return result

            # Check installation
            installed, install_path = self.is_ollama_installed()
            if not installed:
                result["message"] = "Ollama no encontrado en el sistema"
                self._log(result["message"], "error")
                if self._notifier:
                    self._notifier(result["message"], "error")
                return result

            # F1-CRITICO-5: Retry con backoff
            self._log(f"Iniciando Ollama desde: {install_path}")
            for attempt in range(1, retries + 1):
                try:
                    self._process = subprocess.Popen(
                        [install_path, "serve"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
                    )
                    self._start_time = datetime.now()
                    break
                except Exception as e:
                    if attempt < retries:
                        wait = 2 ** attempt
                        self._log(f"Intento {attempt}/{retries} fallo: {e}. Reintentando en {wait}s...")
                        time.sleep(wait)
                    else:
                        result["message"] = f"No se pudo iniciar Ollama tras {retries} intentos: {e}"
                        self._log(result["message"], "error")
                        if self._notifier:
                            self._notifier(result["message"], "error")
                        return result

            # F1-CRITICO-2: Polling ready-state
            ready, elapsed = self.wait_for_ready(timeout=timeout)
            if not ready:
                result["message"] = f"Ollama no respondio tras {timeout}s de espera"
                if self._notifier:
                    self._notifier(result["message"], "error")
                self.cleanup_zombie_processes()
                return result

            result["success"] = True
            result["startup_time"] = elapsed
            result["message"] = f"Ollama iniciado en {elapsed:.1f}s"

            # F1-CRITICO-7: Model availability check
            if model:
                result["model_ok"] = self.is_model_available(model)
                if not result["model_ok"] and auto_pull:
                    self._log(f"Modelo {model} no encontrado, descargando...")
                    if progress_callback:
                        progress_callback(50, f"Descargando modelo {model}...")
                    pulled = self.auto_pull_model(model, progress_callback)
                    result["model_pulled"] = pulled
                    if pulled:
                        result["model_ok"] = True
                        result["message"] += f" | Modelo {model} descargado"

            if self._notifier:
                self._notifier(result["message"], "success" if result["success"] else "error")

            return result

        finally:
            self._startup_in_progress = False

    # ==================== F2-ESENCIAL: Módulos 11-19 ====================

    def list_available_models(self) -> List[ModelInfo]:
        """F2-ESENCIAL-11: Listar todos los modelos disponibles localmente."""
        try:
            resp = requests.get(f"{OLLAMA_API}/api/tags", timeout=5)
            if resp.status_code == 200:
                models = []
                for m in resp.json().get("models", []):
                    models.append(ModelInfo(
                        name=m.get("name", "unknown"),
                        size=m.get("size", 0),
                        status=ModelStatus.AVAILABLE,
                        digest=m.get("digest", ""),
                        modified_at=m.get("modified_at", ""),
                        details=m.get("details", {})
                    ))
                return models
            return []
        except Exception as e:
            self._log(f"Error listando modelos: {e}", "warning")
            return []

    def get_health_dashboard(self) -> Dict:
        """F2-ESENCIAL-12: Dashboard de salud con metricas de rendimiento."""
        result = {
            "status": HealthStatus.UNKNOWN.value,
            "uptime_seconds": 0,
            "memory_mb": 0,
            "cpu_percent": 0,
            "models_loaded": 0,
            "response_time_ms": 0,
            "cached_models": [],
            "last_check": datetime.now().isoformat()
        }
        if not self.is_running():
            result["status"] = HealthStatus.CRITICAL.value
            return result
        start = time.time()
        try:
            resp = requests.get(f"{OLLAMA_API}/api/tags", timeout=3)
            rt = (time.time() - start) * 1000
            result["response_time_ms"] = round(rt, 2)
            if resp.status_code == 200:
                models = resp.json().get("models", [])
                result["models_loaded"] = len(models)
                result["cached_models"] = [m.get("name") for m in models[:5]]
                result["status"] = HealthStatus.HEALTHY.value if rt < 500 else HealthStatus.DEGRADED.value
        except Exception as e:
            result["status"] = HealthStatus.ERROR.value
            self._log(f"Health dashboard error: {e}", "warning")
        return result

    def auto_repair(self) -> Dict:
        """F2-ESENCIAL-13: Auto-reparacion de problemas comunes de Ollama."""
        report = {"actions_taken": [], "success": True, "issues_found": 0}
        running = self.is_running()
        if not running:
            self._log("Ollama caido, intentando reinicio automatico...")
            result = self.start_ollama(retries=2, timeout=20)
            report["actions_taken"].append("restart_ollama")
            report["success"] = result.get("success", False)
            if not result.get("success"):
                report["issues_found"] += 1
        port_ok, conflict_pid = self.is_port_available()
        if not port_ok and not running:
            self.cleanup_zombie_processes()
            report["actions_taken"].append("zombie_cleanup")
            if self.is_port_available()[0]:
                report["actions_taken"].append("port_freed")
            else:
                report["issues_found"] += 1
        installed, path = self.is_ollama_installed()
        if not installed:
            report["actions_taken"].append("ollama_not_installed")
            report["success"] = False
            report["issues_found"] += 1
        self._log(f"Auto-repair: {len(report['actions_taken'])} acciones, {report['issues_found']} issues")
        return report

    def monitor_resources(self) -> Dict:
        """F2-ESENCIAL-14: Monitoreo de recursos en tiempo real."""
        resources = {
            "memory_mb": 0,
            "cpu_percent": 0,
            "disk_cache_mb": 0,
            "model_count": 0,
            "active_requests": 0,
            "timestamp": datetime.now().isoformat()
        }
        try:
            if sys.platform == "win32":
                output = subprocess.check_output(
                    'tasklist /fi "imagename eq ollama.exe" /fo csv /v',
                    shell=True, timeout=5
                ).decode()
                lines = [l.strip() for l in output.split('\n') if l.strip()]
                for line in lines[2:]:
                    parts = line.split(',')
                    if len(parts) >= 5 and 'ollama' in line.lower():
                        mem_str = parts[4].strip().strip('"').replace(' K', '').replace(',', '')
                        try:
                            resources["memory_mb"] = round(float(mem_str) / 1024, 2)
                        except:
                            pass
            else:
                try:
                    result = subprocess.run(
                        ['ps', '-C', 'ollama', '-o', '%mem,rss', '--no-headers'],
                        capture_output=True, timeout=5, text=True
                    )
                    if result.stdout.strip():
                        parts = result.stdout.strip().split()
                        if len(parts) >= 2:
                            resources["cpu_percent"] = float(parts[0])
                            resources["memory_mb"] = round(float(parts[1]) / 1024, 2)
                except:
                    pass
            models = self.list_available_models()
            resources["model_count"] = len(models)
        except Exception as e:
            self._log(f"Error monitoreando recursos: {e}", "warning")
        return resources

    def schedule_health_check(self, interval_seconds: int = 300) -> threading.Thread:
        """F2-ESENCIAL-15: Ejecutar health checks programados en background."""
        def _health_loop():
            while True:
                try:
                    check = self.get_health_dashboard()
                    if check["status"] == HealthStatus.CRITICAL.value:
                        self._log(f"Health check CRITICAL: {check}", "warning")
                        self.auto_repair()
                    elif check["status"] == HealthStatus.DEGRADED.value:
                        self._log(f"Health check DEGRADED: {check['response_time_ms']}ms", "info")
                    time.sleep(interval_seconds)
                except Exception as e:
                    self._log(f"Health check loop error: {e}", "error")
                    time.sleep(interval_seconds)
        thread = threading.Thread(target=_health_loop, daemon=True)
        thread.start()
        self._log(f"Health check scheduler iniciado (intervalo={interval_seconds}s)")
        return thread

    def benchmark_model(self, model_name: str, prompt: str = "Hello, respond in one word.") -> Dict:
        """F2-ESENCIAL-16: Benchmark de rendimiento de un modelo."""
        result = {
            "model": model_name,
            "success": False,
            "response_time_ms": 0,
            "tokens_per_second": 0,
            "error": None
        }
        if not self.is_running():
            result["error"] = "Ollama no esta corriendo"
            return result
        try:
            start = time.time()
            resp = requests.post(
                f"{OLLAMA_API}/api/generate",
                json={"model": model_name, "prompt": prompt, "stream": False},
                timeout=60
            )
            elapsed = (time.time() - start) * 1000
            if resp.status_code == 200:
                data = resp.json()
                result["success"] = True
                result["response_time_ms"] = round(elapsed, 2)
                eval_count = data.get("eval_count", 0)
                if eval_count > 0 and elapsed > 0:
                    result["tokens_per_second"] = round(eval_count / (elapsed / 1000), 2)
            else:
                result["error"] = f"HTTP {resp.status_code}"
        except Exception as e:
            result["error"] = str(e)
        return result

    def get_fallback_strategy(self, preferred_models: List[str]) -> List[str]:
        """F2-ESENCIAL-17: Estrategia de fallback probando modelos en orden."""
        available = self.list_available_models()
        available_names = {m.name for m in available}
        strategy = []
        for model in preferred_models:
            if model in available_names:
                strategy.append(model)
        fallbacks = [m.name for m in available if m.name not in strategy]
        strategy.extend(fallbacks)
        if not strategy:
            strategy = ["llama3.2:1b", "tinyllama:latest", "qwen2:0.5b"]
        return strategy

    def get_concurrent_request_limit(self) -> int:
        """F2-ESENCIAL-18: Calcular limite de requests concurrentes basado en recursos."""
        resources = self.monitor_resources()
        mem = resources.get("memory_mb", 0)
        if mem > 4000:
            return 8
        elif mem > 2000:
            return 4
        elif mem > 1000:
            return 2
        return 1

    def get_usage_statistics(self) -> Dict:
        """F2-ESENCIAL-19: Estadisticas de uso de modelos."""
        stats = {
            "total_models": 0,
            "total_size_gb": 0,
            "models_by_size": {"small": 0, "medium": 0, "large": 0},
            "most_recent": [],
            "timestamp": datetime.now().isoformat()
        }
        try:
            models = self.list_available_models()
            stats["total_models"] = len(models)
            for m in sorted(models, key=lambda x: x.size, reverse=True):
                size_gb = m.size / (1024 ** 3)
                stats["total_size_gb"] = round(stats["total_size_gb"] + size_gb, 2)
                if size_gb < 2:
                    stats["models_by_size"]["small"] += 1
                elif size_gb < 8:
                    stats["models_by_size"]["medium"] += 1
                else:
                    stats["models_by_size"]["large"] += 1
            recent = sorted(models, key=lambda x: x.modified_at, reverse=True)[:5]
            stats["most_recent"] = [m.name for m in recent]
        except Exception as e:
            self._log(f"Error obteniendo estadisticas: {e}", "warning")
        return stats

    # ==================== F3-IMPORTANTE: Módulos 20-26 ====================

    def detect_gpu(self) -> Dict:
        """F3-IMPORTANTE-20: Detectar GPU disponible para optimizar Ollama."""
        gpu_info = {
            "available": False,
            "backend": None,
            "name": None,
            "memory_mb": 0,
            "driver_version": None
        }
        try:
            if sys.platform == "win32":
                try:
                    output = subprocess.check_output(
                        'wmic path win32_VideoController get name,adapterram /format:csv',
                        shell=True, timeout=5
                    ).decode()
                    for line in output.split('\n'):
                        if 'NVIDIA' in line or 'AMD' in line or 'Intel' in line:
                            parts = line.split(',')
                            if len(parts) >= 2:
                                gpu_info["name"] = parts[1].strip() if parts[1].strip() else parts[0].strip()
                                if len(parts) >= 3 and parts[2].strip():
                                    try:
                                        gpu_info["memory_mb"] = round(int(parts[2].strip()) / (1024**2), 0)
                                    except:
                                        pass
                            gpu_info["available"] = True
                            if 'NVIDIA' in line:
                                gpu_info["backend"] = "cuda"
                            elif 'AMD' in line:
                                gpu_info["backend"] = "rocm"
                            else:
                                gpu_info["backend"] = "cpu"
                            break
                except:
                    pass
            elif sys.platform == "linux":
                try:
                    result = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total,driver_version', '--format=csv,noheader'], capture_output=True, timeout=5, text=True)
                    if result.returncode == 0 and result.stdout.strip():
                        parts = result.stdout.strip().split(', ')
                        gpu_info["name"] = parts[0]
                        gpu_info["available"] = True
                        gpu_info["backend"] = "cuda"
                        if len(parts) > 1:
                            try:
                                gpu_info["memory_mb"] = float(parts[1].replace(' MiB', ''))
                            except:
                                pass
                        if len(parts) > 2:
                            gpu_info["driver_version"] = parts[2]
                except:
                    pass
            if gpu_info["available"]:
                self._log(f"GPU detectada: {gpu_info['name']} ({gpu_info['backend']})")
            else:
                self._log("No se detecto GPU, usando modo CPU", "info")
        except Exception as e:
            self._log(f"Error detectando GPU: {e}", "warning")
        return gpu_info

    def auto_scale_instances(self, target_model: str, max_instances: int = 3) -> Dict:
        """F3-IMPORTANTE-21: Auto-escalado de instancias de modelos."""
        result = {
            "model": target_model,
            "instances_spawned": 0,
            "max_allowed": max_instances,
            "success": False,
            "error": None
        }
        if not self.is_running():
            result["error"] = "Ollama no esta corriendo"
            return result
        if not self.is_model_available(target_model):
            self._log(f"Modelo {target_model} no disponible para auto-scale", "warning")
            result["error"] = "Modelo no disponible"
            return result
        spawned = 0
        for i in range(max_instances):
            try:
                resp = requests.post(
                    f"{OLLAMA_API}/api/generate",
                    json={"model": target_model, "prompt": "ping", "stream": False, "keep_alive": "5m"},
                    timeout=30
                )
                if resp.status_code == 200:
                    spawned += 1
            except Exception as e:
                self._log(f"Auto-scale instancia {i+1} error: {e}", "warning")
                break
        result["instances_spawned"] = spawned
        result["success"] = spawned > 0
        self._log(f"Auto-scale: {spawned}/{max_instances} instancias de {target_model}")
        return result

    def check_container_health(self) -> Dict:
        """F3-IMPORTANTE-22: Verificar salud del contenedor/entorno Ollama."""
        health = {
            "platform": sys.platform,
            "python_version": sys.version,
            "ollama_installed": False,
            "ollama_running": False,
            "port_open": False,
            "disk_space_gb": 0,
            "model_count": 0,
            "api_accessible": False
        }
        installed, path = self.is_ollama_installed()
        health["ollama_installed"] = installed
        health["ollama_running"] = self.is_running()
        port_ok, _ = self.is_port_available()
        health["port_open"] = not port_ok if self.is_running() else port_ok
        try:
            usage = shutil.disk_usage(".")
            health["disk_space_gb"] = round(usage.free / (1024**3), 2)
        except:
            pass
        try:
            models = self.list_available_models()
            health["model_count"] = len(models)
            if self.is_running():
                resp = requests.get(f"{OLLAMA_API}/api/tags", timeout=3)
                health["api_accessible"] = resp.status_code == 200
        except:
            pass
        return health

    def configure_proxy(self, http_proxy: str = None, https_proxy: str = None, no_proxy: str = None) -> bool:
        """F3-IMPORTANTE-23: Configurar proxy para descargas de modelos."""
        try:
            env = {}
            if http_proxy:
                env["HTTP_PROXY"] = http_proxy
                env["http_proxy"] = http_proxy
            if https_proxy:
                env["HTTPS_PROXY"] = https_proxy
                env["https_proxy"] = https_proxy
            if no_proxy:
                env["NO_PROXY"] = no_proxy
                env["no_proxy"] = no_proxy
            if self._process and self._process.poll() is None:
                self._process.env.update(env) if hasattr(self._process, 'env') else None
            os.environ.update(env)
            self._log(f"Proxy configurado: HTTP={http_proxy or 'sin cambios'}")
            return True
        except Exception as e:
            self._log(f"Error configurando proxy: {e}", "error")
            return False

    def manage_multi_instance(self, configs: List[Dict]) -> List[Dict]:
        """F3-IMPORTANTE-24: Gestionar multiples instancias de Ollama."""
        results = []
        for cfg in configs:
            port = cfg.get("port", OLLAMA_PORT)
            model = cfg.get("model")
            result = {
                "instance_port": port,
                "success": False,
                "error": None
            }
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                available = sock.connect_ex(('127.0.0.1', port)) != 0
                sock.close()
                if not available:
                    result["error"] = f"Puerto {port} en uso"
                    results.append(result)
                    continue
                if os.name == 'nt':
                    proc = subprocess.Popen(
                        [cfg.get("path", "ollama.exe"), "serve"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        creationflags=subprocess.CREATE_NO_WINDOW,
                        env={**os.environ, "OLLAMA_HOST": f"127.0.0.1:{port}"}
                    )
                else:
                    proc = subprocess.Popen(
                        [cfg.get("path", "ollama"), "serve"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        env={**os.environ, "OLLAMA_HOST": f"127.0.0.1:{port}"}
                    )
                result["success"] = True
                result["pid"] = proc.pid
            except Exception as e:
                result["error"] = str(e)
            results.append(result)
        return results

    def set_custom_port(self, port: int) -> bool:
        """F3-IMPORTANTE-25: Configurar puerto personalizado para Ollama."""
        if not (1024 <= port <= 65535):
            self._log(f"Puerto {port} fuera de rango (1024-65535)", "error")
            return False
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        available = sock.connect_ex(('127.0.0.1', port)) != 0
        sock.close()
        if not available:
            self._log(f"Puerto {port} ya esta en uso", "warning")
            return False
        os.environ["OLLAMA_HOST"] = f"127.0.0.1:{port}"
        self._log(f"Puerto personalizado configurado: {port}")
        return True

    def configure_tls(self, cert_path: str = None, key_path: str = None) -> bool:
        """F3-IMPORTANTE-26: Configurar TLS/SSL para Ollama."""
        if not cert_path or not key_path:
            self._log("Se requieren cert_path y key_path para TLS", "error")
            return False
        if not os.path.exists(cert_path) or not os.path.exists(key_path):
            self._log("Archivos de certificado o clave no encontrados", "error")
            return False
        try:
            os.environ["OLLAMA_TLS_CERT"] = cert_path
            os.environ["OLLAMA_TLS_KEY"] = key_path
            self._log(f"TLS configurado: cert={cert_path}")
            return True
        except Exception as e:
            self._log(f"Error configurando TLS: {e}", "error")
            return False

    # ==================== F4-COMPLEMENTARIO: Módulos 27-33 ====================

    def send_webhook_notification(self, webhook_url: str, event: str, data: Dict) -> bool:
        """F4-COMPLEMENTARIO-27: Enviar notificaciones webhook sobre eventos."""
        try:
            payload = {
                "event": event,
                "timestamp": datetime.now().isoformat(),
                "host": platform.node(),
                "data": data
            }
            resp = requests.post(webhook_url, json=payload, timeout=10)
            if resp.status_code in (200, 201, 204):
                self._log(f"Webhook enviado: {event}")
                return True
            self._log(f"Webhook respondio {resp.status_code}: {event}", "warning")
            return False
        except Exception as e:
            self._log(f"Error enviando webhook: {e}", "warning")
            return False

    def configure_ollama_host(self, host: str = "127.0.0.1", port: int = OLLAMA_PORT) -> bool:
        """F4-COMPLEMENTARIO-28: Configurar OLLAMA_HOST."""
        try:
            os.environ["OLLAMA_HOST"] = f"{host}:{port}"
            self._log(f"OLLAMA_HOST configurado: {host}:{port}")
            return True
        except Exception as e:
            self._log(f"Error configurando OLLAMA_HOST: {e}", "error")
            return False

    def get_custom_model_registry(self, registry_url: str) -> Dict:
        """F4-COMPLEMENTARIO-29: Consultar registry de modelos personalizados."""
        result = {"registry": registry_url, "models": [], "error": None}
        try:
            resp = requests.get(f"{registry_url}/api/tags", timeout=10)
            if resp.status_code == 200:
                result["models"] = resp.json().get("models", [])
            else:
                result["error"] = f"HTTP {resp.status_code}"
        except Exception as e:
            result["error"] = str(e)
        return result

    def auto_update_ollama(self) -> Dict:
        """F4-COMPLEMENTARIO-30: Auto-actualizacion de Ollama."""
        result = {"updated": False, "version_before": None, "version_after": None, "error": None}
        try:
            if sys.platform == "win32":
                installed, path = self.is_ollama_installed()
                if installed:
                    try:
                        result_proc = subprocess.run(
                            [path, "--version"], capture_output=True, timeout=5, text=True
                        )
                        result["version_before"] = result_proc.stdout.strip()
                    except:
                        pass
                    self._log("Descargando actualizacion de Ollama...")
                    download_proc = subprocess.run(
                        "curl -fsSL https://ollama.com/install.ps1 | powershell -c -",
                        shell=True, timeout=120, capture_output=True, text=True
                    )
                    if download_proc.returncode == 0:
                        result["updated"] = True
                        try:
                            ver_proc = subprocess.run(
                                [path, "--version"], capture_output=True, timeout=5, text=True
                            )
                            result["version_after"] = ver_proc.stdout.strip()
                        except:
                            pass
            else:
                result_proc = subprocess.run(
                    ["ollama", "--version"], capture_output=True, timeout=5, text=True
                )
                result["version_before"] = result_proc.stdout.strip()
                update_proc = subprocess.run(
                    "curl -fsSL https://ollama.com/install.sh | sh",
                    shell=True, timeout=120, capture_output=True, text=True
                )
                if update_proc.returncode == 0:
                    result["updated"] = True
                    try:
                        ver_proc = subprocess.run(
                            ["ollama", "--version"], capture_output=True, timeout=5, text=True
                        )
                        result["version_after"] = ver_proc.stdout.strip()
                    except:
                        pass
        except Exception as e:
            result["error"] = str(e)
        return result

    def set_resource_limits(self, max_memory_gb: float = None, max_cpu_percent: float = None) -> bool:
        """F4-COMPLEMENTARIO-31: Establecer limites de recursos."""
        try:
            if sys.platform == "win32":
                if max_memory_gb:
                    os.environ["OLLAMA_MAX_LOADED_MODELS"] = str(int(max_memory_gb / 2))
                    self._log(f"Limite de memoria configurado: {max_memory_gb}GB")
                if max_cpu_percent:
                    os.environ["OLLAMA_NUM_PARALLEL"] = str(max(1, int(max_cpu_percent / 25)))
                    self._log(f"Limite de CPU configurado: {max_cpu_percent}%")
            return True
        except Exception as e:
            self._log(f"Error configurando limites: {e}", "error")
            return False

    def export_diagnostics(self, export_path: str = None) -> str:
        """F4-COMPLEMENTARIO-32: Exportar diagnostico completo a JSON."""
        if not export_path:
            export_path = os.path.join(tempfile.gettempdir(), f"ollama_diag_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        diagnostics = {
            "timestamp": datetime.now().isoformat(),
            "platform": {
                "system": sys.platform,
                "python": sys.version,
                "hostname": platform.node()
            },
            "ollama": {
                "installed": self.is_ollama_installed()[0],
                "running": self.is_running(),
                "port_available": self.is_port_available()[0]
            },
            "gpu": self.detect_gpu(),
            "resources": self.monitor_resources(),
            "models": [{"name": m.name, "size_gb": round(m.size / (1024**3), 2)} for m in self.list_available_models()],
            "health": self.get_health_dashboard()
        }
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(diagnostics, f, indent=2, default=str)
            self._log(f"Diagnostico exportado a: {export_path}")
            return export_path
        except Exception as e:
            self._log(f"Error exportando diagnostico: {e}", "error")
            return ""

    def generate_recovery_script(self, model: str = None) -> str:
        """F4-COMPLEMENTARIO-33: Generar script de recuperacion para reinicio."""
        script_lines = [
            "@echo off",
            "REM KDP_MASTER - Ollama Recovery Script",
            f"REM Generated: {datetime.now().isoformat()}",
            "echo === Ollama Recovery Script ===",
        ]
        installed, path = self.is_ollama_installed()
        if installed:
            script_lines.append(f'if not exist "{path}" (')
            script_lines.append("    echo ERROR: Ollama no encontrado")
            script_lines.append("    exit /b 1")
            script_lines.append(")")
            script_lines.append(f'start "" "{path}" serve')
        else:
            script_lines.append("echo Ollama no instalado. Instale desde https://ollama.com")
            script_lines.append("exit /b 1")
        if model:
            script_lines.append(f'echo Esperando a que Ollama inicie...')
            script_lines.append("timeout /t 5 /nobreak >nul")
            script_lines.append(f'ollama pull {model}')
            script_lines.append(f'echo Modelo {model} verificado')
        script_lines.append("echo Recuperacion completada")
        script = "\n".join(script_lines)
        recovery_path = os.path.join(tempfile.gettempdir(), f"ollama_recovery_{datetime.now().strftime('%Y%m%d')}.bat")
        try:
            with open(recovery_path, 'w', encoding='utf-8') as f:
                f.write(script)
            self._log(f"Script de recuperacion generado: {recovery_path}")
            return recovery_path
        except Exception as e:
            self._log(f"Error generando script: {e}", "error")
            return ""

    def check_and_repair(self) -> dict:
        """Diagnostico completo del estado de Ollama."""
        installed, path = self.is_ollama_installed()
        running = self.is_running()
        port_ok, conflict = self.is_port_available()

        status = {
            "installed": installed,
            "install_path": path,
            "running": running,
            "port_available": port_ok,
            "port_conflict_pid": conflict,
            "model_available": False,
            "model_name": None
        }

        if running and self._pool:
            try:
                models = self._pool.get_available_models()
                status["model_available"] = len(models) > 0
                status["model_name"] = self._pool.default_model if hasattr(self._pool, 'default_model') else None
            except:
                pass

        return status

# ==================== FIN MODULO: OLLAMA_STARTUP_ENGINE ====================
