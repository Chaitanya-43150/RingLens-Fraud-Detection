"""Frozen evaluation. Labels are confined to this evaluation script."""
from run import score,read
from generate import generate,FAMILIES
from replay import replay
from collections import defaultdict
from statistics import mean

def measure(pairs,base=False):
    truth=defaultdict(set)
    predicted=defaultdict(set)
    for a,label in pairs:
        if label:
            truth[label].add(a['application_id'])
    pos=set().union(*truth.values())
    rows=[a for a,_ in pairs]
    scores={}
    for j,(g,e,s,r) in enumerate(score(rows)):
        if base:
            r=str(j) if e else ''
            s=float(bool(e))
        for a in g:
            i=a['application_id']
            scores[i]=s
            if r: predicted[r].add(i)
    neg=sorted((s for i,s in scores.items() if i not in pos),reverse=True)
    cutoff=neg[int(.02*len(neg))]
    rec=sum(scores[i]>cutoff for i in pos)/len(pos)
    def matches(left,right):
        return sum(any(2*len(a&b)>=len(a|b) for b in right.values()) for a in left.values())/max(1,len(left))
    rp,rr=matches(predicted,truth),matches(truth,predicted)
    flags=set().union(*predicted.values())
    return [100*rec,100*rp,100*rr,50*rec+25*(rp+rr),len(flags-pos),len(pos-flags)]

def cases(path):
    labels={r['application_id']:r['ring_id'] for r in read(path+'/labels.csv')}
    return [(a,labels.get(a['application_id'],'')) for a in read(path+'/applications.csv')]

if __name__=='__main__':
    data=cases('testcases')
    print('Recall@2%, ring precision, ring recall, score, FP, FN')
    print('Any link',measure(data,True))
    print('RingLens',measure(data))
    for family in FAMILIES:
        results=[measure(generate(seed,[family])) for seed in range(300,310)]
        print(family, [round(mean(v),2) for v in zip(*results)])
    labels={a['application_id'] for a,r in data if r}
    logs=list(replay([a for a,r in data]))
    alerts={i for i,s,n,t in logs if s>=.5}
    print('Arrival TP FP FN p95 ms',len(alerts&labels),len(alerts-labels),len(labels-alerts),sorted(t for i,s,n,t in logs)[4749])
