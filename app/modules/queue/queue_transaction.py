"""
KDP MASTER - Queue Transaction (Módulo 10)
==========================================
Sincronización transaccional con recuperación.
Garantiza consistencia de la cola ante fallos.

Versión: 1.0.0
Fecha: 2026-05-17
"""

import logging
import json
import os
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from copy import deepcopy

logger = logging.getLogger(__name__)


class TransactionState(Enum):
    PENDING = "pending"
    COMMITTED = "committed"
    ROLLED_BACK = "rolled_back"
    FAILED = "failed"


class OperationType(Enum):
    ADD = "add"
    REMOVE = "remove"
    UPDATE = "update"
    MOVE = "move"
    CLEAR = "clear"
    REORDER = "reorder"


@dataclass
class TransactionOperation:
    operation: OperationType
    item: Optional[Dict[str, Any]] = None
    index: Optional[int] = None
    old_index: Optional[int] = None
    new_index: Optional[int] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Transaction:
    id: str
    operations: List[TransactionOperation]
    state: TransactionState
    created_at: datetime
    committed_at: Optional[datetime] = None
    snapshot_before: Optional[List[Dict[str, Any]]] = None
    snapshot_after: Optional[List[Dict[str, Any]]] = None


@dataclass
class QueueTransactionState:
    active_transaction: Optional[Transaction] = None
    transaction_count: int = 0
    successful_commits: int = 0
    failed_transactions: int = 0
    last_recovery_time: Optional[datetime] = None


