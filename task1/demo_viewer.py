"""Interactive visual-memory demo: visible, hidden, moved, then reappearing mug."""
from pathlib import Path
import time
import mujoco
import mujoco.viewer

MODEL = mujoco.MjModel.from_xml_path(str(Path(__file__).with_name("scene.xml")))
DATA = mujoco.MjData(MODEL)
mujoco.mj_forward(MODEL, DATA)
MUG_BODY = MODEL.body("mug").id
MUG_MOCAP = MODEL.body_mocapid[MUG_BODY]
MUG_GEOM = next(g for g in range(MODEL.ngeom) if int(MODEL.geom_bodyid[g]) == MUG_BODY)
INITIAL = [-0.2, 0.0, 0.045]
MOVED = [0.35, 0.0, 0.165]

def show_for(viewer, seconds):
    deadline = time.monotonic() + seconds
    while viewer.is_running() and time.monotonic() < deadline:
        viewer.sync()
        time.sleep(0.02)

if __name__ == "__main__":
    DATA.mocap_pos[MUG_MOCAP] = INITIAL
    MODEL.geom_rgba[MUG_GEOM, 3] = 1.0
    mujoco.mj_forward(MODEL, DATA)
    with mujoco.viewer.launch_passive(MODEL, DATA) as viewer:
        viewer.cam.lookat[:] = [0.05, 0.0, 0.06]
        viewer.cam.distance = 1.1
        viewer.cam.azimuth = 135
        viewer.cam.elevation = -28
        print("All objects visible; memory observes the mug at its table position.")
        show_for(viewer, 3)
        if not viewer.is_running(): raise SystemExit

        MODEL.geom_rgba[MUG_GEOM, 3] = 0.0
        viewer.sync()
        print("Mug hidden: memory keeps the last observed position.")
        show_for(viewer, 3)
        if not viewer.is_running(): raise SystemExit

        DATA.mocap_pos[MUG_MOCAP] = MOVED
        mujoco.mj_forward(MODEL, DATA)
        viewer.sync()
        print("Mug moved to the shelf while hidden; memory still has the old position.")
        show_for(viewer, 3)
        if not viewer.is_running(): raise SystemExit

        MODEL.geom_rgba[MUG_GEOM, 3] = 1.0
        viewer.sync()
        print("Mug reappeared at the shelf; the next observation updates memory.")
        while viewer.is_running():
            viewer.sync()
            time.sleep(0.02)
