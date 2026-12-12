import xarray as xr, pandas as pd, numpy as np
F = pd.read_csv('../data/flares.csv', parse_dates=['start','peak','end'])
def load(f):
    ds = xr.open_dataset(f); print(f.split('/')[-1], list(ds.data_vars)[:20])
    for v in ['xrsb_flux']:
        print('  attrs', {k: str(ds[v].attrs.get(k))[:200] for k in ds[v].attrs})
    df = ds.to_dataframe().reset_index(); df['status']=df.status.astype(str)
    pk = df[df.status=='EVENT_PEAK'][['time','xrsb_flux','flare_id']]
    return pk
for sat, f, a, b in [('g15','dl/ncei/sci_xrsf-l2-flsum_g15_s20100407_e20200304_v2-3-0.nc','2010-04-07','2020-03-04'),
                     ('g16','dl/ncei/sci_xrsf-l2-flsum_g16_s20170209_e20250407_v2-2-2.nc','2020-03-04','2025-04-07')]:
    pk = load(f); pk = pk[(pk.time>=a)&(pk.time<b)]
    Fs = F[F.sat==sat]
    mm = pk.assign(fid=pk.time.dt.strftime('%Y%m%d_%H%M')).merge(Fs, left_on='fid', right_on='flare_id', how='outer', indicator=True)
    print(sat, 'NCEI peaks', len(pk), 'in csv', len(Fs), mm._merge.value_counts().to_dict(),
          'max rel flux diff', (np.abs(mm.xrsb_flux/mm.peak_flux-1)).max(), ' M+ in NCEI', (pk.xrsb_flux>=1e-5).sum(), 'M+ in csv', (Fs.peak_flux>=1e-5).sum())
    if sat=='g15':
        for d in ['2017-09-06','2017-09-10','2013-05-13','2011-08-09']:
            x = pk[(pk.time.dt.strftime('%Y-%m-%d')==d)&(pk.xrsb_flux>=1e-5)]
            print('  NCEI', d, [(str(t)[11:16], f'{v:.3e}', f'op~X{v*0.7/1e-4:.1f}') for t, v in zip(x.time, x.xrsb_flux)])
    else:
        for d in ['2024-05-14','2024-10-03']:
            x = pk[(pk.time.dt.strftime('%Y-%m-%d')==d)&(pk.xrsb_flux>=1e-4)]
            print('  NCEI', d, [(str(t)[11:16], f'{v:.3e}') for t, v in zip(x.time, x.xrsb_flux)])
for d in ['2017-09-06','2017-09-10','2013-05-13','2011-08-09','2024-05-14','2024-10-03']:
    print('csv', d, F[(F.peak.dt.strftime('%Y-%m-%d')==d)&(F.peak_flux>=1e-5)][['flare_id','cls','sat','start','end']].values.tolist())
print('csv sat counts by year (M+):'); G=F[F.peak_flux>=1e-5]; print(pd.crosstab(G.peak.dt.year, G.sat).to_string())
print('missing start', F.start.isna().sum(), 'missing end', F.end.isna().sum(), 'of', len(F))
