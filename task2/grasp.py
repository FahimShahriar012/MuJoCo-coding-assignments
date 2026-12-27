"""Repeatable vertical grasp, hold-based evaluator and contact diagnostics."""
import mujoco
import numpy as np
from pathlib import Path

MODEL = mujoco.MjModel.from_xml_path(str(Path(__file__).with_name("gripper.xml")))
DATA = mujoco.MjData(MODEL)
CUBE_ID = MODEL.geom("cube_geom").id
LEFT_ID = MODEL.geom("left_pad").id
RIGHT_ID = MODEL.geom("right_pad").id

def reset_cube(x, y):
    mujoco.mj_resetData(MODEL, DATA)
    j = MODEL.joint("cube_free").qposadr[0]
    DATA.qpos[j:j+3] = [x, y, .025]
    mujoco.mj_forward(MODEL, DATA)

def phase(z, closure, seconds):
    start = DATA.ctrl.copy()
    target = np.array([z, closure, closure], dtype=float)
    steps = round(seconds / MODEL.opt.timestep)
    heights = []
    for k in range(steps):
        alpha = min(1.0, (k + 1) / max(1, steps * .6))
        DATA.ctrl[:] = start + alpha * (target - start)
        mujoco.mj_step(MODEL, DATA)
        heights.append(float(DATA.body("cube").xpos[2]))
    return heights

def contacts():
    left = right = False
    for i in range(DATA.ncon):
        c = DATA.contact[i]
        pair = {int(c.geom1), int(c.geom2)}
        left |= pair == {CUBE_ID, LEFT_ID}
        right |= pair == {CUBE_ID, RIGHT_ID}
    return bool(left), bool(right)

def grasp_success(initial_z, hold_heights):
    """Success requires every hold sample to clear initial height by 5 cm."""
    return bool(hold_heights) and min(hold_heights) >= float(initial_z) + 0.05

def run_trial(x, y):
    reset_cube(x, y)
    samples = []
    def run_phase(name, z, closure, seconds):
        vals = phase(z, closure, seconds)
        samples.extend((name, h) for h in vals)
        return vals
    run_phase("settle", .15, 0, .2)
    initial_z = float(DATA.body("cube").xpos[2])
    # The slide actuator target is joint displacement from carriage's .15 m
    # home pose, so -.06 places the pads near z=.05 m and .05 lifts to z=.20 m.
    run_phase("descend", -.06, 0, .5)
    run_phase("close", -.06, .03, .5)
    closing_left, closing_right = contacts()
    run_phase("lift", .05, .03, .7)
    hold = run_phase("hold", .05, .03, .4)
    left, right = contacts()
    final_z = float(DATA.body("cube").xpos[2])
    return {"x": float(x), "y": float(y), "initial_z": initial_z, "final_z": final_z,
            "min_hold_z": min(hold) if hold else float("nan"),
            "left_contact": left, "right_contact": right,
            "closing_left_contact": closing_left, "closing_right_contact": closing_right,
            "success": grasp_success(initial_z, hold), "samples": samples}
