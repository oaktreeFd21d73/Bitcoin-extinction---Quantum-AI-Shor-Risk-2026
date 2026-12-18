import numpy as np, pandas as pd, json
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.diagnostic import het_breuschpagan, acorr_ljungbox

# EODHD adjusted_close. BTC-USD.CC daily 2026-08-31..2026-12-08, QQQ.US daily 2026-08-31..2026-12-07
btc = [78548.6328125,77403.625,77300.4765625,81271.7421875,79671.96875,79823.8671875,80350.046875,79115.8515625,78438.578125,78259.5234375,
76568.125,77173.796875,77270.46875,76838.15625,78163.3828125,75612.5078125,76150.3203125,76403.7734375,80901.4609375,81233.6796875,
81142.609375,86602.9140625,86172.28125,84383.0078125,84379.0625,84034.921875,84406.453125,84458.0859375,83502.609375,83622.4296875,
83553.8515625,84853.1015625,84497.2109375,84763.578125,86480.3046875,85786.59375,85557.5625,83275.9296875,81676.3359375,82546.3203125,
82912.2265625,83679.46875,81762.5625,83095.125,81562.4921875,82141.4609375,81500.8046875,81382.1484375,82017.6015625,81853.5390625,
82941,84011.96875,81311.890625,81074.1875,80790.8359375,80024.0078125,80006.65625,80805.078125,81267.5859375,77775.109375,
77198.2109375,77434.75,78248.453125,76677.296875,77345.046875,80405.2890625,75942.125,75746.9296875,75747.578125,74584.6484375,
75223.1484375,73720.1171875,73964.46875,71342.96875,68249.2734375,64128.05078125,65305.0625,64855.84375,64893.9453125,62987.265625,
61901.8203125,58798.98046875,60094.08984375,61161.91015625,61210.984375,59747.765625,60378.19921875,60494.7109375,59866.37109375,59321.421875,
59959.484375,59535.66015625,59621.58203125,58867.9921875,52760.890625,45358.2890625,43018.3359375,46408.94921875,47403.43359375,47297.519271208]
bidx = pd.date_range("2026-08-31", "2026-12-08", freq="D"); assert len(btc) == len(bidx)
B = pd.Series(btc, index=bidx)
qd = """2026-08-31 716.0135|2026-09-01 706.903|2026-09-02 708.5013|2026-09-03 716.9225|2026-09-04 718.2112|2026-09-08 717.6118|2026-09-09 715.5639|2026-09-10 707.9519|2026-09-11 714.1354|2026-09-14 708.4413|2026-09-15 703.8062|2026-09-16 703.986|2026-09-17 716.1733|2026-09-18 720.6986|2026-09-21 741.47|2026-09-22 747.46|2026-09-23 741.21|2026-09-24 741.1|2026-09-25 744.5|2026-09-28 736.53|2026-09-29 737.93|2026-09-30 739.77|2026-10-01 742.03|2026-10-02 749.58|2026-10-05 756.2|2026-10-06 759.66|2026-10-07 757.73|2026-10-08 747.58|2026-10-09 751.27|2026-10-12 746.04|2026-10-13 743.57|2026-10-14 728.95|2026-10-15 728|2026-10-16 709.8|2026-10-19 718.36|2026-10-20 717.63|2026-10-21 725.2|2026-10-22 704.47|2026-10-23 704.4|2026-10-26 712.2|2026-10-27 721.25|2026-10-28 725.61|2026-10-29 715.34|2026-10-30 690.49|2026-11-02 681.09|2026-11-03 685.28|2026-11-04 691.95|2026-11-05 647.05|2026-11-06 656.1|2026-11-09 679.35|2026-11-10 674.76|2026-11-11 690.38|2026-11-12 688.17|2026-11-13 679.89|2026-11-16 661.75|2026-11-17 656.95|2026-11-18 659.51|2026-11-19 645.04|2026-11-20 608.45|2026-11-23 651.03|2026-11-24 638.1|2026-11-25 633.93|2026-11-27 650.99|2026-11-30 658.15|2026-12-01 670.01|2026-12-02 666.26|2026-12-03 672.16|2026-12-04 654.41|2026-12-07 644.16"""
Q = pd.Series({pd.Timestamp(x.split()[0]): float(x.split()[1]) for x in qd.split("|")})
out = {}
# ---- drawdown facts
out["peak_date"], out["peak"] = str(B.idxmax().date()), float(B.max())
out["trough_date"], out["trough"] = str(B.idxmin().date()), float(B.min())
out["last"] = float(B.iloc[-1])
out["dd_peak_trough"] = float(B.min() / B.max() - 1); out["dd_peak_last"] = float(B.iloc[-1] / B.max() - 1)
out["dd_mar30_last"] = float(B.iloc[-1] / 66691.4453125 - 1); out["dd_jan1_last"] = float(B.iloc[-1] / 87508.046875 - 1)
out["dec2_to_trough"] = float(B["2026-12-05"] / B["2026-12-02"] - 1); out["dec2_to_last"] = float(B.iloc[-1] / B["2026-12-02"] - 1)
out["nov8_to_dec2"] = float(B["2026-12-02"] / B["2026-11-08"] - 1); out["oct5_to_nov8"] = float(B["2026-11-08"] / B["2026-10-05"] - 1)
out["qqq_oct5_to_nov8"] = float(Q["2026-11-06"] / Q["2026-10-05"] - 1); out["qqq_nov6_to_dec2"] = float(Q["2026-12-02"] / Q["2026-11-06"] - 1)
out["qqq_dec2_to_dec7"] = float(Q["2026-12-07"] / Q["2026-12-02"] - 1); out["btc_dec2_to_dec7"] = float(B["2026-12-07"] / B["2026-12-02"] - 1)
# ---- regimes on daily BTC returns
r = 100 * np.log(B).diff().dropna()
def reg(d):
    if d <= pd.Timestamp("2026-10-05"): return 0
    if d <= pd.Timestamp("2026-11-08"): return 1
    if d <= pd.Timestamp("2026-12-01"): return 2
    return 3
