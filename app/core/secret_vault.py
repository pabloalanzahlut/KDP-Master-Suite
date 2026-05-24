"""
SecretVault - Módulos de Infraestructura F1 CRÍTICO (Módulos 13-24)
Vault local para secretos, RBAC, compliance, enmascaramiento, y más.

Requiere: cryptography>=41.0.0
"""

import os
import io
import re
import json
import gzip
import base64
import hashlib
import logging
import subprocess
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any, Callable

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

logger = logging.getLogger("KDP_MASTER")

__all__ = [
    "SecretVault",
    "RBACController",
    "DataMasker",
    "ComplianceChecker",
    "IntrusionDetector",
    "NetworkIsolator",
    "SIEMLite",
    "LogRetentionManager",
]

_BASE_DIR = Path(__file__).resolve().parent.parent.parent
_DATA_DIR = _BASE_DIR / "data"


# =============================================================================
# Módulo 13: Vault Local para Secretos con Cifrado AES-256 (Fernet)
# Módulo 17: Rotación Automática de Claves de Cifrado
# Módulo 19: Validación de Integridad de Binarios (SHA-256)
# Módulo 24: Exportación Segura de Configuración para DR
# =============================================================================

class SecretVault:
    """Vault local para secretos con cifrado AES-256 vía Fernet.
    Incluye rotación de claves, integridad de binarios y backup seguro."""

    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = Path(data_dir or _DATA_DIR)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.vault_path = self.data_dir / "secret_vault.json"
        self.key_path = self.data_dir / ".vault_key"
        self._fernet = self._load_or_create_fernet()

    # -- Gestión de clave maestra --

    def _load_or_create_fernet(self) -> Fernet:
        try:
            if self.key_path.exists():
                with open(self.key_path, "rb") as f:
                    key = f.read()
                Fernet(key)
                return Fernet(key)
        except Exception as e:
            logger.warning(f"Error cargando vault key, generando nueva: {e}")
        return self._generate_new_key()

    def _generate_new_key(self) -> Fernet:
        key = Fernet.generate_key()
        with open(self.key_path, "wb") as f:
            f.write(key)
        if os.name == "nt":
            try:
                import ctypes
                ctypes.windll.kernel32.SetFileAttributesW(str(self.key_path), 0x02)
            except Exception:
                pass
        logger.info(f"Vault key generada en {self.key_path}")
        return Fernet(key)

    def _load_vault(self) -> Dict[str, str]:
        if not self.vault_path.exists():
            return {}
        try:
            with open(self.vault_path, "rb") as f:
                encrypted_data = f.read()
            if not encrypted_data:
                return {}
            decrypted = self._fernet.decrypt(encrypted_data)
            return json.loads(decrypted.decode())
        except Exception as e:
            logger.error(f"Error descifrando vault: {e}")
            return {}

    def _save_vault(self, vault: Dict[str, str]):
        try:
            plaintext = json.dumps(vault, ensure_ascii=False).encode()
            encrypted = self._fernet.encrypt(plaintext)
            with open(self.vault_path, "wb") as f:
                f.write(encrypted)
        except Exception as e:
            logger.error(f"Error cifrando vault: {e}")
            raise

    # -- API de secretos --

    def set_secret(self, key: str, value: str):
        vault = self._load_vault()
        vault[key] = value
        self._save_vault(vault)

    def get_secret(self, key: str) -> Optional[str]:
        vault = self._load_vault()
        return vault.get(key)

    def delete_secret(self, key: str) -> bool:
        vault = self._load_vault()
        if key in vault:
            del vault[key]
            self._save_vault(vault)
            return True
        return False

    def list_secrets(self) -> List[str]:
        vault = self._load_vault()
        return list(vault.keys())

    # -- Módulo 17: Rotación de claves --

    def rotate_master_key(self) -> bool:
        try:
            old_vault = self._load_vault()
            new_key = Fernet.generate_key()
            with open(self.key_path, "wb") as f:
                f.write(new_key)
            if os.name == "nt":
                try:
                    import ctypes
                    ctypes.windll.kernel32.SetFileAttributesW(str(self.key_path), 0x02)
                except Exception:
                    pass
            self._fernet = Fernet(new_key)
            self._save_vault(old_vault)
            logger.info("Master key rotada exitosamente")
            return True
        except Exception as e:
            logger.error(f"Error rotando master key: {e}")
            return False

    def get_key_age_days(self) -> float:
        try:
            if self.key_path.exists():
                mtime = os.path.getmtime(self.key_path)
                age = datetime.now() - datetime.fromtimestamp(mtime)
                return age.days + age.seconds / 86400
        except Exception:
            pass
        return 0.0

    def is_rotation_needed(self, max_age_days: int = 90) -> bool:
        return self.get_key_age_days() >= max_age_days

    # -- Módulo 19: Integridad de binarios --

    def verify_binary_integrity(self, filepath: str, expected_sha256: str) -> bool:
        try:
            path = Path(filepath)
            if not path.exists():
                logger.warning(f"Archivo no encontrado: {filepath}")
                return False
            sha = hashlib.sha256()
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    sha.update(chunk)
            return sha.hexdigest() == expected_sha256.lower()
        except Exception as e:
            logger.error(f"Error verificando integridad de {filepath}: {e}")
            return False

    def generate_binary_manifest(self, directory: str) -> str:
        manifest = {}
        base = Path(directory)
        if not base.exists():
            logger.error(f"Directorio no existe: {directory}")
            return ""
        for entry in sorted(base.rglob("*")):
            if entry.is_file():
                try:
                    sha = hashlib.sha256()
                    with open(entry, "rb") as f:
                        for chunk in iter(lambda: f.read(65536), b""):
                            sha.update(chunk)
                    rel = str(entry.relative_to(base))
                    manifest[rel] = sha.hexdigest()
                except Exception as e:
                    logger.warning(f"Error procesando {entry}: {e}")
        manifest_path = base / "manifest.json"
        try:
            with open(manifest_path, "w") as f:
                json.dump(manifest, f, indent=2)
            logger.info(f"Manifest generado: {manifest_path} ({len(manifest)} archivos)")
            return str(manifest_path)
        except Exception as e:
            logger.error(f"Error guardando manifest: {e}")
            return ""

    def verify_binary_manifest(self, manifest_file: str) -> Dict[str, Any]:
        result = {"passed": True, "verified": 0, "failed": 0, "errors": []}
        try:
            with open(manifest_file) as f:
                manifest = json.load(f)
            base = Path(manifest_file).parent
            for rel, expected_hash in manifest.items():
                full_path = base / rel
                if not full_path.exists():
                    result["passed"] = False
                    result["failed"] += 1
                    result["errors"].append(f"Falta: {rel}")
                    continue
                sha = hashlib.sha256()
                with open(full_path, "rb") as f:
                    for chunk in iter(lambda: f.read(65536), b""):
                        sha.update(chunk)
                if sha.hexdigest() != expected_hash:
                    result["passed"] = False
                    result["failed"] += 1
                    result["errors"].append(f"Hash mismatch: {rel}")
                else:
                    result["verified"] += 1
        except Exception as e:
            result["passed"] = False
            result["errors"].append(str(e))
        return result

    # -- Módulo 24: Backup seguro --

    def export_secure_backup(self, password: str) -> Optional[str]:
        try:
            vault = self._load_vault()
            rbac_path = self.data_dir / "rbac_policy.json"
            rbac = {}
            if rbac_path.exists():
                with open(rbac_path) as f:
                    rbac = json.load(f)
            backup_data = {
                "vault": vault,
                "rbac": rbac,
                "exported_at": datetime.now().isoformat(),
                "version": "1.0",
            }
            plaintext = json.dumps(backup_data, ensure_ascii=False).encode()
            salt = os.urandom(16)
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=600000,
                backend=default_backend(),
            )
            key = kdf.derive(password.encode())
            iv = os.urandom(12)
            cipher = Cipher(algorithms.AES(key), modes.GCM(iv), backend=default_backend())
            encryptor = cipher.encryptor()
            ciphertext = encryptor.update(plaintext) + encryptor.finalize()
            payload = salt + iv + encryptor.tag + ciphertext
            backup_path = self.data_dir / f"vault_backup_{datetime.now():%Y%m%d_%H%M%S}.enc"
            with open(backup_path, "wb") as f:
                f.write(payload)
            logger.info(f"Backup exportado: {backup_path}")
            return str(backup_path)
        except Exception as e:
            logger.error(f"Error exportando backup: {e}")
            return None

    def import_secure_backup(self, filepath: str, password: str) -> bool:
        try:
            with open(filepath, "rb") as f:
                payload = f.read()
            salt = payload[:16]
            iv = payload[16:28]
            tag = payload[28:44]
            ciphertext = payload[44:]
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=600000,
                backend=default_backend(),
            )
            key = kdf.derive(password.encode())
            cipher = Cipher(algorithms.AES(key), modes.GCM(iv, tag), backend=default_backend())
            decryptor = cipher.decryptor()
            plaintext = decryptor.update(ciphertext) + decryptor.finalize()
            backup_data = json.loads(plaintext.decode())
            if "vault" in backup_data:
                self._save_vault(backup_data["vault"])
            if "rbac" in backup_data:
                rbac_path = self.data_dir / "rbac_policy.json"
                with open(rbac_path, "w") as f:
                    json.dump(backup_data["rbac"], f, indent=2)
            logger.info(f"Backup importado desde {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error importando backup: {e}")
            return False


