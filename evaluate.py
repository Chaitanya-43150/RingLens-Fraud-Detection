from generate import generate
from run import score
import random,time
for scenario in ['relay','shared phones across PIN codes','unlinked']:
    pairs=generate(1927,['relay'])
    rng=random.Random(1927)
    positive={a['application_id'] for a,r in pairs if r}
    for a,r in pairs:
        if scenario.startswith('shared') and not r:
            a['pin_code']=str(rng.randrange(100000,999999))
        if scenario=='unlinked' and r:
            a['device_id']=a['sim_hash']=a['application_id']
    start=time.perf_counter()
    flagged={a['application_id'] for g,e,s,r in score([a for a,_ in pairs]) if r for a in g}
    print(scenario,len(flagged & positive),'of',len(positive),'detected,',len(flagged-positive),'false alerts in',len(pairs)-len(positive),'negatives, %.1f ms'%((time.perf_counter()-start)*1000))

