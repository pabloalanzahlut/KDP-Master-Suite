"""
Smart Sorter
============
Ordena archivos por relevancia inteligente.
"""

from typing import List, Dict
import os


class SmartSorter:
    def sort(self, files: List[str]) -> List[Dict]:
        scored = []
        for f in files:
            try:
                size = os.path.getsize(f)
                mtime = os.path.getmtime(f)
                scored.append({"path": f, "size": size, "mtime": mtime})
            except:
                pass
        return sorted(scored, key=lambda x: x["mtime"], reverse=True)


def get_smart_sorter():
    return SmartSorter()