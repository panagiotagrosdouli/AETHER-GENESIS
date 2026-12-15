"""CPU-only analytical control benchmark; not a robot simulator."""
import argparse
import csv
import random
import statistics
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Plant:
    gain: float
    friction: float
    dual: bool = False

    def step(self, u, noise):
        # Single actuator vs antagonistic pair, with different force scaling.
        action = (max(u, 0), max(-u, 0)) if self.dual else (u,)
        effort = action[0] - action[1] if self.dual else action[0]
        return self.gain * effort - self.friction * (1 if effort > 0 else -1) + noise


def fit(rows, prior=(1.0, 0.1), weight=0.1):
    # Ridge least squares, features [u, -sign(u)].
    a = d = weight
    b = 0.0
    e, f = (weight * v for v in prior)
    for u, y in rows:
        s = -1 if u > 0 else 1
        a += u*u; b += u*s; d += s*s; e += u*y; f += s*y
    det = a*d - b*b
    return ((d*e-b*f)/det, (a*f-b*e)/det)


def collect(plant, rng, n):
    rows = []
    for _ in range(n):
        u = rng.choice((-1, 1))*rng.uniform(0.35, 1.0)
        rows.append((u, plant.step(u, rng.gauss(0, 0.025))))
    return rows


def evaluate(plant, model, cases):
    gain, friction = model
    errors, unsafe = [], []
    for goal, noise in cases:
        raw = (abs(goal)+friction)/max(gain, 0.05)
        u = min(1.0, max(0.35, raw)) * (1 if goal > 0 else -1)
        y = plant.step(u, noise)
        errors.append(abs(y-goal))
        unsafe.append(abs(y)>1.0)  # illustrative simulated limit only
    return dict(success=sum(e<0.08 for e in errors)/len(errors),
                mae=statistics.mean(errors), violations=sum(unsafe)/len(unsafe))


def run(seed, budget, shift, extra=None):
    rng = random.Random(seed)
    a, b = Plant(1.2, 0.18), Plant(1.45, shift, True)
    src = collect(a, rng, 128)
    tgt = collect(b, rng, budget)
    cases = [(rng.choice((-1, 1))*rng.uniform(0.38, 0.72), rng.gauss(0, 0.025)) for _ in range(256)]
    source = fit(src)
    methods = {
        'independent': lambda: fit(tgt),
        'warm_start': lambda: fit(tgt, source, 8.0),
        'shared_policy': lambda: source,
        'experience_replay': lambda: fit(src[:min(16, len(src))]+tgt),
    }
    if extra:
        methods.update(extra(src, tgt, source))
    out = []
    for name, train in methods.items():
        start = time.perf_counter()
        model = train()
        elapsed = time.perf_counter()-start
        out.append(dict(seed=seed, budget=budget, friction=shift, method=name,
                        fit_ms=1000*elapsed, **evaluate(b, model, cases)))
    return out


def main(extra=None):
    p = argparse.ArgumentParser()
    p.add_argument('--seeds', type=int, default=30)
    p.add_argument('--output', type=Path, default=Path('results.csv'))
    args = p.parse_args()
    if args.seeds < 1:
        p.error('seeds must be positive')
    rows = [r for seed in range(args.seeds) for budget in (0, 2, 4, 8, 16, 32)
            for shift in (0.18, 0.30) for r in run(seed, budget, shift, extra)]
    with args.output.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    print(f'Wrote {len(rows)} seed-level records to {args.output}')


if __name__ == '__main__':
    main()