# =============================================================================
# Módulo 14: RBAC para Recursos de Infraestructura
# =============================================================================

class RBACController:
    """Control de acceso basado en roles (RBAC) para recursos de infraestructura."""

    DEFAULT_ROLES = {
        "admin": {"permissions": ["*:*"]},
        "operator": {"permissions": ["secrets:read", "secrets:write", "logs:read", "logs:write"]},
        "viewer": {"permissions": ["secrets:read", "logs:read"]},
    }

    def __init__(self, data_dir: Optional[Path] = None):
        self.policy_path = Path(data_dir or _DATA_DIR) / "rbac_policy.json"
        self.policy_path.parent.mkdir(parents=True, exist_ok=True)
        self._load_policy()

    def _load_policy(self):
        if self.policy_path.exists():
            try:
                with open(self.policy_path) as f:
                    self.roles = json.load(f)
                return
            except Exception as e:
                logger.warning(f"Error cargando RBAC policy: {e}")
        self.roles = {k: dict(v) for k, v in self.DEFAULT_ROLES.items()}
        self._save_policy()

    def _save_policy(self):
        try:
            with open(self.policy_path, "w") as f:
                json.dump(self.roles, f, indent=2)
        except Exception as e:
            logger.error(f"Error guardando RBAC policy: {e}")

    def add_role(self, name: str, permissions: List[str]):
        self.roles[name] = {"permissions": list(permissions)}
        self._save_policy()

    def remove_role(self, name: str) -> bool:
        if name in self.roles and name not in self.DEFAULT_ROLES:
            del self.roles[name]
            self._save_policy()
            return True
        return False

    def check_access(self, role: str, resource: str, action: str) -> bool:
        role_def = self.roles.get(role)
        if not role_def:
            return False
        perms = role_def.get("permissions", [])
        if "*:*" in perms:
            return True
        needed = f"{resource}:{action}"
        wildcard_resource = f"{resource}:*"
        wildcard_action = f"*:{action}"
        return needed in perms or wildcard_resource in perms or wildcard_action in perms

    def list_roles(self) -> Dict[str, Any]:
        return dict(self.roles)


