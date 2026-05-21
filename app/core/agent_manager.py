"""
KDP_MASTER - Agent Manager
============================
Gestiona la ejecucion de prompts y la persistencia de resultados.
Implementa el patron Service para desacoplar la UI del motor de IA.

Integrado con OllamaPool para ejecucion local y schema_agent_history para persistencia.

Autor: KDP Master System
Version: 1.0.0
"""

import time
import sqlite3
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path

try:
    from app.core.ollama_pool import OllamaPool
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

try:
    from app.database.schema_agent_history import insert_agent_history, get_agent_history
except ImportError:
    insert_agent_history = None
    get_agent_history = None

logger = logging.getLogger(__name__)


class AgentManager:
    """
    Gestiona la ejecucion de prompts y la persistencia de resultados.
    Implementa el patron Service para desacoplar la UI del motor de IA.
    """
    
    def __init__(self, db_path: str = None, ai_provider=None):
        """
        Inicializa el AgentManager.
        
        Args:
            db_path: Ruta a la base de datos para historial
            ai_provider: Proveedor de IA (OllamaPool u otro). Si es None, usa OllamaPool
        """
        if db_path is None:
            base_dir = Path(__file__).parent.parent.parent
            data_dir = base_dir / "data"
            data_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(data_dir / "channel_monitor.db")
        
        self.db_path = db_path
        self.ai_provider = ai_provider
        
        if self.ai_provider is None and OLLAMA_AVAILABLE:
            self.ai_provider = OllamaPool()
        
        logger.info(f"AgentManager inicializado - DB: {self.db_path}")
    
    def execute_agent_prompt(self, agent_name: str, prompt: str,
                            model: str = None) -> Dict[str, Any]:
        """
        Ejecuta un prompt, mide el rendimiento y guarda en el historial.
        
        Args:
            agent_name: Nombre del agente
            prompt: Prompt a ejecutar
            model: Modelo a usar (opcional)
            
        Returns:
            Diccionario con status, response, execution_time
        """
        start_time = time.time()
        
        try:
            if self.ai_provider is None:
                return {
                    "status": "error",
                    "message": "No hay proveedor de IA configurado",
                    "execution_time": 0
                }
            
            if hasattr(self.ai_provider, 'generate'):
                response_text = self.ai_provider.generate(prompt, model)
            elif hasattr(self.ai_provider, 'generate_completion'):
                response_text = self.ai_provider.generate_completion(prompt)
            else:
                response_text = str(self.ai_provider(prompt))
            
            execution_time = int((time.time() - start_time) * 1000)
            
            if response_text:
                result = {
                    "status": "success",
                    "response": response_text,
                    "execution_time": execution_time
                }
                
                self._log_execution(agent_name, prompt, response_text,
                                   execution_time, model, "success")
                return result
            else:
                execution_time = int((time.time() - start_time) * 1000)
                result = {
                    "status": "error",
                    "message": "La IA no retorno respuesta",
                    "execution_time": execution_time
                }
                self._log_execution(agent_name, prompt, None,
                                   execution_time, model, "error",
                                   "Sin respuesta de la IA")
                return result
                
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            logger.error(f"Error ejecutando agente {agent_name}: {e}")
            return {
                "status": "error",
                "message": str(e),
                "execution_time": execution_time
            }
    
    def execute_with_template(self, agent_name: str, template: str,
                             input_text: str, template_vars: Dict = None,
                             model: str = None) -> Dict[str, Any]:
        """
        Ejecuta un prompt usando una plantilla con variables.
        
        Args:
            agent_name: Nombre del agente
            template: Plantilla con placeholders
            input_text: Texto de entrada
            template_vars: Variables adicionales para la plantilla
            model: Modelo a usar
            
        Returns:
            Diccionario con resultado
        """
        vars_dict = {"input": input_text}
        if template_vars:
            vars_dict.update(template_vars)
        
        try:
            final_prompt = template.format(**vars_dict)
        except KeyError as e:
            return {
                "status": "error",
                "message": f"Variable de plantilla faltante: {e}"
            }
        
        return self.execute_agent_prompt(agent_name, final_prompt, model)
    
    def _log_execution(self, agent_name: str, prompt: str, response: str,
                      duration: int, model_used: str = None,
                      status: str = "success", error_message: str = None):
        """Persiste la ejecucion en la BD."""
        if insert_agent_history is None:
            logger.warning("Schema de historial no disponible, no se puede loguear")
            return
        
        insert_agent_history(
            db_path=self.db_path,
            agent_name=agent_name,
            prompt=prompt,
            response=response,
            model_used=model_used,
            execution_time_ms=duration,
            status=status,
            error_message=error_message
        )
    
    def get_history(self, limit: int = 50, agent_name: str = None) -> List[Dict]:
        """
        Recupera el historial reciente.
        
        Args:
            limit: Numero maximo de registros
            agent_name: Filtrar por nombre de agente
            
        Returns:
            Lista de diccionarios con el historial
        """
        if get_agent_history is None:
            logger.warning("Schema de historial no disponible")
            return []
        
        return get_agent_history(self.db_path, limit, agent_name)
    
    def get_available_agents(self) -> List[Dict]:
        """
        Retorna la lista de agentes disponibles con sus plantillas.
        
        Returns:
            Lista de diccionarios con info de agentes
        """
        return [
            {
                "id": "nicho_analisis",
                "name": "Analisis de Nicho",
                "template": "Analiza el potencial de ventas para el nicho: {input}\nConsidera competencia y estacionalidad.",
                "description": "Analiza nichos KDP para evaluar potencial"
            },
            {
                "id": "seo_optimizer",
                "name": "Optimizacion SEO",
                "template": "Genera 7 tags optimizados y un subtitulo persuasivo para: {input}",
                "description": "Genera tags SEO optimizados"
            },
            {
                "id": "legal_compliance",
                "name": "Legal Compliance",
                "template": "Verifica si el siguiente contenido infringe marcas registradas de Amazon: {input}",
                "description": "Verifica compliance legal"
            },
            {
                "id": "estructura_libro",
                "name": "Estructura de Libro",
                "template": "Propone una tabla de contenidos de 10 capitulos para un libro sobre: {input}",
                "description": "Genera estructura de libro"
            },
            {
                "id": "resumen_contenido",
                "name": "Resumen de Contenido",
                "template": "Resume el siguiente contenido de forma profesional: {input}",
                "description": "Resume contenido extenso"
            },
            {
                "id": "kdp_expert",
                "name": "Experto KDP",
                "template": "Actua como experto en KDP. Analiza este nicho: {input}",
                "description": "Analisis experto de nichos KDP"
            }
        ]
    
    def get_history_stats(self) -> Dict:
        """
        Obtiene estadisticas del historial de agentes.
        
        Returns:
            Diccionario con estadisticas
        """
        try:
            from app.database.schema_agent_history import get_agent_history_stats
            return get_agent_history_stats(self.db_path)
        except ImportError:
            return {}
    
    def clear_history(self, older_than_days: int = None) -> int:
        """
        Limpia el historial de agentes.
        
        Args:
            older_than_days: Si se especifica, solo borra registros mas antiguos
            
        Returns:
            Numero de registros eliminados
        """
        try:
            from app.database.schema_agent_history import clear_agent_history
            return clear_agent_history(self.db_path, older_than_days)
        except ImportError:
            return 0
