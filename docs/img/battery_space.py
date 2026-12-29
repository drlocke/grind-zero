"""Top view of the pod interior: free space for the battery (coordinates from docs/PARTS.md and the variant B layout).
Run from the repo root: .venv/bin/python docs/img/battery_space.py"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

fig, ax = plt.subplots(figsize=(7.5, 13), dpi=130)
X0, X1, Y0, Y1 = 53.325, 95.325, 1.3, 98.25           # pod inside
ax.add_patch(Rectangle((X0, Y0), X1 - X0, Y1 - Y0, fc="#f7f7f7", ec="#333", lw=2))
ax.add_patch(Rectangle((56.1, 8.85), 95.0 - 56.1, 46.5 - 8.85, fc="#cfe8cf", ec="#2a6a2a", lw=1.5))
ax.text(75.5, 30, "PCB variant B\n(x 56.1–95.0, y 8.85–46.5)", ha="center", va="center", fontsize=9, color="#2a6a2a")
ax.add_patch(Rectangle((57.5, 31.5), 95.8 - 57.5, 48.5 - 31.5, fc="none", ec="#1f77b4", lw=1.2, ls="--"))
ax.text(76.5, 47.4, "display + clamp from z 8.7", ha="center", fontsize=7.5, color="#1f77b4")
ax.add_patch(Rectangle((55.5, 7.25), 93.1 - 55.5, 26.75 - 7.25, fc="none", ec="#9467bd", lw=1.2, ls=":"))
ax.text(74.3, 8.3, "touch pockets: max. height z 9.0", ha="center", fontsize=7.5, color="#9467bd")
domes = [(55.625, 3.6), (93.025, 3.6), (55.625, 96), (93.025, 96), (93.025, 58), (93.025, 80.5), (55.725, 24.5), (55.725, 50)]
for x, y in domes:
    ax.add_patch(Circle((x, y), 3.2, fc="#e0b0b0", ec="#a00", lw=1))
ax.add_patch(Rectangle((89.2, 65.7), 3.6, 8.6, fc="#ffe08a", ec="#b8860b", lw=1))
ax.text(88.8, 70, "switch", ha="right", va="center", fontsize=7.5, color="#b8860b")
# battery options (all lie on the floor, z 1.6; lid underside z 12.1 -> 10.5 mm height)
ax.add_patch(Rectangle((59.3, 53.7), 30, 40, fc="#ffd6a6", ec="#e67e22", lw=2, alpha=0.8))
ax.text(74.3, 73.7, "803040 / 903040\n30 × 40 mm\n8 mm: 1000 mAh\n9 mm: ≈1100–1200 mAh", ha="center", va="center", fontsize=9, weight="bold")
ax.add_patch(Rectangle((59.1, 48.9), 30.2, 48.8, fc="none", ec="#c0392b", lw=1.6, ls="--"))
ax.text(74.2, 96.6, "largest free rectangle right of the domes: 30 × 48.8 mm", ha="center", fontsize=7.5, color="#c0392b")
ax.set_xlim(50, 99); ax.set_ylim(-1, 101); ax.set_aspect("equal")
ax.set_xlabel("x [mm]"); ax.set_ylabel("y [mm] (front → rear)")
ax.set_title("GRIND ZERO pod, top view: battery space\nheight z 1.6–12.1 (10.5 mm), cell max. ≈ 9.5 mm thick incl. swelling margin", fontsize=10)
fig.tight_layout(); fig.savefig("docs/img/battery_space.png")
print("docs/img/battery_space.png")
