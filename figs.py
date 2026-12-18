import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 300, "figure.dpi": 100})
BLUE, ORANGE, GRAY, RED, GREEN, INK = "#222222", "#777777", "#999999", "#000000", "#555555", "#111111"

def box(ax, x, y, w, h, text, fc="#f2f2f2", ec=BLUE, fs=8, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.1))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK, fontweight="bold" if bold else "normal")

def arrow(ax, x1, y1, x2, y2, color=INK, ls="-", label=None, lx=0, ly=0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1, ls=ls, shrinkA=0, shrinkB=0))
    if label:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, ha="center", va="center", fontsize=7.5, color=color)

# ---------- Figure 1: key chain and attack points ----------
fig, ax = plt.subplots(figsize=(7.4, 3.9)); ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis("off")
xs = [1.1, 3.7, 6.3, 8.9]; y = 4.2; w, h = 1.75, 0.9
box(ax, xs[0], y, w, h, "Private key k\n(256-bit secret)", bold=True, fs=7.6)
box(ax, xs[1], y, w, h, "Public key Q = kG\n(elliptic curve)", fs=7.6)
box(ax, xs[2], y, w, h, "Address\n(hash of Q)", fs=8)
box(ax, xs[3], y, w, h, "Coins recorded\non the blockchain", fs=7.6)
for i, lab in enumerate(["one-way\ncurve math", "one-way\nhash", "locks\ncoins"]):
    arrow(ax, xs[i] + w / 2 + 0.04, y, xs[i + 1] - w / 2 - 0.04, y, label=lab, ly=0.82)
box(ax, xs[1], 2.3, 2.4, 1.0, "Shor's algorithm\nrecovers k from Q", fc="#d0d0d0", ec=RED, bold=True, fs=8)
box(ax, xs[2], 2.3, 2.4, 1.0, "Grover's algorithm\nhalves hash strength only", fc="#f5f5f5", ec=GRAY, fs=7.4)
arrow(ax, xs[1], 2.84, xs[1], y - h / 2 - 0.05, color=RED)
arrow(ax, xs[1] - 1.2, 2.5, xs[0] + 0.3, y - h / 2 - 0.05, color=RED, ls="--", label="key forged", lx=-0.55, ly=-0.25)
arrow(ax, xs[2], 2.84, xs[2], y - h / 2 - 0.05, color=GRAY, ls="--")
box(ax, 5.0, 0.65, 8.6, 0.8,
    "Q becomes public when coins are spent, when an address is reused, or by design\n"
    "in early pay-to-public-key outputs and Taproot outputs", fc="#e6e6e6", ec=ORANGE, fs=8)
