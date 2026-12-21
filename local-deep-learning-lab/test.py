from train import images, initialize, step, fit
import numpy as np

x,y = images(12, 7)
p = initialize(8)
assert x.shape==(12,25) and y.shape==(12,1)
assert sum(a.size for a in p)==217
assert np.min(np.abs(x @ p[0]+p[1])) > 1e-5
_, _, gradients = step(x,y,p)
errors = []
for param, grad in zip(p, gradients):
    assert param.shape == grad.shape
    for idx in np.ndindex(param.shape):
        initial = param[idx]
        param[idx] = initial + 1e-5
        plus = step(x,y,p)[0]
        param[idx] = initial - 1e-5
        minus = step(x,y,p)[0]
        param[idx] = initial
        errors.append(abs((plus-minus)/2e-5-grad[idx]))
assert max(errors) < 1e-7
print('PASS',len(errors),'parameter derivatives, maximum error',max(errors))
train, valid = images(400,1), images(100,2)
for width in (4,8):
    before = step(*valid,initialize(width))[0]
    loss,epoch,acc,params = fit(train,valid,width)
    assert np.isfinite(loss) and loss < before and acc > 0.5
    assert np.isclose(step(*valid,params)[0], loss)
    print('PASS loss reduction and checkpoint restoration for width',width)
