#!/usr/bin/env python3
"""
Generate the six result-side figures the thesis references:

    figures/training_curves.png    (Figure 5.3)
    figures/class_distribution.png (Figure 4.1)
    figures/sample_images.png      (Figure 4.2)
    figures/cutmix_demo.png        (Figure 3.3)
    figures/gradcam_results.png    (Figure 5.1)
    figures/tsne_embeddings.png    (Figure 5.2)

Inputs:
    results/pipeline_results.json     (training history, class distribution)
    data/PlantVillage-Dataset/raw/color/<class>/*.JPG  (leaf images)
    models/best_protonet.pt           (trained ProtoNet checkpoint)
    mobile/prototypes.json            (38-class prototypes, for GradCAM scoring)

Usage:
    python3 scripts/make_result_figs.py
    python3 scripts/make_result_figs.py --only training_curves tsne_embeddings
"""

import argparse
import json
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as tv_models
import torchvision.transforms as T
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_JSON = PROJECT_ROOT / "results" / "pipeline_results.json"
DATA_ROOT    = PROJECT_ROOT / "data" / "PlantVillage-Dataset" / "raw" / "color"
MODEL_CKPT   = PROJECT_ROOT / "models" / "best_protonet.pt"
PROTO_JSON   = PROJECT_ROOT / "mobile" / "prototypes.json"
FIG_DIR      = PROJECT_ROOT / "figures"

IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".JPG", ".JPEG", ".PNG", ".BMP"}

EVAL_TF = T.Compose([
    T.Resize(256),
    T.CenterCrop(224),
    T.ToTensor(),
    T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

# --------------------------------------------------------------------------
# Model (must match build_prototypes.py / run_pipeline.py)
# --------------------------------------------------------------------------

class MobileNetV3Backbone(nn.Module):
    def __init__(self):
        super().__init__()
        m = tv_models.mobilenet_v3_small(weights=None)
        self.features = m.features
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.out_dim = 576

    def forward(self, x):
        return self.pool(self.features(x)).flatten(1)


class PrototypicalNetwork(nn.Module):
    def __init__(self, backbone):
        super().__init__()
        self.backbone = backbone
        self.projection = nn.Sequential(
            nn.Linear(backbone.out_dim, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Linear(256, 128),
        )

    def embed(self, x):
        return self.projection(self.backbone(x))


def load_model(device):
    model = PrototypicalNetwork(MobileNetV3Backbone()).to(device)
    state = torch.load(MODEL_CKPT, map_location=device, weights_only=False)
    if isinstance(state, dict) and "state_dict" in state:
        state = state["state_dict"]
    model.load_state_dict(state, strict=False)
    model.eval()
    return model


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def pretty(key):
    crop, _, disease = key.partition("___")
    crop = crop.replace("_", " ").replace(",  ", ", ").strip()
    disease = disease.replace("_", " ").strip()
    if disease.lower() == "healthy":
        return f"{crop} (healthy)"
    return f"{crop}\n{disease}" if disease else crop


def pick_images(cls, n, rng):
    folder = DATA_ROOT / cls
    paths = sorted(p for p in folder.iterdir() if p.suffix in IMG_EXTS)
    if n >= len(paths):
        return paths
    return rng.sample(paths, n)


def savefig(path, dpi=180):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"  wrote {path.relative_to(PROJECT_ROOT)}  ({path.stat().st_size/1024:.1f} KB)")


# --------------------------------------------------------------------------
# Figure 5.3 — training curves
# --------------------------------------------------------------------------

def fig_training_curves(results):
    hist = results["training"]["history"]
    epochs = np.arange(1, len(hist["train_acc"]) + 1)
    best_val = max(hist["val_acc"])
    best_ep = int(np.argmax(hist["val_acc"])) + 1

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))

    ax1.plot(epochs, hist["train_loss"], color="#2E7D32", lw=1.8,
             label="Training loss")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Episodic loss (cross-entropy)")
    ax1.set_title("(a) Training loss")
    ax1.grid(alpha=0.3)
    ax1.legend(loc="upper right")

    ax2.plot(epochs, hist["train_acc"], color="#1565C0", lw=1.6,
             label="Training accuracy")
    ax2.plot(epochs, hist["val_acc"],  color="#C62828", lw=1.8,
             label="Validation accuracy")
    ax2.axvline(best_ep, color="#C62828", lw=0.8, ls="--", alpha=0.6)
    ax2.scatter([best_ep], [best_val], color="#C62828", zorder=5, s=36)
    ax2.annotate(f"best: {best_val:.2f}% @ ep {best_ep}",
                 xy=(best_ep, best_val),
                 xytext=(best_ep - 12, best_val - 7),
                 fontsize=9, color="#C62828",
                 arrowprops=dict(arrowstyle="->", color="#C62828", lw=0.6))
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("5-way 5-shot accuracy (%)")
    ax2.set_title("(b) Episodic accuracy")
    ax2.set_ylim(60, 100)
    ax2.grid(alpha=0.3)
    ax2.legend(loc="lower right")

    savefig(FIG_DIR / "training_curves.png")