# =============================================================================
# Módulo 15: Enmascaramiento de Datos Sensibles en Logs
# =============================================================================

class DataMasker:
    """Enmascara patrones de datos sensibles en strings de log."""

    PATTERNS = {
        "api_keys": re.compile(r"(sk-[a-zA-Z0-9]+)|(AIza[0-9A-Za-z\-_]{35,})"),
        "emails": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
        "passwords": re.compile(r"(?i)(password|passwd|pwd|secret|token|apikey)\s*[:=]\s*\S+"),
    }

    @staticmethod
    def mask_api_keys(text: str) -> str:
        return DataMasker.PATTERNS["api_keys"].sub(
            lambda m: m.group(0)[:3] + "****..." + m.group(0)[-4:], text
        )

    @staticmethod
    def mask_emails(text: str) -> str:
        return DataMasker.PATTERNS["emails"].sub(
            lambda m: "****@" + m.group(0).split("@")[1], text
        )

    @staticmethod
    def mask_passwords(text: str) -> str:
        return DataMasker.PATTERNS["passwords"].sub(
            lambda m: m.group(0).split(":")[0].split("=")[0] + ":****", text
        )

    @classmethod
    def mask_all(cls, text: str) -> str:
        text = cls.mask_api_keys(text)
        text = cls.mask_emails(text)
        text = cls.mask_passwords(text)
        return text


