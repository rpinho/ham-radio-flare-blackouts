import pandas as pd, numpy as np
from scipy import stats
M = pd.read_csv('../results/metrics_wspr.csv.gz', parse_dates=['peak','start','end'])
m = M[M.measurable]; d20 = m[(m.band==14)&(m.group=='DAY')].copy(); d20['yr']=d20.peak.dt.year
E = pd.read_csv('../data/events.csv', parse_dates=['peak','start','end','s'])
E['yr']=E.peak.dt.year
print('quiet events per year:'); print(pd.crosstab(E.yr, E.kind).to_string())
q = d20[d20.kind=='quiet']
print('20m DAY measurable quiet by year', q.yr.value_counts().sort_index().to_dict())
print('FPR by era: <2015', ((q[q.yr<2015].D>=.5).mean(), (q.yr<2015).sum()), '2015-2021', ((q[(q.yr>=2015)&(q.yr<2022)].D>=.5).mean(), ((q.yr>=2015)&(q.yr<2022)).sum()), '>=2022', ((q[q.yr>=2022].D>=.5).mean(), (q.yr>=2022).sum()))
print('quiet dark list'); print(q[q.D>=.5][['flare_id','D','n_pre','n_pre_ref','n_ref']].to_string(index=False))
# FPR weighted to flare year distribution (M+)
mm = d20[d20.kind=='M+']
w = mm.yr.value_counts(normalize=True)
fy = q.groupby('yr').apply(lambda g: (g.D>=.5).mean())
common = w.index.intersection(fy.index)
print('FPR reweighted to M+ year mix', float((fy[common]*w[common]).sum()/w[common].sum()))
# quiet D distribution spread vs year
print('quiet 20m D sd by era', q.groupby(q.yr>=2020).D.std().to_dict(), 'n_pre median', q.groupby(q.yr>=2020).n_pre.median().to_dict())
# FPR and C-dark for each band
fl = m[m.kind.isin(['M+','C','B'])]
for b in [3,7,10,14,18,21,28]:
    qq = m[(m.kind=='quiet')&(m.band==b)&(m.group=='DAY')]; cc = fl[(fl.kind=='C')&(fl.band==b)&(fl.group=='DAY')]
    print(f'band {b}: quiet FPR {(qq.D>=.5).sum()}/{len(qq)}  C dark {(cc.D>=.5).sum()}/{len(cc)}  quiet yrs>=2020 frac {(qq.peak.dt.year>=2020).mean():.2f}')
# overlap check for the 8 dark C flares
F = pd.read_csv('../data/flares.csv', parse_dates=['start','peak','end'])
for fid in d20[(d20.kind=='C')&(d20.D>=.5)].flare_id:
    ev = E[E.flare_id==fid].iloc[0]
    near = F[(F.peak>=ev.s-pd.Timedelta(minutes=60))&(F.peak<=ev.peak+pd.Timedelta(minutes=40))&(F.flare_id!=fid)]
    print(fid, ev.cls, 'other flares peaking in [s-60,peak+40]:', near[['flare_id','cls']].values.tolist())
# Overlap in M+ effect windows: other flare >= this flare's flux within [s-60, peak+20]?
Mf = E[E.kind=='M+']
Fv = F[F.peak_flux>=1e-5]
ov = []
for ev in Mf.itertuples():
    o = Fv[(Fv.peak>ev.s-pd.Timedelta(minutes=60))&(Fv.peak<ev.peak+pd.Timedelta(minutes=20))&(Fv.flare_id!=ev.flare_id)]
    ov.append(len(o)>0)
Mf = Mf.assign(ov=ov)
x = d20[d20.kind=='M+'].merge(Mf[['flare_id','ov']], on='flare_id')
print('M+ with another M+ flare peaking in [s-60,peak+20):', x.ov.sum(), '/', len(x))
r = stats.spearmanr(np.log10(x[~x.ov].peak_flux), x[~x.ov].D); print('P1 excluding overlapping', len(x[~x.ov]), r)
# P1 by era
for lo,hi in [(2008,2015),(2015,2020),(2020,2027)]:
    y=x[(x.peak.dt.year>=lo)&(x.peak.dt.year<hi)]
    print('P1 era',lo,hi,len(y), stats.spearmanr(np.log10(y.peak_flux), y.D))
# partial: D on log flux and year
import numpy.linalg as la
X = np.c_[np.ones(len(x)), np.log10(x.peak_flux), x.peak.dt.year-2015, np.log10(x.n_pre)]
b = la.lstsq(X, x.D.values, rcond=None)[0]; print('OLS D ~ 1+logF+year+log n_pre', b.round(4))
# n_ref effect
print('D vs n_ref (M+ 20m):', x.groupby(pd.cut(x.n_ref,[2,5,8,11,14])).agg(n=('D','size'), medD=('D','median'), medF=('peak_flux','median')).to_string())
