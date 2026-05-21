"""
Restore Conflict Resolver
=========================
Resuelve conflictos durante restauración.
"""

from typing import Dict, List


class RestoreConflictResolver:
    def resolve(self, conflicts: List[Dict]) -> Dict:
        resolved = []
        for c in conflicts:
            action = "overwrite" if c.get("newer", False) else "skip"
            resolved.append({"file": c.get("path", ""), "action": action})
        return {"resolved": len(resolved), "decisions": resolved}


def get_restore_conflict_resolver():
    return RestoreConflictResolver()