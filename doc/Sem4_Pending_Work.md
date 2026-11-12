# Pending Work for Semester 4

**Project:** AI-Powered Early Detection of Crop Diseases Using Few-Shot Learning
**Student:** Vaibhav Kumar (25S08RES122)
**Supervisor:** Mr. Pawan Kumar Rai (Autodesk)

---

## 1. Full Training Run (High Priority)

Current results are from **3 epochs only** (early stopped due to time). Need to:

- Run complete 50-epoch training with 100 episodes/epoch on GPU (Colab/lab GPU)
- Run all **4 ablation studies** (without projection, cosine distance, no pretraining, no augmentation) — these were skipped entirely
- Run **600-episode evaluation** (currently used 100 episodes — 600 is the standard for publishable results with tight confidence intervals)
- Update thesis/PPT/report with final numbers using `python3 update_documents.py`

**How:** `python3 run_pipeline.py` on a GPU machine (~30 min on T4)

---

## 2. GradCAM Visualization

- Generate GradCAM attention maps on novel class images (code exists in notebook cell 30, not yet executed)
- Save paper-ready figures (`gradcam_results.png`)
- Add GradCAM figures to thesis (Figure 5.x placeholder exists in create_thesis.py)

---

## 3. t-SNE Embedding Visualization

- Run t-SNE on learned embeddings of novel classes (code exists in notebook cell 39, not yet executed)
- Save `tsne_embeddings.png` — shows well-separated clusters prove the model learned disease-specific features
- Add to thesis results chapter

---

## 4. Training Curves Figure

- Generate training loss and validation accuracy curves (code in notebook cell 24)
- Save `training_curves.png`
- Add to thesis methodology/results chapter

---

## 5. CutMix Ablation

- Current ablation list does not include CutMix separately — the thesis mentions it (Table 5.1) but no code runs it
- Add CutMix-specific ablation: train without CutMix augmentation, measure drop
- Update ablation table in thesis

---

## 6. Cross-Domain Testing (Future Work)

- Test on a different plant disease dataset (e.g., cassava leaf disease, rice disease) to show generalization
- This would strengthen the thesis significantly — shows the model isn't just memorizing PlantVillage

---

## 7. Mobile App Prototype (Optional, Future Work)

- Deploy the ONNX model (4.5 MB) on an Android app using ONNX Runtime Mobile
- Demo video of real-time leaf scanning would be impressive for thesis defense
- The model and export code are ready — just needs the app wrapper

---

## 8. Thesis Document Completion

- Add actual figures (GradCAM, t-SNE, training curves, class distribution) to thesis — currently only text placeholders
- Write/expand the "Future Work" section with cross-domain and mobile deployment plans
- Final proofreading and formatting check against IIT Patna thesis template
- Get supervisor sign-off

---

## 9. Conference Paper (Optional)

- Shorten thesis into 6-8 page conference paper format (IEEE/ACM template)
- Target venues: ICPR, CVPR Workshop on Agriculture, or Indian conferences like NCVPRIPG
- Key selling point: lightweight model (1.1M params, 4.5 MB) achieving 95%+ on novel diseases

---

## Quick Command Reference

```bash
# Full training (on GPU machine)
python3 run_pipeline.py

# Update thesis/PPT with new results
python3 update_documents.py

# Convert thesis to PDF
libreoffice --headless --convert-to pdf doc/Research_Paper_Crop_Disease_FewShot.docx
```

---

**Priority order:** 1 (full training) > 2-4 (figures) > 5 (CutMix ablation) > 8 (thesis completion) > 6-7-9 (stretch goals)
