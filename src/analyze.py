"""Evaluate FREEZE predictions P1-P9 and build dose-response tables. -> results/RESULTS.md, results/*.csv"""
import pandas as pd, numpy as np, os, json
from scipy import stats, optimize
R = os.path.join(os.path.dirname(__file__), '..', 'results')
BN = {1: '160m', 3: '80m', 5: '60m', 7: '40m', 10: '30m', 14: '20m', 18: '17m', 21: '15m', 24: '12m', 28: '10m'}
MHZ = {1: 1.8, 3: 3.6, 5: 5.3, 7: 7.04, 10: 10.14, 14: 14.1, 18: 18.1, 21: 21.1, 24: 24.9, 28: 28.1}
M = pd.read_csv(os.path.join(R, 'metrics_wspr.csv.gz'), parse_dates=['peak', 'start', 'end'])
M['lf'] = np.log10(M.peak_flux)
ms = M[M.measurable]
fl = ms[ms.kind.isin(['M+', 'C', 'B'])]
q = ms[ms.kind == 'quiet']
out = {}; lines = []
def sel(d, band, group): return d[(d.band == band) & (d.group == group)]

# P1
x = sel(fl[fl.kind == 'M+'], 14, 'DAY'); rho, p = stats.spearmanr(x.lf, x.D)
out['P1'] = dict(n=len(x), rho=rho, p=p, pass_=bool(rho > 0.3 and p < 1e-6))

# P2/P3: logistic F50
def f50(d):
    y = (d.D >= 0.5).astype(float).values; xx = d.lf.values
    if len(d) < 30 or y.sum() < 3: return np.nan, np.nan, len(d)
    nll = lambda b: -np.sum(y * (b[0] + b[1] * xx) - np.logaddexp(0, b[0] + b[1] * xx))
    b = optimize.minimize(nll, [10, 2], method='Nelder-Mead', options=dict(maxiter=5000, xatol=1e-6, fatol=1e-9)).x
    if b[1] <= 0: return np.inf, b[1], len(d)
    return 10 ** (-b[0] / b[1]), b[1], len(d)
F50 = {}
for band in [3, 7, 10, 14, 18, 21, 28]:
    f, sl, n = f50(sel(fl, band, 'DAY'))
    # bootstrap CI
    d = sel(fl, band, 'DAY'); rng = np.random.default_rng(1); bs = []
    for _ in range(300):
        bb = d.iloc[rng.integers(0, len(d), len(d))]; bs.append(f50(bb)[0])
    bs = np.array(bs, float); bs = bs[np.isfinite(bs)]
    F50[BN[band]] = dict(F50=f, slope=sl, n=n, lo=np.percentile(bs, 2.5) if len(bs) else np.nan,
                         hi=np.percentile(bs, 97.5) if len(bs) else np.nan,
                         drap_1dB=10 ** ((MHZ[band] - 65) / 10))
seq = [F50[b]['F50'] for b in ['80m', '40m', '30m', '20m', '17m', '15m', '10m']]
eff = [v if (np.isfinite(v) and 1e-7 <= v <= 1e-3) else np.inf for v in seq]
inv = sum(1 for a, b in zip(eff, eff[1:]) if b < a)
above_ok = all(np.isinf(v) for v in eff[next((i for i, v in enumerate(eff) if np.isinf(v)), len(eff)):])
out['P2'] = dict(F50=F50, inversions=inv, pass_=bool(inv <= 1 and above_ok))
f20 = F50['20m']['F50']; out['P3'] = dict(F50_20m=f20, pass_=bool(1e-5 <= f20 <= 3e-4))

# P4
x = fl[(fl.band == 14) & (fl.peak_flux >= 5e-5)]
a, b = x[x.group == 'D01'].D, x[x.group == 'D3'].D
u = stats.mannwhitneyu(a, b, alternative='greater') if len(a) and len(b) else None
out['P4'] = dict(n_low=len(a), n_high=len(b), med_low=a.median(), med_high=b.median(), p=u.pvalue if u else np.nan,
                 pass_=bool(u and a.median() > b.median() and u.pvalue < 0.01))

# P5
P5 = {}
for band in [14, 7]:
    xn = sel(fl[fl.peak_flux >= 1e-4], band, 'N').D; qn = sel(q, band, 'N').D
    u = stats.mannwhitneyu(xn, qn) if len(xn) and len(qn) else None
    P5[BN[band]] = dict(n=len(xn), med=xn.median(), n_q=len(qn), med_q=qn.median(), p=u.pvalue if u else np.nan,
                        pass_=bool(len(xn) and -0.1 <= xn.median() <= 0.1 and u and u.pvalue > 0.01))
out['P5'] = dict(**P5, pass_=all(v['pass_'] for v in P5.values()))

# P6
x = sel(q, 14, 'DAY'); fpr = (x.D >= 0.5).mean()
out['P6'] = dict(n=len(x), fpr=fpr, pass_=bool(fpr < 0.05))
FPR = {BN[b]: float((sel(q, b, 'DAY').D >= 0.5).mean()) for b in [3, 7, 10, 14, 18, 21, 28]}
out['FPR_by_band'] = FPR

