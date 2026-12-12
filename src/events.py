"""Build the census event set (FREEZE section 1) -> data/events.csv"""
import pandas as pd, numpy as np, os
D = os.path.join(os.path.dirname(__file__), '..', 'data')
F = pd.read_csv(os.path.join(D, 'flares.csv'), parse_dates=['start', 'peak', 'end'])
F = F[(F.peak >= '2008-01-01') & (F.peak < '2026-12-10')].copy()
rng = np.random.default_rng(20261212)
M = F[F.peak_flux >= 1e-5].assign(kind='M+')
C = F[(F.peak_flux >= 1e-6) & (F.peak_flux < 1e-5)]
C = C.iloc[np.sort(rng.choice(len(C), 800, replace=False))].assign(kind='C')
B = F[(F.peak_flux >= 1e-7) & (F.peak_flux < 1e-6)]
B = B.iloc[np.sort(rng.choice(len(B), 300, replace=False))].assign(kind='B')
# quiet-time controls
Fc = F[F.peak_flux >= 1e-6]
fs = Fc.start.fillna(Fc.peak - pd.Timedelta(minutes=10)).values
fe = Fc.end.fillna(Fc.peak + pd.Timedelta(minutes=60)).values
t0, t1 = pd.Timestamp('2009-09-19'), pd.Timestamp('2026-12-10')
span = int((t1 - t0) / pd.Timedelta(minutes=2))
Q = []
while len(Q) < 800:
    t = t0 + pd.Timedelta(minutes=2 * int(rng.integers(span)))
    a, b = np.datetime64(t - pd.Timedelta(minutes=70)), np.datetime64(t + pd.Timedelta(minutes=200))
    if not np.any((fs < b) & (fe > a)):
        Q.append(dict(flare_id='Q' + t.strftime('%Y%m%d_%H%M'), start=t - pd.Timedelta(minutes=10), peak=t,
                      end=pd.NaT, peak_flux=np.nan, bkg_flux=np.nan, cls='quiet', sat='', kind='quiet'))
E = pd.concat([M, C, B, pd.DataFrame(Q)]).sort_values('peak').reset_index(drop=True)
# s = start clipped to [peak-60, peak-2]; missing -> peak-10
s = E.start.fillna(E.peak - pd.Timedelta(minutes=10))
s = s.clip(lower=E.peak - pd.Timedelta(minutes=60), upper=E.peak - pd.Timedelta(minutes=2))
E['s'] = s
E.to_csv(os.path.join(D, 'events.csv'), index=False)
print(E.kind.value_counts().to_dict(), len(E))
