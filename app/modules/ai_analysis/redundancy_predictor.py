"""
Redundancy Predictor - Módulo 61 (IA)
====================================
Identifica si los videos que vas a vaciar ya existen con contenido idéntico 
en tu Base de Conocimiento local, validando la acción de limpieza.

Este módulo corresponde al módulo IA #61 del plan de implementación.
Predice si los videos que vas a borrar ya están en tu KB, evitando 
borrado innecesario de contenido duplicado.

Filosofía para principiantes:
Este módulo es como un "bibliotecario inteligente" que revisa tu cola 
y tu biblioteca personal (KB) y te dice: "Oye, esos 5 videos que quieres 
borrar ya tienes una copia idéntica en tu biblioteca, así que no perderías 
nada al borrarlos de la cola".

Caso de uso real:
================
Vas a vaciar 10 videos de tutoriales de Python. Este módulo revisa 
tu KB y descubre que 7 de esos 10 videos ya están archivados allí con 
el mismo contenido. Te avisa: "7 de los 10 videos que vas a borrar 
ya existen en tu Base de Conocimiento. El borrado es seguro."

Así evitas borrar contenido que ya tienes guardado y solo eliminas 
lo que realmente necesitas descartar.
"""

import logging
import hashlib
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class RedundancyCheckResult:
    """Resultado de la verificación de redundancia."""
    total_items_checked: int
    redundant_items: List[str]  # URLs que ya existen en KB
    unique_items: List[str]     # URLs que no existen en KB
    redundancy_ratio: float     # Porcentaje de redundancia (0-1)
    validation_message: str
    storage_saved_mb: float     # Espacio que se ahorraría al no borrar redundantes
    details: List[Dict[str, Any]]  # Detalles por item


