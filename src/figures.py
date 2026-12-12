"""Figures for the report. fig1 dose-response by band, fig2 superposed epoch (20 m), fig3 controls, fig4 SZA."""
import pandas as pd, numpy as np, os, sys, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from multiprocessing import Pool
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(__file__))
from metric import valid_ref, MIN
D = os.path.join(os.path.dirname(__file__), '..', 'data'); R = os.path.join(os.path.dirname(__file__), '..', 'results')
FG = os.path.join(os.path.dirname(__file__), '..', 'figures'); os.makedirs(FG, exist_ok=True)
def curve(ev):
    f = os.path.join(D, 'wspr', f'{ev.flare_id}.parquet')
    df = pd.read_parquet(f); df['t'] = pd.to_datetime(df.t)
    x = df[(df.band == 14) & df.cls.isin(['D0', 'D1', 'D2'])].groupby('t').n.sum()
    refs = [k for k in range(-7, 8) if k != 0 and valid_ref(ev.s - 90 * MIN + pd.Timedelta(days=k), ev.peak + 180 * MIN + pd.Timedelta(days=k))]
    if len(refs) < 3: return None
    grid = np.arange(-60, 182, 2)
    def norm(k):
        o = pd.Timedelta(days=k)
        pre = x[(x.index >= ev.s - 60 * MIN + o) & (x.index < ev.s - 5 * MIN + o)].sum()
        if pre < 100: return None
        plen = (ev.s - 5 * MIN - (ev.s - 60 * MIN)) / MIN
        tt = (ev.peak + o).floor('2min') + pd.to_timedelta(grid, 'min')
        return x.reindex(tt).fillna(0).values / 2 / (pre / plen)
    c0 = norm(0); cr = [norm(k) for k in refs]; cr = [c for c in cr if c is not None]
    if c0 is None or len(cr) < 3: return None
    return c0 / np.maximum(np.median(cr, axis=0), 1e-9)

