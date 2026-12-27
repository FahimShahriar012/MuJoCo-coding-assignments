"""Render and annotate actual MuJoCo states used by the demonstrations."""
from pathlib import Path
import sys

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results" / "demo_screenshots"
OUT.mkdir(parents=True, exist_ok=True)

def camera(lookat, distance, azimuth=135, elevation=-22):
    cam = mujoco.MjvCamera()
    mujoco.mjv_defaultCamera(cam)
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    cam.lookat[:] = lookat
    cam.distance = distance
    cam.azimuth = azimuth
    cam.elevation = elevation
    return cam

def render(model, data, cam, caption, details):
    model.vis.global_.offwidth = 1000
    model.vis.global_.offheight = 700
    renderer = mujoco.Renderer(model, width=1000, height=700)
    renderer.update_scene(data, camera=cam)
    pixels = renderer.render()
    renderer.close()
    image = Image.fromarray(pixels).convert("RGB")
    draw = ImageDraw.Draw(image, "RGBA")
    draw.rectangle((0, 0, 1000, 122), fill=(12, 20, 33, 224))
    try:
        titlefont = ImageFont.truetype("arial.ttf", 30)
        bodyfont = ImageFont.truetype("arial.ttf", 19)
    except OSError:
        titlefont = ImageFont.load_default(); bodyfont = ImageFont.load_default()
    draw.text((24, 15), caption, font=titlefont, fill="white")
    for n, line in enumerate(details):
        draw.text((26, 61 + n * 23), line, font=bodyfont, fill=(212, 232, 248, 255))
    return image

def task1():
    xml = ROOT / "task1" / "scene.xml"
    model = mujoco.MjModel.from_xml_path(str(xml))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    cam = camera([0.02, 0.02, 0.05], 1.15, 135, -32)

    visible = render(model, data, cam, "TASK 1 | Objects visible", [
        "t = 0.0 s | observation contains mug, book and bottle",
        "Memory stores the observed mug position and timestamp."])
    visible.save(OUT / "task1_all_visible.png")

    # Relocate the simulated mocap object but suppress only its rendered geom,
    # representing the experiment's controlled hidden-observation flag.
    body_id = model.body("mug").id
    mocap_id = model.body_mocapid[body_id]
    data.mocap_pos[mocap_id] = [0.35, 0.0, 0.165]
    # The mug is the first geom attached to body mug; identify it by body id.
    mug_geom = -1
    for gid in range(model.ngeom):
        if int(model.geom_bodyid[gid]) == body_id:
            mug_geom = gid
            break
    if mug_geom < 0:
        raise RuntimeError("mug geom not found")
    model.geom_rgba[mug_geom, 3] = 0.0
    mujoco.mj_forward(model, data)
    hidden = render(model, data, cam, "TASK 1 | Mug moved while hidden", [
        "t = 1.0 s | mug is absent from the observation",
        "Memory still recalls [-0.20, 0.00, 0.045] m; true moved pose is not provided to memory."])
    hidden.save(OUT / "task1_hidden_moved.png")
    model.geom_rgba[mug_geom, 3] = 1.0
    mujoco.mj_forward(model, data)
    reappeared = render(model, data, cam, "TASK 1 | Mug reappears", [
        "t = 3.0 s | mug is visible at its new shelf position",
        "Memory now updates position and last_seen from this observation."])
    reappeared.save(OUT / "task1_reappeared.png")

def task2():
    sys.path.insert(0, str(ROOT / "task2"))
    from grasp import run_trial, MODEL, DATA
    cam = camera([0.0, 0.0, 0.10], 0.52, 135, -18)
    for x, name, title, details in [
        (0.0, "success", "TASK 2 | Successful grasp", []),
        (0.11, "failure", "TASK 2 | Failed grasp", []),
    ]:
        row = run_trial(x, 0.0)
        if name == "success":
            details = ["Centered cube | both pads contact during hold",
                       f"Minimum hold z = {row['min_hold_z']:.3f} m; threshold = {row['initial_z'] + .05:.3f} m."]
        else:
            details = ["Offset cube | no pad contact at hold; cube stays on table",
                       f"Minimum hold z = {row['min_hold_z']:.3f} m; threshold = {row['initial_z'] + .05:.3f} m."]
        image = render(MODEL, DATA, cam, title, details)
        image.save(OUT / f"task2_{name}.png")

if __name__ == "__main__":
    task1(); task2()
    print(f"Annotated MuJoCo screenshots saved to {OUT}")
