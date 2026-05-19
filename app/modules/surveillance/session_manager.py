"""
KDP_MASTER - Surveillance Module 5: Session Manager
===================================================
Gestión de cookies/sesión persistente para mantener sesiones activas
y evitar re-logins en fuentes privadas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import time
import logging
import threading
import json
import os
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)


class SessionStatus(Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    INVALID = "invalid"
    REFRESHING = "refreshing"
    UNKNOWN = "unknown"


@dataclass
class SessionData:
    session_id: str
    cookies: Dict[str, str] = field(default_factory=dict)
    headers: Dict[str, str] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    last_used: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    domain: str = ""
    status: SessionStatus = SessionStatus.UNKNOWN
    refresh_token: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SessionConfig:
    session_dir: str = "data/sessions"
    max_session_age_hours: int = 24
    auto_refresh: bool = True
    refresh_threshold_minutes: int = 30
    cookie_prefix: str = "kdp_session_"
    max_sessions: int = 50


class SessionManager:
    """
    Gestor de Sesiones Persistentes
    Mantiene cookies y headers para evitar re-logins.
    """

    DEFAULT_CONFIG = SessionConfig()

    def __init__(self, config: Optional[SessionConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.Lock()
        self._sessions: Dict[str, SessionData] = {}
        self._session_file_path = Path(self.config.session_dir)
        
        self._session_file_path.mkdir(parents=True, exist_ok=True)

    def create_session(self, domain: str, session_id: Optional[str] = None,
                       cookies: Optional[Dict[str, str]] = None,
                       headers: Optional[Dict[str, str]] = None,
                       expires_in_hours: Optional[int] = None) -> SessionData:
        """
        Crea una nueva sesión.

        Args:
            domain: Dominio de la sesión (ej: youtube.com)
            session_id: ID de sesión (generado si no se provee)
            cookies: Cookies iniciales
            headers: Headers iniciales
            expires_in_hours: Horas hasta expiración

        Returns:
            SessionData
        """
        if not session_id:
            session_id = f"{self.config.cookie_prefix}{domain}_{int(time.time())}"

        expires_at = None
        if expires_in_hours:
            expires_at = datetime.now() + timedelta(hours=expires_in_hours)
        elif self.config.max_session_age_hours:
            expires_at = datetime.now() + timedelta(hours=self.config.max_session_age_hours)

        session = SessionData(
            session_id=session_id,
            domain=domain,
            cookies=cookies or {},
            headers=headers or {},
            expires_at=expires_at,
            status=SessionStatus.ACTIVE
        )

        with self._lock:
            self._sessions[session_id] = session
            self._cleanup_old_sessions()

        self._save_session(session)
        logger.info(f"Created session for domain: {domain}")
        
        return session

    def get_session(self, domain: str) -> Optional[SessionData]:
        """
        Obtiene la sesión activa para un dominio.

        Args:
            domain: Dominio a buscar

        Returns:
            SessionData o None si no existe
        """
        with self._lock:
            for session in self._sessions.values():
                if session.domain == domain:
                    if self._is_session_valid(session):
                        session.last_used = datetime.now()
                        return session
        
        loaded_session = self._load_session(domain)
        if loaded_session:
            with self._lock:
                self._sessions[loaded_session.session_id] = loaded_session
            return loaded_session

        return None

    def get_or_create_session(self, domain: str, cookies: Optional[Dict[str, str]] = None,
                               headers: Optional[Dict[str, str]] = None) -> SessionData:
        """Obtiene sesión existente o crea una nueva."""
        existing = self.get_session(domain)
        if existing:
            return existing
        
        return self.create_session(domain, cookies=cookies, headers=headers)

    def update_session(self, session_id: str, cookies: Optional[Dict[str, str]] = None,
                       headers: Optional[Dict[str, str]] = None) -> bool:
        """
        Actualiza una sesión existente.

        Args:
            session_id: ID de la sesión
            cookies: Nuevas cookies
            headers: Nuevos headers

        Returns:
            True si se actualizó correctamente
        """
        with self._lock:
            if session_id not in self._sessions:
                return False

            session = self._sessions[session_id]
            
            if cookies:
                session.cookies.update(cookies)
            if headers:
                session.headers.update(headers)
            
            session.last_used = datetime.now()

        self._save_session(session)
        return True

    def delete_session(self, session_id: str) -> bool:
        """Elimina una sesión."""
        with self._lock:
            if session_id in self._sessions:
                del self._sessions[session_id]
        
        session_file = self._session_file_path / f"{session_id}.json"
        if session_file.exists():
            session_file.unlink()
        
        logger.info(f"Deleted session: {session_id}")
        return True

    def _is_session_valid(self, session: SessionData) -> bool:
        """Verifica si una sesión es válida."""
        if session.status == SessionStatus.INVALID:
            return False

        if session.expires_at and datetime.now() > session.expires_at:
            session.status = SessionStatus.EXPIRED
            return False

        return True

    def _should_refresh(self, session: SessionData) -> bool:
        """Determina si la sesión debe ser refrescada."""
        if not self.config.auto_refresh:
            return False

        if not session.last_used:
            return True

        elapsed = (datetime.now() - session.last_used).total_seconds() / 60
        return elapsed >= self.config.refresh_threshold_minutes

    def needs_refresh(self, domain: str) -> bool:
        """Verifica si una sesión necesita ser refrescada."""
        session = self.get_session(domain)
        if not session:
            return False
        
        return self._should_refresh(session)

    def _cleanup_old_sessions(self) -> None:
        """Limpia sesiones antiguas si se excede el límite."""
        if len(self._sessions) > self.config.max_sessions:
            sorted_sessions = sorted(
                self._sessions.items(),
                key=lambda x: x[1].last_used
            )
            
            to_remove = len(self._sessions) - self.config.max_sessions
            for session_id, _ in sorted_sessions[:to_remove]:
                self.delete_session(session_id)

    def _save_session(self, session: SessionData) -> None:
        """Guarda sesión a disco."""
        try:
            session_file = self._session_file_path / f"{session.session_id}.json"
            
            data = {
                'session_id': session.session_id,
                'domain': session.domain,
                'cookies': session.cookies,
                'headers': session.headers,
                'created_at': session.created_at.isoformat(),
                'last_used': session.last_used.isoformat(),
                'expires_at': session.expires_at.isoformat() if session.expires_at else None,
                'refresh_token': session.refresh_token,
                'metadata': session.metadata
            }
            
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            logger.error(f"Error saving session: {e}")

    def _load_session(self, domain: str) -> Optional[SessionData]:
        """Carga sesión desde disco."""
        try:
            for session_file in self._session_file_path.glob("*.json"):
                with open(session_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    if data.get('domain') == domain:
                        session = SessionData(
                            session_id=data['session_id'],
                            domain=data['domain'],
                            cookies=data.get('cookies', {}),
                            headers=data.get('headers', {}),
                            created_at=datetime.fromisoformat(data['created_at']),
                            last_used=datetime.fromisoformat(data['last_used']),
                            expires_at=datetime.fromisoformat(data['expires_at']) if data.get('expires_at') else None,
                            refresh_token=data.get('refresh_token'),
                            metadata=data.get('metadata', {})
                        )
                        
                        if self._is_session_valid(session):
                            return session
                        else:
                            session_file.unlink()
                            
        except Exception as e:
            logger.error(f"Error loading session: {e}")
        
        return None

    def get_cookies_dict(self, domain: str) -> Dict[str, str]:
        """Retorna cookies en formato para requests."""
        session = self.get_session(domain)
        return session.cookies if session else {}

    def get_headers_dict(self, domain: str) -> Dict[str, str]:
        """Retorna headers en formato para requests."""
        session = self.get_session(domain)
        return session.headers if session else {}

    def get_status_summary(self) -> Dict:
        """Retorna resumen del estado."""
        with self._lock:
            return {
                "total_sessions": len(self._sessions),
                "active_sessions": len([s for s in self._sessions.values() if s.status == SessionStatus.ACTIVE]),
                "expired_sessions": len([s for s in self._sessions.values() if s.status == SessionStatus.EXPIRED]),
                "session_dir": str(self._session_file_path)
            }


def create_session_manager(config: Optional[SessionConfig] = None) -> SessionManager:
    """Factory function para crear SessionManager."""
    return SessionManager(config=config)