# =============================================================================
# Módulo 16: Compliance Checklist ISO 27001/SOC2
# =============================================================================

class ComplianceChecker:
    """Valida cumplimiento de infraestructura contra ISO 27001 y SOC2."""

    def __init__(self, vault=None, rbac=None, siem=None):
        self.vault = vault or SecretVault()
        self.rbac = rbac or RBACController()
        self.siem = siem or SIEMLite()

    def check_encryption_status(self) -> Dict[str, Any]:
        result = {"passed": True, "details": ""}
        checks = []
        key_exists = self.vault.key_path.exists()
        vault_exists = self.vault.vault_path.exists()
        checks.append(f"Vault key presente: {key_exists}")
        checks.append(f"Vault data presente: {vault_exists}")
        if key_exists:
            age = self.vault.get_key_age_days()
            checks.append(f"Edad de clave: {age:.1f} días")
            if age > 90:
                result["passed"] = False
                checks.append("ALERTA: Clave excede 90 días sin rotación")
        key_size_ok = key_exists and os.path.getsize(self.vault.key_path) >= 44
        if not key_size_ok:
            result["passed"] = False
            checks.append("ALERTA: Tamaño de clave inválido")
        result["details"] = "; ".join(checks)
        return result

    def check_access_control(self) -> Dict[str, Any]:
        result = {"passed": True, "details": ""}
        checks = []
        roles = self.rbac.list_roles()
        checks.append(f"Roles configurados: {len(roles)}")
        for rname, rdef in roles.items():
            perms = rdef.get("permissions", [])
            checks.append(f"  {rname}: {len(perms)} permisos")
        if "admin" not in roles:
            result["passed"] = False
            checks.append("ALERTA: Rol admin no definido")
        result["details"] = "; ".join(checks)
        return result

    def check_audit_logging(self) -> Dict[str, Any]:
        result = {"passed": True, "details": ""}
        checks = []
        siem_path = self.siem.log_path
        if siem_path.exists():
            size = os.path.getsize(siem_path)
            checks.append(f"Log de eventos presente ({size} bytes)")
        else:
            result["passed"] = False
            checks.append("ALERTA: Log de eventos no encontrado")
        events = self.siem.query_events(limit=1)
        checks.append(f"Eventos registrados: {self.siem.get_event_count()}")
        result["details"] = "; ".join(checks)
        return result

    def run_full_compliance_check(self) -> Dict[str, Dict[str, Any]]:
        return {
            "encryption_status": self.check_encryption_status(),
            "access_control": self.check_access_control(),
            "audit_logging": self.check_audit_logging(),
        }


# =============================================================================
# Módulo 18: Detección de Intrusión a Nivel de Proceso
# =============================================================================

