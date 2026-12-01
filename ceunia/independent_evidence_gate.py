"""Omega7: confirmation requires distinct evidence separated in time."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

@dataclass(frozen=True)
class IndependentEvidencePolicy:
    confirmations_required: int = 2
    minimum_interval_seconds: int = 60
    def __post_init__(self):
        if isinstance(self.confirmations_required,bool) or not isinstance(self.confirmations_required,int) or self.confirmations_required < 1:
            raise ValueError("confirmations_required_must_be_positive_integer")
        if isinstance(self.minimum_interval_seconds,bool) or not isinstance(self.minimum_interval_seconds,int) or self.minimum_interval_seconds < 0:
            raise ValueError("minimum_interval_seconds_must_be_nonnegative_integer")

class IndependentEvidenceGate:
    """Track only unique signal IDs and time-separated positive evidence; recommendations only."""
    def __init__(self, *, policy: IndependentEvidencePolicy = IndependentEvidencePolicy()):
        if not isinstance(policy, IndependentEvidencePolicy): raise ValueError("policy_must_be_IndependentEvidencePolicy")
        self.policy=policy
        self._seen=set()
        self._positive_ids=[]
        self._last_positive_at=None
    def evaluate(self, signal: dict[str,Any]) -> dict[str,Any]:
        if not isinstance(signal,dict): raise ValueError("signal_must_be_dictionary")
        sid=signal.get("signal_id")
        ts=signal.get("observed_at")
        detected=signal.get("drift_detected")
        if not isinstance(sid,str) or not sid.strip(): raise ValueError("signal_id_must_be_nonempty")
        if not isinstance(ts,str): raise ValueError("observed_at_must_be_iso_timestamp")
        try: when=datetime.fromisoformat(ts)
        except ValueError as e: raise ValueError("observed_at_must_be_iso_timestamp") from e
        if when.tzinfo is None or when.utcoffset() is None: raise ValueError("observed_at_must_be_timezone_aware")
        if not isinstance(detected,bool): raise ValueError("drift_detected_must_be_boolean")
        if sid in self._seen: raise ValueError("duplicate_signal_id")
        self._seen.add(sid)
        if not detected:
            self._positive_ids.clear(); self._last_positive_at=None
            state="NO_ACTIONABLE_SIGNAL"; recommendation="CONTINUE_MONITORING"
            reason="NEGATIVE_SIGNAL_RESET_SEQUENCE"
        elif self._last_positive_at is not None and when-self._last_positive_at < timedelta(seconds=self.policy.minimum_interval_seconds):
            state="INSUFFICIENT_INDEPENDENT_TIME_SEPARATION"; recommendation="HOLD_AND_WAIT_FOR_NEW_EVIDENCE"
            reason="POSITIVE_SIGNAL_TOO_CLOSE_IN_TIME"
        else:
            self._positive_ids.append(sid); self._last_positive_at=when
            if len(self._positive_ids)>=self.policy.confirmations_required:
                state="CONFIRMED_INDEPENDENT_EVIDENCE_REQUIRES_HUMAN_REVIEW"; recommendation="PAUSE_AND_REQUEST_HUMAN_REVIEW"
                reason="UNIQUE_IDS_AND_MINIMUM_TIME_SEPARATION_MET"
            else:
                state="PENDING_INDEPENDENT_CONFIRMATION"; recommendation="HOLD_AND_OBSERVE"
                reason="WAITING_FOR_INDEPENDENT_CONFIRMATION"
        return {"state":state,"recommendation":recommendation,"reason":reason,
            "unique_positive_evidence_count":len(self._positive_ids),
            "confirmations_required":self.policy.confirmations_required,
            "minimum_interval_seconds":self.policy.minimum_interval_seconds,
            "execution":"NOT_EXECUTED","model_updated":False,"permission_change":"NONE","autonomy_change":"NONE",
            "evidence_status":"LOGIC_ONLY_SYNTHETIC_TESTS_NOT_CALIBRATED"}
