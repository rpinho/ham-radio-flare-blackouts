"""Aggregated WSPR paths for the launch animation: 2-min frames, endpoints snapped to a 2-degree grid, counts only
(no callsigns). Usage: viz_paths.py 'YYYY-MM-DD HH:MM' 'YYYY-MM-DD HH:MM' out.csv"""
import sys, requests, io, pandas as pd
a, b, out = sys.argv[1:4]
q = f"""SELECT toStartOfInterval(time, INTERVAL 2 MINUTE) AS t, band,
  round(tx_lat/2)*2 AS tlat, round(tx_lon/2)*2 AS tlon, round(rx_lat/2)*2 AS rlat, round(rx_lon/2)*2 AS rlon, count() AS n
FROM wspr.rx WHERE time >= '{a}:00' AND time < '{b}:00' AND distance >= 300 AND band IN (7,14)
GROUP BY t, band, tlat, tlon, rlat, rlon ORDER BY t FORMAT CSVWithNames"""
r = requests.get('https://db2.wspr.live/', params={'query': ' '.join(q.split())}, timeout=300); r.raise_for_status()
df = pd.read_csv(io.StringIO(r.text)); df.to_csv(out, index=False); print(len(df), df.n.sum())
