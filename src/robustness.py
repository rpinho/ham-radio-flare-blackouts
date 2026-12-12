"""Exploratory robustness checks (not pre-registered): cycle split, frequency exponent of F50,
D-RAP comparison, sensitivity to the effect window. -> results/ROBUSTNESS.json"""
import pandas as pd, numpy as np, os, json, sys
from scipy import stats
sys.path.insert(0, os.path.dirname(__file__))
import analyze as A   # re-uses tables; prints its summary again
R = A.R; fl = A.fl; sel = A.sel; f50 = A.f50
out = {}
# 1. cycle split
for name, d in [('cycle24_2009_2019', fl[fl.peak < '2020-01-01']), ('cycle25_2020_2026', fl[fl.peak >= '2020-01-01'])]:
    out[name] = {A.BN[b]: dict(zip(['F50', 'slope', 'n'], f50(sel(d, b, 'DAY')))) for b in [7, 14, 21, 28]}
# 2. frequency exponent: log F50 = a + k log f
F = A.out['P2']['F50']; bands = ['80m', '40m', '30m', '20m', '17m', '15m', '10m']; fm = [3.6, 7.04, 10.14, 14.1, 18.1, 21.1, 28.1]
k, a = np.polyfit(np.log10(fm), np.log10([F[b]['F50'] for b in bands]), 1)
rng = np.random.default_rng(2); ks = []
for _ in range(500):
    y = [10 ** np.random.default_rng(rng.integers(1e9)).normal(np.log10(F[b]['F50']), (np.log10(F[b]['hi']) - np.log10(F[b]['lo'])) / 3.92) for b in bands]
    ks.append(np.polyfit(np.log10(fm), np.log10(y), 1)[0])
out['F50_freq_exponent'] = dict(k=k, lo=np.percentile(ks, 2.5), hi=np.percentile(ks, 97.5),
                                note='F50 ~ f^k; D-RAP HAF rule implies log10 F = (f-65)/10, i.e. exponential in f')
out['drap_ratio_F50_over_1dB'] = {b: F[b]['F50'] / F[b]['drap_1dB'] for b in bands}
# 3. per-SZA F50 on 20 m
out['F50_20m_by_sza'] = {g: dict(zip(['F50', 'slope', 'n'], f50(sel(fl, 14, g)))) for g in ['D01', 'D2', 'D3']}
# 4. blackout depth by solar cycle at fixed class (X1-3, 20 m)
x = sel(fl, 14, 'DAY'); x = x[(x.peak_flux >= 1e-4) & (x.peak_flux < 3e-4)]
out['X1_3_20m_by_cycle'] = dict(c24=x[x.peak < '2020'].D.median(), n24=int((x.peak < '2020').sum()),
                                c25=x[x.peak >= '2020'].D.median(), n25=int((x.peak >= '2020').sum()))
json.dump(out, open(os.path.join(R, 'ROBUSTNESS.json'), 'w'), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))

# 5. referee R1 M1: exponent without 80 m and leave-one-band-out (misfit-aware)
lf = np.log10(fm); lF = np.log10([F[b]['F50'] for b in bands])
k_no80 = np.polyfit(lf[1:], lF[1:], 1)[0]
lobo = {bands[i]: float(np.polyfit(np.delete(lf, i), np.delete(lF, i), 1)[0]) for i in range(len(bands))}
resid = lF - np.polyval(np.polyfit(lf, lF, 1), lf)
out['F50_freq_exponent_referee'] = dict(k_all=k, k_without_80m=k_no80, leave_one_band_out=lobo,
    residuals_dex=dict(zip(bands, resid.round(3).tolist())), rms_dex=float(np.sqrt(np.mean(resid ** 2))),
    slope_dex_per_MHz_40_10m=float(np.polyfit(fm[1:], lF[1:], 1)[0]))
# referee m2: quiet-time FPR reweighted to the M+ year mix
qq = sel(A.q, 14, 'DAY').copy(); qq['y'] = qq.peak.dt.year
mm = sel(fl[fl.kind == 'M+'], 14, 'DAY').peak.dt.year.value_counts(normalize=True)
fy = qq.groupby('y').D.apply(lambda s: (s >= 0.5).mean())
w = mm.reindex(fy.index).fillna(0); out['quiet_fpr_20m_reweighted_to_Mplus_years'] = float((fy * w).sum() / w.sum())
out['quiet_year_share_2016_2021'] = float(A.M[A.M.kind == 'quiet'].drop_duplicates('flare_id').peak.dt.year.between(2016, 2021).mean())
json.dump(out, open(os.path.join(R, 'ROBUSTNESS.json'), 'w'), indent=1, default=float)
print(json.dumps({k_: out[k_] for k_ in ['F50_freq_exponent_referee', 'quiet_fpr_20m_reweighted_to_Mplus_years', 'quiet_year_share_2016_2021']}, indent=1, default=float))
