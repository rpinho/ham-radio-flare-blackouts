import xarray as xr, pandas as pd, numpy as np, glob
def peaks(sat):
    f = glob.glob(f'../data/goes/sci_xrsf-l2-flsum_{sat}_*.nc')[0]
    df = xr.open_dataset(f).to_dataframe().reset_index(); df['status']=df.status.astype(str)
    return df[df.status=='EVENT_PEAK'][['time','xrsb_flux']].sort_values('time').reset_index(drop=True)
F = pd.read_csv('../data/flares.csv', parse_dates=['start','peak','end'])
P = {s: peaks(s) for s in ['g14','g15','g16','g18','g19']}
def unmatched(sec, a, b, thr=1e-5, tol=10):
    x = P[sec]; x = x[(x.time>=a)&(x.time<b)&(x.xrsb_flux>=thr)]
    pr = F.peak.values
    i = np.searchsorted(pr, x.time.values)
    d = np.minimum(np.abs(x.time.values - pr[np.clip(i-1,0,len(pr)-1)]), np.abs(pr[np.clip(i,0,len(pr)-1)] - x.time.values))
    miss = x[d > np.timedelta64(tol,'m')]
    return len(x), miss
for sec, a, b in [('g14','2010-04-07','2020-03-04'), ('g16','2017-02-09','2020-03-04'), ('g18','2022-06-17','2025-04-07'), ('g18','2025-04-07','2026-12-10'), ('g16','2025-04-07','2025-12-31')]:
    for thr in [1e-5, 1e-4]:
        n, miss = unmatched(sec, a, b, thr)
        print(f'secondary {sec} {a}..{b} >= {thr:g}: {n} flares, {len(miss)} with no catalogue flare within 10 min', miss.assign(f=miss.xrsb_flux.map(lambda v: f'{v:.2e}')).time.dt.strftime('%Y-%m-%d %H:%M').tolist()[:12] if thr==1e-4 else '')
