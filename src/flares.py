"""Build the GOES flare list (science-quality XRS-B 1-8 A peak flux, W/m^2, no 0.7 scaling).
Primary satellite by epoch (NOAA's GOES-primary history):
  G14 2009-09-19 .. 2010-04-07, G15 2010-04-07 .. 2020-03-04, G16 2020-03-04 .. 2025-04-07, G19 2025-04-07 ..
Pre 2009-09-19: NGDC operational text reports (flux /0.7 to put on the science scale).
Output: data/flares.csv  (flare_id, start, peak, end, peak_flux, bkg_flux, cls, sat)
"""
import xarray as xr, pandas as pd, numpy as np, glob, os
D = os.path.join(os.path.dirname(__file__), '..', 'data')
G = os.path.join(D, 'goes')
EPOCHS = [('g14', '2009-09-19', '2010-04-07'), ('g15', '2010-04-07', '2020-03-04'),
          ('g16', '2020-03-04', '2025-04-07'), ('g19', '2025-04-07', '2027-01-01')]

def cls(f):
    for L, v in (('X', 1e-4), ('M', 1e-5), ('C', 1e-6), ('B', 1e-7), ('A', 1e-8)):
        if f >= v: return f'{L}{f/v:.1f}'
    return 'A0'

def from_nc(sat):
    f = glob.glob(os.path.join(G, f'sci_xrsf-l2-flsum_{sat}_s*.nc'))[0]
    df = xr.open_dataset(f).to_dataframe().reset_index()
    df['status'] = df['status'].astype(str)
    out = []
    for fid, g in df[df.flare_id.notna() & (df.sequential_flare_num > 0)].groupby('flare_id'):
        st = g[g.status == 'EVENT_START']; pk = g[g.status == 'EVENT_PEAK']; en = g[g.status == 'EVENT_END']
        if len(pk) == 0: continue
        p = pk.iloc[0]
        out.append(dict(start=st.time.iloc[0] if len(st) else pd.NaT, peak=p.time,
                        end=en.time.iloc[0] if len(en) else pd.NaT,
                        peak_flux=float(p.xrsb_flux), bkg_flux=float(p.background_flux), sat=sat))
    return pd.DataFrame(out)

def from_txt():
    rows = []
    for f in sorted(glob.glob(os.path.join(G, 'goes-xrs-report_*.txt'))):
        for ln in open(f):
            if len(ln) < 60: continue
            try:
                ymd = ln[5:11]; yy = int(ymd[:2]); y = 2000 + yy if yy < 50 else 1900 + yy
                day = pd.Timestamp(f'{y}-{ymd[2:4]}-{ymd[4:6]}')
                hm = lambda s: day + pd.Timedelta(hours=int(s[:2]), minutes=int(s[2:4]))
                s, e, p = hm(ln[13:17]), hm(ln[18:22]), hm(ln[23:27])
                if e < s: e += pd.Timedelta(days=1)
                if p < s: p += pd.Timedelta(days=1)
                L = ln[59]; m = float(ln[61:64]) / 10
                f_ = {'A': 1e-8, 'B': 1e-7, 'C': 1e-6, 'M': 1e-5, 'X': 1e-4}[L] * m / 0.7
                rows.append(dict(start=s, peak=p, end=e, peak_flux=f_, bkg_flux=np.nan, sat='ngdc_txt'))
            except Exception:
                continue
    return pd.DataFrame(rows)

if __name__ == '__main__':
    parts = []
    t = from_txt(); parts.append(t[t.peak < '2009-09-19'])
    for sat, a, b in EPOCHS:
        x = from_nc(sat); parts.append(x[(x.peak >= a) & (x.peak < b)])
    F = pd.concat(parts).sort_values('peak').reset_index(drop=True)
    F['cls'] = F.peak_flux.map(cls)
    F['flare_id'] = F.peak.dt.strftime('%Y%m%d_%H%M')
    F = F.drop_duplicates('flare_id')
    F[['flare_id', 'start', 'peak', 'end', 'peak_flux', 'bkg_flux', 'cls', 'sat']].to_csv(os.path.join(D, 'flares.csv'), index=False)
    print(len(F), F.cls.str[0].value_counts().to_dict())
    print(F.groupby(F.peak.dt.year).apply(lambda g: (g.peak_flux >= 1e-5).sum()).to_dict())
    for d in ['2017-09-06', '2017-09-10', '2024-05-14', '2024-10-03', '2013-05-13']:
        print(F[F.peak.dt.strftime('%Y-%m-%d') == d].query('peak_flux>=1e-5')[['flare_id', 'cls', 'sat']].to_string(header=False))