# --------------------------------------------------------------------------
# Figure 4.1 — class distribution
# --------------------------------------------------------------------------

def fig_class_distribution(results):
    dist = results["dataset"]["class_distribution"]
    base_set  = set(results["dataset"]["base_class_names"])
    val_set   = set(results["dataset"]["val_class_names"])
    novel_set = set(results["dataset"]["novel_class_names"])

    items = sorted(dist.items(), key=lambda kv: kv[1], reverse=True)
    names = [pretty(k).replace("\n", " — ") for k, _ in items]
    counts = [v for _, v in items]

    colors = []
    for k, _ in items:
        if k in base_set:   colors.append("#1565C0")
        elif k in val_set:  colors.append("#F9A825")
        elif k in novel_set: colors.append("#C62828")
        else:                colors.append("#9E9E9E")

    fig, ax = plt.subplots(figsize=(10, 9))
    y = np.arange(len(names))
    ax.barh(y, counts, color=colors, edgecolor="white", lw=0.4)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Number of images")
    ax.set_title("Per-class image count across 38 PlantVillage classes (54 305 images total)")
    ax.grid(axis="x", alpha=0.3)

    from matplotlib.patches import Patch
    ax.legend(handles=[
        Patch(color="#1565C0", label=f"Base ({len(base_set)} classes — used for episodic training)"),
        Patch(color="#F9A825", label=f"Validation ({len(val_set)} classes — held out for model selection)"),
        Patch(color="#C62828", label=f"Novel ({len(novel_set)} classes — held out for final evaluation)"),
    ], loc="lower right", fontsize=9, frameon=True)

    for i, c in enumerate(counts):
        ax.text(c + 50, i, str(c), va="center", fontsize=7, color="#424242")

    savefig(FIG_DIR / "class_distribution.png")


# --------------------------------------------------------------------------
# Figure 4.2 — sample images grid
# --------------------------------------------------------------------------

def fig_sample_images(results, rng):
    # Pick 2 classes per crop type to showcase variety.
    chosen = [
        ("Apple___Apple_scab",                    "base"),
        ("Apple___healthy",                       "base"),
        ("Grape___Esca_(Black_Measles)",          "base"),
        ("Tomato___Late_blight",                  "base"),
        ("Tomato___healthy",                      "base"),
        ("Potato___Early_blight",                 "base"),
        ("Pepper,_bell___Bacterial_spot",         "val"),
        ("Tomato___Tomato_Yellow_Leaf_Curl_Virus","val"),
        ("Apple___Black_rot",                     "novel"),
        ("Corn_(maize)___Common_rust_",           "novel"),
        ("Orange___Haunglongbing_(Citrus_greening)","novel"),
        ("Grape___healthy",                       "novel"),
    ]
    split_color = {"base": "#1565C0", "val": "#F9A825", "novel": "#C62828"}

    fig, axes = plt.subplots(3, 4, figsize=(11, 8.5))
    for ax, (cls, split) in zip(axes.flat, chosen):
        img_path = pick_images(cls, 1, rng)[0]
        img = Image.open(img_path).convert("RGB")
        ax.imshow(img)
        ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor(split_color[split])
            spine.set_linewidth(2.5)
        ax.set_title(pretty(cls), fontsize=9, pad=4)

    fig.suptitle("Representative PlantVillage samples across base / validation / novel splits",
                 fontsize=11, y=0.995)
    from matplotlib.patches import Patch
    fig.legend(handles=[
        Patch(color="#1565C0", label="Base (train)"),
        Patch(color="#F9A825", label="Validation"),
        Patch(color="#C62828", label="Novel (held-out eval)"),
    ], loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.02), frameon=False)
    savefig(FIG_DIR / "sample_images.png")


# --------------------------------------------------------------------------
# Figure 3.3 — CutMix demo
# --------------------------------------------------------------------------

