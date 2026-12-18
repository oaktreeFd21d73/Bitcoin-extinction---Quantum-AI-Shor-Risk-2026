import numpy as np, json
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.diagnostic import het_breuschpagan

# EODHD BTC-USD.CC adjusted_close, 22 daily observations per event (day -11 to day +10)
E = {
 "Google Willow chip|2024-12-09": [95652.465158709,97461.523712984,96449.055812773,97279.792922356,95865.301632375,96002.162144032,98768.527555345,96593.57227221,99920.714730329,99923.336619265,101236.01314035,97432.721260368,96675.433539937,101173.03264511,100042.99791501,101459.25440127,101372.96607865,104298.69579792,106029.7205861,106140.59823843,100041.5427029,97490.949982775],
 "Microsoft Majorana 1|2025-02-19": [96482.449874443,96500.09479027,97437.557262087,95747.43112959,97885.86305519,96623.869008438,97508.969903317,97580.349382101,96175.032040261,95773.384186604,95539.543603183,96635.613212353,98333.937829345,96125.544054965,96577.76154715,96273.919746557,91418.173667442,88736.173441526,84347.019721982,84704.224582283,84373.01032958,86031.912397715],
 "Gidney RSA-2048 estimate|2025-05-21": [104696.32729117,104106.35552626,102812.95325155,104169.81288185,103539.41708913,103744.64358052,103489.29171157,103191.0854777,106446.01055443,105606.18146754,106791.08966171,109678.07630954,111673.28401875,107287.79670682,107791.15754124,109035.38703273,109440.36835823,108994.64215082,107802.32453606,105641.76069838,103998.57224063,104638.091255],
 "Google Quantum Echoes|2025-10-22": [110807.87931986,115169.7639247,115271.07513679,113118.66715981,110783.16685486,108186.03847533,106467.7890625,107198.265625,108666.7109375,110588.9296875,108476.890625,107688.5859375,110069.7265625,111033.921875,111641.7265625,114472.4453125,114119.328125,112956.1640625,110055.3046875,108305.546875,109556.1640625,110064.015625],
 "Google ECC-256 estimate|2026-03-30": [69912.7890625,70522.5859375,68711.5234375,67845.2109375,70914.859375,70517.859375,71309.8828125,68791.625,66338.375,66319.6953125,65954.921875,66691.4453125,68233.3125,68078.5546875,66888.5703125,66931.1015625,67290.515625,68981.8984375,68859.828125,71940.703125,71123.359375,71767.828125],
}
out = {"events": []}
ev, ct, allr, alld, car_paths = [], [], [], [], []
for k, p in E.items():
    name, date = k.split("|")
    r = 100 * np.diff(np.log(np.array(p)))          # 21 returns, rel day -10..+10
    rel = np.arange(-10, 11)
    e = r[(rel >= 0) & (rel <= 2)]
    c = r[(rel < 0) | (rel > 2)]
    ar = r - c.mean()                                # mean-adjusted abnormal return
    car = ar[(rel >= 0) & (rel <= 2)].sum()
    car_paths.append(np.cumsum(ar[rel >= -5]))
    out["events"].append(dict(name=name, date=date, r0=float(r[rel == 0][0]), win=float(e.sum()),
                              car=float(car), ctrl_mean=float(c.mean()), ctrl_sd=float(c.std(ddof=1))))
    ev += list(e); ct += list(c); allr += list(r); alld += list(((rel >= 0) & (rel <= 2)).astype(float))
ev, ct, allr, alld = map(np.array, (ev, ct, allr, alld))
out["n_ev"], out["n_ct"] = len(ev), len(ct)
out["mean_ev"], out["mean_ct"] = float(ev.mean()), float(ct.mean())
out["med_ev"], out["med_ct"] = float(np.median(ev)), float(np.median(ct))
out["sd_ev"], out["sd_ct"] = float(ev.std(ddof=1)), float(ct.std(ddof=1))
t = stats.ttest_ind(ev, ct, equal_var=False); out["welch_t"], out["welch_p"] = float(t.statistic), float(t.pvalue)
kw = stats.kruskal(ev, ct); out["kw_H"], out["kw_p"] = float(kw.statistic), float(kw.pvalue)
lv = stats.levene(ev, ct, center="median"); out["lev_W"], out["lev_p"] = float(lv.statistic), float(lv.pvalue)
F = ev.var(ddof=1) / ct.var(ddof=1)
pF = 2 * min(stats.f.cdf(F, len(ev) - 1, len(ct) - 1), stats.f.sf(F, len(ev) - 1, len(ct) - 1))
out["F"], out["F_p"] = float(F), float(pF)
tab = np.array([[(ev < 0).sum(), (ev >= 0).sum()], [(ct < 0).sum(), (ct >= 0).sum()]])
ch = stats.chi2_contingency(tab, correction=False)
out["down_ev"], out["down_ct"] = float((ev < 0).mean()), float((ct < 0).mean())
out["chi2"], out["chi2_p"] = float(ch.statistic), float(ch.pvalue)
out["fisher_p"] = float(stats.fisher_exact(tab).pvalue)
X = sm.add_constant(alld)
ols = sm.OLS(allr, X).fit()
nw = sm.OLS(allr, X).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
out["b"], out["b_se_nw"], out["b_t_nw"], out["b_p_nw"] = float(nw.params[1]), float(nw.bse[1]), float(nw.tvalues[1]), float(nw.pvalues[1])
out["b_se_ols"] = float(ols.bse[1]); out["a"] = float(nw.params[0])
out["dw"] = float(durbin_watson(ols.resid)); out["aic"] = float(ols.aic)
bp = het_breuschpagan(ols.resid, X); out["bp_lm"], out["bp_p"] = float(bp[0]), float(bp[1])
cars = np.array([e["car"] for e in out["events"]])
tc = stats.ttest_1samp(cars, 0); out["car_mean"], out["car_t"], out["car_p"] = float(cars.mean()), float(tc.statistic), float(tc.pvalue)
out["car_paths"] = [list(map(float, c)) for c in car_paths]
json.dump(out, open("stats.json", "w"), indent=1)
for k, v in out.items():
    if k != "car_paths": print(k, v)
