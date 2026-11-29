# Kaggle cells — full pipeline run

Open https://www.kaggle.com/code → **New Notebook**. In the right sidebar:

1. **Accelerator → GPU T4 x2** (or P100 — either works; we use only one GPU).
2. **Internet → On** (this is OFF by default on Kaggle; you need it to clone
   the repo and the two datasets).
3. **Persistence → Variables and Files** (keeps outputs if you reopen later).
4. **Environment → Pin to original environment** (avoids surprise upgrades).

Then paste each block below as its own cell and run top-to-bottom.

Total wall-clock: ~75–120 min on a T4 (Cell 4 dominates; early stopping may
cut it shorter). Kaggle gives you 12 hours of GPU time per week and up to
9 hours per single run, so the whole pipeline fits comfortably in one session.
The tab can sit idle for the full 9 hours without timing out, unlike Colab.

---

## Cell 1 — Sanity check GPU + clone the repo

```python
# Confirm we got a GPU. If this prints 'False', go to the right sidebar,
# switch Accelerator to "GPU T4 x2" (or P100), Save, and re-run this cell.
import torch, subprocess, os
print("CUDA available:", torch.cuda.is_available())
print("Device       :", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU only")
print()

# Kaggle's writable working directory is /kaggle/working — everything we
# produce has to live there (the Output panel on the right shows this folder).
%cd /kaggle/working
!rm -rf "Research-Paper"
!git clone --depth 1 https://github.com/am-vaibhav/Research-Paper.git
%cd Research-Paper
!git log --oneline -3
```

## Cell 2 — Install dependencies

```python
# Pin matches requirements.txt; takes ~2-3 min on Kaggle.
!pip install -q -r requirements.txt
print("\nDone.")
```

## Cell 3 — Get both datasets (PlantVillage + PlantDoc)

```python
# PlantVillage (~1 GB, ~2 min — primary training/eval dataset)
!git clone --depth 1 https://github.com/spMohanty/PlantVillage-Dataset.git data/PlantVillage-Dataset

# PlantDoc (~60 MB, ~30 s — for cross-domain eval, Section 4.5)
!git clone --depth 1 https://github.com/pratikkayal/PlantDoc-Dataset.git data/PlantDoc-Dataset

# Quick sanity check
import os
pv_root = "data/PlantVillage-Dataset/raw/color"
pd_root = "data/PlantDoc-Dataset/train"
print(f"PlantVillage classes: {len(os.listdir(pv_root))}  (expect 38)")
print(f"PlantDoc classes    : {len(os.listdir(pd_root))}  (expect 27)")
```

> **Tip:** Kaggle also hosts PlantVillage as a public dataset, which you can
> attach via **Add Data** in the right sidebar to skip the 1 GB clone. If you
> do that, symlink it into the expected path before Cell 4:
> `!ln -s /kaggle/input/plantvillage-dataset/color data/PlantVillage-Dataset/raw/color`

## Cell 4 — Run the full pipeline (training + 5 ablations + cross-domain + ONNX export)

```python
# This is the long one. Expect ~70-110 min on a T4 (early-stopping may shorten it).
# Writes:
#   models/best_protonet.pt
#   models/<5 ablation checkpoints>
#   models/crop_disease_model.{pt,onnx}
#   results/pipeline_results.json  (ALL the thesis numbers)
#
# PYTHONUNBUFFERED=1 + -u force line-buffered output so every epoch streams
# into Kaggle's output pane live — DO NOT pipe this through `tail`, that hides
# everything until the whole run finishes.
#
# If the cell dies mid-run (rare on Kaggle — session is good for 9 h), just
# re-run — the script re-uses the trained checkpoint and skips what's already
# done.
!PYTHONUNBUFFERED=1 python3 -u scripts/run_pipeline.py
```

## Cell 5 — Rebuild the mobile prototypes from the real model

```python
# 38-class prototypes.json from the 50-epoch checkpoint, 5 supports/class.
!python3 scripts/build_prototypes.py
!ls -lh mobile/prototypes.json
```

## Cell 6 — Regenerate the three documents (thesis / report / PPT) with real numbers

```python
# Patches create_thesis.py / create_progress_report.py / create_ppt.py
# with the real numbers from results/pipeline_results.json, then re-renders.
!python3 scripts/update_documents.py
!ls -lh doc/*.docx doc/*.pptx
```