class IntrusionDetector:
    """Monitorea procesos del sistema en busca de comportamiento sospechoso."""

    WHITELIST = {
        "python.exe", "pythonw.exe", "ollama.exe", "chrome.exe", "firefox.exe",
        "edge.exe", "explorer.exe", "svchost.exe", "conhost.exe", "powershell.exe",
        "cmd.exe", "taskmgr.exe", "notepad.exe", "code.exe", "winword.exe",
        "excel.exe", "powerpnt.exe", "outlook.exe", "teams.exe", "slack.exe",
        "discord.exe", "spotify.exe", "dwm.exe", "csrss.exe", "winlogon.exe",
        "services.exe", "lsass.exe", "smss.exe", "System", "SystemIdleProcess",
        "Registry", "memory compression", "RuntimeBroker.exe", "SearchIndexer.exe",
        "SecurityHealthSystray.exe", "Widgets.exe", "widgetservice.exe",
        "sihost.exe", "taskhostw.exe", "ShellExperienceHost.exe",
        "StartMenuExperienceHost.exe", "ctfmon.exe", "ApplicationFrameHost.exe",
        "shellexperiencehost.exe", "TabTip.exe", "TabTip32.exe",
        "LockApp.exe", "smartscreen.exe", "OfficeClickToRun.exe",
        "MicrosoftEdge.exe", "MicrosoftEdgeSH.exe", "browser_broker.exe",
    }

    def __init__(self):
        self.siem = SIEMLite()

    def get_running_processes(self) -> List[str]:
        try:
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "Get-Process | Select-Object -ExpandProperty ProcessName"],
                capture_output=True, text=True, timeout=10
            )
            names = set()
            for line in result.stdout.strip().split("\n"):
                line = line.strip().lower()
                if line and not line.startswith("Get-Process"):
                    names.add(line + ".exe")
            return sorted(names)
        except Exception as e:
            logger.error(f"Error obteniendo procesos: {e}")
            return []

    def check_unexpected_processes(self) -> Dict[str, Any]:
        running = self.get_running_processes()
        unexpected = [p for p in running if p.lower() not in self.WHITELIST]
        result = {
            "passed": len(unexpected) == 0,
            "total_processes": len(running),
            "unexpected_count": len(unexpected),
            "unexpected": unexpected[:20],
        }
        if unexpected:
            self.siem.log_event(
                "INTRUSION_SCAN", "WARNING",
                f"Procesos inesperados: {', '.join(unexpected[:10])}"
            )
        return result

    def check_file_integrity(self, paths: Optional[List[str]] = None) -> Dict[str, Any]:
        result = {"passed": True, "checked": 0, "modified": 0, "details": []}
        check_paths = paths or [
            str(_BASE_DIR / "app" / "core"),
        ]
        snapshots = self._load_snapshots()
        for path_str in check_paths:
            base = Path(path_str)
            if not base.exists():
                continue
            for entry in sorted(base.rglob("*.py")):
                try:
                    stat = entry.stat()
                    key = str(entry.relative_to(_BASE_DIR))
                    current = {"size": stat.st_size, "mtime": stat.st_mtime}
                    if key in snapshots:
                        if snapshots[key] != current:
                            result["passed"] = False
                            result["modified"] += 1
                            result["details"].append(f"Modificado: {key}")
                    result["checked"] += 1
                    snapshots[key] = current
                except Exception:
                    pass
        self._save_snapshots(snapshots)
        return result

    def _snapshot_path(self) -> Path:
        return _DATA_DIR / ".file_integrity_snapshots.json"

    def _load_snapshots(self) -> Dict:
        sp = self._snapshot_path()
        if sp.exists():
            try:
                with open(sp) as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _save_snapshots(self, data: Dict):
        try:
            sp = self._snapshot_path()
            sp.parent.mkdir(parents=True, exist_ok=True)
            with open(sp, "w") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def run_security_scan(self) -> Dict[str, Any]:
        return {
            "process_scan": self.check_unexpected_processes(),
            "file_integrity": self.check_file_integrity(),
        }


# =============================================================================
# Módulo 20: Aislamiento de Red para Operaciones de Texto
# Módulo 22: Validación de Configuración de Firewall
# =============================================================================

