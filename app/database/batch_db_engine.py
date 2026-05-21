"""
KDP_MASTER - Batch Database Engine
====================================
Motor de transacciones batch para operaciones masivas en base de datos.
Garantiza atomicidad y alto rendimiento para inserciones y actualizaciones.

Autor: KDP Master System
Version: 1.0.0
"""

import sqlite3
import logging
from typing import List, Any, Iterable, Tuple, Optional, Dict

logger = logging.getLogger(__name__)


class BatchDatabaseEngine:
    """
    Provee metodos para operaciones masivas en DB garantizando
    atomicidad y alto rendimiento.
    """
    
    def __init__(self, db_path: str):
        """
        Inicializa el motor batch.
        
        Args:
            db_path: Ruta a la base de datos SQLite
        """
        self.db_path = db_path
    
    def execute_bulk_insert(self, query: str, data: Iterable[Tuple[Any, ...]]) -> bool:
        """
        Ejecuta una insercion masiva en una unica transaccion.
        Ideal para el Monitor de Canales o importacion de metadatos.
        
        Args:
            query: Sentencia SQL con placeholders
            data: Iterable de tuplas con los datos
            
        Returns:
            True si se ejecuto correctamente
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.executemany(query, data)
            conn.commit()
            conn.close()
            logger.info(f"Bulk insert exitoso: {len(list(data))} registros")
            return True
        except sqlite3.Error as e:
            logger.error(f"[DATABASE BATCH ERROR] Fallo en transaccion masiva: {e}")
            return False
    
    def execute_atomic_batch(self, operations: List[Tuple[str, Tuple[Any, ...]]]) -> bool:
        """
        Ejecuta multiples sentencias SQL diferentes en un solo bloque atomico.
        Si una falla, ninguna se aplica (Rollback automatico).
        
        Args:
            operations: Lista de tuplas (query, params)
            
        Returns:
            True si se ejecuto correctamente
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            for query, params in operations:
                cursor.execute(query, params)
            conn.commit()
            conn.close()
            logger.info(f"Batch atomico exitoso: {len(operations)} operaciones")
            return True
        except sqlite3.Error as e:
            logger.error(f"[DATABASE ATOMIC ERROR] Error en bloque transaccional: {e}")
            return False
    
    def execute_bulk_update(self, query: str, data: Iterable[Tuple[Any, ...]]) -> bool:
        """
        Ejecuta actualizaciones masivas en una unica transaccion.
        
        Args:
            query: Sentencia UPDATE con placeholders
            data: Iterable de tuplas con los datos
            
        Returns:
            True si se ejecuto correctamente
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.executemany(query, data)
            conn.commit()
            conn.close()
            logger.info(f"Bulk update exitoso: {len(list(data))} registros")
            return True
        except sqlite3.Error as e:
            logger.error(f"[DATABASE BATCH UPDATE ERROR]: {e}")
            return False
    
    def execute_bulk_delete(self, query: str, data: Iterable[Tuple[Any, ...]]) -> bool:
        """
        Ejecuta eliminaciones masivas en una unica transaccion.
        
        Args:
            query: Sentencia DELETE con placeholders
            data: Iterable de tuplas con los datos
            
        Returns:
            True si se ejecuto correctamente
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.executemany(query, data)
            conn.commit()
            conn.close()
            logger.info(f"Bulk delete exitoso: {len(list(data))} registros")
            return True
        except sqlite3.Error as e:
            logger.error(f"[DATABASE BATCH DELETE ERROR]: {e}")
            return False
    
    def execute_with_retry(self, query: str, params: Tuple[Any, ...] = None,
                          max_retries: int = 3) -> Optional[sqlite3.Cursor]:
        """
        Ejecuta una query con reintentos automaticos.
        
        Args:
            query: Sentencia SQL
            params: Parametros opcionales
            max_retries: Numero maximo de reintentos
            
        Returns:
            Cursor con resultados o None si fallo
        """
        params = params or ()
        
        for attempt in range(max_retries):
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                cursor.execute(query, params)
                conn.commit()
                result = cursor
                conn.close()
                return result
            except sqlite3.Error as e:
                logger.warning(f"Intento {attempt + 1}/{max_retries} fallo: {e}")
                if attempt == max_retries - 1:
                    logger.error(f"Error despues de {max_retries} intentos: {e}")
                    return None
        return None
    
    def get_batch_stats(self, table_name: str) -> Dict:
        """
        Obtiene estadisticas de una tabla.
        
        Args:
            table_name: Nombre de la tabla
            
        Returns:
            Diccionario con estadisticas
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            total = cursor.fetchone()[0]
            
            conn.close()
            return {"table": table_name, "total_rows": total}
        except sqlite3.Error as e:
            logger.error(f"Error obteniendo stats de {table_name}: {e}")
            return {"table": table_name, "total_rows": 0, "error": str(e)}
