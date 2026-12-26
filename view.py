"""Generate the offline review screen from synthetic cases."""
import json
from pathlib import Path
from run import read,score
from replay import replay

def build():
    rows=read('testcases/applications.csv')
    arrivals={i:round(100*s,1) for i,s,n,t in replay(rows)}
    groups=[]
    for g,e,s,r in score(rows):
        if r:
            groups.append(dict(id=r,score=round(s*100,1),
                rows=[dict(a,arrival=arrivals[a['application_id']]) for a in g],
                links=[dict(key=k,value=v) for k,v in e]))
    groups.sort(key=lambda g:-g['score'])
    data=json.dumps(groups).replace('<',r'\u003c')
    html=Path('template.html').read_text(encoding='utf8').replace('DATA_HERE',data)
    Path('RingLens.html').write_text(html,encoding='utf8')

if __name__=='__main__':
    build()
