# How big must a solar flare be to black out shortwave radio? A census of ~4,400 flares from hobby radio beacons, 2008–2026

## 1. Headline

**Data.** WSPR amateur-radio beacon reports (spots): about 13 billion on the public wspr.live mirrors.

**Events.** I measured the shortwave radio blackout (short-wave fadeout) after:
- every M- and X-class flare in the NCEI science flare summary of the primary GOES satellite, 2008–2026;
- random samples of C and B flares;
- random quiet times.

That is 5,270 events. 4,389 flares are measurable on at least one band and path group, and 3,599 on dayside paths.

**Gaps in the flare list.** Using only the primary satellite, as pre-registered, misses flares that fall in its data gaps. The referee found about 1.7% of M+ flares from 2022–2025 absent, including the X6.3 of 2024-02-22 and the X1.8 of 2012-10-23.

### Findings

- **Blackouts start at a definite size, and that size depends on frequency.** F50 is the GOES 1–8 Å peak flux at which half the flares wipe out at least half the expected dayside reports:

  | band | 80 m | 40 m | 30 m | 20 m | 17 m | 15 m | 10 m |
  |---|---|---|---|---|---|---|---|
  | F50 (W m⁻²) | 6.3e-6 | 3.9e-5 | 6.2e-5 | 9.0e-5 | 1.1e-4 | 1.3e-4 | 1.9e-4 |
  | ≈ class | C6 | M4 | M6 | M9 | X1.1 | X1.3 | X1.9 |

  The 95% bootstrap intervals are in `results/RESULTS.json`.
- **F50 rises with frequency much more slowly than the NOAA D-RAP rule implies.** This comparison is exploratory.
  - The D-RAP rule is highest affected frequency = 10·log10 Ix + 65 MHz.
  - A power law fitted to all seven bands gives F50 ∝ f^1.55. The fit is poor (rms 0.11 dex, curved residuals) and is driven by the 80 m point; without 80 m the exponent is 1.11. So the exponent lies somewhere around 1.1–1.6. It is not a measured constant.
  - Over 40–10 m, log10 F50 rises by 0.031 per MHz. For a fixed absorption, the D-RAP rule implies 0.1 per MHz.
  - D-RAP's 1-dB flux and our 50%-blackout flux meet near 10 m. At 40 m, a blackout needs about 24× D-RAP's 1-dB flux.
- **The Sun's height matters.** For flares ≥ M5 on 20 m:
  - paths with the Sun high (midpoint zenith angle < 45°) lose a median 60% of reports;
  - paths with the Sun low (60–75°) lose a median 31% (p = 2e-27).
- **Nightside paths show no detectable change:** median D on 20 m is +0.02 (n = 122). The null distribution is broad, with an IQR of about ±0.2.
- **False alarms are rare on 20 m and depend on band.** Random quiet times give a 1.3% false-alarm rate on 20 m (95% CI 0.6–2.6%; 0.9% when reweighted to the flare years). By band:

  | 80 m | 40 m | 30 m | 17 m | 15 m | 10 m | RBN 20 m |
  |---|---|---|---|---|---|---|
  | 2.2% | 0.2% | 1.5% | 5.2% | 7.6% | 7.0% | 6.7% |

- **I found no small flares with big effects beyond chance.** C-class flares "go dark" on 20 m at the chance rate: 8 of 612, against 8 of 596 quiet times.
- **Recovery** has a median of 42 min on 20 m.
  - It takes longer for long-decay flares (ρ = 0.24).
  - It does **not** take longer for brighter flares (ρ = −0.07). That was pre-registered, and it **failed**.
- **A second, independent network agrees.** In the Reverse Beacon Network (CW skimmers), D_WSPR and D_RBN correlate at ρ = 0.73 for 79 X-class flares (partial ρ controlling for flux: 0.67). All 5 flares ≥ X5 that are measurable in RBN are dark there.

