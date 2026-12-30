"""CEUNIA Ω12: SQLite-backed, hash-chained decision memory.

Tamper-evident structure is not equivalent to trusted timestamping, signatures,
backup, encryption, or protection against an attacker who can rewrite the DB and code.
"""
import hashlib, json, sqlite3
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS events(
 seq INTEGER PRIMARY KEY AUTOINCREMENT,
 event_id TEXT NOT NULL UNIQUE,
 event_type TEXT NOT NULL,
 created_at TEXT NOT NULL,
 payload_hash TEXT NOT NULL,
 previous_hash TEXT NOT NULL,
 event_hash TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS payloads(
 event_id TEXT PRIMARY KEY REFERENCES events(event_id),
 payload_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS redactions(
 event_id TEXT PRIMARY KEY REFERENCES events(event_id),
 redacted_at TEXT NOT NULL,
 reason TEXT NOT NULL
);
"""

def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

class VerifiableMemory:
    def __init__(self, path="ceunia_memory.sqlite3"):
        self.path=path
        self.db=sqlite3.connect(path, timeout=30)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA busy_timeout=30000")
        self.db.executescript(SCHEMA)
        self.db.commit()

    def close(self):
        self.db.close()

    def append(self, event_id, event_type, payload):
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("event_id_required")
        if not isinstance(event_type, str) or not event_type.strip():
            raise ValueError("event_type_required")
        if not isinstance(payload, dict):
            raise ValueError("payload_must_be_object")
        body = _canonical(payload)
        payload_hash = _sha(body)
        created = datetime.now(timezone.utc).isoformat()
        try:
            self.db.execute("BEGIN IMMEDIATE")
            previous = self.db.execute(
                "SELECT event_hash FROM events ORDER BY seq DESC LIMIT 1"
            ).fetchone()
            previous_hash = previous[0] if previous else "GENESIS"
            event_hash = _sha(_canonical({
                "event_id": event_id, "event_type": event_type,
                "created_at": created, "payload_hash": payload_hash,
                "previous_hash": previous_hash,
            }))
            self.db.execute(
                "INSERT INTO events(event_id,event_type,created_at,payload_hash,previous_hash,event_hash) "
                "VALUES(?,?,?,?,?,?)",
                (event_id, event_type, created, payload_hash, previous_hash, event_hash),
            )
            self.db.execute(
                "INSERT INTO payloads(event_id,payload_json) VALUES(?,?)",
                (event_id, body),
            )
            self.db.commit()
        except sqlite3.IntegrityError as exc:
            if self.db.in_transaction:
                self.db.rollback()
            raise ValueError("event_id_must_be_unique_or_chain_invalid") from exc
        except Exception:
            if self.db.in_transaction:
                self.db.rollback()
            raise
        return {"event_id": event_id, "payload_hash": payload_hash,
                "event_hash": event_hash, "created_at": created}

    def read(self, event_id):
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("event_id_required")
        row=self.db.execute("""SELECT e.event_id,e.event_type,e.created_at,e.payload_hash,
            e.previous_hash,e.event_hash,p.payload_json,r.redacted_at
            FROM events e LEFT JOIN payloads p USING(event_id)
            LEFT JOIN redactions r USING(event_id) WHERE e.event_id=?""",(event_id,)).fetchone()
        if row is None: raise KeyError(event_id)
        return {"event_id":row[0],"event_type":row[1],"created_at":row[2],
            "payload_hash":row[3],"previous_hash":row[4],"event_hash":row[5],
            "payload":json.loads(row[6]) if row[6] is not None else None,
            "redacted":row[7] is not None}

    def read_events(self, event_type=None):
        """Read non-redacted payload events in append order for deterministic replay."""
        if event_type is not None and (not isinstance(event_type, str) or not event_type.strip()):
            raise ValueError("event_type_must_be_nonempty")
        query = """SELECT e.event_id,e.event_type,e.created_at,e.payload_hash,
            e.previous_hash,e.event_hash,p.payload_json,r.redacted_at
            FROM events e LEFT JOIN payloads p USING(event_id)
            LEFT JOIN redactions r USING(event_id)"""
        args = ()
        if event_type is not None:
            query += " WHERE e.event_type=?"
            args = (event_type,)
        query += " ORDER BY e.seq"
        rows = self.db.execute(query, args).fetchall()
        return [{"event_id":r[0],"event_type":r[1],"created_at":r[2],
            "payload_hash":r[3],"previous_hash":r[4],"event_hash":r[5],
            "payload":json.loads(r[6]) if r[6] is not None else None,
            "redacted":r[7] is not None} for r in rows]

    def redact(self, event_id, reason):
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("event_id_required")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("redaction_reason_required")
        try:
            self.db.execute("BEGIN IMMEDIATE")
            if self.db.execute("SELECT 1 FROM events WHERE event_id=?", (event_id,)).fetchone() is None:
                raise KeyError(event_id)
            if self.db.execute("SELECT 1 FROM redactions WHERE event_id=?", (event_id,)).fetchone():
                raise ValueError("already_redacted")
            self.db.execute("DELETE FROM payloads WHERE event_id=?", (event_id,))
            self.db.execute("INSERT INTO redactions(event_id,redacted_at,reason) VALUES(?,?,?)",
                (event_id, datetime.now(timezone.utc).isoformat(), reason))
            self.db.commit()
        except Exception:
            if self.db.in_transaction:
                self.db.rollback()
            raise
        return {"event_id": event_id, "payload_removed": True, "hash_metadata_retained": True}

    def verify(self):
        rows=self.db.execute("SELECT seq,event_id,event_type,created_at,payload_hash,previous_hash,event_hash FROM events ORDER BY seq").fetchall()
        previous="GENESIS"
        for row in rows:
            seq,event_id,event_type,created,payload_hash,previous_hash,event_hash=row
            if previous_hash!=previous:
                return {"valid":False,"failed_seq":seq,"reason":"previous_hash_mismatch","events_checked":seq-1}
            expected=_sha(_canonical({"event_id":event_id,"event_type":event_type,
                "created_at":created,"payload_hash":payload_hash,"previous_hash":previous_hash}))
            if expected!=event_hash:
                return {"valid":False,"failed_seq":seq,"reason":"event_hash_mismatch","events_checked":seq-1}
            payload=self.db.execute("SELECT payload_json FROM payloads WHERE event_id=?",(event_id,)).fetchone()
            redacted=self.db.execute("SELECT 1 FROM redactions WHERE event_id=?",(event_id,)).fetchone()
            if payload:
                if _sha(payload[0])!=payload_hash:
                    return {"valid":False,"failed_seq":seq,"reason":"payload_hash_mismatch","events_checked":seq-1}
            elif not redacted:
                return {"valid":False,"failed_seq":seq,"reason":"payload_missing_without_redaction","events_checked":seq-1}
            previous=event_hash
        return {"valid":True,"events_checked":len(rows),"last_hash":previous,
            "redacted_events":self.db.execute("SELECT COUNT(*) FROM redactions").fetchone()[0],
            "scope":"LOCAL_HASH_CHAIN_ONLY"}

    def export_manifest(self):
        return {"format":"CEUNIA_OMEGA12_MANIFEST_V1",
            "verification":self.verify(),
            "events":[{"event_id":r[0],"event_type":r[1],"created_at":r[2],
                "payload_hash":r[3],"previous_hash":r[4],"event_hash":r[5]}
                for r in self.db.execute("SELECT event_id,event_type,created_at,payload_hash,previous_hash,event_hash FROM events ORDER BY seq")],
            "limitations":["Local hash chain is not a digital signature",
                "No independent trusted timestamp or external anchoring",
                "SQLite file permissions, encryption, backups, and secure deletion are deployment responsibilities",
                "A privileged attacker able to rewrite the database can recompute the chain",
                "Redaction retains hashes and metadata; it is not proof of secure physical erasure"]}
