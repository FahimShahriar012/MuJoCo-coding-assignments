"""Interactive real-time demonstration of one successful and one failed grasp."""
import time
import numpy as np
import mujoco.viewer
from grasp import MODEL, DATA, reset_cube, contacts, grasp_success

BATCH = 10

def animated_phase(viewer, z, closure, seconds):
    start = DATA.ctrl.copy()
    target = np.array([z, closure, closure], dtype=float)
    steps = round(seconds / MODEL.opt.timestep)
    heights = []
    for k in range(steps):
        alpha = min(1.0, (k + 1) / max(1, steps * .6))
        DATA.ctrl[:] = start + alpha * (target - start)
        mujoco.mj_step(MODEL, DATA)
        heights.append(float(DATA.body("cube").xpos[2]))
        if (k + 1) % BATCH == 0:
            if not viewer.is_running(): break
            viewer.sync()
            time.sleep(MODEL.opt.timestep * BATCH)
    return heights

def show_trial(viewer, x, y, label):
    reset_cube(x, y)
    viewer.sync()
    animated_phase(viewer, .15, 0, .2)   # settle, fingers open
    initial_z = float(DATA.body("cube").xpos[2])
    animated_phase(viewer, -.06, 0, .5)  # descend
    animated_phase(viewer, -.06, .03, .5) # close
    closing_contacts = contacts()
    animated_phase(viewer, .05, .03, .7) # lift
    hold = animated_phase(viewer, .05, .03, .4)
    hold_contacts = contacts()
    success = grasp_success(initial_z, hold)
    print(f"{label}: {'SUCCESS' if success else 'FAIL'}; "
          f"closing contacts L/R={closing_contacts}; hold contacts L/R={hold_contacts}; "
          f"min hold z={min(hold):.3f} m; required={initial_z + .05:.3f} m")
    # Leave the final pose on screen long enough to inspect.
    end = time.monotonic() + 2.5
    while viewer.is_running() and time.monotonic() < end:
        viewer.sync()
        time.sleep(.02)
    return viewer.is_running()

if __name__ == "__main__":
    with mujoco.viewer.launch_passive(MODEL, DATA) as viewer:
        viewer.cam.lookat[:] = [0.0, 0.0, 0.09]
        viewer.cam.distance = .48
        viewer.cam.azimuth = 135
        viewer.cam.elevation = -18
        print("Watch the centered cube lift successfully, then the offset cube miss.")
        if show_trial(viewer, 0.0, 0.0, "Centered trial"):
            show_trial(viewer, .11, 0.0, "Offset trial")
        print("Demo finished. Close the MuJoCo window to exit.")
