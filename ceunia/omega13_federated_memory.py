"""CEUNIA Ω13: portable, verifiable federation for decision-memory events.

This is a synchronization protocol prototype, not an authenticated network.
Hashes provide tamper evidence, not identity or trust.
"""
import hashlib, json, sqlite3
from datetime import datetime, timezone

ROLES = {
    "viewer": {"read"},
    "exporter": {"read", "export"},
    "importer": {"read", "import"},
    "operator": {"read", "export", "import"},
}
GENESIS = "GENESIS"

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def _is_sha256(value):
    return isinstance(value, str) and len(value) == 64 and all(ch in "0123456789abcdef" for ch in value)

def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def event_hash(source_id, seq, event_id, event_type, created_at, payload_hash, previous_hash):
    return digest(canonical({"source_id":source_id,"seq":seq,"event_id":event_id,
        "event_type":event_type,"created_at":created_at,
        "payload_hash":payload_hash,"previous_hash":previous_hash}))

class FederatedMemory:
    def __init__(self, path="ceunia_federated_memory.sqlite3", instance_id="ceunia-instance"):
        if not isinstance(instance_id,str) or not instance_id.strip():
            raise ValueError("instance_id_required")
        self.instance_id=instance_id
        self.db=sqlite3.connect(path)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS federated_events(
          source_id TEXT NOT NULL, seq INTEGER NOT NULL, event_id TEXT NOT NULL,
          event_type TEXT NOT NULL, created_at TEXT NOT NULL, payload_json TEXT NOT NULL,
          payload_hash TEXT NOT NULL, previous_hash TEXT NOT NULL, event_hash TEXT NOT NULL,
          PRIMARY KEY(source_id,seq), UNIQUE(source_id,event_id), UNIQUE(source_id,event_hash));
        CREATE TABLE IF NOT EXISTS federation_audit(
          audit_id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL,
          source_id TEXT NOT NULL, occurred_at TEXT NOT NULL, outcome TEXT NOT NULL,
          detail TEXT NOT NULL);
        """)
        self.db.commit()

    def close(self): self.db.close()

    @staticmethod
    def authorize(role, action):
        if (not isinstance(role, str) or not isinstance(action, str)
                or role not in ROLES or action not in ROLES[role]):
            raise PermissionError("role_not_authorized_for_" + action)

    def append_local(self, event_id, event_type, payload, role="operator"):
        self.authorize(role,"import")
        if not isinstance(payload,dict): raise ValueError("payload_must_be_object")
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("event_id_required")
        if not isinstance(event_type, str) or not event_type.strip():
            raise ValueError("event_type_required")
        last=self.db.execute("SELECT seq,event_hash FROM federated_events WHERE source_id=? ORDER BY seq DESC LIMIT 1",(self.instance_id,)).fetchone()
        seq=last[0]+1 if last else 1
        prev=last[1] if last else GENESIS
        created=datetime.now(timezone.utc).isoformat()
        body=canonical(payload); ph=digest(body)
        eh=event_hash(self.instance_id,seq,event_id,event_type,created,ph,prev)
        try:
            with self.db:
                self.db.execute("INSERT INTO federated_events VALUES(?,?,?,?,?,?,?,?,?)",
                    (self.instance_id,seq,event_id,event_type,created,body,ph,prev,eh))
        except sqlite3.IntegrityError as exc:
            raise ValueError("local_event_id_must_be_unique") from exc
        return {"source_id":self.instance_id,"seq":seq,"event_id":event_id,"event_hash":eh}

    def export_bundle(self, role="exporter"):
        self.authorize(role,"export")
        rows=self.db.execute("""SELECT source_id,seq,event_id,event_type,created_at,payload_json,
            payload_hash,previous_hash,event_hash FROM federated_events
            WHERE source_id=? ORDER BY seq""",(self.instance_id,)).fetchall()
        events=[]
        for r in rows:
            events.append({"source_id":r[0],"seq":r[1],"event_id":r[2],"event_type":r[3],
                "created_at":r[4],"payload":json.loads(r[5]),"payload_hash":r[6],
                "previous_hash":r[7],"event_hash":r[8]})
        return {"protocol":"CEUNIA_OMEGA13_FEDERATION_V1",
            "source_id":self.instance_id,"exported_at":datetime.now(timezone.utc).isoformat(),
            "events":events}

    def verify_bundle(self, bundle):
        if not isinstance(bundle,dict) or bundle.get("protocol")!="CEUNIA_OMEGA13_FEDERATION_V1":
            return {"valid":False,"reason":"unsupported_protocol"}
        source=bundle.get("source_id"); events=bundle.get("events")
        if not isinstance(source,str) or not source.strip() or not isinstance(events,list):
            return {"valid":False,"reason":"invalid_bundle_shape"}
        previous=GENESIS
        seen_event_ids=set()
        for expected_seq,e in enumerate(events,1):
            if not isinstance(e,dict): return {"valid":False,"reason":"invalid_event"}
            required=("source_id","seq","event_id","event_type","created_at","payload",
                      "payload_hash","previous_hash","event_hash")
            if any(k not in e for k in required): return {"valid":False,"reason":"missing_event_field","seq":expected_seq}
            if not isinstance(e["source_id"], str) or e["source_id"] != source:
                return {"valid":False,"reason":"source_mismatch","seq":expected_seq}
            if isinstance(e["seq"], bool) or not isinstance(e["seq"], int) or e["seq"] != expected_seq:
                return {"valid":False,"reason":"sequence_mismatch","seq":expected_seq}
            for field in ("event_id", "event_type", "created_at"):
                if not isinstance(e[field], str) or not e[field].strip():
                    return {"valid":False,"reason":"invalid_" + field,"seq":expected_seq}
            if e["event_id"] in seen_event_ids:
                return {"valid":False,"reason":"duplicate_event_id","seq":expected_seq}
            seen_event_ids.add(e["event_id"])
            try:
                parsed = datetime.fromisoformat(e["created_at"].replace("Z", "+00:00"))
            except ValueError:
                return {"valid":False,"reason":"invalid_timestamp","seq":expected_seq}
            if parsed.tzinfo is None or parsed.utcoffset() is None:
                return {"valid":False,"reason":"invalid_timestamp","seq":expected_seq}
            if not isinstance(e["payload"],dict):
                return {"valid":False,"reason":"payload_must_be_object","seq":expected_seq}
            if not _is_sha256(e["payload_hash"]) or not _is_sha256(e["event_hash"]):
                return {"valid":False,"reason":"invalid_hash_format","seq":expected_seq}
            try:
                ph=digest(canonical(e["payload"]))
            except (TypeError, ValueError):
                return {"valid":False,"reason":"payload_not_canonical_json","seq":expected_seq}
            if ph!=e["payload_hash"]:
                return {"valid":False,"reason":"payload_hash_mismatch","seq":expected_seq}
            if e["previous_hash"]!=previous:
                return {"valid":False,"reason":"previous_hash_mismatch","seq":expected_seq}
            expected=event_hash(source,expected_seq,e["event_id"],e["event_type"],
                e["created_at"],ph,previous)
            if expected!=e["event_hash"]:
                return {"valid":False,"reason":"event_hash_mismatch","seq":expected_seq}
            previous=e["event_hash"]
        return {"valid":True,"source_id":source,"events_checked":len(events),
            "last_hash":previous}

    def import_bundle(self, bundle, role="importer"):
        self.authorize(role,"import")
        checked=self.verify_bundle(bundle)
        if not checked["valid"]:
            source_for_audit = bundle.get("source_id", "unknown") if isinstance(bundle, dict) else "unknown"
            self._audit("IMPORT",str(source_for_audit),"REJECTED",checked["reason"])
            raise ValueError("bundle_verification_failed:"+checked["reason"])
        source=bundle["source_id"]
        if source==self.instance_id:
            raise ValueError("self_import_not_allowed")
        inserted=0; duplicates=0
        try:
            with self.db:
                for e in bundle["events"]:
                    existing=self.db.execute("""SELECT event_id,event_hash FROM federated_events
                        WHERE source_id=? AND seq=?""",(source,e["seq"])).fetchone()
                    if existing:
                        if existing==(e["event_id"],e["event_hash"]):
                            duplicates+=1; continue
                        raise ValueError("federation_conflict_at_sequence_"+str(e["seq"]))
                    by_id=self.db.execute("""SELECT seq,event_hash FROM federated_events
                        WHERE source_id=? AND event_id=?""",(source,e["event_id"])).fetchone()
                    if by_id:
                        raise ValueError("federation_event_id_conflict")
                    self.db.execute("INSERT INTO federated_events VALUES(?,?,?,?,?,?,?,?,?)",
                        (source,e["seq"],e["event_id"],e["event_type"],e["created_at"],
                         canonical(e["payload"]),e["payload_hash"],e["previous_hash"],e["event_hash"]))
                    inserted+=1
                self.db.execute("INSERT INTO federation_audit(action,source_id,occurred_at,outcome,detail) VALUES(?,?,?,?,?)",
                    ("IMPORT",source,datetime.now(timezone.utc).isoformat(),"ACCEPTED",
                     canonical({"inserted":inserted,"duplicates":duplicates})))
        except Exception:
            raise
        return {"accepted":True,"source_id":source,"inserted":inserted,
            "duplicates":duplicates,"verification":checked}

    def source_events(self, source_id, role="viewer"):
        self.authorize(role,"read")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError("source_id_required")
        rows=self.db.execute("""SELECT seq,event_id,event_type,created_at,payload_json,payload_hash,
            previous_hash,event_hash FROM federated_events WHERE source_id=? ORDER BY seq""",(source_id,)).fetchall()
        return [{"source_id":source_id,"seq":r[0],"event_id":r[1],"event_type":r[2],"created_at":r[3],
            "payload":json.loads(r[4]),"payload_hash":r[5],"previous_hash":r[6],"event_hash":r[7]}
            for r in rows]

    def verify_source(self, source_id):
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError("source_id_required")
        events=self.source_events(source_id)
        bundle={"protocol":"CEUNIA_OMEGA13_FEDERATION_V1","source_id":source_id,"events":events}
        return self.verify_bundle(bundle)

    def _audit(self, action, source, outcome, detail):
        with self.db:
            self.db.execute("INSERT INTO federation_audit(action,source_id,occurred_at,outcome,detail) VALUES(?,?,?,?,?)",
                (action,source,datetime.now(timezone.utc).isoformat(),outcome,detail))
