# GENESIS Sim v0.2 — public examples

Two minimal one-degree-of-freedom MuJoCo models: a prismatic carriage and a revolute arm. They have no contact tasks, no physical hardware or safety certification. These examples are public infrastructure, not a disclosure of the candidate transfer algorithm.

Run locally in Python 3.11 or 3.12:

```bash
python -m pip install -r sim/requirements.txt
python sim/smoke.py
```

The smoke check is provided for validation; MuJoCo could not be installed in the original authoring environment. No claim is made that the check has passed until execution is independently verified. The older analytical baseline remains in research_baseline/.
