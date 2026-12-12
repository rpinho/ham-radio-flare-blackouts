import pandas as pd, numpy as np
from scipy import stats
B = pd.read_csv('../results/metrics_rbn.csv.gz', parse_dates=['peak'])
W = pd.read_csv('../results/metrics_wspr.csv.gz', parse_dates=['peak'])
print('RBN rows', len(B), 'events', B.flare_id.nunique(), B.kind.value_counts().to_dict())
for band in [7,14,21]:
    for g in ['DAY','N']:
        x = B[(B.band==band)&(B.group==g)&B.measurable]
        print(band, g, 'measurable X', (x.kind=='M+').sum(), 'quiet', (x.kind=='quiet').sum(), 'quiet FPR', round((x[x.kind=='quiet'].D>=.5).mean(),3), 'X medD', round(x[x.kind=='M+'].D.median(),3))
Bm = B[B.measurable&(B.band==14)&(B.group=='DAY')]
Wm = W[W.measurable&(W.band==14)&(W.group=='DAY')]
j = Bm[Bm.kind=='M+'][['flare_id','D','peak_flux','peak']].merge(Wm[['flare_id','D']], on='flare_id', suffixes=('_rbn','_wspr'))
print('joint', len(j), stats.spearmanr(j.D_rbn, j.D_wspr), 'pearson', stats.pearsonr(j.D_rbn, j.D_wspr)[0])
# partial out flux: correlate residuals of rank(D) on rank(flux)
rk = lambda s: s.rank()
def resid(y, x): b = np.polyfit(x, y, 1); return y - np.polyval(b, x)
lf = rk(j.peak_flux); print('partial Spearman controlling flux', np.corrcoef(resid(rk(j.D_rbn), lf), resid(rk(j.D_wspr), lf))[0,1])
big = Bm[Bm.peak_flux>=5e-4]; print('RBN >=X5 measurable', big[['flare_id','D']].values.tolist())
print('of those, WSPR measurable:', big.flare_id.isin(Wm.flare_id).sum())
# agreement on dark/non-dark
print(pd.crosstab(j.D_rbn>=.5, j.D_wspr>=.5))
print('joint by year', j.peak.dt.year.value_counts().sort_index().to_dict())
