"""
KDP_MASTER - GEM Agent Service
=================================
Servicio para la gestion y ejecucion de Agentes de IA (GEM Agents).
Sigue el principio de Responsabilidad Unica (SRP).

Integrado con AgentManager para ejecucion y schema_agent_history para historial.

Autor: KDP Master System
Version: 1.0.0
"""

import logging
from datetime import datetime
from typing import List, Dict, Optional

try:
    from app.database.schema_agent_history import (
        insert_agent_history,
        get_agent_history,
        get_agent_history_stats
    )
except ImportError:
    insert_agent_history = None
    get_agent_history = None
    get_agent_history_stats = None

logger = logging.getLogger(__name__)


class GEMAgentService:
    """
    Servicio para la gestion y ejecucion de Agentes de IA (GEM Agents).
    Sigue el principio de Responsabilidad Unica (SRP).
    """
    
    def __init__(self, db_manager=None, ai_provider=None):
        """
        Inicializa el servicio de agentes GEM.
        
        Args:
            db_manager: DatabaseManager para operaciones de DB
            ai_provider: Proveedor de IA (OllamaPool u otro)
        """
        self.db = db_manager
        self.ai = ai_provider
        self.logger = logging.getLogger(__name__)
        
        self._templates = {
            "summarizer": "Resume el siguiente contenido de forma profesional: {input}",
            "kdp_expert": "Actua como experto en KDP. Analiza este nicho: {input}",
            "seo_optimizer": "Genera 10 tags SEO para este titulo: {input}",
            "nicho_analisis": "Analiza el potencial de ventas para el nicho: {input}\nConsidera competencia y estacionalidad.",
            "legal_compliance": "Verifica si el siguiente contenido infringe marcas registradas de Amazon: {input}",
            "estructura_libro": "Propone una tabla de contenidos de 10 capitulos para un libro sobre: {input}"
        }

    def execute_agent_prompt(self, agent_id: str, input_text: str,
                            template_vars: Dict = None) -> Dict:
        """
        Ejecuta un prompt utilizando un agente especifico y procesa la respuesta.
        
        Args:
            agent_id: ID del agente a ejecutar
            input_text: Texto de entrada
            template_vars: Variables adicionales para la plantilla
            
        Returns:
            Diccionario con status y contenido de respuesta
        """
        try:
            template = self._get_agent_template(agent_id)
            
            vars_dict = {"input": input_text}
            if template_vars:
                vars_dict.update(template_vars)
            
            final_prompt = template.format(**vars_dict)
            
            if self.ai:
                if hasattr(self.ai, 'generate'):
                    response = self.ai.generate(final_prompt)
                elif hasattr(self.ai, 'generate_completion'):
                    response = self.ai.generate_completion(final_prompt)
                else:
                    response = str(self.ai(final_prompt))
            else:
                response = "Proveedor de IA no configurado"
            
            self._save_to_history(agent_id, final_prompt, response)
            
            return {
                "status": "success",
                "content": response,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Error ejecutando agente {agent_id}: {str(e)}")
            return {"status": "error", "message": str(e)}

    def _save_to_history(self, agent_id: str, prompt: str, result: str):
        """
        Persiste la ejecucion en la base de datos para auditoria y consulta.
        """
        if insert_agent_history is None:
            return
        
        db_path = None
        if self.db and hasattr(self.db, 'db_path'):
            db_path = self.db.db_path
        
        if db_path is None:
            from pathlib import Path
            base_dir = Path(__file__).parent.parent.parent
            db_path = str(base_dir / "data" / "channel_monitor.db")
        
        try:
            insert_agent_history(
                db_path=db_path,
                agent_name=agent_id,
                prompt=prompt,
                response=result,
                status="success"
            )
        except Exception as e:
            self.logger.error(f"No se pudo guardar historial del agente: {e}")

    def get_agent_history(self, limit: int = 50) -> List[Dict]:
        """
        Recupera las ultimas ejecuciones de agentes.
        
        Args:
            limit: Numero maximo de registros
            
        Returns:
            Lista de diccionarios con el historial
        """
        if get_agent_history is None:
            return []
        
        db_path = None
        if self.db and hasattr(self.db, 'db_path'):
            db_path = self.db.db_path
        
        if db_path is None:
            from pathlib import Path
            base_dir = Path(__file__).parent.parent.parent
            db_path = str(base_dir / "data" / "channel_monitor.db")
        
        return get_agent_history(db_path, limit)

    def get_agent_stats(self) -> Dict:
        """
        Obtiene estadisticas de ejecuciones de agentes.
        
        Returns:
            Diccionario con estadisticas
        """
        if get_agent_history_stats is None:
            return {}
        
        db_path = None
        if self.db and hasattr(self.db, 'db_path'):
            db_path = self.db.db_path
        
        if db_path is None:
            from pathlib import Path
            base_dir = Path(__file__).parent.parent.parent
            db_path = str(base_dir / "data" / "channel_monitor.db")
        
        return get_agent_history_stats(db_path)

    def _get_agent_template(self, agent_id: str) -> str:
        """
        Retorna la plantilla base para el agente.
        
        Args:
            agent_id: ID del agente
            
        Returns:
            Plantilla del agente
        """
        return self._templates.get(agent_id, "{input}")

    def register_template(self, agent_id: str, template: str):
        """
        Registra una nueva plantilla de agente.
        
        Args:
            agent_id: ID del agente
            template: Plantilla con placeholders
        """
        self._templates[agent_id] = template

    def get_available_agents(self) -> List[Dict]:
        """
        Retorna la lista de agentes disponibles.
        
        Returns:
            Lista de diccionarios con info de agentes
        """
        return [
            {"id": aid, "name": aid.replace("_", " ").title()}
            for aid in self._templates.keys()
        ]
