import numpy as np, pandas as pd, json
from scipy import stats
# EODHD BTC-USD.CC monthly adjusted_close, 2014-09 .. 2026-11
c = [386.944,338.321,378.047,320.193,217.464,254.263,244.224,236.145,230.190,263.072,284.650,230.056,236.060,314.166,377.321,430.567,
368.767,437.697,416.729,448.318,531.386,673.337,624.681,575.472,609.735,700.972,745.691,963.743,
970.403,1179.970,1071.790,1347.890,2286.410,2480.840,2875.340,4703.390,4338.710,6468.400,10233.600,14156.400,
10221.100,10397.900,6973.530,9240.550,7494.170,6404.000,7780.44,7037.58,6625.56,6317.61,4017.268,3742.700,
3457.793,3854.785,4105.404,5350.727,8574.502,10817.156,10085.628,9630.664,8293.868,9199.585,7569.630,7193.599,
9350.529,8599.509,6438.645,8658.554,9461.059,9137.993,11323.466,11680.820,10784.492,13780.995,19625.835,29001.720,
33114.358,45137.770,58918.833,57750.177,37332.854,35040.837,41626.196,47166.688,43790.896,61318.958,57005.425,46306.446,
38483.126,43193.234,45538.677,37714.876,31792.310,19784.726,23336.896,20049.763,19431.789,20495.774,17168.566,16547.495,
23139.284,23147.353,28478.485,29268.807,27219.659,30477.251,29230.111,25931.473,26967.916,34667.779,37712.748,42265.186,
42582.606,61198.383,71333.648,60636.857,67489.612,62678.292,64619.250,58969.898,63329.498,70215.186,96449.056,93429.203,
102405.027,84373.010,82548.911,94207.311,104638.091,107135.335,115758.204,108236.710,114056.084,109556.164,90394.313,87508.828,
78621.117,66995.859,68233.313,76304.320,73579.688,58558.859,62813.746,78548.633,83553.852,77434.750,59535.660]
idx = pd.period_range("2014-09", "2026-11", freq="M"); assert len(c) == len(idx), (len(c), len(idx))
P = pd.Series(c, index=idx); r = 100 * np.log(P).diff().dropna()
win = r[r.index.month.isin([11, 12, 1, 2, 3, 4])]; summ = r[r.index.month.isin([5, 6, 7, 8, 9, 10])]
o = {}
def cmp(a, b, tag):
    t = stats.ttest_ind(a, b, equal_var=False); kw = stats.kruskal(a, b); lv = stats.levene(a, b, center="median")
    F = a.var(ddof=1) / b.var(ddof=1); pF = 2 * min(stats.f.cdf(F, len(a) - 1, len(b) - 1), stats.f.sf(F, len(a) - 1, len(b) - 1))
    tab = np.array([[(a > 0).sum(), (a <= 0).sum()], [(b > 0).sum(), (b <= 0).sum()]]); ch = stats.chi2_contingency(tab, correction=False)
    o[tag] = dict(nA=len(a), nB=len(b), meanA=float(a.mean()), meanB=float(b.mean()), medA=float(a.median()), medB=float(b.median()),
                  sdA=float(a.std()), sdB=float(b.std()), winA=float((a > 0).mean()), winB=float((b > 0).mean()),
                  t=float(t.statistic), pt=float(t.pvalue), H=float(kw.statistic), pH=float(kw.pvalue), W=float(lv.statistic), pW=float(lv.pvalue),
                  F=float(F), pF=float(pF), chi2=float(ch.statistic), pchi=float(ch.pvalue))
cmp(win, summ, "winter_vs_summer")
# election-year effect (Waggle and Agrrawal, 2018): even calendar years hold U.S. federal elections.
# Post-election winter = Nov, Dec of an even year and Jan-Apr of the following odd year
def post_elec(p): return (p.month >= 11 and p.year % 2 == 0) or (p.month <= 4 and p.year % 2 == 1)
pe = win[[post_elec(p) for p in win.index]]; npe = win[[not post_elec(p) for p in win.index]]
cmp(pe, npe, "postelection_winter_vs_other_winter")
pre = summ[[p.year % 2 == 0 for p in summ.index]]; npre = summ[[p.year % 2 == 1 for p in summ.index]]
cmp(pre, npre, "preelection_summer_vs_other_summer")
nov = r[r.index.month == 11]; o["nov"] = {str(k): float(v) for k, v in nov.items()}
o["nov_mean_ex2026"] = float(nov[:-1].mean()); o["nov_sd_ex2026"] = float(nov[:-1].std()); o["nov2026_z"] = float((nov.iloc[-1] - nov[:-1].mean()) / nov[:-1].std())
o["nov2026_pct"] = float(P["2026-11"] / P["2026-10"] - 1); o["may_oct_2026_pct"] = float(P["2026-10"] / P["2026-04"] - 1)
o["nov2026_rank"] = int((r <= r["2026-11"]).sum()); o["n_months"] = len(r)
json.dump(o, open("stats3.json", "w"), indent=1); print(json.dumps(o, indent=1))
