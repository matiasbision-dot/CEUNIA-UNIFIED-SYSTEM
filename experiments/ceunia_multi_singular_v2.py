#!/usr/bin/env python3
"""CEUNIA MULTI-SINGULAR v2.0. Synthetic, reproducible benchmark only.

Audit note: CI runs the self-tests and all four benchmark conditions.
"""
from __future__ import annotations
import argparse, hashlib, json, random, statistics
from collections import Counter
from dataclasses import dataclass

MASKS=((0,1,2,3),(2,3,4,5),(4,5,6,7),(0,1,6,7))
PERSPECTIVES=("estructura","relaciones","variabilidad","casos_limite")

@dataclass(frozen=True)
class Example:
    x: tuple[int,...]
    y: int

def target(x):
    return int(((x[0] and x[1]) ^ (x[2] and not x[3])) or
               ((x[4] == x[5]) and (x[6] or not x[7])))

def labelled(seed,n):
    r=random.Random(seed)
    out=[]
    for _ in range(n):
        x=tuple(r.randrange(2) for _ in range(8))
        out.append(Example(x,target(x)))
    return out

def predict(train,x,mask=None,k=7):
    if not train: return 0
    ids=range(len(x)) if mask is None else mask
    nearest=sorted(train,key=lambda e:(sum(e.x[j]!=x[j] for j in ids),e.x))[:min(k,len(train))]
    votes=Counter(e.y for e in nearest)
    return int(votes[1]>votes[0])

def score(train,test,mask=None):
    return sum(predict(train,e.x,mask)==e.y for e in test)/len(test)

def ensemble_score(models,test):
    good=0
    for e in test:
        votes=[predict(rows,e.x,mask) for rows,mask in models]
        good += int(int(sum(votes)*2>len(votes))==e.y)
    return good/len(test)

def run_seed(seed,n_train=120,n_test=160,communication=1.0,noise=0.0):
    train=labelled(seed*1009+17,n_train)
    test=labelled(seed*1013+29,n_test)
    rng=random.Random(seed*2027+3)
    shuffled=train[:]; rng.shuffle(shuffled)
    shards=[shuffled[i::4] for i in range(4)]
    isolated=[(shards[i],MASKS[i]) for i in range(4)]
    isolated_mean=statistics.mean(score(rows,test,mask) for rows,mask in isolated)
    isolated_ensemble=ensemble_score(isolated,test)
    shared=[]
    for i in range(4):
        received=[]
        for j in range(4):
            if i==j: received.extend(shards[j])
            else:
                candidates=shards[j][:]; rng.shuffle(candidates)
                received.extend(candidates[:int(len(candidates)*communication)])
        if noise:
            received=[Example(e.x,1-e.y if rng.random()<noise else e.y) for e in received]
        shared.append((received,MASKS[i]))
    distributed_mean=statistics.mean(score(rows,test,mask) for rows,mask in shared)
    distributed_ensemble=ensemble_score(shared,test)
    central_full=score(train,test)
    central_heterogeneous=ensemble_score([(train,m) for m in MASKS],test)
    central_matched=[]
    for i,mask in enumerate(MASKS):
        budget=len(shared[i][0]); sr=random.Random(seed*5003+i)
        sample=train[:] if budget>=len(train) else sr.sample(train,budget)
        central_matched.append((sample,mask))
    central_budget_matched=ensemble_score(central_matched,test)
    pr=random.Random(seed*3037+11)
    placebo=[Example(e.x,pr.randrange(2)) for e in train]
    placebo_score=ensemble_score([(placebo,m) for m in MASKS],test)
    return {
      "seed":seed,"isolated_agent_mean":isolated_mean,"isolated_ensemble":isolated_ensemble,
      "distributed_agent_mean":distributed_mean,"distributed_ensemble":distributed_ensemble,
      "central_full_feature":central_full,"central_heterogeneous_ensemble":central_heterogeneous,
      "central_budget_matched_ensemble":central_budget_matched,"random_label_placebo":placebo_score,
      "distributed_minus_central_heterogeneous":distributed_ensemble-central_heterogeneous,
      "distributed_minus_central_budget_matched":distributed_ensemble-central_budget_matched,
      "distributed_minus_isolated_ensemble":distributed_ensemble-isolated_ensemble,
      "communication_fraction":communication,"label_noise_fraction":noise}

