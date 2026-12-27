"""Last-seen object memory. Only observations passed by the caller are used."""
import json
from pathlib import Path

memory = {}

def update_memory(observations, time_s):
    """Mark known objects absent, then update entries for current observations."""
    for entry in memory.values():
        entry["visible"] = False
    for name, position in observations.items():
        memory[name] = {"position": list(position), "visible": True, "last_seen": float(time_s)}

def recall(name):
    """Return a copy of the last observed position, or None if unknown."""
    entry = memory.get(name)
    return list(entry["position"]) if entry is not None else None

def save_memory(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(memory, indent=2), encoding="utf-8")

def load_memory(path):
    global memory
    memory = json.loads(Path(path).read_text(encoding="utf-8"))
