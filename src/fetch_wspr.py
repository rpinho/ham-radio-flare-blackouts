"""Fetch WSPR aggregates for every census event: clock window [s-60, peak+190) on days d-7..d+7.
Writes data/wspr/<flare_id>.parquet (resumable)."""
import pandas as pd, os, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from wsprq import fetch
D = os.path.join(os.path.dirname(__file__), '..', 'data')
E = pd.read_csv(os.path.join(D, 'events.csv'), parse_dates=['start', 'peak', 'end', 's'])
if len(sys.argv) > 1: E = E[E.flare_id.isin(sys.argv[1:])]
if os.environ.get('REVERSE'): E = E.iloc[::-1]
def job(row):
    out = os.path.join(D, 'wspr', f'{row.flare_id}.parquet')
    if os.path.exists(out): return 0
    a = row.s - pd.Timedelta(minutes=60); b = row.peak + pd.Timedelta(minutes=190)
    ranges = [(a + pd.Timedelta(days=k), b + pd.Timedelta(days=k)) for k in range(-7, 8)]
    try:
        df = fetch(ranges)
    except Exception as e:
        print('FAIL', row.flare_id, str(e)[:200], flush=True); return 0
    tmp = f'{out}.{os.getpid()}.tmp'; df.to_parquet(tmp, index=False); os.replace(tmp, out)
    return 1
t = time.time(); n = 0
with ThreadPoolExecutor(int(os.environ.get('THREADS', 2))) as ex:
    for i, r in enumerate(ex.map(job, E.itertuples())):
        n += r
        if i % 100 == 0: print(i, len(E), n, round(time.time() - t), flush=True)
print('done', n, round(time.time() - t), flush=True)
