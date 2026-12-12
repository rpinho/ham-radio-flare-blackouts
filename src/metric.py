"""Blackout metric D and recovery time T_rec per event x band x group (FREEZE section 3). Vectorised."""
import pandas as pd, numpy as np, os
D = os.path.join(os.path.dirname(__file__), '..', 'data')
GROUPS_WSPR = {'DAY': ['D0', 'D1', 'D2'], 'D01': ['D0', 'D1'], 'D2': ['D2'], 'D3': ['D3'], 'N': ['N']}
GROUPS_RBN = {'DAY': ['DAY'], 'N': ['N']}
MIN = pd.Timedelta(minutes=1)
_F = None
def flares_m1():
    global _F
    if _F is None:
        F = pd.read_csv(os.path.join(D, 'flares.csv'), parse_dates=['start', 'peak', 'end'])
        F = F[F.peak_flux >= 1e-5]
        _F = (F.start.fillna(F.peak - 10 * MIN).values, F.end.fillna(F.peak + 60 * MIN).values)
    return _F

def valid_ref(a, b):
    fs, fe = flares_m1()
    return not np.any((fs < np.datetime64(b)) & (fe > np.datetime64(a)))

def event_metrics(ev, df, groups, bands=None, min_pre=100, K=7):
    s, pk = ev.s, ev.peak
    a = s - 60 * MIN                      # window origin
    L = int((pk + 190 * MIN - a) / MIN)   # window length in minutes
    refs = [k for k in range(-K, K + 1) if k != 0 and
            valid_ref(s - 90 * MIN + pd.Timedelta(days=k), pk + 180 * MIN + pd.Timedelta(days=k))]
    ks = [0] + refs
    df = df.copy(); df["t"] = pd.to_datetime(df.t)
    rel = (df.t - a) / MIN
    k = np.round((rel - L / 2) / 1440).astype(int)
    df['k'] = k; df['m'] = (rel - k * 1440).astype(int)   # minute of bin start relative to origin
    df = df[(df.m >= -2) & (df.m < L) & df.k.isin(ks)]
    p0, p1 = 0, int((s - 5 * MIN - a) / MIN)               # P = [s-60, s-5)
    w0 = int((pk - a) / MIN); w1 = w0 + 20                 # W = [peak, peak+20)
    plen = p1 - p0
    bands = bands if bands is not None else sorted(df.band.unique())
    out = []
    for band in bands:
        db = df[df.band == band]
        for g, cls in groups.items():
            x = db[db.cls.isin(cls)].groupby(['k', 'm']).n.sum()
            arr = np.zeros((len(ks), L + 2))
            if len(x):
                kk = x.index.get_level_values(0).map({v: i for i, v in enumerate(ks)}).values
                mm = x.index.get_level_values(1).values + 2
                arr[kk, mm] = x.values
            mins = np.arange(-2, L)
            def win(lo, hi): return arr[:, (mins >= lo) & (mins < hi)].sum(axis=1)
            pre = win(p0, p1); w = win(w0, w1)
            with np.errstate(divide='ignore', invalid='ignore'):
                r = (w / 20) / (pre / plen)
                cur = np.stack([(win(w0 + j, w0 + j + 10) / 10) / (pre / plen) for j in range(0, 172, 2)], axis=1)
            pre0, r0 = pre[0], r[0]
            preR = np.median(pre[1:]) if len(refs) else np.nan
            rr = r[1:][np.isfinite(r[1:])]
            rR = np.median(rr) if len(rr) else np.nan
            ok = len(refs) >= 3 and pre0 >= min_pre and preR >= min_pre and rR > 0
            Dv = 1 - r0 / rR if ok else np.nan
            trec = np.nan
            if ok and Dv >= 0.5:
                with np.errstate(divide='ignore', invalid='ignore'):
                    norm = cur[0] / np.nanmedian(np.where(np.isfinite(cur[1:]), cur[1:], np.nan), axis=0)
                hit = np.where(norm >= 0.8)[0]
                trec = float(hit[0] * 2) if len(hit) else 180.0
            out.append(dict(flare_id=ev.flare_id, band=band, group=g, n_pre=pre0, n_pre_ref=preR, n_ref=len(refs),
                            r=r0, r_ref=rR, D=Dv, T_rec=trec, measurable=ok))
    return out

if __name__ == '__main__':
    import sys
    E = pd.read_csv(os.path.join(D, 'events.csv'), parse_dates=['start', 'peak', 'end', 's']).set_index('flare_id', drop=False)
    for fid in sys.argv[1:]:
        df = pd.read_parquet(os.path.join(D, 'wspr', fid + '.parquet'))
        m = pd.DataFrame(event_metrics(E.loc[fid], df, GROUPS_WSPR, bands=[7, 14, 21, 28]))
        print(fid, E.loc[fid].cls); print(m.round(2).to_string())
