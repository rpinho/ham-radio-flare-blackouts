"""Server-side aggregation of WSPR spots on db1.wspr.live (ClickHouse).
For one UTC day and clock window, return spot counts per 2-min bin x band x path class.
Path class (frozen, see FREEZE.txt): solar zenith angle (SZA) at tx, rx and great-circle midpoint.
  D0: all three SZA<75 and midpoint SZA in [0,30)  D1: [30,45)  D2: [45,60)  D3: [60,75)
  N : all three SZA>105 (nightside)                X : anything else
Only skywave paths: distance >= 300 km.
"""
import numpy as np, pandas as pd, requests, io, time, math

import itertools
import os
URLS = itertools.cycle([os.environ.get('WSPR_URL', 'https://db2.wspr.live/')])
BANDS = {1: '160m', 3: '80m', 5: '60m', 7: '40m', 10: '30m', 14: '20m', 18: '17m', 21: '15m', 24: '12m', 28: '10m'}

def sun(day):
    """declination (deg) and equation of time (min) at 12 UTC of the day (NOAA approximation)."""
    d = pd.Timestamp(day)
    g = 2 * math.pi / 365 * (d.day_of_year - 1)
    eot = 229.18 * (0.000075 + 0.001868*math.cos(g) - 0.032077*math.sin(g) - 0.014615*math.cos(2*g) - 0.040849*math.sin(2*g))
    dec = (0.006918 - 0.399912*math.cos(g) + 0.070257*math.sin(g) - 0.006758*math.cos(2*g) + 0.000907*math.sin(2*g)
           - 0.002697*math.cos(3*g) + 0.00148*math.sin(3*g)) * 180/math.pi
    return dec, eot

def sql(ranges):
    """ranges: list of (t0, t1) timestamps. Sun position computed per spot from day-of-year (NOAA approximation)."""
    r = 'pi()/180'
    g = "(2*pi()/365*(toDayOfYear(time)-1))"
    eot = f"(229.18*(0.000075+0.001868*cos({g})-0.032077*sin({g})-0.014615*cos(2*{g})-0.040849*sin(2*{g})))"
    dec = (f"(0.006918-0.399912*cos({g})+0.070257*sin({g})-0.006758*cos(2*{g})+0.000907*sin(2*{g})"
           f"-0.002697*cos(3*{g})+0.00148*sin(3*{g}))")
    sslon = f"(-15*((toHour(time)+toMinute(time)/60) - 12 + {eot}/60))"
    def cz(lat, lon):
        return f"(sin(dec)*sin({lat}*{r}) + cos(dec)*cos({lat}*{r})*cos(({lon}-sslon)*{r}))"
    mid = (f"atan2(sin(tx_lat*{r})+sin(rx_lat*{r}), sqrt(pow(cos(tx_lat*{r})+cos(rx_lat*{r})*cos((rx_lon-tx_lon)*{r}),2)"
           f"+pow(cos(rx_lat*{r})*sin((rx_lon-tx_lon)*{r}),2)))*180/pi()")
    midlon = (f"(tx_lon + atan2(cos(rx_lat*{r})*sin((rx_lon-tx_lon)*{r}), cos(tx_lat*{r})+cos(rx_lat*{r})*cos((rx_lon-tx_lon)*{r}))*180/pi())")
    c75, c105, c30, c45, c60 = [math.cos(math.radians(a)) for a in (75, 105, 30, 45, 60)]
    where = ' OR '.join(f"(time >= '{pd.Timestamp(a):%Y-%m-%d %H:%M:%S}' AND time < '{pd.Timestamp(b):%Y-%m-%d %H:%M:%S}')" for a, b in ranges)
    q = f"""
    SELECT toStartOfInterval(time, INTERVAL 2 MINUTE) AS t, band,
      multiIf(least(ct,cr,cm) > {c75:.6f}, multiIf(cm > {c30:.6f}, 'D0', cm > {c45:.6f}, 'D1', cm > {c60:.6f}, 'D2', 'D3'),
              greatest(ct,cr,cm) < {c105:.6f}, 'N', 'X') AS cls,
      count() AS n, uniq(rx_sign) AS nrx, uniq(tx_sign) AS ntx, round(avg(snr),2) AS snr
    FROM (SELECT time, band, rx_sign, tx_sign, snr,
            {cz('tx_lat','tx_lon')} AS ct, {cz('rx_lat','rx_lon')} AS cr, {cz('ml','mlon')} AS cm
          FROM (SELECT time, band, rx_sign, tx_sign, snr, tx_lat, tx_lon, rx_lat, rx_lon, {mid} AS ml, {midlon} AS mlon,
                  {dec} AS dec, {sslon} AS sslon
                FROM wspr.rx WHERE ({where})
                  AND distance >= 300 AND band IN ({','.join(map(str, BANDS))})))
    GROUP BY t, band, cls ORDER BY t, band, cls FORMAT CSVWithNames"""
    return q

def fetch(ranges, tries=5):
    q = sql(ranges)
    for k in range(tries):
        try:
            r = requests.get(next(URLS), params={"query": " ".join(q.split())}, timeout=300)
            if r.status_code == 200:
                return pd.read_csv(io.StringIO(r.text), parse_dates=['t'])
            err = r.text[:300]
        except Exception as e:
            err = str(e)
        time.sleep(10 * (k + 1))
    raise RuntimeError(err)

if __name__ == '__main__':
    t = time.time()
    df = fetch([(f'2017-09-{d:02d} 10:00', f'2017-09-{d:02d} 15:00') for d in range(1,14)])
    print(time.time() - t, len(df))
    x = df[(df.band == 14)&(df.t.dt.day==6)].pivot_table(index='t', columns='cls', values='n', aggfunc='sum').fillna(0)
    print(x.iloc[::5].to_string())
