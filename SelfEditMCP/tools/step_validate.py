"""Evaluate the frozen four-item input-direction prediction. No fitting on validation."""
from step_signal import observations, vectors, D, np, pairs, json

def selected(name):
    items={x['good'][0]:x for x in observations(name)}
    expected=[r['index'] for r in pairs() if r['split']==name][:4]
    return [items[i] for i in expected]

def verdict():
    dev=selected('fit')
    val=selected('validation')
    assert set(x["good"][0] for x in dev).isdisjoint(x["good"][0] for x in val)
    train=vectors(dev,27,0)
    direction=(train[:,0]-train[:,1]).mean((0,1))
    direction/=np.linalg.norm(direction)
    x=vectors(val,27,0)
    scores=x@direction
    gap=scores[:,0].mean(1)-scores[:,1].mean(1)
    noise=np.abs(scores[:,:,0]-scores[:,:,1]).max(1)
    return dict(dev=[x['good'][0] for x in dev],validation=[x['good'][0] for x in val],
                gap=gap.tolist(),repeat_range=noise.tolist(),positive=int(sum(gap>noise)),
                reverse=int(sum(gap< -noise)),advance=bool(sum(gap>noise)>=3),
                scope='Input separability only. No causal evidence or promotion.')
if __name__=='__main__':
    data=json.dumps(verdict(),indent=2,allow_nan=False)
    (D/'validation4.json').write_text(data)
    print(data)