class QueueTransaction:
    """
    Módulo 10: Sincronización transaccional.
    Garantiza consistencia con rollback y recovery.
    """

    def __init__(self, storage_path: Optional[str] = None):
        self._state = QueueTransactionState()
        self._items: List[Dict[str, Any]] = []
        self._storage_path = storage_path or self._get_default_storage_path()
        self._transaction_history: List[Transaction] = []
        self._max_history = 100
        self._ensure_storage_dir()

    def _get_default_storage_path(self) -> str:
        base = os.path.expanduser("~/.kdp_master")
        return os.path.join(base, "queue_transactions")

    def _ensure_storage_dir(self):
        try:
            os.makedirs(self._storage_path, exist_ok=True)
        except Exception as e:
            logger.warning(f"Could not create storage directory: {e}")

    def set_items(self, items: List[Dict[str, Any]]):
        self._items = list(items)
        logger.info(f"Transaction manager initialized with {len(items)} items")

    def begin_transaction(self, snapshot: Optional[List[Dict[str, Any]]] = None) -> str:
        if self._state.active_transaction:
            logger.warning("Transaction already active, committing previous first")
            self.commit_transaction()

        txn_id = f"txn_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{self._state.transaction_count}"

        self._state.active_transaction = Transaction(
            id=txn_id,
            operations=[],
            state=TransactionState.PENDING,
            created_at=datetime.now(),
            snapshot_before=snapshot or deepcopy(self._items)
        )

        self._state.transaction_count += 1
        logger.info(f"Started transaction: {txn_id}")
        return txn_id

    def add_operation(self, operation: OperationType, **kwargs):
        if not self._state.active_transaction:
            logger.warning("No active transaction, starting one")
            self.begin_transaction()

        op = TransactionOperation(
            operation=operation,
            item=kwargs.get("item"),
            index=kwargs.get("index"),
            old_index=kwargs.get("old_index"),
            new_index=kwargs.get("new_index")
        )

        self._state.active_transaction.operations.append(op)
        logger.debug(f"Added operation to transaction: {operation.value}")

    def commit_transaction(self) -> bool:
        if not self._state.active_transaction:
            logger.warning("No active transaction to commit")
            return False

        txn = self._state.active_transaction
        txn.state = TransactionState.COMMITTED
        txn.committed_at = datetime.now()
        txn.snapshot_after = deepcopy(self._items)

        self._transaction_history.append(txn)
        if len(self._transaction_history) > self._max_history:
            self._transaction_history.pop(0)

        self._save_transaction(txn)
        self._state.successful_commits += 1
        self._state.active_transaction = None

        logger.info(f"Committed transaction: {txn.id}")
        return True

    def rollback_transaction(self) -> bool:
        if not self._state.active_transaction:
            logger.warning("No active transaction to rollback")
            return False

        txn = self._state.active_transaction

        if txn.snapshot_before:
            self._items = txn.snapshot_before

        txn.state = TransactionState.ROLLED_BACK
        self._transaction_history.append(txn)
        if len(self._transaction_history) > self._max_history:
            self._transaction_history.pop(0)

        self._state.active_transaction = None
        logger.info(f"Rolled back transaction: {txn.id}")
        return True

    def abort_transaction(self):
        if self._state.active_transaction:
            self._state.active_transaction.state = TransactionState.FAILED
            self._state.failed_transactions += 1
            self._state.active_transaction = None
            logger.info("Transaction aborted")

    def apply_operation(self, operation: TransactionOperation):
        if operation.operation == OperationType.ADD and operation.item:
            self._items.append(operation.item)
        elif operation.operation == OperationType.REMOVE and operation.index is not None:
            if 0 <= operation.index < len(self._items):
                self._items.pop(operation.index)
        elif operation.operation == OperationType.MOVE and operation.new_index is not None:
            if 0 <= operation.old_index < len(self._items):
                item = self._items.pop(operation.old_index)
                insert_idx = min(operation.new_index, len(self._items))
                self._items.insert(insert_idx, item)
        elif operation.operation == OperationType.CLEAR:
            self._items.clear()
        elif operation.operation == OperationType.REORDER and operation.item:
            if operation.index is not None and operation.index < len(self._items):
                self._items[operation.index] = operation.item

    def replay_transaction(self, txn_id: str) -> bool:
        for txn in self._transaction_history:
            if txn.id == txn_id:
                if txn.snapshot_before:
                    self._items = deepcopy(txn.snapshot_before)
                    logger.info(f"Replayed transaction: {txn_id}")
                    return True
        return False

    def recover_to_last_commit(self) -> bool:
        if not self._transaction_history:
            logger.warning("No transaction history for recovery")
            return False

        committed_txns = [t for t in self._transaction_history if t.state == TransactionState.COMMITTED]
        if not committed_txns:
            logger.warning("No committed transactions to recover")
            return False

        last_committed = committed_txns[-1]
        if last_committed.snapshot_before:
            self._items = deepcopy(last_committed.snapshot_before)
            self._state.last_recovery_time = datetime.now()
            logger.info(f"Recovered to last commit: {last_committed.id}")
            return True

        return False

    def get_transaction_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        recent = self._transaction_history[-limit:] if len(self._transaction_history) >= limit else self._transaction_history
        return [
            {
                "id": t.id,
                "state": t.state.value,
                "operations_count": len(t.operations),
                "created_at": t.created_at.isoformat(),
                "committed_at": t.committed_at.isoformat() if t.committed_at else None
            }
            for t in recent
        ]

    def get_state(self) -> Dict[str, Any]:
        return {
            "active_transaction": self._state.active_transaction.id if self._state.active_transaction else None,
            "transaction_count": self._state.transaction_count,
            "successful_commits": self._state.successful_commits,
            "failed_transactions": self._state.failed_transactions,
            "items_count": len(self._items),
            "history_size": len(self._transaction_history)
        }

    def is_transaction_active(self) -> bool:
        return self._state.active_transaction is not None

    def get_items(self) -> List[Dict[str, Any]]:
        return self._items.copy()

    def _save_transaction(self, txn: Transaction):
        try:
            filename = f"{txn.id}.json"
            filepath = os.path.join(self._storage_path, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump({
                    "id": txn.id,
                    "state": txn.state.value,
                    "operations_count": len(txn.operations),
                    "created_at": txn.created_at.isoformat(),
                    "committed_at": txn.committed_at.isoformat() if txn.committed_at else None
                }, f, indent=2)
        except Exception as e:
            logger.warning(f"Could not save transaction: {e}")

    def export_snapshot(self, filepath: str) -> bool:
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump({
                    "items": self._items,
                    "timestamp": datetime.now().isoformat(),
                    "transaction_state": self.get_state()
                }, f, indent=2, ensure_ascii=False)
            logger.info(f"Snapshot exported to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to export snapshot: {e}")
            return False

    def import_snapshot(self, filepath: str) -> bool:
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                self._items = data.get("items", [])
                logger.info(f"Snapshot imported from {filepath}")
                return True
        except Exception as e:
            logger.error(f"Failed to import snapshot: {e}")
            return False


def create_queue_transaction(storage_path: Optional[str] = None) -> QueueTransaction:
    """Factory function para crear instancia de QueueTransaction."""
    return QueueTransaction(storage_path)