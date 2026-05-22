"""
KDP Master - Notification History Manager
=====================================
Gestor de historial de notificaciones para consulta y análisis.
"""

import sqlite3
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Any
import logging
import json

logger = logging.getLogger("kdp.notification_history")

class NotificationHistoryManager:
    """Gestor de historial de notificaciones almacenado en SQLite."""
    
    def __init__(self, db_path: str = None):
        """Inicializa el gestor de historial."""
        if db_path is None:
            db_path = self._get_default_db_path()
            
        self.db_path = db_path
        self._lock = threading.Lock()
        self.init_table()
        
    def _get_default_db_path(self) -> str:
        """Obtiene la ruta por defecto para la base de datos."""
        # Usar la misma carpeta knowledge que la KB
        base_dir = Path(__file__).parent.parent.parent
        db_dir = base_dir / "knowledge"
        db_dir.mkdir(exist_ok=True)
        return str(db_dir / "notification_history.db")
        
    def _get_connection(self) -> sqlite3.Connection:
        """Crea conexión a la base de datos."""
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        # Mejorar rendimiento para escrituras concurrentes
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.execute("PRAGMA cache_size=10000")
        conn.execute("PRAGMA temp_store=MEMORY")
        return conn
        
    def init_table(self):
        """Crea la tabla de historial si no existe."""
        with self._lock:
            conn = self._get_connection()
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS notification_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        title TEXT NOT NULL,
                        message TEXT NOT NULL,
                        type TEXT NOT NULL,
                        event_type TEXT,
                        channel_id TEXT,
                        is_summary BOOLEAN DEFAULT 0,
                        summary_count INTEGER DEFAULT 0,
                        user_action TEXT,  -- clicked, ignored, etc.
                        action_taken TEXT  -- what the user did with the notification
                    )
                """)
                
                # Índices para consultas rápidas
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_timestamp 
                    ON notification_history(timestamp DESC)
                """)
                
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_event_type 
                    ON notification_history(event_type)
                """)
                
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_channel_id 
                    ON notification_history(channel_id)
                """)
                
                conn.commit()
                logger.info(f"Tabla de historial de notificaciones inicializada: {self.db_path}")
                
            except Exception as e:
                logger.error(f"Error creating notification history table: {e}")
                conn.rollback()
            finally:
                conn.close()
    
    def log_notification(self, 
                        title: str,
                        message: str,
                        type: str = "info",
                        event_type: str = None,
                        channel_id: str = None,
                        is_summary: bool = False,
                        summary_count: int = 0,
                        user_action: str = None,
                        action_taken: str = None) -> bool:
        """
        Registra una notificación en el historial.
        
        Returns:
            True si se registró correctamente.
        """
        try:
            with self._lock:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO notification_history 
                    (timestamp, title, message, type, event_type, channel_id, 
                     is_summary, summary_count, user_action, action_taken)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    title,
                    message,
                    type,
                    event_type,
                    channel_id,
                    1 if is_summary else 0,
                    summary_count,
                    user_action,
                    action_taken
                ))
                
                conn.commit()
                logger.debug(f"Notificación registrada en historial: {title[:50]}...")
                return True
                
        except Exception as e:
            logger.error(f"Error logging notification to history: {e}")
            return False
        finally:
            if 'conn' in locals():
                conn.close()
    
    def get_recent_notifications(self, 
                               limit: int = 50,
                               event_type: str = None,
                               channel_id: str = None,
                               hours: int = 24,
                               include_summary: bool = True) -> List[Dict]:
        """
        Obtiene notificaciones recientes con filtros opcionales.
        
        Args:
            limit: Número máximo de resultados
            event_type: Filtrar por tipo de evento (new_video, processing_complete, etc.)
            channel_id: Filtrar por ID de canal
            hours: Horas hacia atrás desde ahora
            include_summary: Incluir notificaciones de resumen
            
        Returns:
            Lista de diccionarios con las notificaciones
        """
        try:
            with self._lock:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                # Construir consulta dinámicamente
                where_clauses = []
                params = []
                
                # Filtro de tiempo
                since_time = (datetime.now() - timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M:%S")
                where_clauses.append("timestamp >= ?")
                params.append(since_time)
                
                # Filtro de tipo de evento
                if event_type:
                    where_clauses.append("event_type = ?")
                    params.append(event_type)
                    
                # Filtro de canal
                if channel_id:
                    where_clauses.append("channel_id = ?")
                    params.append(channel_id)
                    
                # Filtro de resúmenes
                if not include_summary:
                    where_clauses.append("is_summary = 0")
                
                where_clause = " AND ".join(where_clauses) if where_clauses else "1=1"
                
                query = f"""
                    SELECT id, timestamp, title, message, type, event_type, 
                           channel_id, is_summary, summary_count, user_action, action_taken
                    FROM notification_history
                    WHERE {where_clause}
                    ORDER BY timestamp DESC
                    LIMIT ?
                """
                params.append(limit)
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                # Convertir a lista de diccionarios
                result = []
                for row in rows:
                    result.append({
                        "id": row["id"],
                        "timestamp": row["timestamp"],
                        "title": row["title"],
                        "message": row["message"],
                        "type": row["type"],
                        "event_type": row["event_type"],
                        "channel_id": row["channel_id"],
                        "is_summary": bool(row["is_summary"]),
                        "summary_count": row["summary_count"],
                        "user_action": row["user_action"],
                        "action_taken": row["action_taken"]
                    })
                
                return result
                
        except Exception as e:
            logger.error(f"Error fetching notification history: {e}")
            return []
        finally:
            if 'conn' in locals():
                conn.close()
    
    def get_notification_stats(self, 
                             hours: int = 24,
                             channel_id: str = None) -> Dict[str, Any]:
        """
        Obtiene estadísticas de notificaciones.
        
        Returns:
            Diccionario con conteos y métricas
        """
        try:
            with self._lock:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                # Construir consulta base
                where_clauses = []
                params = []
                
                # Filtro de tiempo
                since_time = (datetime.now() - timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M:%S")
                where_clauses.append("timestamp >= ?")
                params.append(since_time)
                
                # Filtro de canal
                if channel_id:
                    where_clauses.append("channel_id = ?")
                    params.append(channel_id)
                
                where_clause = " AND ".join(where_clauses) if where_clauses else "1=1"
                
                # Total de notificaciones
                cursor.execute(f"""
                    SELECT COUNT(*) as total
                    FROM notification_history
                    WHERE {where_clause}
                """, params)
                total = cursor.fetchone()["total"]
                
                # Notificaciones de resumen
                cursor.execute(f"""
                    SELECT COUNT(*) as summary_count
                    FROM notification_history
                    WHERE {where_clause} AND is_summary = 1
                """, params)
                summary_count = cursor.fetchone()["summary_count"]
                
                # Por tipo de evento
                cursor.execute(f"""
                    SELECT event_type, COUNT(*) as count
                    FROM notification_history
                    WHERE {where_clause}
                    GROUP BY event_type
                    ORDER BY count DESC
                """, params)
                event_type_counts = {row["event_type"]: row["count"] for row in cursor.fetchall()}
                
                # Por canal (top 10)
                cursor.execute(f"""
                    SELECT channel_id, COUNT(*) as count
                    FROM notification_history
                    WHERE {where_clause} AND channel_id IS NOT NULL
                    GROUP BY channel_id
                    ORDER BY count DESC
                    LIMIT 10
                """, params)
                channel_counts = {row["channel_id"]: row["count"] for row in cursor.fetchall()}
                
                # Tasas de acción (si hay datos)
                cursor.execute(f"""
                    SELECT user_action, COUNT(*) as count
                    FROM notification_history
                    WHERE {where_clause} AND user_action IS NOT NULL
                    GROUP BY user_action
                """, params)
                action_counts = {row["user_action"]: row["count"] for row in cursor.fetchall()}
                
                return {
                    "period_hours": hours,
                    "total_notifications": total,
                    "summary_notifications": summary_count,
                    "regular_notifications": total - summary_count,
                    "events_by_type": event_type_counts,
                    "top_channels": channel_counts,
                    "user_actions": action_counts,
                    "reduction_ratio": round((summary_count / max(total, 1)) * 100, 1) if total > 0 else 0
                }
                
        except Exception as e:
            logger.error(f"Error getting notification stats: {e}")
            return {}
        finally:
            if 'conn' in locals():
                conn.close()
    
    def export_to_csv(self, 
                     file_path: str,
                     limit: int = 1000,
                     event_type: str = None,
                     channel_id: str = None,
                     hours: int = 168) -> bool:  # 1 semana por defecto
        """
        Exporta el historial a CSV.
        
        Returns:
            True si se exportó correctamente.
        """
        try:
            import csv
            
            notifications = self.get_recent_notifications(
                limit=limit,
                event_type=event_type,
                channel_id=channel_id,
                hours=hours,
                include_summary=True
            )
            
            if not notifications:
                logger.warning("No hay notificaciones para exportar")
                return False
                
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['id', 'timestamp', 'title', 'message', 'type', 
                            'event_type', 'channel_id', 'is_summary', 'summary_count',
                            'user_action', 'action_taken']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for notif in notifications:
                    writer.writerow(notif)
                    
            logger.info(f"Historial exportado a CSV: {file_path} ({len(notifications)} registros)")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting notification history to CSV: {e}")
            return False
    
    def clear_old_notifications(self, days: int = 30) -> int:
        """
        Elimina notificaciones antiguas.
        
        Returns:
            Número de registros eliminados.
        """
        try:
            with self._lock:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
                
                cursor.execute("""
                    DELETE FROM notification_history
                    WHERE timestamp < ?
                """, (cutoff_date,))
                
                deleted_count = cursor.rowcount
                conn.commit()
                
                logger.info(f"Eliminadas {deleted_count} notificaciones antiguas (> {days} días)")
                return deleted_count
                
        except Exception as e:
            logger.error(f"Error clearing old notifications: {e}")
            return 0
        finally:
            if 'conn' in locals():
                conn.close()
    
    def get_channels_with_activity(self, hours: int = 24) -> List[str]:
        """
        Obtiene lista de canales con actividad reciente.
        
        Returns:
            Lista de IDs de canales activos
        """
        try:
            with self._lock:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                since_time = (datetime.now() - timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M:%S")
                
                cursor.execute("""
                    SELECT DISTINCT channel_id
                    FROM notification_history
                    WHERE channel_id IS NOT NULL 
                    AND timestamp >= ?
                    ORDER BY channel_id
                """, (since_time,))
                
                channels = [row["channel_id"] for row in cursor.fetchall()]
                return channels
                
        except Exception as e:
            logger.error(f"Error getting active channels: {e}")
            return []
        finally:
            if 'conn' in locals():
                conn.close()


# Instancia singleton para uso global
_history_manager = None

def get_notification_history_manager() -> NotificationHistoryManager:
    """Obtiene la instancia singleton del gestor de historial."""
    global _history_manager
    if _history_manager is None:
        _history_manager = NotificationHistoryManager()
    return _history_manager

def log_notification(title: str, 
                    message: str,
                    type: str = "info",
                    event_type: str = None,
                    channel_id: str = None,
                    is_summary: bool = False,
                    summary_count: int = 0,
                    user_action: str = None,
                    action_taken: str = None) -> bool:
    """
    Función de conveniencia para registrar una notificación.
    
    Wrapper alrededor del método de instancia para facilitar el uso.
    """
    manager = get_notification_history_manager()
    return manager.log_notification(
        title=title,
        message=message,
        type=type,
        event_type=event_type,
        channel_id=channel_id,
        is_summary=is_summary,
        summary_count=summary_count,
        user_action=user_action,
        action_taken=action_taken
    )

def get_recent_notifications(limit: int = 50, **kwargs) -> List[Dict]:
    """Función de conveniencia para obtener notificaciones recientes."""
    manager = get_notification_history_manager()
    return manager.get_recent_notifications(limit=limit, **kwargs)

def get_notification_stats(**kwargs) -> Dict[str, Any]:
    """Función de conveniencia para obtener estadísticas."""
    manager = get_notification_history_manager()
    return manager.get_notification_stats(**kwargs)

if __name__ == "__main__":
    # Test básico
    print("Testing Notification History Manager...")
    
    manager = NotificationHistoryManager()
    
    # Registrar algunas notificaciones de prueba
    manager.log_notification(
        title="Test Video Detected",
        message="Nuevo video detectado: Cómo hacer KDP en 2026",
        type="info",
        event_type="new_video",
        channel_id="test_channel_1",
        is_summary=False
    )
    
    manager.log_notification(
        title="Resumen de Actividad",
        message="5 videos nuevos de 2 canales",
        type="info",
        event_type="summary",
        channel_id=None,
        is_summary=True,
        summary_count=5
    )
    
    # Obtener notificaciones recientes
    recent = manager.get_recent_notifications(limit=10)
    print(f"Notificaciones recientes: {len(recent)}")
    for notif in recent:
        print(f"  - [{notif['timestamp']}] {notif['title']}")
    
    # Obtener estadísticas
    stats = manager.get_notification_stats(hours=1)
    print(f"Estadísticas: {json.dumps(stats, indent=2)}")
    
    print("Test completado.")