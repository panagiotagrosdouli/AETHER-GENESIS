"""Headless sanity check for the public XML examples."""
from pathlib import Path
import math
import mujoco

for path in sorted((Path(__file__).parent / "models").glob("*.xml")):
    model = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(model)
    assert model.nq == model.nv == model.nu == 1
    data.qvel[0] = 0.5
    mujoco.mj_forward(model, data)
    mujoco.mj_step(model, data)
    assert math.isfinite(float(data.qvel[0]))
    assert 0 < float(data.qvel[0]) < 0.5, path
    for _ in range(50):
        data.ctrl[0] = 0.5
        mujoco.mj_step(model, data)
    assert math.isfinite(float(data.qvel[0]))
    print(path.name, "PASS", float(data.qvel[0]))
