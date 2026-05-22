"""
OllamaStartupEngine - Elite Corporate
Motor centralizado de auto-inicio para Ollama con deteccion de puertos,
polling ready-state, retry con backoff, auto-pull de modelos y cleanup.

Dependencias: ollama_pool.py (OllamaPool)
Autor: KDP Master System
Version: 1.0.0
"""

import os
import sys
import socket
import shutil
import logging
import subprocess
import threading
import time
import requests
from typing import Optional, Callable
from datetime import datetime

logger = logging.getLogger(__name__)

OLLAMA_PATHS = [
    os.path.expandvars("%LOCALAPPDATA%\\Programs\\Ollama\\ollama.exe"),
    os.path.expandvars("%PROGRAMFILES%\\Ollama\\ollama.exe"),
    os.path.join(os.environ.get("USERPROFILE", ""), ".local", "bin", "ollama.exe"),
    "ollama.exe"
]

OLLAMA_PORT = 11434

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