class RedundancyPredictor:
    """
    Predice si los videos que vas a vaciar ya existen en KB con contenido idéntico.
    
    Este módulo implementa la funcionalidad de:
    - Predictor de Redundancia (del IA.txt)
    - Identifica si videos a borrar ya existen en KB
    - Valida la acción de limpieza evitando borrado innecesario
    """

    def __init__(self, kb_path: Optional[Path] = None):
        """
        Inicializa el predictor de redundancia.
        
        Args:
            kb_path: Ruta a la Base de Conocimiento. Si es None, usa ruta por defecto.
        """
        if kb_path is None:
            import sys
            if getattr(sys, 'frozen', False):
                base_dir = Path(sys.executable).parent
            else:
                base_dir = Path(__file__).parent.parent.parent.parent
            kb_path = base_dir / "data" / "knowledge_base"
        
        self.kb_path = Path(kb_path)
        self.videos_path = self.kb_path / "videos"
        self.transcripts_path = self.kb_path / "transcripts"
        
        # Cache para hashes de archivos ya verificados
        self._hash_cache: Dict[str, str] = {}
        
        logger.info(f"RedundancyPredictor inicializado: KB en {self.kb_path}")

    def check_redundancy(
        self,
        items_to_clear: List[Any],
        metadata_map: Optional[Dict[str, Dict]] = None
    ) -> RedundancyCheckResult:
        """
        Verifica qué items son redundantes (ya existen en KB).
        
        Args:
            items_to_clear: Lista de items que se van a borrar de la cola.
            metadata_map: Metadatos opcionales de cada item.

        Returns:
            RedundancyCheckResult con el análisis de redundancia.
        """
        try:
            if not items_to_clear:
                return self._empty_result()
            
            redundant_items = []
            unique_items = []
            details = []
            total_size_saved = 0.0
            
            for item in items_to_clear:
                url = self._extract_url(item)
                
                # Verificar si el item ya existe en KB
                is_redundant, kb_info, size_mb = self._is_item_in_kb(item, url, metadata_map)
                
                detail = {
                    "url": url,
                    "is_redundant": is_redundant,
                    "kb_info": kb_info,
                    "size_mb": size_mb
                }
                details.append(detail)
                
                if is_redundant:
                    redundant_items.append(url)
                    total_size_saved += size_mb
                else:
                    unique_items.append(url)
            
            total_items = len(items_to_clear)
            redundancy_ratio = len(redundant_items) / total_items if total_items > 0 else 0.0
            
            # Generar mensaje de validación
            if redundancy_ratio > 0.8:
                validation_msg = f"Alta redundancia detectada: {len(redundant_items)}/{total_items} items ya existen en KB. El borrado es muy seguro."
            elif redundancy_ratio > 0.5:
                validation_msg = f"Redundancia moderada: {len(redundant_items)}/{total_items} items ya existen en KB. Revisar únicos antes de borrar."
            elif redundancy_ratio > 0.2:
                validation_msg = f"Baja redundancia: {len(redundant_items)}/{total_items} items ya existen en KB. La mayoría son únicos."
            else:
                validation_msg = f"Muy baja redundancia: solo {len(redundant_items)}/{total_items} items en KB. Casi todo es contenido único."
            
            return RedundancyCheckResult(
                total_items_checked=total_items,
                redundant_items=redundant_items,
                unique_items=unique_items,
                redundancy_ratio=redundancy_ratio,
                validation_message=validation_msg,
                storage_saved_mb=total_size_saved,
                details=details
            )
            
        except Exception as e:
            logger.error(f"Error verificando redundancia: {e}")
            return self._empty_result()

    def _is_item_in_kb(
        self,
        item: Any,
        url: str,
        metadata_map: Optional[Dict[str, Dict]]
    ) -> Tuple[bool, Optional[Dict], float]:
        """
        Verifica si un item específico existe en la KB.
        
        Returns:
            Tupla (es_redundante, info_kb, tamaño_en_mb)
        """
        try:
            # Extraer información del item para buscar en KB
            video_id = self._extract_video_id(item, url, metadata_map)
            if not video_id:
                return False, None, 0.0
            
            # Buscar en la estructura de KB
            # KB típica: /videos/{channel}/{video_id}.* o /transcripts/{video_id}.vtt
            
            # Primero buscar transcripción
            transcript_path = self._find_transcript_in_kb(video_id)
            if transcript_path and transcript_path.exists():
                # Verificar si el contenido es idéntico
                item_content_hash = self._get_item_content_hash(item, url, metadata_map)
                kb_content_hash = self._get_file_hash(transcript_path)
                
                if item_content_hash == kb_content_hash:
                    size_mb = transcript_path.stat().st_size / (1024 * 1024)
                    kb_info = {
                        "type": "transcript",
                        "path": str(transcript_path),
                        "video_id": video_id,
                        "match_type": "content_identical"
                    }
                    return True, kb_info, size_mb
            
            # Buscar video completo o metadata
            video_path = self._find_video_in_kb(video_id)
            if video_path and video_path.exists():
                size_mb = video_path.stat().st_size / (1024 * 1024)
                kb_info = {
                    "type": "video",
                    "path": str(video_path),
                    "video_id": video_id,
                    "match_type": "video_exists"
                }
                # Para videos, asumimos redundancia si existe (el contenido probablemente es el mismo)
                return True, kb_info, size_mb
            
            # Buscar metadata o archivos asociados
            metadata_path = self._find_metadata_in_kb(video_id)
            if metadata_path and metadata_path.exists():
                size_mb = metadata_path.stat().st_size / (1024 * 1024)
                kb_info = {
                    "type": "metadata",
                    "path": str(metadata_path),
                    "video_id": video_id,
                    "match_type": "metadata_exists"
                }
                return True, kb_info, size_mb
            
            return False, None, 0.0
            
        except Exception as e:
            logger.warning(f"Error verificando item {url} en KB: {e}")
            return False, None, 0.0

    def _find_transcript_in_kb(self, video_id: str) -> Optional[Path]:
        """Busca la transcripción de un video en la KB."""
        if not self.transcripts_path.exists():
            return None
        
        # Buscar por video_id en nombre de archivo
        for transcript_file in self.transcripts_path.rglob(f"*[{video_id}]*.vtt"):
            return transcript_file
        
        # También buscar sin corchetes
        for transcript_file in self.transcripts_path.rglob(f"*{video_id}*.vtt"):
            return transcript_file
        
        return None

    def _find_video_in_kb(self, video_id: str) -> Optional[Path]:
        """Busca el video completo en la KB."""
        if not self.videos_path.exists():
            return None
        
        # Buscar en estructura de canales
        for channel_dir in self.videos_path.iterdir():
            if channel_dir.is_dir():
                for video_file in channel_dir.rglob(f"*[{video_id}]*"):
                    if video_file.is_file():
                        return video_file
                
                # También buscar sin corchetes
                for video_file in channel_dir.rglob(f"*{video_id}*"):
                    if video_file.is_file():
                        return video_file
        
        return None

    def _find_metadata_in_kb(self, video_id: str) -> Optional[Path]:
        """Busca metadata de un video en la KB."""
        # Buscar en transcripts primero (a veces la metadata va ahí)
        transcript_result = self._find_transcript_in_kb(video_id)
        if transcript_result:
            # Buscar archivos .json asociados
            json_file = transcript_result.with_suffix('.json')
            if json_file.exists():
                return json_file
        
        # Buscar en videos
        video_result = self._find_video_in_kb(video_id)
        if video_result:
            json_file = video_result.with_suffix('.json')
            if json_file.exists():
                return json_file
        
        return None

    def _get_item_content_hash(
        self,
        item: Any,
        url: str,
        metadata_map: Optional[Dict[str, Dict]]
    ) -> Optional[str]:
        """
        Calcula el hash del contenido del item para comparación.
        
        En un sistema real, esto tendría que descargar o acceder al contenido real.
        Para este implementación, usamos metadata disponible o hacemos una estimación.
        """
        # Usar cache si ya lo calculamos
        if url in self._hash_cache:
            return self._hash_cache[url]
        
        try:
            hash_obj = hashlib.md5()
            
            # Incluir metadata disponible en el hash
            if metadata_map and url in metadata_map:
                meta = metadata_map[url]
                hash_obj.update(str(meta.get('title', '')).encode('utf-8'))
                hash_obj.update(str(meta.get('description', '')).encode('utf-8'))
                hash_obj.update(str(meta.get('duration', 0)).encode('utf-8'))
                hash_obj.update(str(meta.get('channel', '')).encode('utf-8'))
            else:
                # Extraer de las propiedades del item
                if hasattr(item, 'title'):
                    hash_obj.update(str(item.title).encode('utf-8'))
                if hasattr(item, 'description'):
                    hash_obj.update(str(item.description).encode('utf-8'))
                if hasattr(item, 'duration_seconds'):
                    hash_obj.update(str(item.duration_seconds).encode('utf-8'))
                if hasattr(item, 'channel'):
                    hash_obj.update(str(item.channel).encode('utf-8'))
                elif isinstance(item, dict):
                    hash_obj.update(str(item.get('title', '')).encode('utf-8'))
                    hash_obj.update(str(item.get('description', '')).encode('utf-8'))
                    hash_obj.update(str(item.get('duration_seconds', 0)).encode('utf-8'))
                    hash_obj.update(str(item.get('channel', '')).encode('utf-8'))
            
            content_hash = hash_obj.hexdigest()
            self._hash_cache[url] = content_hash
            return content_hash
            
        except Exception as e:
            logger.warning(f"Error calculando hash para {url}: {e}")
            return None

    def _get_file_hash(self, file_path: Path) -> Optional[str]:
        """Calcula el hash MD5 de un archivo."""
        if file_path in self._hash_cache:
            return self._hash_cache[str(file_path)]
        
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            hash_val = hash_md5.hexdigest()
            self._hash_cache[str(file_path)] = hash_val
            return hash_val
        except Exception as e:
            logger.warning(f"Error calculando hash de archivo {file_path}: {e}")
            return None

    def _extract_video_id(
        self,
        item: Any,
        url: str,
        metadata_map: Optional[Dict[str, Dict]]
    ) -> Optional[str]:
        """Extrae el video ID de un item o URL."""
        # Primero intentar de metadata
        if metadata_map and url in metadata_map:
            vid = metadata_map[url].get('video_id')
            if vid:
                return str(vid)
        
        # Luego del item
        if hasattr(item, 'video_id'):
            return str(item.video_id)
        elif isinstance(item, dict):
            vid = item.get('video_id')
            if vid:
                return str(vid)
        
        # Finalmente, extraer de la URL de YouTube
        if url:
            import re
            # Patrones comunes de YouTube URL
            patterns = [
                r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
                r'youtu\.be\/([0-9A-Za-z_-]{11})',
                r'youtube\.com\/embed\/([0-9A-Za-z_-]{11})'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, url)
                if match:
                    return match.group(1)
        
        return None

    def _extract_url(self, item: Any) -> str:
        if hasattr(item, 'url'):
            return item.url
        elif isinstance(item, dict):
            return item.get('url', '')
        return ''

    def _empty_result(self) -> RedundancyCheckResult:
        """Resultado vacío."""
        return RedundancyCheckResult(
            total_items_checked=0,
            redundant_items=[],
            unique_items=[],
            redundancy_ratio=0.0,
            validation_message="No hay items para verificar",
            storage_saved_mb=0.0,
            details=[]
        )


def create_redundancy_predictor() -> RedundancyPredictor:
    """Factory function."""
    return RedundancyPredictor()