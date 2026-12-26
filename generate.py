"""Synthetic data only. No identifiers from actual applicants."""
import csv, random
from datetime import datetime, timedelta
from pathlib import Path

FIELDS = 'application_id ts name dob pin_code device_id sim_hash payout_account_hash ifsc amount channel'.split()
FAMILIES = ['account', 'device', 'sim', 'relay']

def generate(seed, families=FAMILIES, count=300):
    rng = random.Random(seed)
    def token():
        return '%016x' % rng.getrandbits(64)
    def row():
        name = rng.choice('Mira Arjun Sneha Ravi Tara Neha Anil Kabir Pooja Deepa'.split()) + ' ' + rng.choice('Das Bora Kumar Jain Sen Patel Devi Singh Roy Khan'.split())
        return dict(name=name, dob=str((datetime(1965,1,1)+timedelta(days=rng.randrange(15000))).date()),
                    pin_code=rng.choice('781001 795001 751001 834001 226001 793001'.split()),
                    device_id='d_'+token(), sim_hash=token(), payout_account_hash=token(),
                    ifsc=rng.choice(['SBIN','BARB','IDIB'])+'0%06d'%rng.randrange(500),
                    amount=rng.randint(1,50)*1000,channel=rng.choice(['android']*7+['ios','web']))
    rows = []
    def group(n, family, label):
        base = row()
        start = datetime(2026,7,1)+timedelta(seconds=rng.randrange(60*86400))
        step = rng.choice([240,1800,43200,172800])
        last = base
        for i in range(n):
            a = row()
            if family == 'retry':
                a.update(base)
            elif family in ('household','device'):
                a['device_id'] = base['device_id']
                if family == 'household' and rng.random() < 0.7:
                    a['pin_code'] = base['pin_code']
            elif family == 'sim':
                a['sim_hash'] = base['sim_hash']
            elif family == 'account':
                for key in ('payout_account_hash','ifsc'):
                    a[key] = base[key]
            elif family == 'relay':
                key = ['sim_hash','device_id'][i%2]
                a[key] = last[key]
            a['ts'] = (start+timedelta(seconds=i*step+rng.randrange(120))).isoformat()
            rows.append((a,label))
            last = a
    for i in range(100):
        group(rng.randint(2,4),'household','')
        group(rng.randint(2,3),'retry','')
    for i in range(count//10):
        group(rng.randint(3,10),families[i%len(families)],'R%d'%i)
    while len(rows)<5000:
        group(1,'single','')
    rng.shuffle(rows)
    for i,(a,_) in enumerate(rows):
        a['application_id']='A%05d'%i
    return rows

if __name__=='__main__':
    rows=generate(26)
    for file,fields in [('applications',FIELDS),('labels',['application_id','ring_id'])]:
        with Path('testcases',file+'.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fields)
            w.writeheader()
            for a,label in rows:
                if file=='applications':
                    w.writerow(a)
                elif label:
                    w.writerow(dict(application_id=a['application_id'],ring_id=label))

