"""Run five repetitions of each memory scenario and save auditable results."""
import csv
import json
import math
from pathlib import Path
import mujoco
import memory as mem

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
MODEL = mujoco.MjModel.from_xml_path(str(Path(__file__).with_name("scene.xml")))
DATA = mujoco.MjData(MODEL)
mujoco.mj_forward(MODEL, DATA)

def observe(names):
    return {name: DATA.body(name).xpos.copy().tolist() for name in names}

def move_mug(position):
    body_id = MODEL.body("mug").id
    DATA.mocap_pos[MODEL.body_mocapid[body_id]] = position
    mujoco.mj_forward(MODEL, DATA)

def run():
    RESULTS.mkdir(parents=True, exist_ok=True)
    rows = []
    names = ["mug", "book", "bottle"]
    for trial in range(1, 6):
        # All visible: initialize all three entries.
        mem.memory.clear(); update = mem.update_memory
        update(observe(names), 0.0)
        ok = set(mem.memory) == set(names) and all(mem.memory[n]["visible"] for n in names)
        rows.append(dict(trial=trial, scenario="all_visible", object="all", expected="3 visible records", actual=f"{len(mem.memory)} records", stored_position="", true_position="", visible="all true", last_seen=0.0, position_error_m="", passed=ok))

        # Hide without moving: last position/time remain intact and visibility flips.
        before = mem.memory["mug"].copy()
        update({}, 1.0)
        ok = mem.memory["mug"]["position"] == before["position"] and mem.memory["mug"]["last_seen"] == before["last_seen"] and not mem.memory["mug"]["visible"]
        rows.append(dict(trial=trial, scenario="hidden_unchanged", object="mug", expected=f"{before['position']}; invisible; t=0", actual=f"{mem.memory['mug']['position']}; {mem.memory['mug']['visible']}; t={mem.memory['mug']['last_seen']}", stored_position=json.dumps(mem.memory['mug']['position']), true_position=json.dumps(DATA.body("mug").xpos.tolist()), visible=False, last_seen=mem.memory['mug']['last_seen'], position_error_m=0.0, passed=ok))

        # Move while hidden; ground truth is used only for evaluation below.
        moved = [0.35, 0.0, 0.165]
        move_mug(moved)
        update(observe(["book", "bottle"]), 2.0)
        stored = mem.recall("mug"); truth = DATA.body("mug").xpos.copy().tolist()
        error = math.dist(stored, truth)
        ok = stored == before["position"] and not mem.memory["mug"]["visible"] and mem.memory["mug"]["last_seen"] == 0.0
        rows.append(dict(trial=trial, scenario="moved_while_hidden", object="mug", expected="retain last seen; invisible", actual=f"{stored}; {mem.memory['mug']['visible']}; t={mem.memory['mug']['last_seen']}", stored_position=json.dumps(stored), true_position=json.dumps(truth), visible=False, last_seen=mem.memory['mug']['last_seen'], position_error_m=round(error, 6), passed=ok))

        # Reappearance supplies the new position and timestamp.
        update(observe(names), 3.0)
        entry = mem.memory["mug"]
        ok = entry["visible"] and entry["last_seen"] == 3.0 and math.dist(entry["position"], truth) < 1e-9
        rows.append(dict(trial=trial, scenario="reappears_after_move", object="mug", expected=f"{truth}; visible; t=3", actual=f"{entry['position']}; {entry['visible']}; t={entry['last_seen']}", stored_position=json.dumps(entry["position"]), true_position=json.dumps(truth), visible=entry["visible"], last_seen=entry["last_seen"], position_error_m=round(math.dist(entry["position"], truth), 8), passed=ok))

        path = RESULTS / f"memory_trial_{trial}.json"
        mem.save_memory(path)
        expected = json.loads(path.read_text(encoding="utf-8"))
        mem.memory.clear(); mem.load_memory(path)
        ok = mem.memory == expected and mem.recall("not_seen") is None
        rows.append(dict(trial=trial, scenario="restart_reload", object="all", expected="JSON restored; unknown=None", actual=f"restored {len(mem.memory)} records; unknown={mem.recall('not_seen')}", stored_position="", true_position="", visible="", last_seen="", position_error_m="", passed=ok))

    with (RESULTS / "memory_scenarios.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    mem.save_memory(RESULTS / "memory.json")
    print(f"Task 1: {sum(bool(r['passed']) for r in rows)}/{len(rows)} checks passed")

if __name__ == "__main__": run()
