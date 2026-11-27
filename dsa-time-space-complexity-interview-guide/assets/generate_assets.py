"""
Asset generator for the DSA complexity guide (blog-export palette).
Run: python generate_assets.py   ->  writes the banner and diagrams next to this script
Light-theme invariant: white canvas, no text in banners, standalone PNG.
"""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = Path(__file__).parent
OUT.mkdir(exist_ok=True)

INK, MUTED, BORDER = "#0f172a", "#64748b", "#cbd5e1"
INDIGO, INDIGO_T = "#4f46e5", "#e0e7ff"
AMBER, AMBER_T = "#d97706", "#fef3c7"
SKY_T, GREY_T = "#f0f9ff", "#f1f5f9"


def card(ax, x, y, w, h, fill="#ffffff"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                fc=fill, ec=BORDER, lw=1.2))


def loop_bounds():
    fig, ax = plt.subplots(figsize=(16, 7), facecolor="#ffffff")
    ax.set_xlim(0, 48)
    ax.set_ylim(0, 21)
    ax.axis("off")

    # ---------- Panel 1: triangular nested loops ----------
    card(ax, 0.5, 0.5, 14.5, 20, SKY_T)
    ax.text(7.75, 19.0, "Dependent nested loops", ha="center", fontsize=15, weight="bold", color=INK)
    ax.text(7.75, 17.7, "j starts at i + 1", ha="center", fontsize=11, family="monospace", color=MUTED)
    n, s, ox, oy = 6, 1.55, 3.25, 5.2
    for i in range(n):
        ax.text(ox - 0.9, oy + (n - 1 - i) * s + s / 2, f"i={i}", ha="right", va="center",
                fontsize=9, family="monospace", color=MUTED)
        for j in range(n):
            work = j > i
            ax.add_patch(Rectangle((ox + j * s, oy + (n - 1 - i) * s), s, s,
                                   fc=INDIGO_T if work else GREY_T,
                                   ec=INDIGO if work else BORDER, lw=1.2))
    for j in range(n):
        ax.text(ox + j * s + s / 2, oy + n * s + 0.35, f"{j}", ha="center", fontsize=9,
                family="monospace", color=MUTED)
    ax.text(7.75, 3.55, "15 = 5 + 4 + 3 + 2 + 1 = n(n−1)/2", ha="center", fontsize=11.5,
            family="monospace", color=INK)
    ax.text(7.75, 2.1, "O(n²) time · O(1) space", ha="center", fontsize=14, weight="bold", color=INDIGO)

    # ---------- Panel 2: halving ----------
    card(ax, 16.5, 0.5, 15, 20, "#ffffff")
    ax.text(24, 19.0, "Halving / doubling", ha="center", fontsize=15, weight="bold", color=INK)
    ax.text(24, 17.7, "i *= 2   ≡   n → n/2 → … → 1", ha="center", fontsize=11, family="monospace", color=MUTED)
    vals = [32, 16, 8, 4, 2, 1]
    maxw, left = 10.0, 19.4
    for k, v in enumerate(vals):
        y = 14.6 - k * 1.95
        w = maxw * v / 32
        ax.add_patch(Rectangle((left, y), w, 1.25, fc=INDIGO_T, ec=INDIGO, lw=1.2))
        ax.text(left - 0.3, y + 0.62, f"n={v}", ha="right", va="center", fontsize=9,
                family="monospace", color=MUTED)
        ax.text(left + w + 0.3, y + 0.62, f"halve ×{k}" if k else "start", va="center",
                fontsize=9, color=MUTED)
    ax.text(24, 3.55, "5 halvings for n = 32  =  log₂ 32", ha="center", fontsize=11.5,
            family="monospace", color=INK)
    ax.text(24, 2.1, "O(log n) time", ha="center", fontsize=14, weight="bold", color=INDIGO)

    # ---------- Panel 3: independent inputs ----------
    card(ax, 33, 0.5, 14.5, 20, "#f0fdf4")
    ax.text(40.25, 19.0, "Independent inputs", ha="center", fontsize=15, weight="bold", color=INK)
    ax.text(40.25, 17.7, "arrA has n items, arrB has m items", ha="center", fontsize=10.5,
            family="monospace", color=MUTED)
    cs, lx = 1.2, 34.0
    for k in range(7):  # arrA, n = 7
        ax.add_patch(Rectangle((lx + k * cs, 13.6), cs, cs, fc=INDIGO_T, ec=INDIGO, lw=1.2))
    for k in range(4):  # arrB, m = 4
        ax.add_patch(Rectangle((lx + k * cs, 10.6), cs, cs, fc=INDIGO_T, ec=INDIGO, lw=1.2))
    ax.text(lx + 7 * cs + 0.4, 14.35, "arrA (n)", va="center", fontsize=9, family="monospace", color=INK)
    ax.text(lx + 4 * cs + 0.4, 11.35, "arrB (m)", va="center", fontsize=9, family="monospace", color=INK)
    ax.text(40.25, 9.0, "one loop after the other:", ha="center", fontsize=10, color=MUTED)
    ax.text(40.25, 7.9, "n + m  →  O(n + m)", ha="center", fontsize=12.5, weight="bold",
            family="monospace", color=INDIGO)
    card(ax, 34.2, 3.0, 12.1, 3.6, AMBER_T)
    ax.text(40.25, 5.35, "nested instead:  n × m", ha="center", fontsize=11.5, family="monospace", color=INK)
    ax.text(40.25, 4.0, "Never collapse m into n", ha="center", fontsize=11, weight="bold", color=AMBER)

    fig.savefig(OUT / "loop-bounds-comparison.png", dpi=150, facecolor="#ffffff", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def _canvas(w=16, h=7, xl=48, yl=21):
    fig, ax = plt.subplots(figsize=(w, h), facecolor="#ffffff")
    ax.set_xlim(0, xl)
    ax.set_ylim(0, yl)
    ax.axis("off")
    return fig, ax


def _save(fig, name, facecolor="#ffffff"):
    fig.savefig(OUT / name, dpi=150, facecolor=facecolor, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def _cells(ax, x, y, vals, cs=1.5, hi=()):
    for k, v in enumerate(vals):
        on = k in hi
        ax.add_patch(Rectangle((x + k * cs, y), cs, cs, fc=INDIGO_T if on else "#ffffff",
                               ec=INDIGO if on else BORDER, lw=1.2))
        ax.text(x + k * cs + cs / 2, y + cs / 2, str(v), ha="center", va="center",
                fontsize=9, family="monospace", color=INK)


def amortized():
    fig, ax = _canvas(16, 8, 48, 24)
    card(ax, 0.5, 12.5, 47, 11, SKY_T)
    ax.text(24, 22.0, "Sliding window: while inside for", ha="center", fontsize=15, weight="bold", color=INK)
    vals = [2, 7, 1, 8, 3, 9, 4, 6, 5, 0]
    cs, x0, y0 = 2.2, 6.5, 17.0
    _cells(ax, x0, y0, vals, cs, hi=range(3, 8))
    for k in range(len(vals)):
        ax.text(x0 + k * cs + cs / 2, y0 + cs + 0.35, str(k), ha="center", fontsize=8.5,
                family="monospace", color=MUTED)
    lx = x0 + 3 * cs + cs / 2
    rx = x0 + 7 * cs + cs / 2
    ax.annotate("", xy=(lx, y0 - 0.2), xytext=(lx, y0 - 1.5),
                arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.8))
    ax.text(lx, y0 - 2.3, "left", ha="center", fontsize=11, family="monospace", color=AMBER, weight="bold")
    ax.annotate("", xy=(rx, y0 - 0.2), xytext=(rx, y0 - 1.5),
                arrowprops=dict(arrowstyle="-|>", color=INDIGO, lw=1.8))
    ax.text(rx, y0 - 2.3, "right", ha="center", fontsize=11, family="monospace", color=INDIGO, weight="bold")
    ax.text(31.5, 20.2, "right: n moves", fontsize=11, family="monospace", color=MUTED)
    ax.text(31.5, 18.8, "left: only moves forward,", fontsize=11, family="monospace", color=MUTED)
    ax.text(31.5, 17.4, "≤ n moves in total", fontsize=11, family="monospace", color=MUTED)
    ax.text(24, 13.1, "≤ 2n pointer moves  →  O(n) amortized, not O(n²)", ha="center", fontsize=12.5,
            weight="bold", family="monospace", color=INDIGO)

    n = 8
    card(ax, 0.5, 0.5, 23, 11, "#ffffff")
    ax.text(12, 10.0, "Java  s += c  inside a loop", ha="center", fontsize=13.5, weight="bold", color=INK)
    ax.text(12, 8.7, "each += copies the whole string", ha="center", fontsize=10, color=MUTED)
    for k in range(n):
        ax.add_patch(Rectangle((2.6 + k * 2.4, 2.8), 1.9, 0.6 * (k + 1), fc=AMBER_T, ec=AMBER, lw=1.2))
    ax.text(12, 1.5, "copies: 1 + 2 + … + n  →  O(n²)", ha="center", fontsize=10.5,
            family="monospace", color=INK)

    card(ax, 24.5, 0.5, 23, 11, "#f0fdf4")
    ax.text(36, 10.0, "StringBuilder  /  C++ s += c", ha="center", fontsize=13.5, weight="bold", color=INK)
    ax.text(36, 8.7, "buffer grows by doubling", ha="center", fontsize=10, color=MUTED)
    for k in range(n):
        ax.add_patch(Rectangle((26.6 + k * 2.4, 2.8), 1.9, 0.6, fc=INDIGO_T, ec=INDIGO, lw=1.2))
    ax.text(36, 1.5, "amortized O(1) append  →  O(n) total", ha="center", fontsize=10.5,
            family="monospace", color=INK)
    _save(fig, "amortized-and-hidden-costs.png")


def _tree(ax, cx, top, depth, dx, dy, path_hl=True, fill=INDIGO_T, edge=INDIGO):
    pts = {}

    def rec(x, y, d, spread, on):
        pts[(x, y)] = on
        if d == depth:
            return
        for sgn in (-1, 1):
            nx, ny = x + sgn * spread, y - dy
            ax.plot([x, nx], [y - 0.4, ny + 0.4], color=BORDER, lw=1.4, zorder=1)
            rec(nx, ny, d + 1, spread / 2, on and sgn == -1 and path_hl)

    rec(cx, top, 0, dx, True)
    for (x, y), on in pts.items():
        ax.add_patch(plt.Circle((x, y), 0.42, fc=fill if on else "#ffffff", ec=edge if on else BORDER,
                                lw=1.4, zorder=2))
    return pts


def recursion():
    fig, ax = _canvas(16, 10, 48, 30)
    card(ax, 0.5, 15.5, 23, 14, SKY_T)
    ax.text(12, 28.0, "Balanced tree: stack = height", ha="center", fontsize=13.5, weight="bold", color=INK)
    _tree(ax, 12, 25.6, 3, 5.2, 2.3)
    ax.text(12, 16.6, "h = log n  →  O(log n) stack", ha="center", fontsize=11.5, weight="bold",
            family="monospace", color=INDIGO)

    card(ax, 24.5, 15.5, 23, 14, "#ffffff")
    ax.text(36, 28.0, "Skewed tree: stack = n", ha="center", fontsize=13.5, weight="bold", color=INK)
    px = py = None
    for k in range(5):
        x, y = 33.5 + k * 1.3, 25.6 - k * 1.7
        if k:
            ax.plot([px, x], [py - 0.4, y + 0.4], color=BORDER, lw=1.4, zorder=1)
        ax.add_patch(plt.Circle((x, y), 0.42, fc=INDIGO_T, ec=INDIGO, lw=1.4, zorder=2))
        px, py = x, y
    ax.text(36, 16.6, "h = n  →  O(n) stack", ha="center", fontsize=11.5, weight="bold",
            family="monospace", color=AMBER)

    card(ax, 0.5, 0.5, 23, 14, "#f0fdf4")
    ax.text(12, 13.0, "Subsets: 2ⁿ leaves", ha="center", fontsize=13.5, weight="bold", color=INK)
    pts = _tree(ax, 12, 10.8, 3, 5.2, 1.9, path_hl=False)
    for (x, y) in pts:
        if y < 5:
            ax.add_patch(Rectangle((x - 0.55, y - 1.15), 1.1, 0.5, fc=AMBER_T, ec=AMBER, lw=1.0, zorder=3))
    ax.text(12, 2.9, "each leaf copies a list: O(n)", ha="center", fontsize=10, color=MUTED)
    ax.text(12, 1.5, "O(n · 2ⁿ) time · O(n) stack", ha="center", fontsize=11.5, weight="bold",
            family="monospace", color=INDIGO)

    card(ax, 24.5, 0.5, 23, 14, "#ffffff")
    ax.text(36, 13.0, "DP: states × work per state", ha="center", fontsize=13.5, weight="bold", color=INK)
    rows, cols, cs, gx, gy = 4, 5, 1.9, 36.0, 4.8
    for r in range(rows):
        for c in range(cols):
            act = (r, c) == (2, 3)
            dep = (r, c) in {(1, 3), (2, 2)}
            ax.add_patch(Rectangle((gx + c * cs - cols * cs / 2, gy + (rows - 1 - r) * cs), cs, cs,
                                   fc=INDIGO_T if act else (AMBER_T if dep else "#ffffff"),
                                   ec=INDIGO if act else (AMBER if dep else BORDER), lw=1.3))
    ox = gx - cols * cs / 2
    ax.annotate("", xy=(ox + 3 * cs + cs / 2, gy + 1 * cs + cs * 0.75),
                xytext=(ox + 3 * cs + cs / 2, gy + 2 * cs + cs * 0.5),
                arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.6, linestyle="--"))
    ax.annotate("", xy=(ox + 3 * cs + cs * 0.2, gy + 1 * cs + cs / 2),
                xytext=(ox + 2 * cs + cs * 0.5, gy + 1 * cs + cs / 2),
                arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.6, linestyle="--"))
    ax.text(36, 3.0, "20 states × O(1) transition", ha="center", fontsize=10, color=MUTED)
    ax.text(36, 1.5, "time = states × work · space = states", ha="center", fontsize=11, weight="bold",
            family="monospace", color=INDIGO)
    _save(fig, "recursion-tree-and-stack.png")