def cutmix(img_a, img_b, lam):
    """CutMix two 224×224 tensors. Returns (mixed_tensor, bbox)."""
    _, h, w = img_a.shape
    cut_rat = (1.0 - lam) ** 0.5
    cut_w = int(w * cut_rat)
    cut_h = int(h * cut_rat)
    cx = np.random.randint(w)
    cy = np.random.randint(h)
    x1 = max(0, cx - cut_w // 2); x2 = min(w, cx + cut_w // 2)
    y1 = max(0, cy - cut_h // 2); y2 = min(h, cy + cut_h // 2)
    out = img_a.clone()
    out[:, y1:y2, x1:x2] = img_b[:, y1:y2, x1:x2]
    actual_lam = 1.0 - ((x2 - x1) * (y2 - y1)) / (w * h)
    return out, (x1, y1, x2, y2), actual_lam


def tensor_to_rgb(t):
    """Un-normalise an ImageNet-normalised tensor back to a 0-1 HWC array."""
    mean = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
    std  = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)
    img = (t.cpu() * std + mean).clamp(0, 1)
    return img.permute(1, 2, 0).numpy()


def fig_cutmix_demo(rng):
    np.random.seed(7)
    src_a = pick_images("Apple___Apple_scab", 1, rng)[0]
    src_b = pick_images("Apple___healthy",     1, rng)[0]
    ta = EVAL_TF(Image.open(src_a).convert("RGB"))
    tb = EVAL_TF(Image.open(src_b).convert("RGB"))
    mixed, bbox, actual_lam = cutmix(ta, tb, lam=0.65)

    fig, axes = plt.subplots(1, 3, figsize=(11, 4))
    for ax, (t, title) in zip(axes, [
        (ta,    "(a) Source A — Apple scab"),
        (tb,    "(b) Source B — Apple (healthy)"),
        (mixed, f"(c) CutMix output  (λ = {actual_lam:.2f})"),
    ]):
        ax.imshow(tensor_to_rgb(t))
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(title, fontsize=10)

    # Dotted rectangle on panel (c) to highlight the pasted patch.
    x1, y1, x2, y2 = bbox
    from matplotlib.patches import Rectangle
    axes[2].add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1,
                                fill=False, edgecolor="#FFFF00", lw=1.5, linestyle=":"))

    fig.suptitle("CutMix augmentation on a diseased/healthy leaf pair",
                 fontsize=11, y=1.02)
    savefig(FIG_DIR / "cutmix_demo.png")


# --------------------------------------------------------------------------
# Figure 5.1 — GradCAM
# --------------------------------------------------------------------------

def fig_gradcam(model, prototypes, device, rng):
    """GradCAM over the last conv feature map of the MobileNetV3-Small
    backbone. Score = log-softmax over negative squared Euclidean distances
    to all 38 prototypes, evaluated at the true class — i.e. the ProtoNet
    classification loss. This is the standard GradCAM-for-metric-learning
    recipe: gradients then highlight regions that discriminate the true
    class from its 37 alternatives, rather than regions that merely reduce
    absolute distance to the one prototype (which gets dominated by
    background similarity)."""
    model.eval()
    targets = [
        "Tomato___Late_blight",
        "Apple___Apple_scab",
        "Grape___Esca_(Black_Measles)",
        "Corn_(maize)___Common_rust_",
    ]

    # Stack all 38 prototypes so gradients are computed w.r.t. the full
    # classification posterior, not a single-prototype distance.
    class_names = list(prototypes.keys())
    proto_tensor = torch.tensor(np.stack([prototypes[c] for c in class_names]),
                                dtype=torch.float32, device=device)

    fig, axes = plt.subplots(2, 4, figsize=(12, 6.3))

    for col, cls in enumerate(targets):
        img_path = pick_images(cls, 1, rng)[0]
        pil = Image.open(img_path).convert("RGB").resize((224, 224))
        x = EVAL_TF(Image.open(img_path).convert("RGB")).unsqueeze(0).to(device)
        true_idx = class_names.index(cls)

        activations, gradients = {}, {}
        # features[8] is the last block at 14×14 spatial resolution, right
        # before the stride-2 downsample to 7×7. Hooking here gives 2×
        # better spatial precision in the CAM (14×14 vs. 7×7 upsampled to
        # 224×224) and dramatically reduces the corner artefacts caused by
        # 32× bilinear upsampling at the final 7×7 feature map.
        target_layer = model.backbone.features[8]

        def fwd_hook(_, __, out):
            activations["v"] = out
        def bwd_hook(_, grad_in, grad_out):
            gradients["v"] = grad_out[0]
        h1 = target_layer.register_forward_hook(fwd_hook)
        h2 = target_layer.register_full_backward_hook(bwd_hook)

        model.zero_grad()
        emb = model.embed(x).squeeze(0)                       # (128,)
        # Negative squared Euclidean distance to every prototype → logits
        dists  = ((emb.unsqueeze(0) - proto_tensor) ** 2).sum(dim=1)  # (38,)
        logits = -dists
        log_probs = F.log_softmax(logits, dim=0)
        score = log_probs[true_idx]
        score.backward()

        h1.remove(); h2.remove()

        act  = activations["v"].detach()[0]
        grad = gradients["v"].detach()[0]
        weights = grad.mean(dim=(1, 2))
        cam = torch.einsum("c,chw->hw", weights, act).clamp(min=0)
        cam = cam.cpu().numpy()
        if cam.max() > 0:
            cam = cam / cam.max()
        # Bilinear upsampling for a smoother overlay than nearest-neighbour.
        cam_img = np.array(
            Image.fromarray(np.uint8(cam * 255)).resize((224, 224), Image.BILINEAR)
        )

        axes[0, col].imshow(pil)
        axes[0, col].set_xticks([]); axes[0, col].set_yticks([])
        axes[0, col].set_title(pretty(cls).replace("\n", " — "), fontsize=9)

        axes[1, col].imshow(pil)
        axes[1, col].imshow(cam_img, cmap="jet", alpha=0.45)
        axes[1, col].set_xticks([]); axes[1, col].set_yticks([])

    axes[0, 0].set_ylabel("Original image",
                          rotation=90, labelpad=10, fontsize=10)
    axes[1, 0].set_ylabel("GradCAM overlay",
                          rotation=90, labelpad=10, fontsize=10)

    fig.suptitle("GradCAM on MobileNetV3-Small features[8] (14 × 14 spatial), "
                 "scored by the ProtoNet classification posterior over all 38 prototypes",
                 fontsize=10, y=1.0)
    savefig(FIG_DIR / "gradcam_results.png")