### Did I find something new?

Yes, in the narrow sense of pre-registered predictions tested on new data. As far as I found (PRIOR_ART.md, with its search limits), there is no published flare-by-flare dose-response of link outcomes by band and zenith angle from amateur networks. Earlier amateur-network studies were case studies of a few flares.
- **What was already known:**
  - The qualitative physics is textbook: D-region absorption, frequency ordering, and zenith-angle dependence.
  - A 2015 RBN poster (Squibb, Virginia Tech REU) already reported, qualitatively for some X flares, the band ordering and slower recovery for slowly decaying flares.
- **What is new:** the census, the measured thresholds, the false-positive rates and the D-RAP comparison.

### Verification status

- **What was frozen, and when.** The analysis definitions and the nine predictions were frozen as text (FREEZE.txt) in git commit `ca11318`, before any census query, together with the flare-list and query code. The freeze time rests on git dates, with no external timestamp.
- **Code written after the freeze.** The metric and analysis code (`events.py`, `metric.py`, `compute.py`, `analyze.py`) came later. The blind referee audited it line by line against FREEZE.txt and found it faithful, with one small deviation:
  - P9's "≥ 80% of those ≥ X5" counts flares measurable in RBN rather than in both networks;
  - the outcome is the same either way (5/5 and 4/4).
- **Checks run:** null and false-positive controls; replication in a second instrument.
- **Blind clean-room referee, round 1:** ACCEPT_WITH_EDITS, with no fatal issues. All edits are applied; see §6 and `referee/`.

## 2. Pre-registered predictions (FREEZE.txt): 8 pass, 1 fails

| | prediction | result | verdict |
|---|---|---|---|
| P1 | 20 m, M1+: Spearman(log flux, D) > 0.3, p < 1e-6 | ρ = 0.52, p = 6e-183, n = 2,670 | PASS |
| P2 | F50 increases with frequency, 80 → 10 m | monotonic, 0 inversions | PASS |
| P3 | F50(20 m) in [M1, X3] | 9.0e-5 (≈ M9) | PASS |
| P4 | 20 m, ≥ M5: D(SZA < 45°) > D(60–75°) | 0.60 vs 0.31, p = 2e-27 | PASS |
| P5 | nightside, ≥ X1: median D in ±0.1 and ≈ quiet | 20 m +0.02 (n = 122), 40 m −0.02 (n = 145); MWU p = 0.69, 0.86 | PASS |
| P6 | quiet-time false-positive rate < 5% (20 m) | 1.3% (8/596) | PASS |
| P7 | named big flares are dark | see below | PASS 5/5 |
| P8 | T_rec rises with decay time AND with peak flux | decay ρ = 0.24 (p = 2e-5); flux ρ = −0.07 (p = 0.19) | **FAIL** |
| P9 | RBN: ρ(D_WSPR, D_RBN) > 0.5; ≥ 80% of ≥ X5 dark | ρ = 0.73 (n = 79); 5/5 measurable in RBN (4/4 in both networks) | PASS |

**P7 detail:**

| flare | D |
|---|---|
| 2017-09-06 | 1.00 |
| 2017-09-10 | 1.00 |
| 2024-05-14 | 0.89 |
| 2024-10-03 | 0.60 |
| 2013-05-13 | 0.98 |
| 2011-08-09 | untestable (56 pre-window spots) |

## 3. Method (as frozen in FREEZE.txt)

- **Flares.** NOAA/NCEI GOES XRS L2 flare summaries on the science scale (no 0.7 factor for GOES 13–15), from the primary satellite of each epoch.
  - Example: the 2017 "X9.3" (operational class) appears here as 1.34e-3.
  - Classes in this report are on the science scale. Up to GOES-15's last primary day (2020-03-04), the operational class is about 0.7× ours.
  - Events before 2009-09-19 come from the NGDC operational reports, divided by 0.7.
