"""
Full Text Searcher
=================
Busca en contenido de archivos.
"""

from typing import List, Dict


class FullTextSearcher:
    def __init__(self):
        self.index: Dict[str, List[str]] = {}

    def index_file(self, file_path: str, content: str):
        words = content.lower().split()
        for w in words:
            if w not in self.index:
                self.index[w] = []
            self.index[w].append(file_path)

    def search(self, query: str) -> List[str]:
        return self.index.get(query.lower(), [])


def get_full_text_searcher():
    return FullTextSearcher()