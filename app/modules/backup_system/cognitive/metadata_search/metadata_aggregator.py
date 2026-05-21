"""
Metadata Aggregator
===================
Agrega metadata de múltiples fuentes.
"""

from typing import Dict, List
import os


class MetadataAggregator:
    def aggregate(self, file_path: str) -> Dict:
        try:
            stat = os.stat(file_path)
            return {
                "size": stat.st_size,
                "mtime": stat.st_mtime,
                "ctime": stat.st_ctime,
                "path": file_path
            }
        except:
            return {"error": "file not found", "path": file_path}

    def batch_aggregate(self, files: List[str]) -> List[Dict]:
        return [self.aggregate(f) for f in files]


def get_metadata_aggregator():
    return MetadataAggregator()