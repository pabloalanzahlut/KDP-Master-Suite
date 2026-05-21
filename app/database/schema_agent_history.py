"""
KDP_MASTER - Agent History Schema
==================================
Schema para la tabla de historial de ejecuciones de agentes IA.
Integrado con DatabaseManager para persistencia de prompts y respuestas.

Autor: KDP Master System
Version: 1.0.0
"""

import sqlite3
import logging
from typing import Optional, Dict, List

logger = logging.getLogger(__name__)


def init_agent_history_table(db_path: str) -> bool:
    """
    Crea la tabla agent_history si no existe.
    
    Args:
        db_path: Ruta a la base de datos SQLite
        
    Returns:
        True si se creo correctamente, False en caso de error
    """
    query = """
    CREATE TABLE IF NOT EXISTS agent_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent_name TEXT NOT NULL,
        agent_id TEXT,
        prompt TEXT NOT NULL,
        response TEXT,
        model_used TEXT,
        tokens_estimated INTEGER,
        execution_time_ms INTEGER,
        status TEXT DEFAULT 'success',
        error_message TEXT,
        template_vars TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """
    try:
        conn = sqlite3.connect(db_path)
        conn.execute(query)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_agent_history_timestamp ON agent_history(timestamp DESC)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_agent_history_agent ON agent_history(agent_name)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_agent_history_status ON agent_history(status)")
        conn.commit()
        conn.close()
        logger.info("Tabla agent_history inicializada correctamente")
        return True
    except sqlite3.Error as e:
        logger.error(f"Error al crear tabla agent_history: {e}")
        return False


def insert_agent_history(db_path: str, agent_name: str, prompt: str,
                         response: str = None, model_used: str = None,
                         tokens_estimated: int = None, execution_time_ms: int = None,
                         status: str = "success", error_message: str = None,
                         agent_id: str = None, template_vars: str = None) -> bool:
    """
    Inserta un registro de ejecucion de agente en el historial.
    
    Args:
        db_path: Ruta a la base de datos
        agent_name: Nombre del agente
        prompt: Prompt enviado
        response: Respuesta recibida
        model_used: Modelo utilizado
        tokens_estimated: Tokens estimados
        execution_time_ms: Tiempo de ejecucion en ms
        status: Estado (success/error)
        error_message: Mensaje de error si aplica
        agent_id: ID del agente
        template_vars: Variables de plantilla usadas
        
    Returns:
        True si se inserto correctamente
    """
    query = """
        INSERT INTO agent_history 
        (agent_name, agent_id, prompt, response, model_used, tokens_estimated, 
         execution_time_ms, status, error_message, template_vars)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    try:
        conn = sqlite3.connect(db_path)
        conn.execute(query, (agent_name, agent_id, prompt, response, model_used,
                            tokens_estimated, execution_time_ms, status, error_message,
                            template_vars))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        logger.error(f"Error insertando historial de agente: {e}")
        return False


def get_agent_history(db_path: str, limit: int = 50, 
                      agent_name: str = None) -> List[Dict]:
    """
    Recupera el historial de ejecuciones de agentes.
    
    Args:
        db_path: Ruta a la base de datos
        limit: Numero maximo de registros
        agent_name: Filtrar por nombre de agente (opcional)
        
    Returns:
        Lista de diccionarios con el historial
    """
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        
        if agent_name:
            query = """
                SELECT * FROM agent_history 
                WHERE agent_name = ?
                ORDER BY timestamp DESC LIMIT ?
            """
            rows = conn.execute(query, (agent_name, limit)).fetchall()
        else:
            query = "SELECT * FROM agent_history ORDER BY timestamp DESC LIMIT ?"
            rows = conn.execute(query, (limit,)).fetchall()
        
        conn.close()
        return [dict(row) for row in rows]
    except sqlite3.Error as e:
        logger.error(f"Error obteniendo historial: {e}")
        return []


def get_agent_history_stats(db_path: str) -> Dict:
    """
    Obtiene estadisticas del historial de agentes.
    
    Args:
        db_path: Ruta a la base de datos
        
    Returns:
        Diccionario con estadisticas
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        cursor.execute("SELECT COUNT(*) FROM agent_history")
        stats['total_executions'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM agent_history WHERE status = 'success'")
        stats['successful'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM agent_history WHERE status = 'error'")
        stats['failed'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT AVG(execution_time_ms) FROM agent_history WHERE execution_time_ms IS NOT NULL")
        stats['avg_execution_time_ms'] = round(cursor.fetchone()[0] or 0, 2)
        
        cursor.execute("""
            SELECT agent_name, COUNT(*) as count 
            FROM agent_history 
            GROUP BY agent_name 
            ORDER BY count DESC
        """)
        stats['by_agent'] = {row[0]: row[1] for row in cursor.fetchall()}
        
        cursor.execute("""
            SELECT model_used, COUNT(*) as count 
            FROM agent_history 
            WHERE model_used IS NOT NULL
            GROUP BY model_used 
            ORDER BY count DESC
        """)
        stats['by_model'] = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        return stats
    except sqlite3.Error as e:
        logger.error(f"Error obteniendo stats de historial: {e}")
        return {}


def clear_agent_history(db_path: str, older_than_days: int = None) -> int:
    """
    Limpia el historial de agentes.
    
    Args:
        db_path: Ruta a la base de datos
        older_than_days: Si se especifica, solo borra registros mas antiguos que X dias
        
    Returns:
        Numero de registros eliminados
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        if older_than_days:
            cursor.execute("""
                DELETE FROM agent_history 
                WHERE timestamp < datetime('now', ?)
            """, (f'-{older_than_days} days',))
        else:
            cursor.execute("DELETE FROM agent_history")
        
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        logger.info(f"Historial de agentes limpiado: {deleted} registros eliminados")
        return deleted
    except sqlite3.Error as e:
        logger.error(f"Error limpiando historial: {e}")
        return 0
