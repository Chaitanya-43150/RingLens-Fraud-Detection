from run import read, components
from collections import Counter
apps = read('testcases/applications.csv')
labels = read('testcases/labels.csv')
truth = {a['application_id'] for a in labels}
assert len({a['application_id'] for a in apps}) == len(apps) == 5000
assert truth <= {a['application_id'] for a in apps}
print(f'{len(apps)} applications, {len(truth)} labelled members ({len(truth)/len(apps):.1%}), {len(set(a["ring_id"] for a in labels))} rings')

groups = list(components(apps))
print('Group size -> number of groups')
print(dict(sorted(Counter(len(g) for g, links in groups).items())))
for field in ['device_id','sim_hash','payout_account_hash']:
    counts = Counter(a[field] for a in apps)
    shared = [a for a in apps if counts[a[field]] > 1]
    benign = sum(a['application_id'] not in truth for a in shared)
    print(field, len(shared), 'applications sharing an ID,', benign, 'unlabelled')

for group, links in groups:
    if len(links)==1 and next(iter(links))[0]=='device_id' and len({a['name'] for a in group})>1 and all(a['application_id'] not in truth for a in group):
        for a in group:
            print(a['application_id'],a['name'],a['pin_code'],a['ts'])
        break
