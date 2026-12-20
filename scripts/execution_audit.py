"""SQLite-backed append-only execution audit log with a SHA-256 event chain.

The database is tamper-evident against ordinary application writes, not signed or
tamper-proof against an administrator who can replace the database file.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import argparse
import sys
import re
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path


GENESIS = "0" * 64
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


class DuplicateIdempotencyKey(ValueError):
    """Raised when a dispatch key has already been accepted."""


class ExecutionAuditStore:
    def __init__(self, database_path):
        self.path = Path(database_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as connection:
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS audit_events (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL UNIQUE,
                    correlation_id TEXT NOT NULL,
                    idempotency_key TEXT,
                    event_type TEXT NOT NULL,
                    created_at_utc TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    previous_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL
                );
                CREATE UNIQUE INDEX IF NOT EXISTS uq_audit_request_idempotency
                    ON audit_events(idempotency_key)
                    WHERE event_type = 'requested' AND idempotency_key IS NOT NULL;
                CREATE UNIQUE INDEX IF NOT EXISTS uq_audit_request_correlation
                    ON audit_events(correlation_id)
                    WHERE event_type = 'requested';
                CREATE TRIGGER IF NOT EXISTS audit_events_no_update
                    BEFORE UPDATE ON audit_events
                    BEGIN SELECT RAISE(ABORT, 'audit log is append-only'); END;
                CREATE TRIGGER IF NOT EXISTS audit_events_no_delete
                    BEFORE DELETE ON audit_events
                    BEGIN SELECT RAISE(ABORT, 'audit log is append-only'); END;
            """)

    def _connect(self):
        connection = sqlite3.connect(str(self.path), timeout=10, isolation_level=None)
        connection.row_factory = sqlite3.Row
        return connection

    def append(self, event_type, correlation_id, payload, idempotency_key=None):
        if not isinstance(event_type, str) or not event_type.strip():
            raise ValueError("event_type obrigatório.")
        if not isinstance(correlation_id, str) or not correlation_id.strip():
            raise ValueError("correlation_id obrigatório.")
        if event_type == "verified":
            if not isinstance(payload, dict):
                raise ValueError("Evento verified exige objeto de evidência.")
            if not isinstance(payload.get("evidence_reference"), str) or not payload["evidence_reference"].strip():
                raise ValueError("verified exige evidence_reference.")
            if not isinstance(payload.get("evidence_sha256"), str) or not HEX64.fullmatch(payload["evidence_sha256"]):
                raise ValueError("verified exige evidence_sha256 SHA-256 válido.")
            if not isinstance(payload.get("verification_method"), str) or not payload["verification_method"].strip():
                raise ValueError("verified exige verification_method.")
            if not isinstance(payload.get("verifier"), str) or not payload["verifier"].strip():
                raise ValueError("verified exige verifier.")
        encoded = canonical(payload).decode("utf-8")
        stored_idempotency_key = (
            hashlib.sha256(idempotency_key.encode("utf-8")).hexdigest()
            if isinstance(idempotency_key, str) else None
        )
        event_id = __import__("uuid").uuid4().hex
        timestamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                if event_type == "verified":
                    started = connection.execute(
                        "SELECT 1 FROM audit_events WHERE correlation_id=? AND event_type='execution_started' LIMIT 1",
                        (correlation_id,),
                    ).fetchone()
                    already_verified = connection.execute(
                        "SELECT 1 FROM audit_events WHERE correlation_id=? AND event_type='verified' LIMIT 1",
                        (correlation_id,),
                    ).fetchone()
                    if not started:
                        raise ValueError("Não é possível verificar uma operação sem execution_started.")
                    if already_verified:
                        raise ValueError("Esta operação já possui evento verified.")
                previous_row = connection.execute(
                    "SELECT event_hash FROM audit_events ORDER BY sequence DESC LIMIT 1"
                ).fetchone()
                previous = previous_row["event_hash"] if previous_row else GENESIS
                sequence_row = connection.execute(
                    "SELECT COALESCE(MAX(sequence), 0) + 1 AS next_sequence FROM audit_events"
                ).fetchone()
                sequence = sequence_row["next_sequence"]
                unsigned = {
                    "sequence": sequence, "event_id": event_id,
                    "correlation_id": correlation_id, "idempotency_key": stored_idempotency_key,
                    "event_type": event_type, "created_at_utc": timestamp,
                    "payload": json.loads(encoded), "previous_hash": previous,
                }
                event_hash = digest(unsigned)
                connection.execute(
                    """INSERT INTO audit_events
                    (sequence,event_id,correlation_id,idempotency_key,event_type,created_at_utc,payload_json,previous_hash,event_hash)
                    VALUES (?,?,?,?,?,?,?,?,?)""",
                    (sequence,event_id,correlation_id,stored_idempotency_key,event_type,timestamp,encoded,previous,event_hash),
                )
                connection.commit()
            except sqlite3.IntegrityError as exc:
                connection.rollback()
                if "idempotency" in str(exc).lower() or "UNIQUE constraint failed: audit_events.idempotency_key" in str(exc):
                    raise DuplicateIdempotencyKey("Chave de idempotência já utilizada; despacho repetido bloqueado.") from exc
                raise
            except Exception:
                connection.rollback()
                raise
        return {"sequence": sequence, "event_id": event_id, "event_hash": event_hash}

    def unresolved_executions(self):
        """List dispatched operations without an independently recorded verification event."""
        integrity_report = self.verify()
        if integrity_report["status"] != "CLEAN":
            return {"status": "BLOCKED", "pending_count": None, "items": [], "integrity_issues": integrity_report["issues"]}
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT correlation_id, event_type, payload_json, sequence FROM audit_events ORDER BY sequence"
            ).fetchall()
        states = {}
        for row in rows:
            state = states.setdefault(row["correlation_id"], {"correlation_id": row["correlation_id"], "started": False, "verified": False, "resolved_not_executed": False, "last_state": None, "last_sequence": 0, "metadata": {}})
            payload = json.loads(row["payload_json"])
            if row["event_type"] == "execution_started":
                state["started"] = True
                state["last_state"] = "STARTED"
                state["metadata"] = payload
            elif row["event_type"] == "executed":
                state["last_state"] = "ADAPTER_RETURNED_UNVERIFIED"
            elif row["event_type"] == "execution_outcome_unknown":
                state["last_state"] = "OUTCOME_UNKNOWN"
            elif row["event_type"] == "reconciled_not_executed":
                state["resolved_not_executed"] = True
                state["last_state"] = "CONFIRMED_NOT_APPLIED"
            elif row["event_type"] == "verified":
                valid_evidence = (
                    isinstance(payload, dict)
                    and isinstance(payload.get("evidence_reference"), str) and bool(payload["evidence_reference"].strip())
                    and isinstance(payload.get("evidence_sha256"), str) and bool(HEX64.fullmatch(payload["evidence_sha256"]))
                    and isinstance(payload.get("verification_method"), str) and bool(payload["verification_method"].strip())
                    and isinstance(payload.get("verifier"), str) and bool(payload["verifier"].strip())
                )
                if valid_evidence:
                    state["verified"] = True
            state["last_sequence"] = row["sequence"]
        pending = [
            {
                "correlation_id": item["correlation_id"],
                "state": item["last_state"],
                "last_sequence": item["last_sequence"],
                "metadata": item["metadata"],
                "requires_reconciliation": True,
            }
            for item in states.values() if item["started"] and not item["verified"] and not item["resolved_not_executed"]
        ]
        return {"status": "RECONCILIATION_REQUIRED" if pending else "CLEAN", "pending_count": len(pending), "items": pending}

    def verify(self):
        issues = []
        with closing(self._connect()) as connection:
            integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                issues.append("SQLite integrity_check falhou: " + str(integrity))
            rows = connection.execute("SELECT * FROM audit_events ORDER BY sequence").fetchall()
        previous = GENESIS
        for expected_sequence, row in enumerate(rows, start=1):
            if row["sequence"] != expected_sequence:
                issues.append(f"Sequência inválida no evento {expected_sequence}.")
            if row["previous_hash"] != previous:
                issues.append(f"Encadeamento inválido no evento {expected_sequence}.")
            try:
                payload = json.loads(row["payload_json"])
                if row["event_type"] == "verified":
                    if not isinstance(payload, dict) or not isinstance(payload.get("evidence_reference"), str) or not payload["evidence_reference"].strip() or not isinstance(payload.get("evidence_sha256"), str) or not HEX64.fullmatch(payload["evidence_sha256"]) or not isinstance(payload.get("verification_method"), str) or not payload["verification_method"].strip() or not isinstance(payload.get("verifier"), str) or not payload["verifier"].strip():
                        issues.append(f"Evento verified sem evidência completa no evento {expected_sequence}.")
                unsigned = {
                    "sequence": row["sequence"], "event_id": row["event_id"],
                    "correlation_id": row["correlation_id"], "idempotency_key": row["idempotency_key"],
                    "event_type": row["event_type"], "created_at_utc": row["created_at_utc"],
                    "payload": payload, "previous_hash": row["previous_hash"],
                }
                actual = digest(unsigned)
            except (ValueError, TypeError, json.JSONDecodeError):
                actual = None
            if actual != row["event_hash"]:
                issues.append(f"Hash divergente no evento {expected_sequence}.")
            previous = row["event_hash"]
        return {
            "status": "CLEAN" if not issues else "BLOCKED",
            "event_count": len(rows), "head_hash": previous, "issues": issues,
            "trust_note": "CLEAN valida a cadeia no banco atual; não autentica autoria nem impede substituição do banco por administrador. Preserve uma âncora fora deste ambiente.",
        }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify", help="Verificar integridade do banco de auditoria.")
    verify.add_argument("database")
    pending = sub.add_parser("pending", help="Listar operações que aguardam reconciliação externa.")
    pending.add_argument("database")
    args = parser.parse_args()
    try:
        store = ExecutionAuditStore(args.database)
        report = store.verify() if args.command == "verify" else store.unresolved_executions()
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["status"] == "CLEAN" else 1
    except (OSError, sqlite3.Error, ValueError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
