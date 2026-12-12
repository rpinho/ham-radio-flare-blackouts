"""Referee's independent re-measurement of D (20 m dayside) - own SQL, own solar geometry (not src/wsprq.py)."""
import sys, io, time, requests, pandas as pd, numpy as np
ev_id = sys.argv[1]
E = pd.read_csv('../data/events.csv', parse_dates=['start','peak','end','s']).set_index('flare_id')
ev = E.loc[ev_id]; s, pk = ev.s, ev.peak
P0, P1 = s - pd.Timedelta(minutes=60), s - pd.Timedelta(minutes=5)
W0, W1 = pk, pk + pd.Timedelta(minutes=20)
day0 = s.normalize()
rng = []
for k in range(-7, 8):
    o = pd.Timedelta(days=k)
    rng.append(f"(time >= '{P0+o}' AND time < '{W1+o}')")
off = lambda t: int((t - day0) / pd.Timedelta(minutes=1))
p0, p1, w0, w1 = map(off, (P0, P1, W0, W1))
# own solar geometry: Cooper declination, Spencer-free simple EoT (Woolf), unit-vector midpoint
q = f"""
WITH toDayOfYear(time) AS doy, toHour(time)+toMinute(time)/60.0 AS h,
 radians(-23.44*cos(2*pi()*(doy+10)/365)) AS dl,
 (9.87*sin(2*(2*pi()*(doy-81)/364)) - 7.53*cos(2*pi()*(doy-81)/364) - 1.5*sin(2*pi()*(doy-81)/364)) AS eot,
 cos(radians(tx_lat))*cos(radians(tx_lon)) + cos(radians(rx_lat))*cos(radians(rx_lon)) AS vx,
 cos(radians(tx_lat))*sin(radians(tx_lon)) + cos(radians(rx_lat))*sin(radians(rx_lon)) AS vy,
 sin(radians(tx_lat)) + sin(radians(rx_lat)) AS vz,
 degrees(atan2(vz, sqrt(vx*vx+vy*vy))) AS mlat, degrees(atan2(vy, vx)) AS mlon,
 degrees(acos(sin(radians(tx_lat))*sin(dl)+cos(radians(tx_lat))*cos(dl)*cos(radians(15*(h-12)+tx_lon+eot/4)))) AS zt,
 degrees(acos(sin(radians(rx_lat))*sin(dl)+cos(radians(rx_lat))*cos(dl)*cos(radians(15*(h-12)+rx_lon+eot/4)))) AS zr,
 degrees(acos(sin(radians(mlat))*sin(dl)+cos(radians(mlat))*cos(dl)*cos(radians(15*(h-12)+mlon+eot/4)))) AS zm,
 dateDiff('minute', toDateTime('{day0:%Y-%m-%d %H:%M:%S}'), time) AS mm,
 intDiv(mm + 7*1440, 1440) - 7 AS k,
 mm - k*1440 AS mod
SELECT k,
 countIf(mod >= {p0} AND mod < {p1}) AS pre_all,
 countIf(mod >= {w0} AND mod < {w1}) AS w_all,
 countIf(mod >= {p0} AND mod < {p1} AND greatest(zt,zr,zm) < 75 AND zm < 60) AS pre_day,
 countIf(mod >= {w0} AND mod < {w1} AND greatest(zt,zr,zm) < 75 AND zm < 60) AS w_day,
 countIf(mod >= {p0} AND mod < {p1} AND least(zt,zr,zm) > 105) AS pre_n,
 countIf(mod >= {w0} AND mod < {w1} AND least(zt,zr,zm) > 105) AS w_n
FROM wspr.rx WHERE band = 14 AND distance >= 300 AND ({' OR '.join(rng)})
GROUP BY k ORDER BY k FORMAT CSVWithNames"""
t = time.time()
r = requests.get('https://db2.wspr.live/', params={'query': ' '.join(q.split())}, timeout=600)
print('HTTP', r.status_code, round(time.time()-t,1), 's', file=sys.stderr)
if r.status_code != 200: print(r.text[:500]); sys.exit(1)
df = pd.read_csv(io.StringIO(r.text)).set_index('k')
df.to_csv(f'dl/remeasure_{ev_id}.csv')
# own ref-day validity: no >=M1 flare overlapping [s-90, peak+180] on that day
F = pd.read_csv('../data/flares.csv', parse_dates=['start','peak','end']); F = F[F.peak_flux >= 1e-5]
fs = F.start.fillna(F.peak - pd.Timedelta(minutes=10)); fe = F.end.fillna(F.peak + pd.Timedelta(minutes=60))
valid = [k for k in range(-7, 8) if k != 0 and not ((fs < pk + pd.Timedelta(minutes=180, days=k)) & (fe > s - pd.Timedelta(minutes=90) + pd.Timedelta(days=k))).any()]
plen = p1 - p0
for g in ['day', 'n']:
    r_ = (df[f'w_{g}']/20) / (df[f'pre_{g}']/plen)
    rref = r_.loc[[k for k in valid if k in r_.index]].replace([np.inf], np.nan).dropna()
    D = 1 - r_.loc[0]/rref.median()
    print(f'{ev_id} {g:3s}: pre0={df.loc[0,"pre_"+g]} w0={df.loc[0,"w_"+g]} median pre_ref={df.loc[valid,"pre_"+g].median()} n_ref={len(valid)} r0={r_.loc[0]:.3f} r_ref={rref.median():.3f} D={D:.3f}')
