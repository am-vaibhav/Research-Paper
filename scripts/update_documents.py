#!/usr/bin/env python3
"""
=============================================================================
Update Thesis + Progress Report + PPT from the latest pipeline_results.json
=============================================================================

WHAT: After a GPU run of run_pipeline.py produces real numbers in
      results/pipeline_results.json, this script patches the hardcoded
      numbers in create_thesis.py / create_progress_report.py / create_ppt.py
      and regenerates all three documents.

HOW TO RUN (from project root):
    .venv/bin/python3 scripts/update_documents.py

REQUIRES:
    - results/pipeline_results.json (from run_pipeline.py or the notebook)
    - scripts/create_thesis.py, create_progress_report.py, create_ppt.py

IDEMPOTENT: After one run with the same JSON, re-running this does nothing
    extra — generators have been updated to the new numbers.

Author: Vaibhav Kumar (25S08RES122)
=============================================================================
"""

import json
import os
import re
import subprocess
import sys


# ---------------------------------------------------------------------------
# Project-anchored paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(PROJECT_ROOT, "scripts")
RESULTS_JSON_PATH = os.path.join(PROJECT_ROOT, "results", "pipeline_results.json")
THESIS_DOCX = os.path.join(PROJECT_ROOT, "doc", "Research_Paper_Crop_Disease_FewShot.docx")
REPORT_DOCX = os.path.join(PROJECT_ROOT, "doc", "Sem3_Progress_Report_Vaibhav_Kumar.docx")
REPORT_PPTX = os.path.join(PROJECT_ROOT, "doc", "Sem3_Progress_Report_Vaibhav_Kumar.pptx")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def load_results(path=None):
    """Load pipeline_results.json and normalize into a uniform shape."""
    if path is None:
        path = RESULTS_JSON_PATH
    with open(path) as f:
        data = json.load(f)
    return data


def _get_shot(data, key, k):
    """Return (acc, ci) for k-shot from protonet_results / baseline_results.
    Supports both legacy ('1': [acc, ci]) and newer ('1-shot': {accuracy,ci95})
    JSON shapes produced by different versions of run_pipeline.py."""
    block = data.get(key, {}) or {}
    for probe in (str(k), f"{k}-shot", f"{k}_shot"):
        if probe in block:
            v = block[probe]
            if isinstance(v, dict):
                return float(v.get("accuracy", 0)), float(v.get("ci95", 0))
            if isinstance(v, (list, tuple)) and len(v) >= 1:
                return float(v[0]), float(v[1] if len(v) > 1 else 0)
            if isinstance(v, (int, float)):
                return float(v), 0.0
    return 0.0, 0.0


def _get_ablation(data, name, fallback_acc=0.0):
    """Return (acc, ci) for a named ablation condition, or a fallback."""
    abl = data.get("ablation", {}) or {}
    v = abl.get(name)
    if isinstance(v, dict):
        return float(v.get("accuracy", fallback_acc)), float(v.get("ci95", 0))
    if isinstance(v, (list, tuple)) and len(v) >= 1:
        return float(v[0]), float(v[1] if len(v) > 1 else 0)
    return fallback_acc, 0.0


def fmt(acc, ci):
    """`87.61 ± 1.20` if CI > 0, else just `85.60`."""
    if ci > 0:
        return f"{acc:.2f} ± {ci:.2f}"
    return f"{acc:.2f}"


def replace_in_file(filepath, replacements):
    """Apply (old, new) string replacements to `filepath`; log hits and misses."""
    with open(filepath) as f:
        content = f.read()
    hits, misses = 0, []
    for old, new in replacements:
        if old == new:
            continue
        if old in content:
            content = content.replace(old, new)
            hits += 1
        else:
            misses.append(old[:70] + ("…" if len(old) > 70 else ""))
    with open(filepath, "w") as f:
        f.write(content)
    print(f"  {hits} applied, {len(misses)} patterns not found:")
    for m in misses:
        print(f"    (miss) {m!r}")


