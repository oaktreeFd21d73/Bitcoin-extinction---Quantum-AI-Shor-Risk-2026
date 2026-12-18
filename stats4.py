import sys, re, numpy as np, pandas as pd, json
from scipy import stats
d = pd.read_csv(sys.argv[1], low_memory=False)
g = d[d.PERMNO == 25288].copy(); g["dt"] = pd.to_datetime(g.DlyCalDt); g = g.sort_values("dt")
print(g.DlyRet.isna().sum(), len(g), g.dt.min(), g.dt.max())
g["m"] = g.dt.dt.to_period("M")
crsp = g.groupby("m").DlyRet.apply(lambda x: 100 * np.log1p(x).sum())
cnt = g.groupby("m").size()
src = open("stats3.py").read(); c = eval(re.search(r"c = (\[.*?\])\nidx", src, re.S).group(1))
P = pd.Series(c, index=pd.period_range("2014-09", "2026-11", freq="M")); eod = 100 * np.log(P).diff()
df = pd.DataFrame({"crsp": crsp, "eodhd": eod}).dropna(); df = df[df.index >= "2024-08"]
print(df.round(2).to_string()); print(cnt.to_string())
o = dict(n=len(df), corr=float(df.corr().iloc[0, 1]), mean_crsp=float(df.crsp.mean()), mean_eod=float(df.eodhd.mean()),
         mean_diff=float((df.crsp - df.eodhd).mean()), sd_diff=float((df.crsp - df.eodhd).std()), mad=float((df.crsp - df.eodhd).abs().mean()))
t = stats.ttest_rel(df.crsp, df.eodhd); w = stats.wilcoxon(df.crsp, df.eodhd); lv = stats.levene(df.crsp, df.eodhd, center="median")
sl = stats.linregress(df.eodhd, df.crsp)
o.update(t=float(t.statistic), pt=float(t.pvalue), wil_p=float(w.pvalue), lev_p=float(lv.pvalue), slope=float(sl.slope), intercept=float(sl.intercept), r2=float(sl.rvalue**2),
         sign_agree=float((np.sign(df.crsp) == np.sign(df.eodhd)).mean()))
json.dump(o, open("stats4.json", "w"), indent=1); print(json.dumps(o, indent=1))
