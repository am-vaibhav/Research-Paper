# AI-Powered Early Detection of Crop Diseases from Smartphone Images Using Few-Shot Learning

M.Tech thesis project — Executive M.Tech in AI & Data Science Engineering, **IIT Patna**.
**Student:** Vaibhav Kumar (25S08RES122) **Supervisor:** Mr. Pawan Kumar Rai

A lightweight few-shot classifier that recognises novel crop diseases from only 5–10 example images. **Prototypical Networks** over a **MobileNetV3-Small** backbone with a learned 128-dim projection head. Target deployment is smartphones (4.5 MB ONNX model, ~5.5 ms CPU inference).

## Repository layout

```
Research Paper/
├── scripts/                 Pipeline, document generators, figure-maker
│   ├── run_pipeline.py      End-to-end: train, 5 ablations, cross-domain, ONNX
│   ├── update_documents.py  Patch generators from pipeline_results.json + rebuild docs
│   ├── create_thesis.py     Generates doc/Research_Paper_Crop_Disease_FewShot.docx
│   ├── create_progress_report.py
│   ├── create_ppt.py
│   └── make_arch_figs.py    Generates figures 3.1 / 3.2 (block diagrams)
├── notebooks/               Jupyter notebook (data exploration + figure generation)
├── doc/                     Thesis, progress report, PPT, annexures, speaker notes
├── models/                  Trained checkpoints (best_protonet.pt, ONNX, TorchScript)
├── results/                 pipeline_results.json, meta_splits.pt
├── figures/                 Architecture, episodic-training, GradCAM, t-SNE, curves...
├── mobile/                  CropSpot — browser-based few-shot scanner (PWA)
│   ├── index.html · app.js · style.css · manifest.json · sw.js
│   └── model/crop_disease_model.onnx  (bundled for offline use)
└── data/                    (PlantVillage + PlantDoc live here — not in git)
```

## Quick start (GPU, e.g. Google Colab T4)

```bash
# 1. Clone and install
git clone https://github.com/am-vaibhav/Research-Paper.git
cd Research-Paper
pip install -r requirements.txt

# 2. Get PlantVillage (main training/eval dataset)
git clone --depth 1 https://github.com/spMohanty/PlantVillage-Dataset.git data/PlantVillage-Dataset

# 3. (Optional) Get PlantDoc for the cross-domain evaluation in Section 4.5
git clone https://github.com/pratikkayal/PlantDoc-Dataset.git data/PlantDoc-Dataset

# 4. Run the full pipeline (~30-45 min on T4)
python3 scripts/run_pipeline.py

# 5. Regenerate thesis + progress report + PPT with the new numbers
python3 scripts/update_documents.py
```

`run_pipeline.py` writes:
- `models/best_protonet.pt` + 5 ablation checkpoints
- `models/crop_disease_model.{pt,onnx}` (deployment exports)
- `results/pipeline_results.json` (all numbers)

`update_documents.py` reads that JSON and patches the generator scripts, then rebuilds the three documents in `doc/` with the real numbers (and embedded figures from `figures/`).

## Method

- **Backbone:** MobileNetV3-Small (ImageNet-pretrained, 2.5M params, 576-dim features)
- **Projection:** Linear 576→256 · BN · ReLU · Linear 256→128
- **Classifier:** Nearest-prototype in the learned embedding space, Euclidean distance
- **Training:** Episodic, 5-way 5-shot, 100 episodes/epoch, differentiated LRs (1e-4 backbone / 1e-3 projection), cosine annealing, early stopping (patience 15), gradient clipping (max-norm 5)
- **Augmentation:** RandomResizedCrop · HFlip · VFlip · ColorJitter · Rotate · RandomErasing · **CutMix** on the query set
- **Splits:** 24 base / 7 validation / 7 novel classes from the 38 PlantVillage categories (class-disjoint — novel classes are never seen during training)

## Evaluation

- **Protocol:** 600 episodes, N=5 way, K ∈ {1, 5, 10} shot, mean ± 95% CI
- **In-domain:** PlantVillage novel classes (held-out during training)
- **Cross-domain:** PlantDoc field-captured images (zero-fine-tune transfer; Section 4.5)
- **Baselines:** Fine-tuning MobileNetV3; literature-reported Matching Net / MAML / Relation Net / ProtoNet-Conv4 for context
- **Ablations:** (1) no projection, (2) cosine distance, (3) no ImageNet pretraining, (4) no augmentation, (5) no CutMix

## Deployment

The trained model is exported to both **ONNX** (4.5 MB) and **TorchScript** (4.8 MB); CPU benchmarks live in Table 5.2 of the thesis.

## Mobile prototype (PWA)

`mobile/` is a browser-based Progressive Web App that runs the exported
ONNX model entirely on-device via **ONNX Runtime Web**. Two modes in
a single tab-switch:

- **Quick scan** (default, farmer-facing): the app loads
  `mobile/prototypes.json` — a tiny file (≈90 KB) of precomputed 128-dim
  prototypes for every disease in the shipped catalog — and classifies a
  single query photo in one step. Zero setup, works offline.
- **Custom classes** (expert-facing): user creates classes at runtime,
  uploads 3+ support photos per class; the app embeds them, builds a
  prototype per class, then classifies query photos. This is the flow an
  agronomist uses to add a new or rare disease.

Both modes share the same ONNX model, preprocessing, and nearest-prototype
classifier. The app is installable to the phone home screen.

**Regenerate prototypes after retraining:**
```bash
python3 scripts/build_prototypes.py          # all 38 classes, K=5 supports each
# optional:
#   --model models/best_protonet.pt   (use a different checkpoint)
#   --k 10                            (more supports -> tighter prototype)
#   --classes "Apple___Black_rot,Corn_(maize)___Common_rust_,..."  (subset)
```

**Try it locally:**
```bash
python3 -m http.server 8080 --directory mobile
# then open http://localhost:8080/ in Chrome/Safari
# from a phone on the same Wi-Fi: http://<your-LAN-IP>:8080/
```

**Deploy via GitHub Pages:** push this branch, then in the repo's
*Settings → Pages* choose *Deploy from a branch → `main` → `/` (root)*.
The app will be live at `https://am-vaibhav.github.io/Research-Paper/mobile/`.

## Documents

- `doc/Research_Paper_Crop_Disease_FewShot.docx` — Full thesis (~7 chapters)
- `doc/Sem3_Progress_Report_Vaibhav_Kumar.docx` — Sem 3 progress report
- `doc/Sem3_Progress_Report_Vaibhav_Kumar.pptx` — Progress presentation
- `doc/Speaker_Notes_Detailed.md` — Defence-ready concept walkthrough
- `doc/Sem4_Pending_Work.md` — Sem 4 task list
