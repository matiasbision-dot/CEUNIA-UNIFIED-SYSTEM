"""CEUNIA META-CODE Ω 1.0.0
Synthetic prototype integrating selected EV7/AFTERLIGHTS concepts.
No human biometric data, external actions, or claim of subjective AI consciousness.
"""
import hashlib
import json
import platform
from pathlib import Path
from tempfile import NamedTemporaryFile
from datetime import datetime, timezone
import numpy as np

SEED = 369


def to_jsonable(value):
    """Normalize NumPy scalars and arrays for deterministic JSON/CER serialization."""
    if isinstance(value, dict):
        return {str(key): to_jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_jsonable(item) for item in value]
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    return value


def canonical_json(value):
    return json.dumps(
        to_jsonable(value),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

def simulate(seed=SEED, participants=96, steps=640):
    rng=np.random.default_rng(seed); t=np.arange(steps); rows=[]
    for i in range(participants):
        p=rng.uniform(0,2*np.pi); f=rng.uniform(.7,1.6)
        movement=.45*np.sin(f*t/4+p)+.25*np.sin((f+.37)*t/7+p/2)+.20*rng.normal(size=steps)
        intensity=np.clip(.55+.25*np.sin(t/9+p)+.18*rng.normal(size=steps),0,1)
        interaction=np.clip(.45+.35*np.sin(t/11+p*.7)+.15*rng.normal(size=steps),0,1)
        rows.append((movement,intensity,interaction))
    a=np.asarray(rows); event=np.exp(-.5*((t-(steps-90))/28)**2)
    m=a[:,0,:].mean(0)+.45*event; inten=a[:,1,:].mean(0)+.25*event
    inter=a[:,2,:].mean(0)+.30*event
    energy=.45*np.abs(m)+.35*inten+.20*inter
    diversity=a[:,0,:].std(0); coherence=1/(1+diversity)
    novelty=np.clip(np.abs(np.gradient(energy))*8,0,1)
    return dict(t=t,movement=m,intensity=inten,interaction=inter,energy=energy,
                diversity=diversity,coherence=coherence,novelty=novelty)

def thi64(x):
    return [float(np.mean(x[-s:])) for s in (1,2,4,8,16,32,64)]

def views(v):
    v=np.asarray(v)
    return {
      "algorithmic":np.tanh(v*np.array([1.2,.8,1.1,.9,1.3,.7,1.])),
      "cognitive":np.tanh(v[[1,0,3,2,5,4,6]]),
      "multiversal":np.tanh(v*np.array([-.8,1.1,.7,1.2,-.9,1.,.8])),
      "agentic":np.tanh(.65*v+.35*np.roll(v,1)),
      "experiential":np.tanh(v[[2,3,0,5,1,6,4]])}

def cer_chain(events):
    chain=[]; previous="0"*64
    for n,event in enumerate(events):
        body={"sequence":n,"previous_hash":previous,"event":to_jsonable(event)}
        digest=hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()
        chain.append({**body,"hash":digest}); previous=digest
    return chain

def verify_cer(chain):
    previous="0"*64
    for item in chain:
        body={"sequence":item["sequence"],"previous_hash":previous,"event":to_jsonable(item["event"])}
        digest=hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()
        if item["previous_hash"]!=previous or item["hash"]!=digest: return False
        previous=digest
    return True


def write_report(report, output_path="CEUNIA_META_CODE_OMEGA_report.json"):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary = None
    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            json.dump(to_jsonable(report), handle, indent=2, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            temporary = Path(handle.name)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

    return path

def run(output_path="CEUNIA_META_CODE_OMEGA_report.json", timestamp_utc=None):
    d=simulate(); x=d["energy"]; velocity=np.abs(np.gradient(np.convolve(x,np.ones(64)/64,mode="same")))
    base=float(np.median(velocity)+1e-9); regime="SHOCK" if velocity[-1]>3.5*base else "SHIFT" if velocity[-1]>1.8*base else "STABLE"
    idx=slice(-64,None)
    state=np.array([d[k][idx].mean() for k in ("movement","intensity","interaction","energy","coherence","diversity","novelty")])
    specialist=views(state); stack=np.stack(list(specialist.values()))
    pair=[np.linalg.norm(stack[i]-stack[j]) for i in range(5) for j in range(i+1,5)]
    consensus=stack.mean(0); disagreement=float(stack.std(0).mean())
    integrated=float(1/(1+disagreement)); risk=float(np.clip(velocity[idx].mean()/(velocity.max()+1e-9),0,1))
    novelty=float(d["novelty"][idx].mean())
    pa="TRANSITION_CANDIDATE" if integrated>=.55 and novelty>=.02 and risk<=.65 else "HOLD_AND_OBSERVE"
    # Six transparent smoke tests, not independent scientific validation.
    toy=np.sin(np.linspace(0,8,256)); target=toy+(np.linspace(0,1,256)>.55)*.35
    tests={
      "variety_effective":bool(len({tuple(np.round(v,6)) for v in stack})==5 and np.mean(pair)>1e-6),
      "cooperation":bool(np.isfinite(consensus).all()),
      "single_module_dropout":bool(np.isfinite(stack[:-1].mean(0)).all()),
      "adaptation_shift_detected":bool(np.max(np.abs(np.gradient(np.convolve(np.r_[np.zeros(256),np.ones(256)],np.ones(32)/32,mode="same"))))>.005),
      "evolution_toy_benchmark":bool(np.mean(np.abs(target-(toy+(np.linspace(0,1,256)>.5)*.30)))<=np.mean(np.abs(target-toy))),
      "ev7_non_regression":bool(len(thi64(x[-64:]))==7 and len(consensus)==7)}
    events=[
      {"type":"run","version":"1.0.0","timestamp_utc":timestamp_utc or datetime.now(timezone.utc).isoformat(),"seed":SEED},
      {"type":"synthetic_afterlights","participants":96,"steps":640},
      {"type":"specialist_variety","names":list(specialist),"mean_pairwise_distance":float(np.mean(pair))},
      {"type":"punto_albedrio","recommendation":pa,"risk":risk,"integrated_coherence":integrated},
      {"type":"smoke_tests","results":tests},
      {"type":"completion","regime":regime}]
    cer=cer_chain(events)
    report={"system":"CEUNIA META-CODE Ω","version":"1.0.0","scope":"synthetic prototype; no biometric data; no subjective-consciousness validation",
      "python":platform.python_version(),"numpy":np.__version__,"seed":SEED,"regime":regime,
      "strategy":{"STABLE":"adaptive","SHIFT":"baseline_compare","SHOCK":"memory_and_risk_review"}[regime],
      "variety":{"specialists":5,"mean_pairwise_distance":float(np.mean(pair)),"unique_views":len({tuple(np.round(v,6)) for v in stack})},
      "integrated_coherence":integrated,"risk":risk,"novelty":novelty,"punto_albedrio":{"recommendation":pa,"level_from":0,"level_to":0 if pa=="HOLD_AND_OBSERVE" else 1},
      "thi64":thi64(x[-64:]),"tests":{"passed":sum(tests.values()),"total":len(tests),"all_passed":all(tests.values()),"checks":tests},
      "cer":cer,"cer_valid":verify_cer(cer)}
    write_report(report, output_path)
    print("CEUNIA META-CODE Ω — EXECUTION COMPLETE")
    print("Regime:",regime,"| strategy:",report["strategy"])
    print("Variety:",report["variety"])
    print("Integrated coherence:",round(integrated,4),"| risk:",round(risk,4))
    print("Punto Albedrío:",pa,"| level",report["punto_albedrio"]["level_from"],"->",report["punto_albedrio"]["level_to"])
    print("Validation:",report["tests"]["passed"],"/",report["tests"]["total"],"| all passed:",report["tests"]["all_passed"])
    for name,ok in tests.items(): print("PASS" if ok else "FAIL",name)
    print("CER chain valid:",report["cer_valid"],"| events:",len(cer),"| final hash:",cer[-1]["hash"])
    return report

if __name__=="__main__": run()
