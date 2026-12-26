"""Independent stress scenarios. Use --baseline with an archived run.py for paired comparisons."""
import argparse
import importlib.util
from collections import defaultdict
from datetime import datetime,timedelta
from statistics import mean
import benchmark,run
from generate import generate

def scenario(seed,mode):
    pairs=generate(seed)
    rings=defaultdict(list)
    for a,r in pairs:
        if r:
            rings[r].append(a)
        if mode=='local':
            a['pin_code']='781001'
    if mode in ('shared','rapid'):
        solo=[g[0] for g,e in run.components([a for a,r in pairs]) if len(g)==1]
        for j,a in enumerate(solo[:150]):
            a['device_id']=solo[j//6*6]['device_id']
            if mode=='rapid':
                a['ts']='2026-07-01T0%d:00:00'%(j%6)
    if mode=='bridges':
        for j,g in enumerate(rings.values()):
            g[0]['sim_hash']='bridge'+str(j//3)
    if mode=='slow':
        for g in rings.values():
            for j,a in enumerate(g):
                a['ts']=(datetime(2026,7,1)+timedelta(days=7*j)).isoformat()
    return pairs

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--baseline')
    args=parser.parse_args()
    models=[run]
    if args.baseline:
        spec=importlib.util.spec_from_file_location('baseline',args.baseline)
        old=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        models.insert(0,old)
    for mode in ('normal','shared','local','slow','bridges','rapid'):
        data=[scenario(seed,mode) for seed in range(810,820)]
        for model in models:
            benchmark.score=model.score
            res=[benchmark.measure(d) for d in data]
            print(mode,model.__name__,*[round(mean(v),2) for v in zip(*res)])
