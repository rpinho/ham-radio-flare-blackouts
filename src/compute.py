"""Compute metrics for all fetched events. Usage: compute.py wspr|rbn  -> results/metrics_<src>.csv"""
import pandas as pd, numpy as np, os, sys, glob
from types import SimpleNamespace
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from metric import event_metrics, GROUPS_WSPR, GROUPS_RBN
D = os.path.join(os.path.dirname(__file__), '..', 'data'); R = os.path.join(os.path.dirname(__file__), '..', 'results')
SRC = sys.argv[1]
E = pd.read_csv(os.path.join(D, 'events.csv' if SRC == 'wspr' else 'rbn_events.csv'), parse_dates=['start', 'peak', 'end', 's'])
_rbn = {}
def rbn_df(ev):
    days = sorted({(ev.peak + pd.Timedelta(days=k, minutes=m)).strftime('%Y%m%d') for k in range(-7, 8) for m in (-130, 0, 190)})
    fs = [os.path.join(D, 'rbn', f'agg_{d}.parquet') for d in days]
    return pd.concat([pd.read_parquet(f) for f in fs if os.path.exists(f)])
def one(ev):
    try:
        if SRC == 'wspr':
            f = os.path.join(D, 'wspr', f'{ev.flare_id}.parquet')
            if not os.path.exists(f): return []
            return event_metrics(ev, pd.read_parquet(f), GROUPS_WSPR)
        return event_metrics(ev, rbn_df(ev), GROUPS_RBN, bands=[7, 14, 21])
    except Exception as e:
        print('ERR', ev.flare_id, e); return []
if __name__ == '__main__':
    os.makedirs(R, exist_ok=True)
    with Pool(8) as p:
        res = p.map(one, [SimpleNamespace(**r) for r in E.to_dict("records")], chunksize=8)
    M = pd.DataFrame([x for r in res for x in r])
    M = M.merge(E[['flare_id', 'peak', 'start', 'end', 'peak_flux', 'cls', 'kind']], on='flare_id')
    M.to_csv(os.path.join(R, f'metrics_{SRC}.csv.gz'), index=False)
    print(len(M), M.flare_id.nunique(), M.measurable.mean())
