"""CEUNIA Ω14: signed federation envelopes and explicit sharing consent.

Requires: cryptography (Ed25519). Private keys are supplied by the caller and are
never written by this module. This is a prototype policy layer, not a key vault.
"""
import base64, json, sqlite3
from datetime import datetime, timezone
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

PROTOCOL="CEUNIA_OMEGA14_SIGNED_FEDERATION_V1"

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")

def utcnow(): return datetime.now(timezone.utc).isoformat()

def public_key_b64(private_key):
    raw=private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw)
    return base64.b64encode(raw).decode("ascii")

def verify_envelope(envelope, trusted_keys, revoked_signers=None):
    revoked_signers=revoked_signers or set()
    if not isinstance(envelope,dict) or envelope.get("protocol")!=PROTOCOL:
        return {"valid":False,"reason":"unsupported_protocol"}
    signer=envelope.get("signer_id")
    if not isinstance(signer,str) or not signer:
        return {"valid":False,"reason":"missing_signer"}
    if signer in revoked_signers:
        return {"valid":False,"reason":"signer_revoked"}
    pinned=trusted_keys.get(signer)
    if not pinned:
        return {"valid":False,"reason":"signer_not_trusted"}
    if pinned!=envelope.get("public_key"):
        return {"valid":False,"reason":"public_key_pin_mismatch"}
    try:
        pub=Ed25519PublicKey.from_public_bytes(base64.b64decode(pinned,validate=True))
        sig=base64.b64decode(envelope["signature"],validate=True)
        pub.verify(sig,canonical(envelope["bundle"]))
    except (ValueError,KeyError,InvalidSignature,TypeError):
        return {"valid":False,"reason":"signature_invalid"}
    bundle=envelope["bundle"]
    if not isinstance(bundle,dict) or not isinstance(bundle.get("events"),list):
        return {"valid":False,"reason":"invalid_bundle"}
    return {"valid":True,"signer_id":signer,"source_id":bundle.get("source_id"),
            "events":len(bundle["events"])}

class FederationTrust:
    def __init__(self,path="ceunia_omega14_trust.sqlite3",instance_id="ceunia-instance"):
        if not instance_id: raise ValueError("instance_id_required")
        self.instance_id=instance_id
        self.db=sqlite3.connect(path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS consents(
          consent_id TEXT PRIMARY KEY, owner_id TEXT NOT NULL, recipient_id TEXT NOT NULL,
          event_types_json TEXT NOT NULL, granted_at TEXT NOT NULL,
          expires_at TEXT, revoked_at TEXT);
        CREATE TABLE IF NOT EXISTS trust_audit(
          audit_id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL,
          subject_id TEXT NOT NULL, occurred_at TEXT NOT NULL, detail TEXT NOT NULL);
        """)
        self.db.commit()

    def close(self): self.db.close()

    def grant_consent(self,consent_id,recipient_id,event_types,expires_at=None):
        if not consent_id or not recipient_id or recipient_id==self.instance_id:
            raise ValueError("invalid_consent_identity")
        if not isinstance(event_types,list) or not event_types or any(not isinstance(x,str) or not x for x in event_types):
            raise ValueError("explicit_event_types_required")
        with self.db:
            self.db.execute("INSERT INTO consents VALUES(?,?,?,?,?,?,NULL)",
                (consent_id,self.instance_id,recipient_id,json.dumps(sorted(set(event_types))),
                 utcnow(),expires_at))
            self._audit("CONSENT_GRANTED",recipient_id,{"consent_id":consent_id,"event_types":sorted(set(event_types))})
        return {"consent_id":consent_id,"owner_id":self.instance_id,
                "recipient_id":recipient_id,"event_types":sorted(set(event_types))}

    def revoke_consent(self,consent_id):
        row=self.db.execute("SELECT recipient_id,revoked_at FROM consents WHERE consent_id=? AND owner_id=?",
            (consent_id,self.instance_id)).fetchone()
        if not row: raise KeyError(consent_id)
        if row[1]: return {"revoked":False,"reason":"already_revoked"}
        with self.db:
            self.db.execute("UPDATE consents SET revoked_at=? WHERE consent_id=?",(utcnow(),consent_id))
            self._audit("CONSENT_REVOKED",row[0],{"consent_id":consent_id})
        return {"revoked":True,"consent_id":consent_id}

    def allowed_event_types(self,recipient_id):
        rows=self.db.execute("""SELECT event_types_json,expires_at FROM consents
            WHERE owner_id=? AND recipient_id=? AND revoked_at IS NULL""",
            (self.instance_id,recipient_id)).fetchall()
        allowed=set()
        now=datetime.now(timezone.utc)
        for types,expires in rows:
            if expires:
                try:
                    expiry=datetime.fromisoformat(expires)
                    if expiry.tzinfo is None or expiry<=now: continue
                except ValueError: continue
            allowed.update(json.loads(types))
        return allowed

    def sign_bundle(self,bundle,recipient_id,private_key,role="owner"):
        if role!="owner": raise PermissionError("only_owner_can_sign_shared_bundle")
        if not isinstance(private_key,Ed25519PrivateKey):
            raise TypeError("Ed25519_private_key_required")
        if bundle.get("source_id")!=self.instance_id:
            raise ValueError("bundle_source_must_match_signing_instance")
        allowed=self.allowed_event_types(recipient_id)
        filtered=[e for e in bundle.get("events",[]) if e.get("event_type") in allowed]
        unsigned={"protocol":PROTOCOL,"signer_id":self.instance_id,
                  "public_key":public_key_b64(private_key),
                  "recipient_id":recipient_id,
                  "created_at":utcnow(),
                  "bundle":{"protocol":bundle.get("protocol"),
                            "source_id":bundle.get("source_id"),"events":filtered}}
        unsigned["signature"]=base64.b64encode(private_key.sign(canonical(unsigned["bundle"]))).decode("ascii")
        self._audit("BUNDLE_SIGNED",recipient_id,{"events_shared":len(filtered)})
        return unsigned

    def verify_incoming(self,envelope,trusted_keys,revoked_signers=None):
        result=verify_envelope(envelope,trusted_keys,revoked_signers)
        if not result["valid"]:
            self._audit("BUNDLE_REJECTED",str(envelope.get("signer_id","unknown")),result)
            return result
        if envelope.get("recipient_id")!=self.instance_id:
            result={"valid":False,"reason":"recipient_mismatch"}
            self._audit("BUNDLE_REJECTED",envelope["signer_id"],result)
            return result
        self._audit("BUNDLE_VERIFIED",envelope["signer_id"],{"events":result["events"]})
        return result

    def _audit(self,action,subject,detail):
        with self.db:
            self.db.execute("INSERT INTO trust_audit(action,subject_id,occurred_at,detail) VALUES(?,?,?,?)",
                (action,subject,utcnow(),json.dumps(detail,sort_keys=True)))
