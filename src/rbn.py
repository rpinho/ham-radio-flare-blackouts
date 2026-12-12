"""RBN second instrument (FREEZE section 4).
Download daily CSVs, map de_pfx/dx_pfx to cty.dat entity centroids, aggregate per 2-min bin x band x class.
class DAY: SZA<60 at both centroids; N: SZA>110 at both; X otherwise.  -> data/rbn/agg_YYYYMMDD.parquet
"""
import pandas as pd, numpy as np, os, sys, io, zipfile, requests, time, math
from concurrent.futures import ThreadPoolExecutor
D = os.path.join(os.path.dirname(__file__), '..', 'data')
BANDS = {'40m': 7, '20m': 14, '15m': 21}

def cty():
    lines = open(os.path.join(D, 'cty.dat'), encoding='latin-1').read().split(';')
    m = {}
    for rec in lines:
        rec = rec.strip()
        if not rec: continue
        head, _, al = rec.partition('\n') if rec.count(':') >= 8 else (rec, '', '')
        f = [x.strip() for x in head.split(':')]
        if len(f) < 8: continue
        lat, lon = float(f[4]), -float(f[5])
        p = f[7].lstrip('*')
        m.setdefault(p, (lat, lon))
        for a in al.replace('\n', '').split(','):
            a = a.strip().split('(')[0].split('[')[0].split('<')[0].split('{')[0].split('~')[0]
            if a and not a.startswith('='): m.setdefault(a, (lat, lon))
    return m

def cosz(lat, lon, t):
    doy = t.dt.day_of_year.values; g = 2*np.pi/365*(doy-1)
    eot = 229.18*(0.000075+0.001868*np.cos(g)-0.032077*np.sin(g)-0.014615*np.cos(2*g)-0.040849*np.sin(2*g))
    dec = (0.006918-0.399912*np.cos(g)+0.070257*np.sin(g)-0.006758*np.cos(2*g)+0.000907*np.sin(2*g)
           -0.002697*np.cos(3*g)+0.00148*np.sin(3*g))
    h = t.dt.hour.values + t.dt.minute.values/60
    sslon = -15*(h-12+eot/60)
    la = np.radians(lat); return np.sin(la)*np.sin(dec)+np.cos(la)*np.cos(dec)*np.cos(np.radians(lon-sslon))

CTY = None
def day(d):
    global CTY
    out = os.path.join(D, 'rbn', f'agg_{d}.parquet')
    if os.path.exists(out): return 'have'
    for k in range(4):
        try:
            r = requests.get(f'https://data.reversebeacon.net/rbn_history/{d}.zip', timeout=120)
            break
        except Exception: time.sleep(10)
    if r.status_code != 200: return f'http {r.status_code}'
    try:
        z = zipfile.ZipFile(io.BytesIO(r.content))
        raw = z.open(z.namelist()[0]).read().decode('latin-1')
    except Exception:
        return 'badzip'
    first = raw.split('\n', 1)[0]
    names = ['callsign', 'de_pfx', 'de_cont', 'freq', 'band', 'dx', 'dx_pfx', 'dx_cont', 'mode', 'db', 'date', 'speed', 'tx_mode']
    hdr = 0 if first.startswith('callsign') else None
    df = pd.read_csv(io.StringIO(raw), header=hdr, names=None if hdr == 0 else names[:first.count(',') + 1],
                     dtype=str, on_bad_lines='skip', usecols=lambda c: c in ('de_pfx', 'dx_pfx', 'band', 'date'))
    df = df[df.band.isin(BANDS)]
    if CTY is None: CTY = cty()
    t = pd.to_datetime(df.date, errors='coerce'); ok = t.notna()
    df, t = df[ok], t[ok]
    de = df.de_pfx.map(CTY); dx = df.dx_pfx.map(CTY)
    ok = de.notna() & dx.notna(); df, t, de, dx = df[ok], t[ok], de[ok], dx[ok]
    c1 = cosz(np.array([a[0] for a in de]), np.array([a[1] for a in de]), t)
    c2 = cosz(np.array([a[0] for a in dx]), np.array([a[1] for a in dx]), t)
    cls = np.where((c1 > math.cos(math.radians(60))) & (c2 > math.cos(math.radians(60))), 'DAY',
                   np.where((c1 < math.cos(math.radians(110))) & (c2 < math.cos(math.radians(110))), 'N', 'X'))
    a = pd.DataFrame(dict(t=t.dt.floor('2min'), band=df.band.map(BANDS).values, cls=cls))
    a = a.groupby(['t', 'band', 'cls']).size().rename('n').reset_index()
    a.to_parquet(out, index=False)
    return f'ok {len(df)} matched {ok.mean():.3f}'

if __name__ == '__main__':
    E = pd.read_csv(os.path.join(D, 'events.csv'), parse_dates=['start', 'peak', 'end', 's'])
    rng = np.random.default_rng(20261213)
    q = E[E.kind == 'quiet']; q = q.iloc[np.sort(rng.choice(len(q), 200, replace=False))]
    R = pd.concat([E[E.peak_flux >= 1e-4], q])
    R[R.peak >= '2009-02-01'].to_csv(os.path.join(D, 'rbn_events.csv'), index=False)
    days = sorted({(p + pd.Timedelta(days=k)).strftime('%Y%m%d') for p in R.peak for k in range(-7, 8)}
                  | {(p + pd.Timedelta(days=k, minutes=190)).strftime('%Y%m%d') for p in R.peak for k in range(-7, 8)}
                  | {(p + pd.Timedelta(days=k, minutes=-130)).strftime('%Y%m%d') for p in R.peak for k in range(-7, 8)})
    if len(sys.argv) > 1: days = sys.argv[1:]
    print(len(days), 'days', flush=True)
    def safe(d):
        try: return day(d)
        except Exception as e: return 'ERR ' + str(e)[:100]
    with ThreadPoolExecutor(3) as ex:
        for d, res in zip(days, ex.map(safe, days)): print(d, res, flush=True)