g = pd.Series([reg(d) for d in r.index], index=r.index)
groups = [r[g == k].values for k in range(4)]
out["regimes"] = [dict(n=len(x), mean=float(x.mean()), median=float(np.median(x)), sd=float(x.std(ddof=1)),
                       ann_vol=float(x.std(ddof=1) * np.sqrt(365)), down=float((x < 0).mean()), cum=float(x.sum())) for x in groups]
out["welch_vs0"] = [[float(s) for s in stats.ttest_ind(groups[k], groups[0], equal_var=False)] for k in (1, 2, 3)]
out["kw"] = [float(s) for s in stats.kruskal(*groups)]
out["levene"] = [float(s) for s in stats.levene(*groups, center="median")]
out["anova"] = [float(s) for s in stats.f_oneway(*groups)]
out["F_vs0"] = []
for k in (1, 2, 3):
    F = groups[k].var(ddof=1) / groups[0].var(ddof=1); n1, n0 = len(groups[k]) - 1, len(groups[0]) - 1
    out["F_vs0"].append([float(F), float(2 * min(stats.f.cdf(F, n1, n0), stats.f.sf(F, n1, n0)))])
tab = np.array([[(x < 0).sum(), (x >= 0).sum()] for x in groups])
ch = stats.chi2_contingency(tab, correction=False); out["chi2"] = [float(ch.statistic), float(ch.pvalue), int(ch.dof)]
# ---- market model on equity trading days
Bq = B.reindex(Q.index); rb = 100 * np.log(Bq).diff().dropna(); rq = 100 * np.log(Q).diff().dropna()
gq = pd.Series([reg(d) for d in rb.index], index=rb.index)
X = pd.DataFrame({"const": 1.0, "qqq": rq, "D1": (gq == 1).astype(float), "D2": (gq == 2).astype(float), "D3": (gq == 3).astype(float)})
ols = sm.OLS(rb, X).fit(); nw = sm.OLS(rb, X).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
out["mm"] = {k: dict(b=float(nw.params[k]), se=float(nw.bse[k]), t=float(nw.tvalues[k]), p=float(nw.pvalues[k])) for k in X.columns}
out["mm_n"], out["mm_r2"], out["mm_aic"] = int(ols.nobs), float(ols.rsquared), float(ols.aic)
out["mm_dw"] = float(durbin_watson(ols.resid)); bp = het_breuschpagan(ols.resid, X); out["mm_bp"] = [float(bp[0]), float(bp[1])]
lb = acorr_ljungbox(ols.resid, lags=[5]); out["mm_lb5"] = [float(lb["lb_stat"].iloc[0]), float(lb["lb_pvalue"].iloc[0])]
ols0 = sm.OLS(rb, X[["const", "qqq"]]).fit(); out["mm0_aic"] = float(ols0.aic); out["mm0_beta"] = float(ols0.params["qqq"])
# ---- implied hazard
lam0 = -np.log(1 - 1 / 6) / 9; out["lam0"] = lam0
L = {"Base": 0.30 * 0.65 + 0.70 * 0.12, "Severe": 0.60 * 0.935 + 0.40 * 0.12}
out["implied"] = {}
for lab, Dobs in (("to_last", -out["dec2_to_last"]), ("to_trough", -out["dec2_to_trough"])):
    for sc, l in L.items():
        P = Dobs / l
        out["implied"][f"{lab}_{sc}"] = dict(D=Dobs, L=l, P10=P, lam=(float(-np.log(1 - P) / 10) if P < 1 else None))
# AI acceleration: lambda(t)=lam0*exp(g t)
for gg in (0.0, 0.10, 0.20, 0.30):
    P10 = 1 - np.exp(-lam0 * 10) if gg == 0 else 1 - np.exp(-lam0 * (np.exp(gg * 10) - 1) / gg)
    out[f"P10_g{gg}"] = float(P10)
json.dump(out, open("stats2.json", "w"), indent=1)
B.to_csv("btc_daily.csv"); Q.to_csv("qqq_daily.csv")
print(json.dumps(out, indent=1))
