import json
from generate import generate,FAMILIES
from run import components,features,predict,MODEL,WEIGHTS,math

# Fit logistic regression on independent graphs. Relay is never seen in training.
def train():
    samples=[]
    for seed in range(4):
        pairs=generate(seed,FAMILIES[:3])
        truth={a['application_id'] for a,r in pairs if r}
        for g,e in components([a for a,r in pairs]):
            if e:
                samples.append((features(g,e),int(g[0]['application_id'] in truth)))
    w=[0.]*len(samples[0][0])
    for epoch in range(100):
        for x,y in samples:
            delta=0.06/(1+epoch/30)*(y-predict(x,w))
            for j,v in enumerate(x):
                w[j]+=delta*v
    MODEL.write_text(json.dumps(w))
    if not all(math.isclose(a,b,abs_tol=1e-10) for a,b in zip(w,WEIGHTS,strict=True)):
        raise ValueError("New coefficients differ from frozen run.py. Review before updating.")

if __name__=='__main__':
    train()