if __name__ == '__main__':
    M = pd.read_csv(os.path.join(R, 'metrics_wspr.csv.gz'), parse_dates=['peak']); M = M[M.measurable]
    fl = M[M.kind.isin(['M+', 'C', 'B'])]; q = M[M.kind == 'quiet']
    BN = {3: '80 m', 7: '40 m', 10: '30 m', 14: '20 m', 18: '17 m', 21: '15 m', 28: '10 m'}
    RES = json.load(open(os.path.join(R, 'RESULTS.json')))
    cols = plt.cm.viridis(np.linspace(0, 0.95, 7))
    # fig1
    fig, ax = plt.subplots(figsize=(7, 4.5))
    edges = np.logspace(-7, -3, 17)
    for c, (b, name) in zip(cols, BN.items()):
        x = fl[(fl.band == b) & (fl.group == 'DAY')]
        idx = np.digitize(x.peak_flux, edges)
        med = [x.D[idx == i].median() if (idx == i).sum() >= 8 else np.nan for i in range(1, len(edges))]
        ctr = np.sqrt(edges[1:] * edges[:-1])
        ax.plot(ctr, med, 'o-', color=c, ms=3.5, label=f"{name}  F50={RES['P2']['F50'][name.replace(' ', '')]['F50']:.1e}")
    for v, l in [(1e-6, 'C1'), (1e-5, 'M1'), (1e-4, 'X1'), (1e-3, 'X10')]:
        ax.axvline(v, color='0.85', lw=0.8, zorder=0); ax.text(v * 1.08, -0.12, l, color='0.5', fontsize=8)
    ax.axhline(0, color='0.6', lw=0.8); ax.axhline(0.5, color='0.6', lw=0.8, ls=':')
    ax.set_xscale('log'); ax.set_xlabel('GOES 1–8 Å peak flux (W m$^{-2}$, science scale)')
    ax.set_ylabel('Blackout depth D (median)\n1 = all dayside reports lost'); ax.set_ylim(-0.15, 1.05)
    ax.set_title(f'{fl[fl.group == "DAY"].flare_id.nunique()} flares 2008–2026, WSPR dayside paths (midpoint SZA<60°)', fontsize=10)
    ax.legend(fontsize=7.5, loc='upper left'); fig.tight_layout(); fig.savefig(os.path.join(FG, 'fig1_dose_response.png'), dpi=160)

    # fig2 superposed epoch: normalised 20 m DAY rate per 2-min bin from -60 to +180 min
    E = pd.read_csv(os.path.join(D, 'events.csv'), parse_dates=['start', 'peak', 'end', 's'])
    groups = [('quiet times', E[E.kind == 'quiet']), ('C1–C9', E[(E.peak_flux >= 1e-6) & (E.peak_flux < 1e-5)]),
              ('M1–M4.9', E[(E.peak_flux >= 1e-5) & (E.peak_flux < 5e-5)]), ('M5–X0.9', E[(E.peak_flux >= 5e-5) & (E.peak_flux < 1e-4)]),
              ('X1–X2.9', E[(E.peak_flux >= 1e-4) & (E.peak_flux < 3e-4)]), ('≥X3', E[E.peak_flux >= 3e-4])]
    fig, ax = plt.subplots(figsize=(7, 4.2)); grid = np.arange(-60, 182, 2); SE = {}
    with Pool(8) as p:
        for (name, g), c in zip(groups, ['0.5'] + list(plt.cm.inferno(np.linspace(0.15, 0.8, 5)))):
            cs = [z for z in p.map(curve, [SimpleNamespace(**r) for r in g.to_dict('records')], chunksize=8) if z is not None]
            m = np.median(np.vstack(cs), axis=0); SE[name] = dict(n=len(cs), curve=m.round(3).tolist())
            ax.plot(grid, m, color=c, lw=1.8, label=f'{name} (n={len(cs)})')
    json.dump(dict(minutes=grid.tolist(), **SE), open(os.path.join(R, 'superposed_epoch_20m.json'), 'w'))
    ax.axvline(0, color='0.7', lw=0.8); ax.axhline(1, color='0.7', lw=0.8, ls=':')
    ax.set_xlabel('minutes from GOES X-ray peak'); ax.set_ylabel('20 m dayside WSPR spot rate\n(relative to expected)')
    ax.set_ylim(0, 1.4); ax.legend(fontsize=7.5, loc='lower right'); ax.set_title('Superposed epoch, median over events', fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(FG, 'fig2_superposed_epoch_20m.png'), dpi=160)

    # fig3 controls
    fig, ax = plt.subplots(figsize=(7, 3.8)); bins = np.linspace(-1, 1, 41)
    X = fl[fl.peak_flux >= 1e-4]
    for d, lab, c in [(q[(q.band == 14) & (q.group == 'DAY')].D, 'quiet times, dayside', '0.55'),
                      (X[(X.band == 14) & (X.group == 'N')].D, 'X-class flares, nightside paths', 'tab:blue'),
                      (X[(X.band == 14) & (X.group == 'DAY')].D, 'X-class flares, dayside paths', 'tab:red')]:
        ax.hist(d.clip(-1, 1), bins=bins, histtype='step', lw=1.8, density=True, color=c, label=f'{lab} (n={len(d)})')
    ax.axvline(0.5, color='k', ls=':', lw=0.8); ax.set_xlabel('Blackout depth D, 20 m'); ax.set_ylabel('density')
    ax.legend(fontsize=8, loc='upper left'); fig.tight_layout(); fig.savefig(os.path.join(FG, 'fig3_controls_20m.png'), dpi=160)

    # fig4 SZA
    fig, ax = plt.subplots(figsize=(6, 4)); x = fl[fl.band == 14]
    for g, lab, c in [('D01', 'midpoint SZA < 45°', 'tab:red'), ('D2', '45–60°', 'tab:orange'), ('D3', '60–75°', 'tab:olive')]:
        y = x[x.group == g]; idx = np.digitize(y.peak_flux, edges)
        med = [y.D[idx == i].median() if (idx == i).sum() >= 8 else np.nan for i in range(1, len(edges))]
        ax.plot(np.sqrt(edges[1:] * edges[:-1]), med, 'o-', ms=3.5, color=c, label=lab)
    ax.set_xscale('log'); ax.axhline(0, color='0.6', lw=0.8); ax.set_xlabel('GOES peak flux (W m$^{-2}$)'); ax.set_ylabel('median D, 20 m')
    ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(os.path.join(FG, 'fig4_sza_20m.png'), dpi=160)
    print('ok')