- **WSPR.** Aggregated on the server at wspr.live with one SQL query per event (`src/wsprq.py`).
  - Skywave spots only (≥ 300 km), on 10 bands.
  - The solar zenith angle is computed per spot at the transmitter, the receiver and the great-circle midpoint.
  - DAY = all three < 75° and midpoint < 60°. NIGHT = all three > 105°.
- **Windows** (minutes):
  - pre-flare P = [start−60, start−5);
  - effect W = [peak, peak+20);
  - r = rate in W / rate in P.
- **Baseline.** The same clock windows on days ±1..±7.
  - A reference day counts only if no ≥ M1 flare falls in its window; at least 3 are needed.
  - Blackout depth: D = 1 − r_event / median(r_ref).
  - Dark: D ≥ 0.5.
  - Measurable: ≥ 100 spots in P on the event day and on the median reference day.
- **Recovery time T_rec.** The first 10-min window after the peak whose normalised rate is back to ≥ 0.8. Computed for dark events only, censored at 180 min.
- **F50.** Logistic regression of 1[D ≥ 0.5] on log10 flux, over all B/C/M/X census flares, with 300 bootstrap resamples.
- **RBN.**
  - Daily CSVs.
  - Skimmer and DX positions from cty.dat entity centroids, which are coarse.
  - DAY = SZA < 60° at both ends.
  - Events: X1+ flares and 200 quiet times.
- **Sizes.**
  - Events: 5,270 (3,370 M+, 800 C, 300 B, 800 quiet).
  - Measurable on 20 m DAY: 2,670 M+, 612 C, 202 B, 596 quiet.
  - The event × band × group table has 262,835 rows, of which 34% are measurable.

**Figures:**
- `figures/fig1_dose_response.png`: D vs flux, by band. Each point is the median over flares measurable on dayside paths in that band.
- `fig2_superposed_epoch_20m.png`: median 20 m rate around the X-ray peak. The dip starts about 15 min before the peak, while the flux is still rising.
- `fig3_controls_20m.png`: the controls.
- `fig4_sza_20m.png`: dependence on zenith angle.

## 4. Caveats

- **Counts, not signal strength.** D is a loss in report counts. It mixes absorption with the WSPR decoding threshold, so F50 is a "most links lost" threshold, not an absorption in dB. Stronger transmitters survive longer.
- **The station network changes.** On 1 June, WSPR logged 58,346 spots in 2010 and 4,117,700 in 2025 (about 70×), and the bands differ in geography. Several checks show this does not drive the result:
  - the ratio-of-ratios baseline cancels slow changes;
  - cycles 24 and 25 give the same F50 on 20 m (9.6e-5 vs 8.6e-5);
  - the referee found P1 holds within each era (ρ = 0.45, 0.48, 0.54), and year and log n_pre add nothing to a fit of D on log flux.

  But the higher bands (15/10 m) are measurable mostly in cycle 25, and daytime 80 m paths are few and short.
- **Overlapping flares.** 640 of the 2,670 measurable M+ events have another M+ peak inside the window. Excluding them leaves P1 unchanged (ρ = 0.53, referee).
- **Geomagnetic storms are an untested confound.**
  - Reference days exclude ≥ M1 flares but not storms.
  - CME arrivals 1–3 days after big flares fall on reference days.
  - The within-day ratio and the median over up to 14 reference days should absorb slow storm-time shifts. This was not tested.
- **The quiet-time controls are not a perfect match to the flares.**
  - They cluster at solar minimum: 56% fall in 2016–2021.
  - They are also stricter than the flare windows: no ≥ C1 flare within 4.5 h.
  - The 20 m false-alarm rate is flat across eras, and 0.9% when reweighted to the M+ year mix.
  - The false-alarm rate is higher on 15/10 m (about 7%), so those bands' F50s sit above that floor.
