"""Two dense layers, a ReLU and a binary output. Run on a CPU."""
import numpy as np


def images(n, seed):
    rng = np.random.default_rng(seed)
    labels = np.arange(n) % 2
    rng.shuffle(labels)
    x = np.zeros((n, 5, 5))
    for image, vertical in zip(x, labels):
        offset = rng.integers(0, 5)
        if vertical:
            image[:, offset] = 1
        else:
            image[offset, :] = 1
    x += rng.normal(0, 0.28, x.shape)
    return x.reshape(n, 25), labels[:, None]


def initialize(width, seed=45):
    rng = np.random.default_rng(seed)
    return [rng.normal(0, np.sqrt(2/25), (25, width)), np.zeros(width),
            rng.normal(0, np.sqrt(1/width), (width, 1)), np.zeros(1)]


def step(x, y, params):
    w, b, v, c = params
    z = x @ w + b
    h = np.maximum(0, z)
    logits = h @ v + c
    loss = np.mean(np.logaddexp(0, logits) - logits*y)
    probability = np.exp(-np.logaddexp(0, -logits))
    g = (probability - y) / len(x)
    d = (g @ v.T) * (z > 0)
    gradients = (x.T @ d, d.sum(axis=0), h.T @ g, g.sum(axis=0))
    accuracy = np.mean((logits >= 0) == y)
    return loss, accuracy, gradients


def fit(train, valid, width, epochs=300):
    params = initialize(width)
    best = float('inf')
    for epoch in range(1, epochs+1):
        _, _, grads = step(*train, params)
        for p, grad in zip(params, grads):
            p -= 0.3 * grad
        loss, acc, _ = step(*valid, params)
        if loss < best:
            best = loss
            checkpoint = [p.copy() for p in params]
            best_epoch, best_accuracy = epoch, acc
    return best, best_epoch, best_accuracy, checkpoint


def experiment():
    train, valid = images(400, 1), images(100, 2)
    candidates = {}
    for width in (4, 8):
        result = fit(train, valid, width)
        candidates[width] = result
        loss, epoch, acc, _ = result
        print(f'Width {width}  epoch {epoch}  validation loss {loss:.5f}  accuracy {acc:.1%}')
    chosen = min(candidates, key=lambda w: (candidates[w][0], w))
    params = candidates[chosen][-1]
    test = images(200, 3)
    loss, acc, _ = step(*test, params)
    print(f'Width {chosen}  test loss {loss:.5f}  accuracy {acc:.1%}  constant baseline 50%')
    return params


if __name__ == '__main__':
    experiment()