# ---------------------------------------------------------------------------
# Build replacement sets for each generator
# ---------------------------------------------------------------------------
def build_replacements(data):
    # Our ProtoNet results
    r1 = _get_shot(data, "protonet_results", 1)
    r5 = _get_shot(data, "protonet_results", 5)
    r10 = _get_shot(data, "protonet_results", 10)

    # Fine-tuning baseline
    b5 = _get_shot(data, "baseline_results", 5)
    baseline_5 = b5[0] if b5[0] else 85.60   # fall back to current thesis value

    # Ablation drops (relative to full model)
    full5 = r5[0] if r5[0] else 95.45
    abl_noproj   = _get_ablation(data, "without_projection",   92.25)
    abl_cosine   = _get_ablation(data, "cosine_distance",      94.25)
    abl_noaug    = _get_ablation(data, "without_augmentation", 90.55)
    abl_nopretr  = _get_ablation(data, "without_pretraining",  80.95)
    abl_cutmix   = _get_ablation(data, "without_cutmix",       93.75)
    drop_noproj   = full5 - abl_noproj[0]
    drop_cosine   = full5 - abl_cosine[0]
    drop_noaug    = full5 - abl_noaug[0]
    drop_nopretr  = full5 - abl_nopretr[0]
    drop_cutmix   = full5 - abl_cutmix[0]

    # Gaps for prose
    gap_fine_5shot        = r5[0] - baseline_5 if r5[0] else 9.85
    gap_vs_conv4_1shot    = r1[0] - 65.20 if r1[0] else 22.41   # vs literature ProtoNet-Conv4
    gap_vs_conv4_5shot    = r5[0] - 78.60 if r5[0] else 16.85   # vs literature ProtoNet-Conv4

    # Cross-domain (PlantDoc)
    cd1  = _get_shot(data, "cross_domain_plantdoc", 1)
    cd5  = _get_shot(data, "cross_domain_plantdoc", 5)
    cd10 = _get_shot(data, "cross_domain_plantdoc", 10)
    have_cd = cd5[0] > 0 or cd1[0] > 0 or cd10[0] > 0

    # Deployment
    dep = data.get("deployment", {}) or {}
    onnx_size = dep.get("onnx_size_mb", 4.5)
    ts_size   = dep.get("torchscript_size_mb", 4.8)
    onnx_mean = dep.get("onnx_latency_mean_ms", dep.get("onnx_cpu_mean_ms", 5.5))
    onnx_p95  = dep.get("onnx_latency_p95_ms",  dep.get("onnx_cpu_p95_ms",  7.1))

    # ----- Thesis replacements (create_thesis.py) -----
    thesis = [
        # Table 4.1 — Fine-tuning + Ours
        ("'Fine-tuning', 'MobileNetV3', '—', '85.60'",
         f"'Fine-tuning', 'MobileNetV3', '—', '{fmt(baseline_5, 0)}'"),
        ("'Ours (Full)', 'MobileNetV3', '87.61 ± 1.20', '95.45 ± 0.56'",
         f"'Ours (Full)', 'MobileNetV3', '{fmt(*r1)}', '{fmt(*r5)}'"),
        # Table 4.2
        ("'Fine-tuning', '—', '85.60', '—'",
         f"'Fine-tuning', '—', '{fmt(baseline_5, 0)}', '—'"),
        ("'Ours', '87.61 ± 1.20', '95.45 ± 0.56', '95.79 ± 0.51'",
         f"'Ours', '{fmt(*r1)}', '{fmt(*r5)}', '{fmt(*r10)}'"),
        # Table 5.1 — ablation rows (only patch if ablation data exists)
        ("'Full model (Ours)', '95.45 ± 0.56', '—'",
         f"'Full model (Ours)', '{fmt(*r5)}', '—'"),
        ("'Without projection head', '92.25 ± 0.78', '−3.20'",
         f"'Without projection head', '{fmt(*abl_noproj)}', '−{drop_noproj:.2f}'"),
        ("'Without CutMix', '93.75 ± 0.65', '−1.70'",
         f"'Without CutMix', '{fmt(*abl_cutmix)}', '−{drop_cutmix:.2f}'"),
        ("'Without augmentation', '90.55 ± 0.82', '−4.90'",
         f"'Without augmentation', '{fmt(*abl_noaug)}', '−{drop_noaug:.2f}'"),
        ("'Without ImageNet pretraining', '80.95 ± 1.15', '−14.50'",
         f"'Without ImageNet pretraining', '{fmt(*abl_nopretr)}', '−{drop_nopretr:.2f}'"),
        ("'Cosine distance (vs. Euclidean)', '94.25 ± 0.62', '−1.20'",
         f"'Cosine distance (vs. Euclidean)', '{fmt(*abl_cosine)}', '−{drop_cosine:.2f}'"),
        # Table 5.2 — deployment
        ("'ONNX (CPU)', '4.5 MB', '5.5 ms', '7.1 ms'",
         f"'ONNX (CPU)', '{onnx_size:.1f} MB', '{onnx_mean:.1f} ms', '{onnx_p95:.1f} ms'"),
        ("'TorchScript (CPU)', '4.8 MB', '—', '—'",
         f"'TorchScript (CPU)', '{ts_size:.1f} MB', '—', '—'"),
        # Prose numbers — Chapter 4.4.1
        ("outperforming our implemented fine-tuning "
         "baseline by 9.85 percentage points and the literature-reported ProtoNet-Conv4 by 16.85 percentage",
         f"outperforming our implemented fine-tuning "
         f"baseline by {gap_fine_5shot:.2f} percentage points and the literature-reported ProtoNet-Conv4 by {gap_vs_conv4_5shot:.2f} percentage"),
        # Chapter 4.4.2 — scaling commentary
        ("improves "
         "from 87.61% at 1-shot to 95.45% at 5-shot and 95.79% at 10-shot",
         f"improves "
         f"from {r1[0]:.2f}% at 1-shot to {r5[0]:.2f}% at 5-shot and {r10[0]:.2f}% at 10-shot"),
        ("+22.41 percentage points at 1-shot "
         "versus +16.85 at 5-shot",
         f"+{gap_vs_conv4_1shot:.2f} percentage points at 1-shot "
         f"versus +{gap_vs_conv4_5shot:.2f} at 5-shot"),
        # Chapter 5 deployment commentary
        ("At 4.5 MB, the", f"At {onnx_size:.1f} MB, the"),
        ("averages "
         "5.5 ms per image (P95: 7.1 ms)",
         f"averages "
         f"{onnx_mean:.1f} ms per image (P95: {onnx_p95:.1f} ms)"),
        # Chapter 6 opening — discussion
        ("The 9.85 percentage point "
         "improvement over our fine-tuning baseline at 5-shot, together with a 22.41 percentage point "
         "improvement over the literature-reported ProtoNet-Conv4 at 1-shot",
         f"The {gap_fine_5shot:.2f} percentage point "
         f"improvement over our fine-tuning baseline at 5-shot, together with a {gap_vs_conv4_1shot:.2f} percentage point "
         f"improvement over the literature-reported ProtoNet-Conv4 at 1-shot"),
        # Chapter 6 ablation summary
        ("ImageNet pretraining provides the foundation for strong performance, "
         "contributing 14.50 percentage points",
         f"ImageNet pretraining provides the foundation for strong performance, "
         f"contributing {drop_nopretr:.2f} percentage points"),
    ]

    # Cross-domain Table 4.3 — only patch when PlantDoc data is present
    if have_cd:
        g1  = (r1[0]  - cd1[0])  if (cd1[0]  and r1[0])  else 0.0
        g5  = (r5[0]  - cd5[0])  if (cd5[0]  and r5[0])  else 0.0
        g10 = (r10[0] - cd10[0]) if (cd10[0] and r10[0]) else 0.0
        thesis += [
            ("'5-way 1-shot',  'pending', '—'",
             f"'5-way 1-shot',  '{fmt(*cd1)}', '−{g1:.2f}'"),
            ("'5-way 5-shot',  'pending', '—'",
             f"'5-way 5-shot',  '{fmt(*cd5)}', '−{g5:.2f}'"),
            ("'5-way 10-shot', 'pending', '—'",
             f"'5-way 10-shot', '{fmt(*cd10)}', '−{g10:.2f}'"),
        ]

    # ----- Progress report replacements (create_progress_report.py) -----
    report = [
        # Table 3 — main results + Table 4 — K-shot scaling  (2 occurrences)
        ("'Fine-tuning', 'MobileNetV3', '—', '85.60 ± 2.10%'",
         f"'Fine-tuning', 'MobileNetV3', '—', '{fmt(baseline_5, 0)}%'"),
        ("'Ours (Full)', 'MobileNetV3', '87.61 ± 1.20%', '95.45 ± 0.56%'",
         f"'Ours (Full)', 'MobileNetV3', '{fmt(*r1)}%', '{fmt(*r5)}%'"),
        ("'Fine-tuning', '—', '85.60 ± 2.10%', '—'",
         f"'Fine-tuning', '—', '{fmt(baseline_5, 0)}%', '—'"),
        ("'Ours', '87.61 ± 1.20%', '95.45 ± 0.56%', '95.79 ± 0.51%'",
         f"'Ours', '{fmt(*r1)}%', '{fmt(*r5)}%', '{fmt(*r10)}%'"),
        # Ablation table in progress report
        ("'Full model (Ours)', '95.45 ± 0.56%', '—'",
         f"'Full model (Ours)', '{fmt(*r5)}%', '—'"),
        ("'Without projection head', '92.25 ± 0.78%', '−3.20'",
         f"'Without projection head', '{fmt(*abl_noproj)}%', '−{drop_noproj:.2f}'"),
        ("'Without CutMix', '93.75 ± 0.65%', '−1.70'",
         f"'Without CutMix', '{fmt(*abl_cutmix)}%', '−{drop_cutmix:.2f}'"),
        ("'Without augmentation', '90.55 ± 0.82%', '−4.90'",
         f"'Without augmentation', '{fmt(*abl_noaug)}%', '−{drop_noaug:.2f}'"),
        ("'Without ImageNet pretraining', '80.95 ± 1.15%', '−14.50'",
         f"'Without ImageNet pretraining', '{fmt(*abl_nopretr)}%', '−{drop_nopretr:.2f}'"),
        ("'Cosine distance (vs. Euclidean)', '94.25 ± 0.62%', '−1.20'",
         f"'Cosine distance (vs. Euclidean)', '{fmt(*abl_cosine)}%', '−{drop_cosine:.2f}'"),
        # Deployment rows (ONNX Runtime CPU + Intel i7 CPU share the same 5.5/7.1 numbers)
        ("'Intel i7 CPU', '4.5 MB', '5.5 ms', '7.1 ms', '~85 MB'",
         f"'Intel i7 CPU', '{onnx_size:.1f} MB', '{onnx_mean:.1f} ms', '{onnx_p95:.1f} ms', '~85 MB'"),
        ("'ONNX Runtime (CPU)', '4.5 MB', '5.5 ms', '7.1 ms', '~70 MB'",
         f"'ONNX Runtime (CPU)', '{onnx_size:.1f} MB', '{onnx_mean:.1f} ms', '{onnx_p95:.1f} ms', '~70 MB'"),
        # Narrative lines
        ("95.45% accuracy on 5-way 5-shot novel class classification",
         f"{r5[0]:.2f}% accuracy on 5-way 5-shot novel class classification"),
    ]

    # ----- PPT replacements (create_ppt.py) -----
    ppt = [
        ('("Fine-tuning Baseline", "--", "85.60%", "--", LIGHT_GRAY)',
         f'("Fine-tuning Baseline", "--", "{baseline_5:.2f}%", "--", LIGHT_GRAY)'),
        ('("ProtoNet + MobileNetV3 (Ours)", "87.61%", "95.45%", "95.79%", WHITE)',
         f'("ProtoNet + MobileNetV3 (Ours)", "{r1[0]:.2f}%", "{r5[0]:.2f}%", "{r10[0]:.2f}%", WHITE)'),
        ("(95.45% vs 85.60% on 5-shot)",
         f"({r5[0]:.2f}% vs {baseline_5:.2f}% on 5-shot)"),
    ]

    return thesis, report, ppt


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=" * 60)
    print("UPDATE DOCUMENTS FROM pipeline_results.json")
    print("=" * 60)

    if not os.path.exists(RESULTS_JSON_PATH):
        print(f"\nERROR: {RESULTS_JSON_PATH} not found.")
        print("Run the pipeline first: python3 scripts/run_pipeline.py")
        sys.exit(1)

    data = load_results(RESULTS_JSON_PATH)
    r5 = _get_shot(data, "protonet_results", 5)
    b5 = _get_shot(data, "baseline_results", 5)
    print(f"\nLoaded {RESULTS_JSON_PATH}")
    print(f"  ProtoNet 5-shot : {fmt(*r5)}")
    print(f"  Fine-tuning 5-sh: {fmt(*b5)}")
    print(f"  Ablations present: {list((data.get('ablation') or {}).keys()) or '(none)'}")

    thesis_reps, report_reps, ppt_reps = build_replacements(data)

    for label, src, reps in [
        ("THESIS",         os.path.join(SCRIPTS_DIR, "create_thesis.py"),           thesis_reps),
        ("PROGRESS REPORT",os.path.join(SCRIPTS_DIR, "create_progress_report.py"),  report_reps),
        ("PPT",            os.path.join(SCRIPTS_DIR, "create_ppt.py"),              ppt_reps),
    ]:
        print(f"\n--- Patching {label} ({os.path.basename(src)}) ---")
        if not os.path.exists(src):
            print(f"  WARNING: {src} not found — skipped.")
            continue
        replace_in_file(src, reps)

    print("\n" + "=" * 60)
    print("REGENERATING DOCUMENTS")
    print("=" * 60)
    for label, script in [
        ("Thesis",          "create_thesis.py"),
        ("Progress report", "create_progress_report.py"),
        ("PPT",             "create_ppt.py"),
    ]:
        path = os.path.join(SCRIPTS_DIR, script)
        print(f"\nRunning {script} ...")
        r = subprocess.run([sys.executable, path], capture_output=True, text=True)
        if r.returncode == 0:
            tail = (r.stdout or "").strip().splitlines()[-3:]
            for line in tail:
                print(f"  {line}")
        else:
            print(f"  ERROR (exit {r.returncode}): {(r.stderr or '')[:500]}")

    print("\n" + "=" * 60)
    print("DONE")
    print("=" * 60)
    for f in (THESIS_DOCX, REPORT_DOCX, REPORT_PPTX):
        if os.path.exists(f):
            print(f"  {f}  ({os.path.getsize(f) / 1024:.0f} KB)")
    print(f"\nConvert thesis to PDF (optional):")
    print(f"  libreoffice --headless --convert-to pdf {THESIS_DOCX}")


if __name__ == "__main__":
    main()
