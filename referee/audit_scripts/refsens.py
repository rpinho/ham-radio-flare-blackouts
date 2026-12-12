import sys, os, pandas as pd, numpy as np
from multiprocessing import Pool
from types import SimpleNamespace
sys.path.insert(0, '../src'); import metric
from scipy import stats
mode = sys.argv[1]
if mode == 'all': metric.valid_ref = lambda a, b: True
if mode == 'pre': pass
E = pd.read_csv('../data/events.csv', parse_dates=['start','peak','end','s'])
E = E[E.kind.isin(['M+','C','B','quiet'])]
def one(r):
    f = f'../data/wspr/{r.flare_id}.parquet'
    if not os.path.exists(f): return []
    try:
        df = pd.read_parquet(f); df = df[df.band == 14]
        o = metric.event_metrics(r, df, {'DAY': ['D0','D1','D2']}, bands=[14])
        if mode == 'k3':   # only use the 3 nearest-day refs (+-1..+-2): alternative, done below
            pass
        return [dict(x, kind=r.kind, peak_flux=r.peak_flux) for x in o]
    except Exception as e: return []
if __name__ == '__main__':
    with Pool(4) as p: res = p.map(one, [SimpleNamespace(**d) for d in E.to_dict('records')], chunksize=16)
    M = pd.DataFrame([x for r in res for x in r]); M = M[M.measurable]
    x = M[M.kind=='M+']; print(mode, 'P1', len(x), stats.spearmanr(np.log10(x.peak_flux), x.D))
    q = M[M.kind=='quiet']; print(mode, 'FPR', (q.D>=.5).sum(), len(q))
    fl = M[M.kind!='quiet']; y=(fl.D>=.5).values.astype(float); xx=np.log10(fl.peak_flux.values)
    from scipy.optimize import minimize
    b = minimize(lambda b: -np.sum(y*(b[0]+b[1]*xx)-np.logaddexp(0,b[0]+b[1]*xx)), [10,2], method='Nelder-Mead', options=dict(maxiter=5000,xatol=1e-8,fatol=1e-10)).x
    print(mode, 'F50 20m', 10**(-b[0]/b[1]), 'n', len(fl))
