"""
Policy Enforcer
===============
Aplica políticas de backup.
"""

from typing import Dict


class PolicyEnforcer:
    def __init__(self):
        self.policies = {"max_backups": 10, "max_size_gb": 50, "encryption_required": True}

    def check(self, backup_info: Dict) -> Dict:
        compliant = True
        violations = []
        if backup_info.get("size_gb", 0) > self.policies["max_size_gb"]:
            compliant = False
            violations.append("size_exceeded")
        return {"compliant": compliant, "violations": violations}


def get_policy_enforcer():
    return PolicyEnforcer()