- **RBN positions are country centroids.** For large countries (USA, Russia) the day/night class is approximate. This should dilute D toward 0.
- **The D-RAP comparison is exploratory.**
  - D-RAP's HAF (Sauer & Wilkinson 2008; NOAA D-RAP2 documentation) is a 1-dB vertical-absorption frequency at the subsolar point, scaling with cos(SZA)^0.75. F50 pools paths with midpoint SZA 0–60° and is a loss-of-reports threshold.
  - Since GOES-16 became primary in 2020, the operational and science scales agree. For GOES 13–15-era calibrations the ratios would shift by about ×0.7.
  - Treat the ratios as indicative only.
- **No per-callsign output.** Only aggregates are published.
- **Practical notes.**
  - FREEZE.txt names db1.wspr.live; the fetch used the db2 mirror (same data; db1 was throttled).
  - `get_goes.sh` also downloads GOES-18, which the pre-registered list does not use.
  - Two 2008 B events have no WSPR data, so 5,268 of the 5,270 events have metrics.
  - `requirements.txt` pins recent versions; the analysis also runs on pandas 2.3 / scipy 1.13.

## 5. Reproduce

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
sh src/get_goes.sh                      # GOES flare summaries (NCEI), checksums in data/goes/SHA256SUMS
.venv/bin/python src/flares.py          # data/flares.csv
.venv/bin/python src/events.py          # data/events.csv (seeded)
.venv/bin/python src/fetch_wspr.py      # ~1.5-3 h against db2.wspr.live, data/wspr/*.parquet
sh src/get_cty.sh                       # prefix -> location table for RBN
.venv/bin/python src/rbn.py             # RBN daily files -> data/rbn/agg_*.parquet
.venv/bin/python src/compute.py wspr && .venv/bin/python src/compute.py rbn
.venv/bin/python src/analyze.py         # P1-P9 -> results/RESULTS.json
.venv/bin/python src/robustness.py      # exploratory -> results/ROBUSTNESS.json
.venv/bin/python src/figures.py
```

- **Server aggregates:** the per-event aggregates (2-min counts per band × SZA class, no callsigns) are in the Zenodo deposit as `wspr_agg.parquet` (360 MB, all events in one file; rows of the mixed day/night class 'X' are omitted because no analysis uses them) and `rbn_agg.tar.gz`. Run `src/unpack_wspr_agg.py wspr_agg.parquet` and untar `rbn_agg.tar.gz` into `data/`, then run `compute.py` onwards without querying the servers. This reproduces every measurable metric exactly.
- **Metric table:** the per-event table is in the repo (`results/metrics_wspr.csv.gz`), so `analyze.py` runs directly.

## 6. Referee and next steps

**Referee, round 1:** blind clean-room review (`referee/REFEREE_REPORT_R1.md`, prompt in `referee/`). Verdict: ACCEPT_WITH_EDITS, with no fatal issues.

What it did:
- re-measured 7 events with its own SQL on the live database (|ΔD| ≤ 0.04);
- re-derived the flare list from NCEI;
- reproduced every number.

This version addresses its five major points and its minor points. The five major points were:
- the frequency-exponent fit;
- the completeness wording;
- missing file references;
- the prior-art dating;
- the scope of the pre-registration.

**Next steps:**
- SNR-based absorption in dB for surviving spots, for a calibrated comparison with D-RAP;
- a gap-filled flare list (backup satellites);
- a per-path-length analysis;
- offering the census to HamSCI as a community dataset.

## Credits

- **Data:** WSPRnet and the wspr.live mirror; the WSPR protocol (Joe Taylor, K1JT); the Reverse Beacon Network; NOAA/NCEI GOES XRS; cty.dat (AD1C).
- **Precedents:** Frissell et al. 2014 and 2019 (HamSCI); Squibb 2015 (Virginia Tech REU poster, RBN + SuperDARN).
- **Who did what:** AI agents (Claude) did the analysis under the direction of Ricardo Pinho.
