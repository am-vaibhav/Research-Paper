# 07 · Optional — CD or Pen Drive (Soft Copy + Supporting Material)

**Status: OPTIONAL** (format manual §3.5).

**Purpose.** If included, a CD or pen drive carrying the soft copy and any supporting material (code, data, GradCAM visualisations, ONNX model) goes in a **closed packet glued or stapled to the inside of the back cover** of the bound thesis.

## What to put on the media

Suggested top-level folders on the CD/pen drive:

```
25S08RES122_Vaibhav_Kumar_MTech/
├── thesis/
│   └── 25S08RES122_Vaibhav_Kumar_MTech_Thesis.pdf
├── annexures/
│   ├── Annexure_I_Problem_Statement.pdf
│   └── Annexure_II_Supervisor_Consent.pdf
├── code/
│   ├── README.md                         (link to the GitHub repo)
│   ├── scripts/                          (copy of scripts/ from the repo)
│   ├── src/                              (copy of src/ from the repo)
│   └── requirements.txt                  (pip freeze or your requirements file)
├── results/
│   └── pipeline_results.json             (the canonical results JSON)
├── model/
│   └── protonet_mobilenetv3_small.onnx   (4.5 MB ONNX export)
└── README.txt                            (plain-text overview — see "Label text" below)
```

## Label text to write on / print and stick on the media

> **Vaibhav Kumar** (25S08RES122)
> M.Tech Thesis, E-M.Tech AI & DS
> IIT Patna, December 2026
> **Artificial Intelligence Based Early Detection of Crop Diseases from Smartphone Images Using Few-Shot Learning**
> © Vaibhav Kumar 2026 — All Rights Reserved
> Date of submission: __/01/2027

(Format manual §3.5 explicitly requires: _"Proper label should be given to non paper material that should include name of student, date of submission and copyright notice."_)

## Checklist (only if you're including a CD/pen drive)

- [ ] Media is **inside a closed packet** (paper envelope or plastic sleeve) — not loose (rule 3.5)
- [ ] Packet is **glued or stapled to the inside of the back cover** of the bound thesis (rule 3.5 — "in closed packet in the back cover page of the thesis")
- [ ] Label on the media carries **name, date of submission, copyright notice** (rule 3.5)
- [ ] Media is either a CD-R (DVD-R) burned read-only, or a cheap pen drive you're OK leaving behind
- [ ] Media has been **verified readable** on a different computer than the one that wrote it
- [ ] No sensitive files on the media: no `.env`, no credentials, no personal photos, no email dumps — only what belongs with the thesis
- [ ] Code folder is a **snapshot** matching the commit that produced the final results (e.g., `ae5a6fb` or later) — note the commit hash in the `README.txt`

## If skipping

Nothing to do. The bound thesis + annexures is a complete submission. The soft copy is already on Moodle (submitted 2026-12-15).

## Source

- Format manual §3.5 (Non paper material)
- `doc/M. Tech Thesis Format Final_CET.pdf`
