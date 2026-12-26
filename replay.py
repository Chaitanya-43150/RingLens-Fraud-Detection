"""Chronological pre-decision scoring. Keeps only prior and current evidence."""
from collections import defaultdict
from run import KEYS, timestamp, assess, read
from time import perf_counter_ns
import csv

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
    import sys
    with open(sys.argv[2],'w',newline='') as out:
        w=csv.writer(out)
        w.writerow(['application_id','arrival_risk','group_size','elapsed_ms'])
        w.writerows(replay(read(sys.argv[1])))
