# MuJoCo Robotics Practical: Object Memory and Grasp Evaluation

Two small reproducible Python/MuJoCo experiments based on the attached practical guide. No robot hardware, GPU, or learned model is used.

## Setup

**Student name:** Fahim Shahriar

Use Python 3.10 or 3.11. From this folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The completed runs in `results/` were generated with Python 3.10 and MuJoCo 3.13.0. The guide's example used MuJoCo 4.2.0; this project records the available installed version rather than claiming that version. The XML and Python APIs used here run in the tested environment.

The `.gitignore` excludes virtual environments and Python cache files so they are not included in a repository hand-in.

## Run

```powershell
cd task1
python -m unittest -v
python experiment.py
cd ..\task2
python -m unittest -v
python experiment.py
```

From the project root, generate annotated screenshots from actual MuJoCo scene/trial states:

```powershell
python create_demo_screenshots.py
```

The images are saved under `results/demo_screenshots/`. They show Task 1 before hiding, after the mug moved unseen, and after it reappears, plus Task 2 at a successful hold and a failed offset trial.

Task 1 saves the final memory JSON and 25 scenario checks. Task 2 runs 20 trials with seed 42, writes every height sample, trial and failure diagnostic CSVs, a JSON summary, and two plots. Run each experiment from its task folder; paths are resolved relative to the files.

### Watch the demos live

Opening `scene.xml` or `gripper.xml` in the MuJoCo viewer only shows a static starting scene. To watch the experiments animate, run these from the project root. Close the first viewer window before starting the second:

```powershell
cd task1
python demo_viewer.py
```

The mug is visible, disappears while hidden, moves to the shelf without updating its remembered position, then reappears. For the grasp sequence:

```powershell
cd ..\task2
python demo_viewer.py
```

The centered cube is grasped and lifted first; the off-centre cube then misses. The terminal prints contact flags and the measured hold threshold for each trial.

## Task 1: visual memory

`memory.py` gets only the visible-object dictionary. Every update first marks known records invisible, then updates the entries that were actually observed. Hidden objects retain their last observed position and timestamp. `experiment.py` uses MuJoCo ground truth only to move objects and calculate an evaluation error; ground truth is never passed to `memory.py`.

Five repetitions each cover: all objects visible; mug hidden and unchanged; mug moved while hidden; mug reappearing at its new position; and save/restart/reload. Results are in `results/memory_scenarios.csv`, with one final JSON state in `results/memory.json` and per-trial restart snapshots. `results/task1_demo.txt` is a short console-style demonstration.

## Task 2: grasp evaluation

The gripper follows one fixed settle, descend, close, lift, and hold sequence. Slide commands are joint displacements from the carriage's 0.15 m home position. The cube is never teleported during a trial. A trial succeeds only when every sample in the final 0.4 s hold stays at least 0.05 m above its initial centre height. Contact flags are measured independently at the end of closing and holding.

The 20 seeded trials produced **10/20 successes (50%)**: **10/10 near-centre** and **0/10 off-centre**. The fixed diagnostic sweep records two distinct observed failure signatures: one-pad-only contact during closing (`x=0.03 m`), followed by loss of contact and no lift, and no pad contact at all (`x=0.11 m`), which leaves the cube on the table. These explain the failure mechanisms without changing the 20-trial dataset. The experiment is deterministic for the recorded software/version and seed; small numerical differences may occur with other MuJoCo versions.

Files: `grasp_trials.csv` has required fields plus group and closing-contact diagnostics; `grasp_height_samples.csv` stores all phase samples; `grasp_failure_diagnostics.csv` captures the two failure modes; `grasp_height_traces.png` compares a real success and failure; `grasp_success_rate.png` compares placement groups; `grasp_summary.json` records rates and version. The run log is `results/task2_demo.txt`. Annotated simulator states are in `results/demo_screenshots/`.

## Results at a glance

| Experiment | Measured result |
| --- | --- |
| Task 1 object memory | 25/25 scenario checks passed across five repetitions of each scenario. |
| Task 2 grasp trials | 10/20 successful (50%); near-centre 10/10, off-centre 0/10. |
| Task 2 failure diagnostics | One-pad contact then drop; no-pad-contact miss. |

### Cube height during representative trials

The blue trace is a successful lift; the orange trace is a failed offset grasp. The dashed line marks the evaluator's 0.075 m threshold.

![Cube centre height for representative success and failure trials](results/grasp_height_traces.png)

### Success rate by placement

![Grasp success rate for near-centre and off-centre cube placement](results/grasp_success_rate.png)

### Simulation demonstrations

Task 1 shows the mug moved while hidden from the observation and then reappearing at its new position. Task 2 screenshots show a successful centred grasp and a failed offset grasp.

| Task 1: moved unseen | Task 1: reappeared |
| --- | --- |
| ![Mug moved while hidden from observation](results/demo_screenshots/task1_hidden_moved.png) | ![Mug reappeared at the shelf](results/demo_screenshots/task1_reappeared.png) |

| Task 2: successful grasp | Task 2: failed grasp |
| --- | --- |
| ![Successful centered cube grasp](results/demo_screenshots/task2_success.png) | ![Failed offset cube grasp](results/demo_screenshots/task2_failure.png) |

### Live run evidence

These screenshots were captured from the Windows live demos. The Task 1 viewer shows the mug after it reappears at the shelf; its console shows the visible, hidden, moved, and reappeared stages. The Task 2 console records the successful centered trial and failed offset trial with measured contacts and hold heights.

![Task 1 live MuJoCo viewer after the mug reappears](results/live_run_evidence/task1_live_viewer.png)

![Task 1 live demo stage log](results/live_run_evidence/task1_live_console.png)

![Task 2 live demo success and failure results](results/live_run_evidence/task2_live_console.png)

## Limitations and interpretation

Task 1 visibility is an experiment-controlled flag, not camera-based perception. The memory has no uncertainty model and can be stale while an object is hidden. Task 2 is a simplified vertical pinch gripper with a single axis of randomized displacement; it does not model full robot arm motion, visual detection, or real hardware. Its threshold is an explicit evaluator rule, while pad contacts help explain outcomes. The recorded zero off-centre success rate follows from the deliberately large horizontal offsets and the narrow gripper reach; it is not a general grasping benchmark.

## AI assistance

AI assistance was used to implement and run the code, tests, experiments, plots, and written analysis. The student should review the code and results and be prepared to explain the observation boundary, success criterion, and limitations.