arrow(ax, xs[1], 1.07, xs[1], 1.78, color=ORANGE)
fig.savefig("fig/fig1.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ---------- Figure 2: resource estimates ----------
fig, ax = plt.subplots(figsize=(6.6, 3.9))
rsa = [(2012, 1e9, "Fowler et al."), (2021, 2e7, "Gidney and Ekerå"), (2025, 1e6, "Gidney")]
ecc = [(2022, 3.17e8, "Webber et al. (1 hour)"), (2022, 1.3e7, "Webber et al. (1 day)"),
       (2023, 9e6, "Litinski"), (2026, 5e5, "Babbush et al.")]
ax.plot([a for a, b, c in rsa], [b for a, b, c in rsa], "-o", color="black", lw=1.6, ms=6, label="RSA-2048 (factoring)")
ax.scatter([a for a, b, c in ecc], [b for a, b, c in ecc], facecolor="white", edgecolor="black", linewidth=1.2, marker="s", s=40, zorder=3,
           label="ECC-256 (Bitcoin signatures)")
ax.plot([2022, 2023, 2026], [1.3e7, 9e6, 5e5], "--", color="#555555", lw=1.4)
off = {"Fowler et al.": (6, 6), "Gidney and Ekerå": (-8, -14), "Gidney": (-8, -13), "Webber et al. (1 hour)": (-6, 7),
       "Webber et al. (1 day)": (3, 9), "Litinski": (8, -4), "Babbush et al.": (-8, -13)}
for a, b, c in rsa + ecc:
    dx, dy = off[c]
    ax.annotate(c, (a, b), textcoords="offset points", xytext=(dx, dy), fontsize=7.5, color=INK,
                ha="left" if dx > 0 else "right")
ax.axhline(1.2e3, color="#666666", ls=":", lw=1.3)
ax.text(2012.1, 1.7e3, "Largest machines in 2026: about 1,000 to 1,200 physical qubits", fontsize=7.5, color="#444444")
ax.set_yscale("log"); ax.set_ylim(3e2, 5e9); ax.set_xlim(2011.5, 2027)
ax.set_xlabel("Year of estimate"); ax.set_ylabel("Physical qubits required (log scale)")
ax.grid(axis="y", color="#e0e0e0", lw=0.6); ax.legend(frameon=False, loc=(0.03, 0.2), fontsize=8)
fig.savefig("fig/fig2.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ---------- Figure 3: exposure ----------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw={"width_ratios": [1.25, 1]})
parts = [("Exposed and dormant", 2.3, "#111111"), ("Exposed, can migrate", 3.7, "#6e6e6e"), ("Key not exposed", 14.0, "#c4c4c4")]
left = 0
for lab, v, col in parts:
    a1.barh([0], [v], left=left, color=col, edgecolor="white", height=0.5)
    a1.text(left + v / 2, 0, f"{v:.1f}M", ha="center", va="center", color="black" if col == "#c4c4c4" else "white", fontsize=9, fontweight="bold")
    a1.text(left + v / 2, 0.42 if lab != "Exposed, can migrate" else -0.42, lab, ha="center", va="center", fontsize=8, color=INK)
    left += v
a1.set_ylim(-0.8, 0.8); a1.set_yticks([]); a1.set_xlabel("Bitcoin supply (million BTC)"); a1.spines["left"].set_visible(False)
a1.set_title("(a) Decomposition of supply", fontsize=9, loc="left")
src = ["Gershteyn and\nAlber (2026)", "Lopp et al.\n(2026)", "Babbush et al.\n(2026)"]; val = [30, 34, 34.5]
a2.bar(src, val, color=["#8c8c8c"] * 3, edgecolor="black", linewidth=0.6, width=0.55)
for i, v in enumerate(["30%", "over 34%", "6.9M BTC\n(about 35%)"]):
    a2.text(i, val[i] + 1, v, ha="center", va="bottom", fontsize=8)
a2.set_ylim(0, 48); a2.set_ylabel("Supply with exposed public key (%)"); a2.tick_params(axis="x", labelsize=7.5)
a2.set_title("(b) Exposure estimates by source", fontsize=9, loc="left")
fig.tight_layout(); fig.savefig("fig/fig3.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ---------- Figure 4: transmission flowchart ----------
fig, ax = plt.subplots(figsize=(7.2, 5.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 8.2); ax.axis("off")
box(ax, 5, 7.6, 6.6, 0.8, "Cryptographically relevant quantum computer arrives\n(arrival intensity λ)", fc="#d0d0d0", ec=RED, bold=True)
box(ax, 2.5, 6.0, 4.3, 0.95, "At-rest attack\nkeys already on chain, no time limit", fc="#e6e6e6", ec=ORANGE)
box(ax, 7.5, 6.0, 4.3, 0.95, "On-spend attack\nkey derived while a payment waits", fc="#e6e6e6", ec=ORANGE)
arrow(ax, 4.0, 7.18, 2.8, 6.5); arrow(ax, 6.0, 7.18, 7.2, 6.5)
box(ax, 5, 4.45, 4.6, 0.8, "Was migration to post-quantum\nsignatures completed in time?", fc="#f2f2f2", ec=BLUE, bold=True)
arrow(ax, 2.8, 5.5, 4.2, 4.88); arrow(ax, 7.2, 5.5, 5.8, 4.88)
box(ax, 2.5, 2.75, 4.4, 1.15, "Yes (probability 1 − π)\nOnly dormant exposed coins are taken\nLost supply returns to the float", fc="#ffffff", ec=GREEN)
box(ax, 7.5, 2.75, 4.4, 1.15, "No (probability π)\nAll exposed coins are at risk\nOwnership records lose credibility", fc="#d0d0d0", ec=RED)
arrow(ax, 4.0, 4.03, 2.8, 3.36); arrow(ax, 6.0, 4.03, 7.2, 3.36)
box(ax, 2.5, 0.85, 4.4, 0.95, "Bounded loss\nsupply shock of size $\\alpha_d$", fc="#ffffff", ec=GREEN, bold=True)
box(ax, 7.5, 0.85, 4.4, 0.95, "Extinction-type loss\ntheft $\\alpha_e$ plus confidence loss $\\kappa$", fc="#d0d0d0", ec=RED, bold=True)
arrow(ax, 2.5, 2.15, 2.5, 1.36); arrow(ax, 7.5, 2.15, 7.5, 1.36)
fig.savefig("fig/fig4.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ---------- Figure 5: model ----------
lam = -np.log(1 - 1 / 6) / 9
def D(T, pi, ad, ae, kap, lam=lam):
    lF = ae + (1 - ae) * kap
    return (1 - np.exp(-lam * T)) * (pi * lF + (1 - pi) * ad)
sc = {"Low": (0.10, 0.12, 0.30, 0.25), "Base": (0.30, 0.12, 0.30, 0.50), "Severe": (0.60, 0.12, 0.35, 0.90)}
T = np.linspace(0, 25, 200)
fig, ax = plt.subplots(figsize=(6.4, 3.7))
for (k, v), ls in zip(sc.items(), [":", "--", "-"]):
    ax.plot(T, 100 * D(T, *v), color="black", lw=1.8, ls=ls)
    ax.text(25.3, 100 * D(25, *v), k, color="black", va="center", fontsize=8.5)
ax.set_xlim(0, 28); ax.set_ylim(0, 30); ax.set_xlabel("Horizon T (years from 2026)")
ax.set_ylabel("Expected quantum discount D(T), %"); ax.grid(axis="y", color="#e0e0e0", lw=0.6)
fig.savefig("fig/fig5.png", bbox_inches="tight", facecolor="white"); plt.close(fig)
model = {"lambda": lam}
for k, v in sc.items():
    pi, ad, ae, kap = v
    lF = ae + (1 - ae) * kap
    model[k] = dict(pi=pi, ad=ad, ae=ae, kappa=kap, lF=lF, D5=D(5, *v), D10=D(10, *v), D25=D(25, *v),
                    spread_bp=1e4 * lam * (pi * lF + (1 - pi) * ad))
json.dump(model, open("model.json", "w"), indent=1); print(json.dumps(model, indent=1))

# ---------- Figure 6: CAR paths ----------
st = json.load(open("stats.json"))
fig, ax = plt.subplots(figsize=(6.6, 3.8)); rel = np.arange(-5, 11)
P = np.array(st["car_paths"])
cols = [("-", "#8a8a8a"), ("--", "#555555"), (":", "#333333"), ("-.", "#777777"), ((0, (5, 1, 1, 1, 1, 1)), "#444444")]
for p, e, (ls, col) in zip(P, st["events"], cols):
    ax.plot(rel, p, color=col, lw=1.1, ls=ls, label=f'{e["name"]} ({e["date"]})')
ax.plot(rel, P.mean(axis=0), color="black", lw=2.6, label="Average of five events")
ax.axvspan(-0.5, 2.5, color="#ececec", zorder=0); ax.axhline(0, color=INK, lw=0.6)
ax.text(1.0, ax.get_ylim()[1] * 0.93, "event\nwindow", ha="center", va="top", fontsize=7.5, color="#444444")
ax.set_xlabel("Days relative to announcement"); ax.set_ylabel("Cumulative abnormal return, %")
ax.legend(frameon=False, fontsize=7, loc="lower left", ncol=2, bbox_to_anchor=(0, 1.0))
fig.savefig("fig/fig6.png", bbox_inches="tight", facecolor="white"); plt.close(fig)