# P7
named = ['2017-09-06 12:02', '2017-09-10 16:06', '2024-05-14 16:51', '2024-10-03 12:18', '2011-08-09 08:05', '2013-05-13 16:05']
P7 = {}
for t in named:
    t = pd.Timestamp(t); cand = M[(M.kind == 'M+') & ((M.peak - t).abs() <= pd.Timedelta(minutes=10))]
    if cand.empty: P7[str(t)] = dict(status='not in list'); continue
    fid = cand.iloc[(cand.peak - t).abs().argmin()].flare_id
    d20 = M[(M.flare_id == fid) & (M.band == 14) & (M.group == 'DAY')]
    d40 = M[(M.flare_id == fid) & (M.band == 7) & (M.group == 'DAY')]
    if len(d20) and d20.measurable.iloc[0]: v, bb = d20.D.iloc[0], '20m'
    elif len(d40) and d40.measurable.iloc[0]: v, bb = d40.D.iloc[0], '40m'
    else: P7[str(t)] = dict(flare=fid, status='untestable'); continue
    P7[str(t)] = dict(flare=fid, band=bb, D=v, cls=cand.cls.iloc[0], pass_=bool(v >= 0.5))
tested = [v for v in P7.values() if 'pass_' in v]
out['P7'] = dict(events=P7, pass_=bool(tested and all(v['pass_'] for v in tested)))

# P8
x = sel(fl, 14, 'DAY'); x = x[x.D >= 0.5].copy()
x['decay'] = (x.end - x.peak) / pd.Timedelta(minutes=1)
xx = x.dropna(subset=['decay', 'T_rec'])
r1 = stats.spearmanr(xx.T_rec, xx.decay); r2 = stats.spearmanr(x.T_rec, x.lf)
out['P8'] = dict(n=len(x), rho_decay=r1.statistic, p_decay=r1.pvalue, rho_flux=r2.statistic, p_flux=r2.pvalue,
                 median_Trec=x.T_rec.median(), censored=int((x.T_rec >= 180).sum()),
                 pass_=bool(r1.statistic > 0 and r1.pvalue < 0.01 and r2.statistic > 0 and r2.pvalue < 0.01))

# P9 RBN
fr = os.path.join(R, 'metrics_rbn.csv.gz')
if os.path.exists(fr):
    B = pd.read_csv(fr); Bm = B[B.measurable & (B.band == 14) & (B.group == 'DAY')]
    W = sel(ms, 14, 'DAY')[['flare_id', 'D', 'peak_flux']]
    j = Bm[Bm.kind == 'M+'][['flare_id', 'D']].merge(W, on='flare_id', suffixes=('_rbn', '_wspr'))
    rr = stats.spearmanr(j.D_rbn, j.D_wspr) if len(j) > 3 else None
    big = Bm[(Bm.peak_flux >= 5e-4)]
    qb = B[B.measurable & (B.band == 14) & (B.group == 'DAY') & (B.kind == 'quiet')]
    qn = B[B.measurable & (B.band == 14) & (B.group == 'N')]
    out['P9'] = dict(n_joint=len(j), rho=rr.statistic if rr else np.nan, p=rr.pvalue if rr else np.nan,
                     n_X5=len(big), frac_dark_X5=(big.D >= 0.5).mean() if len(big) else np.nan,
                     rbn_quiet_fpr=(qb.D >= 0.5).mean() if len(qb) else np.nan,
                     rbn_night_Xflares_medD=qn[qn.kind == 'M+'].D.median(),
                     pass_=bool(rr is not None and rr.statistic > 0.5 and len(big) and (big.D >= 0.5).mean() >= 0.8))

# dose-response tables
bins = [1e-7, 1e-6, 3e-6, 1e-5, 2e-5, 5e-5, 1e-4, 3e-4, 1e-2]
lab = ['B', 'C1-3', 'C3-9', 'M1-2', 'M2-5', 'M5-9', 'X1-3', 'X3+']
fl2 = fl.copy(); fl2['fbin'] = pd.cut(fl2.peak_flux, bins, labels=lab, right=False)
T = fl2[fl2.group == 'DAY'].groupby(['band', 'fbin'], observed=True).D.agg(['median', 'count', lambda s: (s >= 0.5).mean()]).reset_index()
T.columns = ['band', 'fbin', 'median_D', 'n', 'frac_dark']; T['band'] = T.band.map(BN)
T.to_csv(os.path.join(R, 'dose_response_band.csv'), index=False)
S = fl2[(fl2.band == 14) & fl2.group.isin(['D01', 'D2', 'D3'])].groupby(['group', 'fbin'], observed=True).D.agg(['median', 'count']).reset_index()
S.to_csv(os.path.join(R, 'dose_response_sza_20m.csv'), index=False)
TR = fl2[(fl2.group == 'DAY') & (fl2.D >= 0.5)].groupby(['band', 'fbin'], observed=True).T_rec.agg(['median', 'count']).reset_index()
TR['band'] = TR.band.map(BN); TR.to_csv(os.path.join(R, 'recovery_band.csv'), index=False)
# surprises: small flares dark on 20 m
sm = sel(fl, 14, 'DAY'); sm = sm[(sm.peak_flux < 1e-5) & (sm.D >= 0.5)]
out['small_dark_20m'] = dict(n=len(sm), n_tested=int((sel(fl, 14, 'DAY').peak_flux < 1e-5).sum()),
                             list=sm[['flare_id', 'cls', 'D', 'n_pre']].to_dict('records'))
json.dump(out, open(os.path.join(R, 'RESULTS.json'), 'w'), indent=1, default=lambda o: float(o) if isinstance(o, (np.floating, np.integer)) else str(o))
for k, v in out.items():
    print(k, 'PASS' if v.get('pass_') else ('FAIL' if 'pass_' in v else ''), {a: b for a, b in v.items() if a not in ('list', 'events', 'F50')} if isinstance(v, dict) else v)
print(json.dumps(out['P2']['F50'], indent=0, default=float)); print(json.dumps(out['P7'], default=str))
print(T.pivot(index='fbin', columns='band', values='median_D').round(2).to_string())
print(S.pivot(index='fbin', columns='group', values='median').round(2).to_string())
print(TR.pivot(index='fbin', columns='band', values='median').to_string())
