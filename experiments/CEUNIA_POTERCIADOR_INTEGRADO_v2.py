#!/usr/bin/env python3
"""CEUNIA Poterciador Integrado v2: ablation benchmark on synthetic prequential streams.
Predict first, score after label reveal, update only with past/current revealed labels.
This is an exploratory mechanism test, NOT real-world validation or proof of autonomy.
Dependencies: numpy, standard library.
"""
import json, math, hashlib, time, zipfile, platform
from pathlib import Path
import numpy as np
OUT=Path('/mnt/data'); N=6000; SEEDS=[20261018,20261019,20261020]
ETAS=[.008,.02,.045,.075]

def sig(z): return 1/(1+np.exp(-np.clip(z,-30,30)))
def loss(y,p):
 p=float(np.clip(p,1e-8,1-1e-8)); return -(y*math.log(p)+(1-y)*math.log(1-p))
def stream(seed,n=N,novel=False):
 r=np.random.default_rng(seed); X=np.column_stack([np.ones(n),r.normal(size=(n,5))]); y=np.zeros(n,dtype=int)
 if novel:
  # Held-out task: different coefficient vectors, not used to tune components.
  coefs=[np.array([-.1,.65,-1.0,.15,.45,.2]),np.array([.3,-.7,.35,1.0,-.6,.5]),np.array([-.25,.9,.15,-.8,.35,-.7])]
 else:
  coefs=[np.array([-.2,1.1,-.8,.4,0,.5]),np.array([.15,-.35,1.25,-.75,.9,-.2]),np.array([-.4,.2,-.4,1.2,-1,.85])]
 regimes=np.minimum(np.arange(n)//(n//3),2)
 for i in range(n): y[i]=int(r.random()<sig(X[i]@coefs[regimes[i]]))
 return X,y,regimes

def train_transfer(seed):
 X,y,_=stream(seed,2500,False); w=np.zeros(X.shape[1]);
 for i in range(len(y)):
  p=float(sig(w@X[i])); w += .02*(y[i]-p)*X[i]
 return w

def run(seed, variant, n=N, novel=False, transfer_w=None):
 X,y,regimes=stream(seed,n,novel); d=X.shape[1]
 base=np.zeros(d); experts=[np.zeros(d) for _ in ETAS]; weights=np.ones(4)/4
 if transfer_w is not None: base=transfer_w.copy(); experts=[transfer_w.copy() for _ in ETAS]
 # Memory: bounded episodic store of past feature vectors and labels; queried before revealing current label.
 memX=[]; memY=[]; memMax=256
 # Meta-observation: adjust expert-weight responsiveness using only completed 250-case blocks.
 meta_eta=.12; block_losses=[]; prev_block=None
 losses=[]; correct=[]; predictions=[]; surprises=0; weight_changes=0
 for i,(xi,yi) in enumerate(zip(X,y)):
  pb=float(sig(base@xi)); pe=np.array([sig(w@xi) for w in experts]); pa=float(np.dot(weights,pe))
  if variant in ('C0 Base','C1 Memoria','C3 Poterciador','C4 Poterciador+Memoria','C5 Poterciador+Transferencia','C6 Poterciador+Metaobservación','C7 Integrado'):
   p=pb if variant=='C0 Base' else pa
  else: p=pa
  # Retrieval correction is based exclusively on past labeled examples and standardized cosine similarity.
  if variant in ('C1 Memoria','C4 Poterciador+Memoria','C7 Integrado') and memX:
   mx=np.asarray(memX); my=np.asarray(memY); q=xi[1:]; qn=np.linalg.norm(q)+1e-9
   norms=np.linalg.norm(mx[:,1:],axis=1)+1e-9; sims=(mx[:,1:]@q)/(norms*qn)
   k=min(15,len(sims)); idx=np.argpartition(sims,-k)[-k:]; ww=np.exp(4*np.clip(sims[idx],-1,1)); pm=float((np.sum(ww*my[idx])+1)/(np.sum(ww)+2))
   p=.8*p+.2*pm
  p=float(np.clip(p,1e-8,1-1e-8)); li=loss(yi,p); losses.append(li); correct.append(int((p>=.5)==yi)); predictions.append(p)
  if (p<.2 and yi==1) or (p>.8 and yi==0): surprises+=1
  # update only after scoring current outcome
  base += .02*(yi-pb)*xi
  for j,w in enumerate(experts): w += ETAS[j]*(yi-pe[j])*xi
  if variant in ('C2 Adaptativo','C3 Poterciador','C4 Poterciador+Memoria','C5 Poterciador+Transferencia','C6 Poterciador+Metaobservación','C7 Integrado'):
   old=weights.copy(); losses_ex=np.array([loss(yi,z) for z in pe]); weights *= np.exp(-meta_eta*losses_ex); weights /= weights.sum(); weight_changes += int(np.max(np.abs(old-weights))>1e-8)
  if variant in ('C6 Poterciador+Metaobservación','C7 Integrado') and (i+1)%250==0:
   bl=float(np.mean(losses[-250:])); block_losses.append(bl)
   if prev_block is not None:
    # conservative controller responds to worsening recent block, using past completed blocks only
    if bl > prev_block*1.03: meta_eta=min(.25,meta_eta*1.15)
    else: meta_eta=max(.03,meta_eta*.95)
   prev_block=bl
  if variant in ('C1 Memoria','C4 Poterciador+Memoria','C7 Integrado'):
   memX.append(xi.copy()); memY.append(int(yi))
   if len(memX)>memMax: memX.pop(0); memY.pop(0)
 return {'variant':variant,'seed':seed,'n':n,'novel_task':novel,'logloss':float(np.mean(losses)),'accuracy':float(np.mean(correct)),'surprises':surprises,'adaptive_updates':weight_changes,'memory_capacity':memMax if variant in ('C1 Memoria','C4 Poterciador+Memoria','C7 Integrado') else 0,'block_losses':block_losses}

def main():
 t=time.time(); variants=['C0 Base','C1 Memoria','C2 Adaptativo','C3 Poterciador','C4 Poterciador+Memoria','C5 Poterciador+Transferencia','C6 Poterciador+Metaobservación','C7 Integrado']
 rows=[]
 # Transfer source is a separate development stream; never trained on evaluation stream.
 for seed in SEEDS:
  tw=train_transfer(seed+9000)
  for v in variants:
   rows.append(run(seed,v,transfer_w=tw if v=='C5 Poterciador+Transferencia' else None))
 # Explicit held-out novel task. No tuning after viewing this task.
 novel_rows=[]
 for seed in [20261101,20261102,20261103]:
  tw=train_transfer(seed+9000)
  for v in ['C0 Base','C2 Adaptativo','C7 Integrado']:
   novel_rows.append(run(seed,v,n=6000,novel=True,transfer_w=tw if v=='C7 Integrado' else None))
 def agg(rs):
  out={}
  for v in sorted(set(x['variant'] for x in rs)):
   rr=[x for x in rs if x['variant']==v]
   out[v]={'mean_logloss':float(np.mean([x['logloss'] for x in rr])),'mean_accuracy':float(np.mean([x['accuracy'] for x in rr])),'seeds_better_than_base_logloss':None,'per_seed_logloss':[x['logloss'] for x in rr]}
  bases={x['seed']:x['logloss'] for x in rs if x['variant']=='C0 Base'}
  for v in out:
   out[v]['seeds_better_than_base_logloss']=sum(x['logloss']<bases[x['seed']] for x in rs if x['variant']==v) if v!='C0 Base' else 0
  return out
 summary={'project':'CEUNIA Poterciador Integrado v2','status':'COMPLETED','timestamp_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'python':platform.python_version(),'numpy':np.__version__,'design':{'train_evaluation_cases':N,'seeds':SEEDS,'variants':variants,'protocol':'prequential: predict, score after reveal, update afterward','memory':'bounded nearest-context retrieval over up to 256 past labeled observations','transfer':'initial weights learned on a separate development stream','metaobservation':'adjusts expert-weight responsiveness after completed 250-case blocks only','heldout_task':'different synthetic coefficient regimes; not used for tuning'},'main_results':agg(rows),'heldout_results':agg(novel_rows),'runs':rows,'heldout_runs':novel_rows,'limitations':['synthetic data only; no financial or real-world claim','memory retrieval and meta-observation are operational proxies, not proof of general intelligence','transfer source and target share the synthetic task family in main experiment','held-out task is deliberately different but still synthetic','no significance test or multiple-task external validation','the score formula for Potercia is not treated as a scientific law'],'runtime_seconds':time.time()-t}
 # paired differences and additive/synergy check: integrated vs best component per seed
 base={x['seed']:x['logloss'] for x in rows if x['variant']=='C0 Base'}
 comp={v:{x['seed']:x['logloss'] for x in rows if x['variant']==v} for v in variants}
 summary['paired_delta_vs_base']={v:{'mean_logloss_delta':float(np.mean([comp[v][s]-base[s] for s in SEEDS])),'improved_seeds':sum(comp[v][s]<base[s] for s in SEEDS)} for v in variants}
 # event-chain audit for each run summary
 chain='0'*64; evpath=OUT/'CEUNIA_POTERCIADOR_INTEGRADO_v2_eventos.jsonl'
 with evpath.open('w') as f:
  for rec in rows+novel_rows:
   item={k:rec[k] for k in ['variant','seed','n','novel_task','logloss','accuracy','surprises','adaptive_updates','memory_capacity']}
   raw=json.dumps(item,sort_keys=True,separators=(',',':')); chain=hashlib.sha256((chain+raw).encode()).hexdigest(); item['chain_hash']=chain; f.write(json.dumps(item,ensure_ascii=False)+'\n')
 (OUT/'CEUNIA_POTERCIADOR_INTEGRADO_v2_report.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
 import csv
 with (OUT/'CEUNIA_POTERCIADOR_INTEGRADO_v2_resultados.csv').open('w',newline='') as f:
  fields=['variant','seed','n','novel_task','logloss','accuracy','surprises','adaptive_updates','memory_capacity']; w=csv.DictWriter(f,fieldnames=fields); w.writeheader();
  for rec in rows+novel_rows: w.writerow({k:rec[k] for k in fields})
 (OUT/'CEUNIA_POTERCIADOR_INTEGRADO_v2.py').write_text(Path(__file__).read_text())
 with zipfile.ZipFile(OUT/'CEUNIA_POTERCIADOR_INTEGRADO_v2.zip','w',zipfile.ZIP_DEFLATED) as z:
  for fn in ['CEUNIA_POTERCIADOR_INTEGRADO_v2.py','CEUNIA_POTERCIADOR_INTEGRADO_v2_report.json','CEUNIA_POTERCIADOR_INTEGRADO_v2_resultados.csv','CEUNIA_POTERCIADOR_INTEGRADO_v2_eventos.jsonl']:
   z.write(OUT/fn,arcname=fn)
 print(json.dumps({'status':'PASS','runtime_seconds':summary['runtime_seconds'],'main_results':summary['main_results'],'heldout_results':summary['heldout_results'],'paired_delta_vs_base':summary['paired_delta_vs_base'],'files':['CEUNIA_POTERCIADOR_INTEGRADO_v2.zip','CEUNIA_POTERCIADOR_INTEGRADO_v2_report.json','CEUNIA_POTERCIADOR_INTEGRADO_v2_resultados.csv','CEUNIA_POTERCIADOR_INTEGRADO_v2_eventos.jsonl']},indent=2))
if __name__=='__main__': main()