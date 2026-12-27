"""Run the fixed-seed 20-trial grasp dataset and produce plots and summaries."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from grasp import run_trial

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

def run():
    RESULTS.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    rows, sample_rows = [], []
    for i in range(20):
        if i < 10:
            x, y = rng.uniform(-.01, .01, 2); group = "near-centre"
        else:
            x = rng.choice([-1, 1]) * rng.uniform(.06, .09)
            y = rng.uniform(-.01, .01); group = "off-centre"
        result = run_trial(float(x), float(y))
        samples = result.pop("samples")
        rows.append({"trial": i + 1, "group": group, **result})
        for step, (phase, height) in enumerate(samples):
            sample_rows.append({"trial": i + 1, "group": group, "phase": phase, "sample": step, "time_s": step * .002, "cube_z": height})
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "grasp_trials.csv", index=False)
    sample_df = pd.DataFrame(sample_rows)
    sample_df.to_csv(RESULTS / "grasp_height_samples.csv", index=False)
    
    # Choose actual success/failure records so both representative traces are visible.
    examples = []
    for status, label in [(True, "success"), (False, "failure")]:
        found = df[df.success == status]
        if len(found): examples.append((int(found.iloc[0].trial), label))
    fig, ax = plt.subplots(figsize=(9, 4.8))
    for trial, label in examples:
        s = sample_df[sample_df.trial == trial]
        ax.plot(s.time_s, s.cube_z, label=f"Trial {trial}: {label}")
    ax.axhline(.075, color="black", linestyle="--", label="success threshold (0.075 m)")
    ax.set(xlabel="Time (s)", ylabel="Cube centre height z (m)", title="Representative grasp height traces")
    ax.grid(alpha=.25); ax.legend(); fig.tight_layout(); fig.savefig(RESULTS / "grasp_height_traces.png", dpi=160); plt.close(fig)

    rates = df.groupby("group").success.mean().reindex(["near-centre", "off-centre"]).fillna(0) * 100
    fig, ax = plt.subplots(figsize=(6, 4.2))
    ax.bar(rates.index, rates.values, color=["#2389a8", "#dd8042"])
    ax.set(ylabel="Success rate (%)", ylim=(0, 112), title="Grasp success by cube placement")
    for i, v in enumerate(rates.values): ax.text(i, v + 2, f"{v:.0f}%", ha="center")
    ax.grid(axis="y", alpha=.25); fig.tight_layout(); fig.savefig(RESULTS / "grasp_success_rate.png", dpi=160); plt.close(fig)

    summary = {"trials": len(df), "overall_successes": int(df.success.sum()), "overall_success_rate_percent": round(float(df.success.mean() * 100), 1), "groups": {g: {"trials": int((df.group == g).sum()), "successes": int(df[df.group == g].success.sum()), "rate_percent": round(float(df[df.group == g].success.mean() * 100), 1)} for g in rates.index}, "mujoco_version": __import__("mujoco").__version__}
    # Small, fixed diagnostic sweep makes distinct failure signatures visible.
    diagnostics = []
    for label, x in [("one_pad_contact_then_drop", .03), ("no_pad_contact", .11)]:
        r = run_trial(x, 0.0)
        diagnostics.append({"case": label, "x": x, "y": 0.0,
                            "closing_left_contact": r["closing_left_contact"],
                            "closing_right_contact": r["closing_right_contact"],
                            "left_contact_at_hold": r["left_contact"],
                            "right_contact_at_hold": r["right_contact"],
                            "min_hold_z": r["min_hold_z"], "success": r["success"]})
    pd.DataFrame(diagnostics).to_csv(RESULTS / "grasp_failure_diagnostics.csv", index=False)
    (RESULTS / "grasp_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__": run()