def space_accounting():
    fig, ax = _canvas(16, 6.5, 48, 19.5)
    boxes = [
        (0.5, "Input space", "not counted", GREY_T, BORDER, MUTED,
         ["int[] nums", "graph / grid", "String s"]),
        (16.5, "Auxiliary space", "always counted", INDIGO_T, INDIGO, INDIGO,
         ["call stack frames", "HashMap / visited[]", "extra arrays, copies"]),
        (32.5, "Output space", "excluded unless asked", GREY_T, BORDER, MUTED,
         ["result list", "returned array"]),
    ]
    for x, title, tag, fill, edge, col, items in boxes:
        ax.add_patch(FancyBboxPatch((x, 3.2), 15, 14, boxstyle="round,pad=0,rounding_size=0.12",
                                    fc=fill, ec=edge, lw=1.6))
        ax.text(x + 7.5, 15.4, title, ha="center", fontsize=14.5, weight="bold", color=INK)
        ax.text(x + 7.5, 13.5, tag, ha="center", fontsize=11, weight="bold", color=col)
        for k, it in enumerate(items):
            ax.text(x + 7.5, 10.4 - k * 2.4, it, ha="center", fontsize=10.5, family="monospace", color=INK)
    ax.text(24, 1.2, "Space complexity = auxiliary space only. State it before the interviewer asks.",
            ha="center", fontsize=11.5, weight="bold", family="monospace", color=INK)
    _save(fig, "space-accounting-boundaries.png")