def bootstrap_ci(values,seed=991,reps=2000):
    r=random.Random(seed); means=sorted(statistics.mean(r.choice(values) for _ in values) for _ in range(reps))
    return [means[int(.025*reps)],means[min(reps-1,int(.975*reps))]]

def summarize(rows):
    keys=[k for k,v in rows[0].items() if isinstance(v,float)]
    out={}
    for key in keys:
        vals=[r[key] for r in rows]
        out[key]={"mean":statistics.mean(vals),"sd":statistics.stdev(vals) if len(vals)>1 else 0.0,
                  "bootstrap_95_ci":bootstrap_ci(vals)}
    return out

def self_tests():
    assert len(MASKS)==4 and len(set(MASKS))==4
    assert all(len(m)==4 for m in MASKS)
    x=(1,1,0,1,1,1,1,0); assert target(x) in (0,1)
    tiny=[Example((0,)*8,0),Example((1,)*8,1)]
    assert predict(tiny,(0,)*8)==0
    assert 0<=score(tiny,[Example((0,)*8,0)])<=1
    a=run_seed(3,n_train=80,n_test=100)
    assert abs(a["distributed_minus_central_heterogeneous"])<1e-12
    return {"count":6,"status":"PASS"}

def run(seeds=8,n_train=120,n_test=160):
    conditions=[]
    for communication,noise in ((1.0,0.0),(.75,0.0),(.50,0.0),(.75,.10)):
        rows=[run_seed(s,n_train,n_test,communication,noise) for s in range(seeds)]
        conditions.append({
          "communication_fraction":communication,"label_noise_fraction":noise,
          "summary":summarize(rows),
          "wins_distributed_vs_isolated":sum(r["distributed_minus_isolated_ensemble"]>0 for r in rows),
          "wins_distributed_vs_central_heterogeneous":sum(r["distributed_minus_central_heterogeneous"]>1e-12 for r in rows),
          "rows":rows})
    return {"experiment":"CEUNIA_MULTI_SINGULAR_v2.0","scope":"synthetic_benchmark_only",
      "seeds":seeds,"singulars":4,"train_examples_per_seed":n_train,"test_examples_per_seed":n_test,
      "feature_masks":[list(m) for m in MASKS],"perspectives":list(PERSPECTIVES),
      "conditions":conditions,"limitations":[
       "Synthetic binary task and simple KNN; no real-world validation.",
       "Centralized heterogeneous ensemble is a fair reference with the same data and masks.",
       "Distributed ensemble cannot exceed a deterministic centralized replica with identical models and complete data.",
       "Communication and label-noise scenarios are exploratory and require larger preregistered runs.",
       "No evidence here establishes consciousness, subjectivity or general intelligence."]}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--seeds",type=int,default=8)
    p.add_argument("--train",type=int,default=120)
    p.add_argument("--test",type=int,default=160)
    p.add_argument("--output",default="CEUNIA_MULTI_SINGULAR_v2_results.json")
    a=p.parse_args(); tests=self_tests(); result=run(a.seeds,a.train,a.test)
    result["tests"]=tests
    canonical=json.dumps(result,sort_keys=True,ensure_ascii=False).encode()
    result["sha256_payload_without_hash"]=hashlib.sha256(canonical).hexdigest()
    with open(a.output,"w",encoding="utf-8") as f: json.dump(result,f,ensure_ascii=False,indent=2)
    print(json.dumps({"experiment":result["experiment"],"tests":tests,"seeds":a.seeds,
      "conditions":[{"communication":c["communication_fraction"],"noise":c["label_noise_fraction"],
       "distributed":c["summary"]["distributed_ensemble"]["mean"],
       "central":c["summary"]["central_heterogeneous_ensemble"]["mean"],
       "central_matched":c["summary"]["central_budget_matched_ensemble"]["mean"],
       "isolated":c["summary"]["isolated_ensemble"]["mean"]} for c in result["conditions"]],
      "sha256":result["sha256_payload_without_hash"],"output":a.output},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