## Cell 7 — Bundle everything we need to push back to the repo

```python
import os, zipfile, datetime, shutil, glob

# Kaggle's Output panel only shows files under /kaggle/working, so write the
# bundle there explicitly.
bundle_name = f"/kaggle/working/kaggle_results_{datetime.datetime.now():%Y%m%d_%H%M}.zip"

# Files to include — everything the laptop needs to commit
include = [
    "results/pipeline_results.json",
    "models/best_protonet.pt",
    "models/crop_disease_model.onnx",
    "models/crop_disease_model.pt",
    "mobile/prototypes.json",
    "mobile/model/crop_disease_model.onnx",
    "doc/Research_Paper_Crop_Disease_FewShot.docx",
    "doc/Sem3_Progress_Report_Vaibhav_Kumar.docx",
    "doc/Sem3_Progress_Report_Vaibhav_Kumar.pptx",
]

# Ablation checkpoints (names come from the pipeline script)
for p in glob.glob("models/ablation_*.pt"):
    include.append(p)

# Copy the trained ONNX into the mobile folder too so the PWA bundle gets the real model
os.makedirs("mobile/model", exist_ok=True)
shutil.copy("models/crop_disease_model.onnx", "mobile/model/crop_disease_model.onnx")

with zipfile.ZipFile(bundle_name, "w", zipfile.ZIP_DEFLATED) as z:
    for p in include:
        if os.path.isfile(p):
            z.write(p)
            print(f"  + {p}  ({os.path.getsize(p)/1024:.1f} KB)")
        else:
            print(f"  ! MISSING: {p}")

print(f"\nBundle: {bundle_name}  ({os.path.getsize(bundle_name)/1024/1024:.1f} MB)")
```

## Cell 8 — Grab the download link

```python
# Kaggle has no files.download() — the bundle is already in /kaggle/working,
# so it appears in the right-hand Output panel automatically. This cell just
# prints a clickable link to speed up finding it.
from IPython.display import FileLink
import glob
latest = sorted(glob.glob("/kaggle/working/kaggle_results_*.zip"))[-1]
print(f"Bundle: {latest}")
FileLink(latest)
```

> If the link doesn't render as clickable, open the **Output** tab on the
> right sidebar, find the .zip, and hit the download arrow next to it.
> Alternatively, **File → Save Version → Save & Run All (Commit)** will
> snapshot the whole `/kaggle/working/` directory as a versioned output
> you can download from the notebook's "Output" page afterwards.

---

## Back on your laptop — one-time step to land the results

```bash
cd "/home/vaibhav/DEV/Research Paper"

# Unzip the bundle on top of the repo (overwrites smoke-test artifacts).
unzip -o ~/Downloads/kaggle_results_*.zip

git status                 # eyeball what changed
git add results/ models/ mobile/ doc/
git commit -m "Full-training results from Kaggle T4 run (50 epochs, 5 ablations, PlantDoc cross-domain)"
git push
```

---

## If something breaks mid-run

| Symptom | Cause | Fix |
|---|---|---|
| Cell 1 says CUDA=False | No GPU accelerator picked | Sidebar → Accelerator → GPU T4 x2 → Save, re-run |
| Cell 1/3 clone fails with "Could not resolve host" | Internet is OFF | Sidebar → Internet → On (needs phone-verified Kaggle account) |
| Cell 3 clone hangs | Network blip | Re-run the cell |
| Cell 4 dies mid-epoch | Rare preemption | Re-run Cell 4 — it resumes from the last checkpoint |
| Cell 4 OOM error | Someone else on the shared GPU (rare on Kaggle) | Restart kernel from the top |
| `results/pipeline_results.json` still has `"epochs_completed": 3` | Script re-used the smoke-test checkpoint | `!rm models/best_protonet.pt` and re-run Cell 4 |
| Nothing in Output panel after Cell 7 | Bundle written outside `/kaggle/working/` | Re-run Cell 7 — the path in it already points there |

Kaggle holds `/kaggle/working/` for the life of the session (up to 9 h
active, 20 min idle grace). Click **Save Version → Quick Save** at any
point to snapshot all outputs — safer than relying on live state.