def banner():
    import numpy as np
    fig, ax = plt.subplots(figsize=(16, 9), facecolor="#f8fafc")
    ax.set_facecolor("#f8fafc")
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")
    for g in range(0, 17):
        ax.plot([g, g], [0, 9], color="#e2e8f0", lw=0.8, zorder=0)
    for g in range(0, 10):
        ax.plot([0, 16], [g, g], color="#e2e8f0", lw=0.8, zorder=0)
    x = np.linspace(1, 15, 200)
    ax.plot(x, 1.2 + 0.035 * (x - 1) ** 2, color=AMBER, lw=5, solid_capstyle="round", zorder=3)
    ax.plot(x, 1.2 + 0.5 * (x - 1), color=INDIGO, lw=5, solid_capstyle="round", zorder=3)
    ax.plot(x, 1.2 + 1.6 * np.log2(x), color="#94a3b8", lw=4, solid_capstyle="round", zorder=3)
    for k in range(5):
        hot = k == 2
        ax.add_patch(FancyBboxPatch((2.2 + k * 1.1, 7.0), 0.85, 0.85, boxstyle="round,pad=0,rounding_size=0.1",
                                    fc=AMBER_T if hot else INDIGO_T, ec=AMBER if hot else INDIGO, lw=2, zorder=2))
    ax.add_patch(plt.Circle((9.0, 7.43), 0.35, fc=AMBER, ec="none", zorder=2))
    _save(fig, "banner.png", facecolor="#f8fafc")


if __name__ == "__main__":
    for fn in (loop_bounds, amortized, recursion, space_accounting, banner):
        fn()
    print("wrote assets to", OUT)
