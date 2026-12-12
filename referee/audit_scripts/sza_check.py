import io, requests, pandas as pd, numpy as np, math
q = """SELECT time, tx_lat, tx_lon, rx_lat, rx_lon FROM wspr.rx WHERE band=14 AND distance>=300 AND
 ((time >= '2017-09-06 12:00:00' AND time < '2017-09-06 12:02:00') OR (time >= '2024-10-03 12:20:00' AND time < '2024-10-03 12:22:00')
  OR (time >= '2019-12-21 06:00:00' AND time < '2019-12-21 06:02:00') OR (time >= '2015-06-21 18:00:00' AND time < '2015-06-21 18:02:00'))
 ORDER BY cityHash64(id) LIMIT 4000 FORMAT CSVWithNames"""
r = requests.get('https://db2.wspr.live/', params={'query': ' '.join(q.split())}, timeout=300); print('HTTP', r.status_code)
df = pd.read_csv(io.StringIO(r.text), parse_dates=['time']); df.to_csv('dl/sza_rows.csv', index=False); print(len(df))
# precise: NOAA solar calculator (Julian century) algorithm
def noaa_cosz(lat, lon, t):
    jd = t.map(pd.Timestamp.to_julian_date).values; T = (jd - 2451545.0) / 36525
    L0 = (280.46646 + T*(36000.76983 + 0.0003032*T)) % 360; Mn = 357.52911 + T*(35999.05029 - 0.0001537*T)
    e = 0.016708634 - T*(0.000042037 + 0.0000001267*T)
    C = np.sin(np.radians(Mn))*(1.914602 - T*(0.004817+0.000014*T)) + np.sin(np.radians(2*Mn))*(0.019993-0.000101*T) + np.sin(np.radians(3*Mn))*0.000289
    lam = L0 + C - 0.00569 - 0.00478*np.sin(np.radians(125.04 - 1934.136*T))
    eps0 = 23 + (26 + (21.448 - T*(46.815 + T*(0.00059 - T*0.001813)))/60)/60
    eps = eps0 + 0.00256*np.cos(np.radians(125.04 - 1934.136*T))
    dec = np.arcsin(np.sin(np.radians(eps))*np.sin(np.radians(lam)))
    y = np.tan(np.radians(eps/2))**2
    eot = 4*np.degrees(y*np.sin(2*np.radians(L0)) - 2*e*np.sin(np.radians(Mn)) + 4*e*y*np.sin(np.radians(Mn))*np.cos(2*np.radians(L0))
                       - 0.5*y*y*np.sin(4*np.radians(L0)) - 1.25*e*e*np.sin(2*np.radians(Mn)))
    mins = t.dt.hour.values*60 + t.dt.minute.values + t.dt.second.values/60
    ha = (mins + eot + 4*lon)/4 - 180
    return np.sin(np.radians(lat))*np.sin(dec) + np.cos(np.radians(lat))*np.cos(dec)*np.cos(np.radians(ha))
# package formula (ported from src/wsprq.py SQL)
def pkg_cosz(lat, lon, t):
    g = 2*np.pi/365*(t.dt.day_of_year.values - 1)
    eot = 229.18*(0.000075+0.001868*np.cos(g)-0.032077*np.sin(g)-0.014615*np.cos(2*g)-0.040849*np.sin(2*g))
    dec = (0.006918-0.399912*np.cos(g)+0.070257*np.sin(g)-0.006758*np.cos(2*g)+0.000907*np.sin(2*g)-0.002697*np.cos(3*g)+0.00148*np.sin(3*g))
    ss = -15*((t.dt.hour.values + t.dt.minute.values/60) - 12 + eot/60)
    return np.sin(np.radians(lat))*np.sin(dec)+np.cos(np.radians(lat))*np.cos(dec)*np.cos(np.radians(lon-ss))
def mid(a1, o1, a2, o2):
    v = np.array([np.cos(np.radians(a1))*np.cos(np.radians(o1)) + np.cos(np.radians(a2))*np.cos(np.radians(o2)),
                  np.cos(np.radians(a1))*np.sin(np.radians(o1)) + np.cos(np.radians(a2))*np.sin(np.radians(o2)),
                  np.sin(np.radians(a1)) + np.sin(np.radians(a2))])
    return np.degrees(np.arctan2(v[2], np.hypot(v[0], v[1]))), np.degrees(np.arctan2(v[1], v[0]))
def pkg_mid(a1,o1,a2,o2):
    r=np.pi/180
    ml = np.degrees(np.arctan2(np.sin(a1*r)+np.sin(a2*r), np.sqrt((np.cos(a1*r)+np.cos(a2*r)*np.cos((o2-o1)*r))**2+(np.cos(a2*r)*np.sin((o2-o1)*r))**2)))
    mlon = o1 + np.degrees(np.arctan2(np.cos(a2*r)*np.sin((o2-o1)*r), np.cos(a1*r)+np.cos(a2*r)*np.cos((o2-o1)*r)))
    return ml, mlon
def classify(ct, cr, cm):
    z = np.degrees(np.arccos(np.clip(np.c_[ct, cr, cm], -1, 1)))
    out = np.where(z.max(1) < 75, np.select([z[:,2] < 30, z[:,2] < 45, z[:,2] < 60], ['D0','D1','D2'], 'D3'), np.where(z.min(1) > 105, 'N', 'X'))
    return out, z
t = df.time
ml, mo = mid(df.tx_lat, df.tx_lon, df.rx_lat, df.rx_lon); pl, po = pkg_mid(df.tx_lat.values, df.tx_lon.values, df.rx_lat.values, df.rx_lon.values)
dlon = ((mo - po + 180) % 360) - 180
print('midpoint diff: max |dlat|', np.abs(ml-pl).max().round(4), 'max |dlon|', np.abs(dlon).max().round(4))
c_ref, z_ref = classify(noaa_cosz(df.tx_lat.values, df.tx_lon.values, t), noaa_cosz(df.rx_lat.values, df.rx_lon.values, t), noaa_cosz(ml, mo, t))
c_pkg, z_pkg = classify(pkg_cosz(df.tx_lat.values, df.tx_lon.values, t), pkg_cosz(df.rx_lat.values, df.rx_lon.values, t), pkg_cosz(pl, po, t))
print('max |SZA diff| deg', np.abs(z_ref - z_pkg).max().round(3), 'median', np.median(np.abs(z_ref-z_pkg)).round(3))
print('class agreement', (c_ref == c_pkg).mean().round(4), 'n disagree', (c_ref != c_pkg).sum())
print(pd.crosstab(pd.Series(c_pkg, name='pkg'), pd.Series(c_ref, name='noaa')).to_string())
df['cls_pkg'] = c_pkg; df['cls_ref'] = c_ref; df['zt'], df['zr'], df['zm'] = z_ref.T.round(1)
print(df.sample(10, random_state=1).to_string(index=False))
# sanity: subsolar point 2017-09-06 12:02 ~ lat 6.4N lon ~ -0.5 (EoT ~ +1.9 min)
