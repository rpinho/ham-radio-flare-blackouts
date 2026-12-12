import pandas as pd, numpy as np, sys
from scipy import stats
M = pd.read_csv('../results/metrics_wspr.csv.gz', parse_dates=['peak','start','end'])
print('rows', len(M), 'measurable frac', M.measurable.mean().round(4), 'events', M.flare_id.nunique())
E = pd.read_csv('../data/events.csv', parse_dates=['peak'])
print('events.csv', len(E), E.kind.value_counts().to_dict(), 'first peak', E.peak.min(), 'pre-2009-09-19 events', (E.peak<'2009-09-19').sum(), E[E.peak<'2009-09-19'].kind.value_counts().to_dict())
print('M+ in 2008-2009 by year', E[E.kind=='M+'].peak.dt.year.value_counts().sort_index().head(3).to_dict())
m = M[M.measurable]
fl_ids = m[m.kind.isin(['M+','C','B'])].flare_id.nunique(); print('flares measurable on >=1 band(any group)', fl_ids,
   ' DAY only', m[m.kind.isin(['M+','C','B'])&(m.group=='DAY')].flare_id.nunique())
d20 = m[(m.band==14)&(m.group=='DAY')]
print('20m DAY measurable by kind', d20.kind.value_counts().to_dict())
# P1 own
x = d20[d20.kind=='M+']; lf=np.log10(x.peak_flux)
rk = lambda a: pd.Series(a).rank().values
r = np.corrcoef(rk(lf), rk(x.D))[0,1]; n=len(x); t = r*np.sqrt((n-2)/(1-r*r)); p = 2*stats.t.sf(abs(t), n-2)
print(f'P1 own: n={n} rho={r:.4f} p={p:.2e}')
# P6 own
q = d20[d20.kind=='quiet']; print('P6 own: dark', (q.D>=0.5).sum(), '/', len(q), (q.D>=0.5).mean().round(4),
  ' Clopper-Pearson 95%', stats.beta.ppf([0.025,0.975],[ (q.D>=0.5).sum(), (q.D>=0.5).sum()+1],[len(q)-(q.D>=0.5).sum()+1, len(q)-(q.D>=0.5).sum()]).round(4))
c = d20[d20.kind=='C']; print('C dark', (c.D>=0.5).sum(), '/', len(c), ' B dark', (d20[d20.kind=='B'].D>=0.5).sum(), '/', (d20.kind=='B').sum())
# F50 own via IRLS
def irls(xx, y):
    X = np.c_[np.ones_like(xx), xx]; b = np.zeros(2)
    for _ in range(100):
        eta = X@b; p_ = 1/(1+np.exp(-eta)); W = p_*(1-p_)
        H = X.T@(X*W[:,None]); g = X.T@(y-p_); step=np.linalg.solve(H,g); b+=step
        if np.abs(step).max()<1e-10: break
    cov = np.linalg.inv(H); return b, cov
fl = m[m.kind.isin(['M+','C','B'])]
for band in [3,7,10,14,18,21,28]:
    d = fl[(fl.band==band)&(fl.group=='DAY')]; xx=np.log10(d.peak_flux.values); y=(d.D>=0.5).astype(float).values
    b,cov = irls(xx,y); x50=-b[0]/b[1]
    gr = np.array([-1/b[1], b[0]/b[1]**2]); se = np.sqrt(gr@cov@gr)
    print(f'F50 own {band:2d}: n={len(d)} F50={10**x50:.3e} (delta-method 95% {10**(x50-1.96*se):.2e}-{10**(x50+1.96*se):.2e}) slope={b[1]:.3f}')
    if band==14: b14=(b,cov)
# P3 check
# P4 own
x = fl[(fl.band==14)&(fl.peak_flux>=5e-5)]
a_,b_ = x[x.group=='D01'].D, x[x.group=='D3'].D
print('P4 own', len(a_), len(b_), a_.median().round(4), b_.median().round(4), stats.mannwhitneyu(a_,b_,alternative='greater').pvalue)
# P5
q_all = m[m.kind=='quiet']
for band in [14,7]:
    xn = fl[(fl.peak_flux>=1e-4)&(fl.band==band)&(fl.group=='N')].D; qn = q_all[(q_all.band==band)&(q_all.group=='N')].D
    print('P5 own', band, len(xn), xn.median().round(4), len(qn), qn.median().round(4), stats.mannwhitneyu(xn,qn).pvalue.round(3),
          'IQR X', xn.quantile([.25,.75]).round(2).tolist(), 'IQR q', qn.quantile([.25,.75]).round(2).tolist(), 'frac D>=0.5 X', (xn>=0.5).mean().round(3), 'q', (qn>=0.5).mean().round(3))
# P8
x = fl[(fl.band==14)&(fl.group=='DAY')&(fl.D>=0.5)].copy(); x['decay']=(x.end-x.peak)/pd.Timedelta(minutes=1)
print('P8 own n', len(x), 'median Trec', x.T_rec.median(), 'cens', (x.T_rec>=180).sum(), stats.spearmanr(x.dropna(subset=['decay']).T_rec, x.dropna(subset=['decay']).decay), stats.spearmanr(x.T_rec, np.log10(x.peak_flux)), 'n decay', x.decay.notna().sum())
# named
for fid in ['20170906_1202','20170910_1606','20240514_1651','20241003_1218','20130513_1605','20110809_0804']:
    r_ = M[(M.flare_id==fid)&(M.band.isin([14,7]))&(M.group=='DAY')][['band','n_pre','n_pre_ref','n_ref','r','r_ref','D','T_rec','measurable']]
    print(fid); print(r_.round(3).to_string(index=False))