class NetworkIsolator:
    """Valida configuración de red para operaciones de solo texto."""

    def __init__(self):
        self.siem = SIEMLite()

    def get_network_profile(self) -> Dict[str, Any]:
        try:
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "Get-NetConnectionProfile | Select-Object Name, NetworkCategory, IPv4Connectivity"],
                capture_output=True, text=True, timeout=10
            )
            profiles = []
            for line in result.stdout.strip().split("\n"):
                line = line.strip()
                if line and not line.startswith("Get-NetConnectionProfile"):
                    profiles.append(line)
            return {"profiles": profiles, "raw": result.stdout.strip()}
        except Exception as e:
            return {"error": str(e)}

    def check_localhost_only(self) -> Dict[str, Any]:
        result = {
            "passed": False,
            "localhost_listening": [],
            "external_listening": [],
        }
        try:
            output = subprocess.run(
                ["netstat", "-ano"],
                capture_output=True, text=True, timeout=10
            )
            for line in output.stdout.split("\n"):
                parts = line.strip().split()
                if len(parts) >= 4 and "LISTENING" in line.upper():
                    addr = parts[1] if len(parts) > 1 else ""
                    port = parts[2] if len(parts) > 2 else ""
                    if addr.startswith("127.0.0.1") or addr.startswith("[::1]"):
                        result["localhost_listening"].append(f"{addr}:{port}")
                    elif addr != "0.0.0.0" and addr != "[::]":
                        result["external_listening"].append(f"{addr}:{port}")
            result["passed"] = len(result["external_listening"]) == 0
            return result
        except Exception as e:
            result["error"] = str(e)
            return result

    def validate_no_external_calls(self) -> Dict[str, Any]:
        result = {
            "passed": True,
            "allowed_endpoints": [],
            "blocked_endpoints": [],
        }
        allowed_prefixes = (
            "127.0.0.1", "::1", "localhost",
            "http://127.0.0.1", "http://localhost",
            "https://127.0.0.1", "https://localhost",
        )
        env_vars = [k for k in os.environ if any(x in k.lower() for x in ("url", "host", "endpoint", "api"))]
        for var in env_vars:
            val = os.environ.get(var, "").strip().lower()
            if val.startswith(allowed_prefixes):
                result["allowed_endpoints"].append(f"{var}={val}")
            elif val and not val.startswith(("http://localhost", "https://localhost")):
                result["blocked_endpoints"].append(f"{var}={val}")
                result["passed"] = False
        if not result["passed"]:
            self.siem.log_event(
                "NETWORK_VIOLATION", "WARNING",
                f"Endpoints externos detectados en entorno: {result['blocked_endpoints']}"
            )
        return result

    def validate_firewall_rules(self) -> Dict[str, Any]:
        result = {"passed": True, "blocking_rules": [], "total_rules": 0}
        try:
            output = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "Get-NetFirewallRule -Enabled True -Direction Inbound | "
                 "Where-Object {$_.Action -eq 'Block'} | "
                 "Select-Object -Property DisplayName, Direction, Action"],
                capture_output=True, text=True, timeout=15
            )
            lines = [l.strip() for l in output.stdout.split("\n") if l.strip()]
            result["total_rules"] = len(lines)
            for line in lines:
                if "Block" in line and not line.startswith("Get-NetFirewallRule"):
                    result["blocking_rules"].append(line)
            return result
        except Exception as e:
            result["error"] = str(e)
            return result

    def check_port_access(self, port: int) -> Dict[str, Any]:
        result = {"port": port, "accessible": False, "details": ""}
        try:
            output = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 f"Test-NetConnection -ComputerName 127.0.0.1 -Port {port} -WarningAction SilentlyContinue | "
                 f"Select-Object -ExpandProperty TcpTestSucceeded"],
                capture_output=True, text=True, timeout=10
            )
            accessible = "True" in output.stdout
            result["accessible"] = accessible
            result["details"] = "Accesible" if accessible else "Bloqueado o cerrado"
            return result
        except Exception as e:
            result["error"] = str(e)
            return result


# =============================================================================
# Módulo 21: SIEM-lite (Registro de Eventos de Seguridad)
# =============================================================================

