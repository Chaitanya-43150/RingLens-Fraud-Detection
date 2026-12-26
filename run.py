"""Batch graph inference. Frozen weights embedded for offline scoring."""
import argparse, csv, math
from time import perf_counter_ns
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

WEIGHTS = [-2.704886082849905, 4.949297699465587, -0.46344327797057394, 7.335511987178039, -6.235474460757731, 0.23377419397795968, 0.6753910900124896, -1.310711546958708, 0.6043070814406218, -1.310711546958708]
MODEL = Path(__file__).parent/'models/weights.json'
KEYS = ['device_id','sim_hash','payout_account_hash']

def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def timestamp(a):
    t=datetime.fromisoformat(a['ts'].replace('Z','+00:00'))
    return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).timestamp()

def components(rows):
    buckets=defaultdict(list)
    for i,a in enumerate(rows):
        for k in KEYS:
            buckets[k,a[k].strip()].append(i)
    # A single reused identifier can join otherwise independent clusters.
    # Separate a bridge only if each endpoint has its own distinct strong
    # anchor (at least three rows), with no anchor repeated on the bridge.
    anchors=defaultdict(set)
    for link,ids in buckets.items():
        if len(ids)>=3:
            for i in ids:
                anchors[i].add(link)

    edges=defaultdict(list)
    for (k,v),ids in buckets.items():
        if len(ids)<2:
            continue
        if 2<=len(ids)<=5:
            other=[anchors[i]-{(k,v)} for i in ids]
            if all(other) and len(set().union(*other))==sum(map(len,other)):
                continue
        for i in ids:
            edges[i].append((k,v))
    seen=set()
    for i in range(len(rows)):
        if i in seen:
            continue
        stack=[i]
        links={}
        group=[]
        while stack:
            j=stack.pop()
            if j in seen:
                continue
            seen.add(j)
            group.append(rows[j])
            for link in edges[j]:
                if link not in links:
                    links[link]=buckets[link]
                    stack.extend(links[link])
        yield sorted(group,key=timestamp),links

def features(group,links):
    n=len(group)
    people=len({(' '.join(a['name'].casefold().split()),a['dob']) for a in group})
    span=timestamp(group[-1])-timestamp(group[0])
    return [1, min(1,(n-1)/5), min(1,(people-1)/3),
            min(1,(len({a['pin_code'] for a in group})-1)/3),
            *(float(any(key==k for key,v in links)) for k in KEYS),
            float(len(links)>1),float(n>1 and span<=86400),float(people==1)]

def predict(x,w):
    return 1/(1+math.exp(-sum(a*b for a,b in zip(x,w))))

def assess(group,links):
    if not links:
        return 0.0
    risk=predict(features(group,links),WEIGHTS)
    people=len({(' '.join(a['name'].casefold().split()),a['dob']) for a in group})
    if people==1:
        return min(risk,0.08)
    if people>=3 and len({k for k,v in links})>=2:
        risk=max(risk,0.85)
    if len(links)==1:
        key=next(iter(links))[0]
        if key=='device_id' and len(group)<=4:
            risk*=0.45
        elif key=='device_id':
            # One device connecting scattered visitors is weak evidence.
            # Preserve concentrated activity even if it spans many weeks.
            times=[timestamp(a) for a in group]
            burst=any(y-x<=86400 for x,y in zip(times,times[2:]))
            if not burst and any(y-x>7*86400 for x,y in zip(times,times[1:])):
                risk*=0.35
            elif people>=5:
                risk=max(risk,0.60)
        elif key in ('sim_hash','payout_account_hash') and people>=3:
            risk=max(risk,0.8)
    return risk

def score(rows):
    for i,(group,links) in enumerate(components(rows)):
        risk=assess(group,links)
        ring='G%04d'%i if risk>=0.5 else ''
        yield group,links,risk,ring

def replay(rows):
    index = defaultdict(set)
    groups = {}
    for a in sorted(rows, key=lambda a: (timestamp(a), a['application_id'])):
        start = perf_counter_ns()
        keys = [(k, a[k].strip()) for k in KEYS]
        roots = sorted({groups[i][0] for key in keys for i in index.get(key, ())})
        root = roots[0] if roots else a['application_id']
        members = [a]
        links = {}
        for r in roots:
            _, prior, shared = groups[r]
            members.extend(prior)
            links.update(shared)
        for key in keys:
            index[key].add(a['application_id'])
            if len(index[key]) > 1:
                links[key] = index[key]
        members.sort(key=timestamp)
        for m in members:
            groups[m['application_id']] = (root, members, links)
        risk = assess(members,links)
        yield a['application_id'], risk, len(members), (perf_counter_ns()-start)/1e6

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--input',required=True)
    p.add_argument('--output',required=True)
    args=p.parse_args()
    with open(args.output,'w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['application_id','fraud_score','ring_id'])
        for group,links,risk,ring in score(read(args.input)):
            for a in group:
                w.writerow([a['application_id'],'%.8f'%risk,ring])