# --------------------------------------------------------------------------
# Figure 5.2 — t-SNE embeddings
# --------------------------------------------------------------------------

def fig_tsne(model, results, device, rng, per_class=25):
    from sklearn.manifold import TSNE
    novel = results["dataset"]["novel_class_names"]
    palette = plt.get_cmap("tab10")

    # Embed `per_class` images per novel class.
    xs, ys = [], []
    with torch.no_grad():
        for cls in novel:
            folder = DATA_ROOT / cls
            paths = sorted(p for p in folder.iterdir() if p.suffix in IMG_EXTS)
            take = rng.sample(paths, min(per_class, len(paths)))
            batch = torch.stack([EVAL_TF(Image.open(p).convert("RGB")) for p in take]).to(device)
            emb = model.embed(batch).cpu().numpy()
            xs.append(emb); ys.extend([cls] * emb.shape[0])
    X = np.vstack(xs)
    print(f"  t-SNE on {X.shape[0]} embeddings ({len(novel)} classes × {per_class} each)")

    Z = TSNE(n_components=2, perplexity=min(30, X.shape[0] // 4),
             init="pca", random_state=7, learning_rate="auto").fit_transform(X)

    fig, ax = plt.subplots(figsize=(8.5, 7))
    for i, cls in enumerate(novel):
        mask = np.array([y == cls for y in ys])
        ax.scatter(Z[mask, 0], Z[mask, 1],
                   s=42, alpha=0.85, color=palette(i % 10),
                   edgecolor="white", lw=0.5,
                   label=pretty(cls).replace("\n", " — "))
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlabel("t-SNE dim 1"); ax.set_ylabel("t-SNE dim 2")
    ax.set_title(f"t-SNE of ProtoNet 128-D embeddings on {len(novel)} held-out novel classes "
                 f"({per_class} images per class)", fontsize=10)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.05),
              ncol=2, fontsize=8, frameon=False)
    savefig(FIG_DIR / "tsne_embeddings.png")


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", default=None,
                    choices=["training_curves", "class_distribution", "sample_images",
                             "cutmix_demo", "gradcam_results", "tsne_embeddings"],
                    help="generate only the named figures (default: all)")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    want = set(args.only) if args.only else {
        "training_curves", "class_distribution", "sample_images",
        "cutmix_demo", "gradcam_results", "tsne_embeddings"
    }

    print(f"Loading results from {RESULTS_JSON.relative_to(PROJECT_ROOT)}")
    results = json.loads(RESULTS_JSON.read_text())

    needs_model = bool(want & {"gradcam_results", "tsne_embeddings"})
    model, prototypes = None, None
    if needs_model:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"Loading model on {device}")
        model = load_model(device)
        prototypes = {entry["key"]: entry["prototype"]
                      for entry in json.loads(PROTO_JSON.read_text())["classes"]}

    if "training_curves"    in want: print("→ training_curves");    fig_training_curves(results)
    if "class_distribution" in want: print("→ class_distribution"); fig_class_distribution(results)
    if "sample_images"      in want: print("→ sample_images");      fig_sample_images(results, rng)
    if "cutmix_demo"        in want: print("→ cutmix_demo");        fig_cutmix_demo(rng)
    if "gradcam_results"    in want: print("→ gradcam_results");    fig_gradcam(model, prototypes, device, rng)
    if "tsne_embeddings"    in want: print("→ tsne_embeddings");    fig_tsne(model, results, device, rng)

    print("Done.")


if __name__ == "__main__":
    main()
