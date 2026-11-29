"""Generate Figures 3.1 (architecture block diagram) and 3.2 (episodic
training schematic) as PNGs in the project's figures/ directory."""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

FIGURES = "/home/vaibhav/DEV/Research Paper/figures"
os.makedirs(FIGURES, exist_ok=True)

# ---------------------------------------------------------------------------
# Figure 3.1 — Architecture block diagram
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 3.6), dpi=160)
ax.set_xlim(0, 11)
ax.set_ylim(0, 4)
ax.axis("off")

blocks = [
    (0.3, 1.0, 1.9, 2.0, "Input image\n224×224×3", "#D5E8F7"),
    (2.6, 1.0, 2.4, 2.0, "MobileNetV3-Small\nbackbone  f_θ\n(0.93M params)", "#B3D4F0"),
    (5.4, 1.0, 2.2, 2.0, "Projection head  g_φ\nLinear 576→256\nBN · ReLU · Linear 256→128", "#8FBFE8"),
    (8.0, 1.0, 2.6, 2.0, "Prototype matching\np_c = mean(z_support)\nargmin ‖ z_q − p_c ‖²", "#66AADD"),
]
dims_between = ["3 channels", "576-dim features", "128-dim embedding", "N-way prediction"]
for x, y, w, h, label, color in blocks:
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                linewidth=1.2, edgecolor="#1F4E79", facecolor=color))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            fontsize=10.5, fontweight="bold")

arrow = dict(arrowstyle="->", lw=1.3, color="#1F4E79", mutation_scale=22)
for i in range(len(blocks) - 1):
    x_start = blocks[i][0] + blocks[i][2]
    x_end = blocks[i + 1][0]
    y_mid = blocks[i][1] + blocks[i][3] / 2
    ax.add_patch(FancyArrowPatch((x_start, y_mid), (x_end, y_mid), **arrow))
    ax.text((x_start + x_end) / 2, y_mid + 0.25,
            dims_between[i + 1], ha="center", fontsize=8.5,
            style="italic", color="#555")

ax.text(5.5, 3.7, "Few-shot crop disease classification pipeline",
        ha="center", fontsize=12, fontweight="bold", color="#1F4E79")
plt.tight_layout()
plt.savefig(os.path.join(FIGURES, "architecture.png"),
            bbox_inches="tight", dpi=160, facecolor="white")
plt.close()


# ---------------------------------------------------------------------------
# Figure 3.2 — Episodic training schematic
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 5.5), dpi=160)
ax.set_xlim(0, 11)
ax.set_ylim(0, 6)
ax.axis("off")

# Episode container
ax.add_patch(FancyBboxPatch((0.2, 2.6), 4.8, 3.1, boxstyle="round,pad=0.1",
                            linewidth=1.5, edgecolor="#1F4E79", facecolor="#F5F8FC"))
ax.text(2.6, 5.5, "Episode (N-way K-shot task)",
        fontsize=11, fontweight="bold", ha="center", color="#1F4E79")

# Support grid: N=5 rows x K=5 cols
sx, sy, cw, ch = 0.5, 4.9, 0.28, 0.21
for i in range(5):
    for j in range(5):
        ax.add_patch(plt.Rectangle(
            (sx + j * (cw + 0.03), sy - i * (ch + 0.04)), cw, ch,
            facecolor="#8FBFE8", edgecolor="#1F4E79", linewidth=0.5))
ax.text(sx + 2.5 * (cw + 0.03) - cw / 2, sy + ch + 0.12,
        "Support set  S  (N=5, K=5)",
        fontsize=9.5, ha="center", fontweight="bold")

# Query grid: N=5 x Q=15
qx, qy, cw2 = 2.3, 4.9, 0.14
for i in range(5):
    for j in range(15):
        ax.add_patch(plt.Rectangle(
            (qx + j * (cw2 + 0.02), qy - i * (ch + 0.04)), cw2, ch,
            facecolor="#D5E8F7", edgecolor="#1F4E79", linewidth=0.3))
ax.text(qx + 7.5 * (cw2 + 0.02) - cw2 / 2, qy + ch + 0.12,
        "Query set  Q  (N=5, Q=15)",
        fontsize=9.5, ha="center", fontweight="bold")

arrow = dict(arrowstyle="->", lw=1.5, color="#1F4E79", mutation_scale=22)

# Arrow to embedding
ax.add_patch(FancyArrowPatch((5.0, 4.2), (5.9, 4.2), **arrow))

# Embedding box
ax.add_patch(FancyBboxPatch((5.9, 3.5), 2.0, 1.5, boxstyle="round,pad=0.08",
                            linewidth=1.3, edgecolor="#1F4E79", facecolor="#B3D4F0"))
ax.text(6.9, 4.25, "Embed all N·(K+Q)\nimages through\nf_θ ∘ g_φ",
        ha="center", va="center", fontsize=9.5)

# Down to prototypes
ax.add_patch(FancyArrowPatch((6.9, 3.5), (6.9, 2.8), **arrow))

# Prototype box
ax.add_patch(FancyBboxPatch((5.7, 1.5), 2.4, 1.3, boxstyle="round,pad=0.08",
                            linewidth=1.3, edgecolor="#1F4E79", facecolor="#8FBFE8"))
ax.text(6.9, 2.15, "Compute prototypes\np_c = (1/K) Σ z_support,c\n(mean per class)",
        ha="center", va="center", fontsize=9.5)

# Down to classifier
ax.add_patch(FancyArrowPatch((6.9, 1.5), (6.9, 0.9), **arrow))

# Classifier box
ax.add_patch(FancyBboxPatch((5.5, -0.1), 2.8, 1.0, boxstyle="round,pad=0.08",
                            linewidth=1.3, edgecolor="#1F4E79", facecolor="#66AADD"))
ax.text(6.9, 0.4, "Classify queries by\nsoftmax(−‖z_q − p_c‖²)",
        ha="center", va="center", fontsize=9.5)

# Loss + backprop annotations
ax.annotate("Cross-entropy loss\non query predictions",
            xy=(8.3, 0.4), xytext=(9.8, 1.4),
            fontsize=9.5, color="#C0392B", fontweight="bold", ha="center",
            arrowprops=dict(arrowstyle="->", color="#C0392B", lw=1.3))

ax.annotate("Backprop updates\nf_θ and g_φ",
            xy=(6.9, 3.5), xytext=(9.8, 4.3),
            fontsize=9.5, color="#2E7D32", fontweight="bold", ha="center",
            arrowprops=dict(arrowstyle="->", color="#2E7D32", lw=1.3, linestyle="--"))

ax.text(5.5, 5.7, "Episodic training for prototypical networks",
        fontsize=12, fontweight="bold", color="#1F4E79")

plt.tight_layout()
plt.savefig(os.path.join(FIGURES, "episodic_training.png"),
            bbox_inches="tight", dpi=160, facecolor="white")
plt.close()

print("Generated figures:")
for f in ("architecture.png", "episodic_training.png"):
    p = os.path.join(FIGURES, f)
    print(f"  {p} ({os.path.getsize(p) / 1024:.1f} KB)")
