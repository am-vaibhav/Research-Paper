#!/usr/bin/env python3
"""
Build per-class prototypes from the trained ProtoNet and save as a JSON
file consumed by the PWA's "Quick scan" mode.

For each class subdirectory under --data, picks K random example images,
runs them through the ProtoNet backbone + projection head, and averages
the 128-dim embeddings into one prototype per class. The resulting
prototypes.json ships with the mobile app so end-users do not have to
provide support images themselves.

USAGE
    python3 scripts/build_prototypes.py
        [--data data/PlantVillage-Dataset/raw/color]
        [--model models/best_protonet.pt]
        [--k 5]
        [--out mobile/prototypes.json]
        [--classes "cls1,cls2,..."]       # default: every class folder
        [--seed 42]

RE-RUN after any Colab training that updates models/best_protonet.pt.
"""

import argparse
import json
import random
from pathlib import Path

import torch
import torch.nn as nn
import torchvision.models as models
import torchvision.transforms as T
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA = PROJECT_ROOT / "data" / "PlantVillage-Dataset" / "raw" / "color"
DEFAULT_MODEL = PROJECT_ROOT / "models" / "best_protonet.pt"
DEFAULT_OUT = PROJECT_ROOT / "mobile" / "prototypes.json"

IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}

EVAL_TRANSFORM = T.Compose([
    T.Resize(256),
    T.CenterCrop(224),
    T.ToTensor(),
    T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


class MobileNetV3Backbone(nn.Module):
    def __init__(self):
        super().__init__()
        m = models.mobilenet_v3_small(weights=None)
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


def prettify(key):
    """`Apple___Black_rot` -> `Apple — Black rot`."""
    crop, _, disease = key.partition("___")
    crop = crop.replace("_", " ").replace(",  ", ", ").strip()
    disease = disease.replace("_", " ").strip()
    if disease.lower() == "healthy":
        return f"{crop} — healthy"
    return f"{crop} — {disease}" if disease else crop


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data",    type=Path, default=DEFAULT_DATA)
    ap.add_argument("--model",   type=Path, default=DEFAULT_MODEL)
    ap.add_argument("--k",       type=int,  default=5,
                    help="support images per class (default: 5)")
    ap.add_argument("--out",     type=Path, default=DEFAULT_OUT)
    ap.add_argument("--classes", default="",
                    help="comma-separated class folder names to include "
                         "(default: every class folder)")
    ap.add_argument("--seed",    type=int, default=42)
    args = ap.parse_args()

    random.seed(args.seed)
    torch.manual_seed(args.seed)

    if not args.data.is_dir():
        raise SystemExit(f"ERROR: data directory not found: {args.data}")
    if not args.model.is_file():
        raise SystemExit(f"ERROR: model checkpoint not found: {args.model}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    model = PrototypicalNetwork(MobileNetV3Backbone()).to(device)
    state = torch.load(args.model, map_location=device, weights_only=True)
    model.load_state_dict(state)
    model.eval()
    print(f"Loaded: {args.model}")

    all_classes = sorted(d.name for d in args.data.iterdir() if d.is_dir())
    if args.classes:
        wanted = {c.strip() for c in args.classes.split(",")}
        all_classes = [c for c in all_classes if c in wanted]
    print(f"Discovered {len(all_classes)} class folder(s) under {args.data}")

    catalog = {
        "backbone": "MobileNetV3-Small",
        "projection_dim": 128,
        "model_source": str(args.model.relative_to(PROJECT_ROOT)),
        "num_support_per_class": args.k,
        "seed": args.seed,
        "classes": [],
    }

    with torch.no_grad():
        for ci, cls in enumerate(all_classes, 1):
            paths = [p for p in (args.data / cls).iterdir()
                     if p.suffix.lower() in IMG_EXTS]
            if len(paths) < args.k:
                print(f"  [{ci:2d}/{len(all_classes)}] SKIP {cls}: only "
                      f"{len(paths)} images (< k={args.k})")
                continue
            picked = random.sample(paths, args.k)
            batch = torch.stack([
                EVAL_TRANSFORM(Image.open(p).convert("RGB")) for p in picked
            ]).to(device)
            embs = model.embed(batch)
            proto = embs.mean(dim=0).cpu().tolist()
            catalog["classes"].append({
                "key": cls,
                "name": prettify(cls),
                "prototype": [round(x, 5) for x in proto],
            })
            print(f"  [{ci:2d}/{len(all_classes)}] {cls} -> {prettify(cls)}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(catalog, indent=2))
    print(f"\nWrote {args.out} ({args.out.stat().st_size / 1024:.1f} KB, "
          f"{len(catalog['classes'])} class prototypes)")


if __name__ == "__main__":
    main()
