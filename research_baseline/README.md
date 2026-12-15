# Analytical transfer benchmark

Requires Python 3.10+ and no third-party packages.

```bash
python research_baseline/benchmark.py --seeds 30 --output results.csv
```

The benchmark uses two scalar response models with one actuator vs an antagonistic actuator pair. It is an analytical surrogate, not MuJoCo, a multi-step robot simulation, or a full reinforcement-learning benchmark. Commands are randomized; the source and target gains differ. Target friction is either invariant or shifted. Four simple baselines use independent ridge fitting, source-prior fitting, source policy reuse, or pooled source/target experience. These are deliberately lightweight proxies for broader learning families. Each seed/budget/condition shares evaluation cases across methods. Output includes success, mean absolute error, simulated limit violations and fit time. Fit time excludes data collection and transport. Source collection is 128 trials; target budgets are 0, 2, 4, 8, 16, 32. Report seed-level paired intervals, not trial-level pseudo-replication. No real-world safety or novelty claims follow from this benchmark.

Future work: stronger adaptive baselines, independent validation, MuJoCo contact tasks, distinct robot kinematics, explicit uncertainty calibration and negative-transfer testing. Do not publish proprietary candidate methods or customer data without IP review.