class SIEMLite:
    """Sistema liviano de registro de eventos de seguridad (SIEM)."""

    SEVERITY_ORDER = {"INFO": 0, "WARNING": 1, "CRITICAL": 2}

    def __init__(self, data_dir: Optional[Path] = None):
        base = Path(data_dir or _DATA_DIR)
        base.mkdir(parents=True, exist_ok=True)
        self.log_path = base / "security_events.log"

    def log_event(self, event_type: str, severity: str, details: str):
        severity = severity.upper() if severity.upper() in self.SEVERITY_ORDER else "INFO"
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "severity": severity,
            "details": details,
        }
        try:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except Exception as e:
            logger.error(f"Error escribiendo evento SIEM: {e}")

    def query_events(
        self,
        event_type: Optional[str] = None,
        severity: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        if not self.log_path.exists():
            return []
        results = []
        try:
            with open(self.log_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entry = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if event_type and entry.get("event_type") != event_type:
                        continue
                    if severity and entry.get("severity") != severity.upper():
                        continue
                    results.append(entry)
        except Exception as e:
            logger.error(f"Error leyendo eventos SIEM: {e}")
        return results[-limit:]

    def get_alerts(self, min_severity: str = "WARNING", limit: int = 50) -> List[Dict[str, Any]]:
        min_order = self.SEVERITY_ORDER.get(min_severity.upper(), 0)
        all_events = self.query_events(limit=10000)
        alerts = [
            e for e in all_events
            if self.SEVERITY_ORDER.get(e.get("severity", "INFO"), 0) >= min_order
        ]
        return alerts[-limit:]

    def get_event_count(self) -> int:
        if not self.log_path.exists():
            return 0
        try:
            with open(self.log_path, "r", encoding="utf-8") as f:
                return sum(1 for line in f if line.strip())
        except Exception:
            return 0


# =============================================================================
# Módulo 23: Política de Retención de Logs con Encriptación
# =============================================================================

class LogRetentionManager:
    """Gestión de retención de logs con compresión y cifrado."""

    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = Path(data_dir or _DATA_DIR)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.policy_path = self.data_dir / "log_retention_policy.json"
        self.archive_dir = self.data_dir / "log_archive"
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        self._load_policy()

    def _load_policy(self):
        defaults = {"max_days": 30, "encrypt": True}
        if self.policy_path.exists():
            try:
                with open(self.policy_path) as f:
                    self.policy = {**defaults, **json.load(f)}
                return
            except Exception:
                pass
        self.policy = dict(defaults)
        self._save_policy()

    def _save_policy(self):
        try:
            with open(self.policy_path, "w") as f:
                json.dump(self.policy, f, indent=2)
        except Exception as e:
            logger.error(f"Error guardando retention policy: {e}")

    def set_retention_policy(self, max_days: int, encrypt: bool = True):
        self.policy["max_days"] = max(max_days, 1)
        self.policy["encrypt"] = encrypt
        self._save_policy()
        logger.info(f"Retention policy: max_days={max_days}, encrypt={encrypt}")

    def apply_retention(self) -> Dict[str, Any]:
        result = {"deleted": 0, "archived": 0, "errors": []}
        cutoff = datetime.now() - timedelta(days=self.policy["max_days"])
        for log_file in self.data_dir.glob("*.log*"):
            try:
                mtime = datetime.fromtimestamp(os.path.getmtime(log_file))
                if mtime < cutoff:
                    if self.policy["encrypt"]:
                        self._archive_and_encrypt(log_file)
                        result["archived"] += 1
                    log_file.unlink()
                    result["deleted"] += 1
            except Exception as e:
                result["errors"].append(f"{log_file.name}: {e}")
        return result

    def _archive_and_encrypt(self, path: Path):
        try:
            data = path.read_bytes()
            compressed = gzip.compress(data)
            fernet = self._get_archive_fernet()
            encrypted = fernet.encrypt(compressed)
            arc_name = f"{path.stem}_{datetime.now():%Y%m%d_%H%M%S}.enc"
            arc_path = self.archive_dir / arc_name
            arc_path.write_bytes(encrypted)
            logger.info(f"Log archivado y cifrado: {arc_path}")
        except Exception as e:
            logger.error(f"Error archivando {path}: {e}")

    def _get_archive_fernet(self) -> Fernet:
        key_file = self.data_dir / ".archive_key"
        if key_file.exists():
            try:
                return Fernet(key_file.read_bytes())
            except Exception:
                pass
        key = Fernet.generate_key()
        key_file.write_bytes(key)
        if os.name == "nt":
            try:
                import ctypes
                ctypes.windll.kernel32.SetFileAttributesW(str(key_file), 0x02)
            except Exception:
                pass
        return Fernet(key)

    def archive_logs(self) -> Dict[str, Any]:
        result = {"archived": 0, "errors": []}
        for log_file in self.data_dir.glob("*.log*"):
            try:
                if log_file.is_file() and log_file.stat().st_size > 0:
                    self._archive_and_encrypt(log_file)
                    result["archived"] += 1
            except Exception as e:
                result["errors"].append(f"{log_file.name}: {e}")
        return result
