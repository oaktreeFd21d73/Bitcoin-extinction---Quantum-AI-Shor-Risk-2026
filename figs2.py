import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq
exec(open("figs.py").read().split("# ---------- Figure 1")[0])   # shared style and helpers

B = pd.read_csv("btc_daily.csv", index_col=0, parse_dates=True).iloc[:, 0]
Q = pd.read_csv("qqq_daily.csv", index_col=0, parse_dates=True).iloc[:, 0]
fig, ax = plt.subplots(figsize=(7.0, 4.0))
spans = [("2026-08-31", "2026-10-05", "#ffffff", "Baseline"), ("2026-10-06", "2026-11-08", "#f0f0f0", "AI agent\nbreach wave"),
         ("2026-11-09", "2026-12-01", "#dcdcdc", "Cryptanalysis\nnews"), ("2026-12-02", "2026-12-08", "#bdbdbd", "Official\nwarning")]
for a, b, c, lab in spans:
    ax.axvspan(pd.Timestamp(a), pd.Timestamp(b) + pd.Timedelta(days=1), color=c, zorder=0)
    mid = pd.Timestamp(a) + (pd.Timestamp(b) - pd.Timestamp(a)) / 2
    ax.text(mid if lab != "Official\nwarning" else pd.Timestamp("2026-12-05"), 116.5, lab, ha="center", va="top", fontsize=7.3, color=INK)
ax.plot(B.index, 100 * B / B.iloc[0], color="black", lw=1.9, label="Bitcoin (BTC-USD)")
ax.plot(Q.index, 100 * Q / Q.iloc[0], color="#555555", lw=1.3, ls="--", label="Nasdaq-100 ETF (QQQ)")
def note(d, txt, dy, dx=0):
    y = 100 * B[d] / B.iloc[0]
    ax.annotate(txt, (pd.Timestamp(d), y), xytext=(pd.Timestamp(d) + pd.Timedelta(days=dx), y + dy), fontsize=7, color=INK, ha="center",
                arrowprops=dict(arrowstyle="-", color=GRAY, lw=0.7))
ax.annotate("Dec 5 close: $43,018", (pd.Timestamp("2026-12-05"), 100 * B["2026-12-05"] / B.iloc[0]), xytext=(pd.Timestamp("2026-11-19"), 52), fontsize=7.5, color=INK, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=GRAY, lw=0.7))
ax.set_ylim(45, 118); ax.set_ylabel("Index, August 31, 2026 = 100"); ax.set_xlim(B.index[0], pd.Timestamp("2026-12-10"))
ax.legend(frameon=False, fontsize=8, loc="lower left"); ax.grid(axis="y", color="#e0e0e0", lw=0.6)
import matplotlib.dates as mdates
ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
fig.savefig("fig/fig7.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ---------- Figure 8: AI channels flowchart ----------
fig, ax = plt.subplots(figsize=(7.2, 4.9)); ax.set_xlim(0, 10); ax.set_ylim(0, 7.2); ax.axis("off")
box(ax, 5, 6.6, 5.0, 0.75, "Frontier AI models and autonomous agents", fc="#f2f2f2", ec=BLUE, bold=True)
xs = [1.7, 5.0, 8.3]
txt = ["Channel 1: Research\nAI finds cheaper quantum\nand classical attacks",
       "Channel 2: Execution\nAgent swarms automate\nintrusion at machine speed",
       "Channel 3: Defense\nAI also weakens candidate\npost-quantum schemes"]
for x, t in zip(xs, txt):
    box(ax, x, 4.75, 3.05, 1.2, t, fc="#e6e6e6", ec=ORANGE, fs=7.8); arrow(ax, 5 + (x - 5) * 0.45, 6.2, x, 5.38)
eff = ["Arrival intensity λ rises\nwith growth rate g", "Salience of breach risk rises\nOn-spend attacks scale", "Migration failure\nprobability π rises"]
for x, t in zip(xs, eff):
    box(ax, x, 2.75, 3.05, 0.95, t, fc="#d0d0d0", ec=RED, fs=7.8); arrow(ax, x, 4.13, x, 3.25)
box(ax, 5, 0.85, 6.4, 0.9, "Higher expected discount D(T)\nRepricing of Bitcoin in November and December 2026", fc="#d0d0d0", ec=RED, bold=True)
for x in xs: arrow(ax, x, 2.26, 5 + (x - 5) * 0.55, 1.32)
fig.savefig("fig/fig8.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

lam0 = -np.log(5 / 6) / 9
f = lambda g, P: 1 - np.exp(-lam0 * (np.exp(g * 10) - 1) / g) - P
for P in (0.3227, 0.4421, 0.7045): print(P, round(brentq(f, 1e-6, 2, args=(P,)), 3))

# ---------- Figure 9: 3D surface of the ten-year discount ----------
from matplotlib import cm
from matplotlib.colors import LinearSegmentedColormap
pi_g, g_g = np.meshgrid(np.linspace(0, 1, 41), np.linspace(1e-6, 0.30, 41))
P10 = 1 - np.exp(-lam0 * (np.exp(g_g * 10) - 1) / g_g)
Z = 100 * P10 * (pi_g * 0.65 + (1 - pi_g) * 0.12)
greys = LinearSegmentedColormap.from_list("g", cm.Greys(np.linspace(0.12, 0.85, 64)))
fig = plt.figure(figsize=(6.6, 5.0)); ax = fig.add_subplot(111, projection="3d")
ax.plot_surface(pi_g, g_g, Z, cmap=greys, edgecolor="black", linewidth=0.25, rstride=2, cstride=2, antialiased=True)
zb = 100 * (1 - np.exp(-lam0 * 10)) * (0.30 * 0.65 + 0.70 * 0.12)
ax.scatter([0.30], [0.0], [zb], color="black", s=28, depthshade=False, zorder=10)
ax.text(0.30, 0.0, zb + 5.5, "Base case\n5.1%", fontsize=7.5, ha="center", color="black", zorder=11)
ax.set_xlabel("Probability of migration failure π", labelpad=6); ax.set_ylabel("Growth rate of arrival intensity g", labelpad=6)
ax.set_zlabel("Ten-year discount D(10), %", labelpad=4); ax.view_init(elev=24, azim=-128); ax.set_zlim(0, 50)
for axis in (ax.xaxis, ax.yaxis, ax.zaxis): axis.pane.set_facecolor("white"); axis.pane.set_edgecolor("#999999")
ax.tick_params(labelsize=8)
fig.savefig("fig/fig9.png", bbox_inches="tight", facecolor="white", pad_inches=0.25); plt.close(fig)
print("corner", Z.max(), "g.3 pi.6", 100*(1-np.exp(-lam0*(np.exp(3)-1)/0.3))*(0.6*0.65+0.4*0.12))
