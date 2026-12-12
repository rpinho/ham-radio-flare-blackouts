# How big does a solar flare have to be to black out shortwave radio?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25127487.svg)](https://doi.org/10.5281/zenodo.25127487)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

A flare-by-flare census from amateur radio beacon reports (WSPR) and the Reverse Beacon Network, 2008–2026.

Hobby radio stations around the world report every beacon they hear. The WSPR archive holds about 13 billion of these reports.
When a solar flare's X-rays hit the sunlit side of the Earth, the lowest layer of the ionosphere (the D region) starts
absorbing shortwave signals, and the reports stop. I measured that drop for every M- and X-class flare in the NCEI science flare summary of the primary GOES satellite,
2008–2026, plus random samples of C and B flares and random quiet times. That is 5,270 events; 3,599 flares were
measurable on dayside paths. (Flares that fell in the primary satellite's data gaps are missing, about 2% of M+ flares.)

![dose-response](figures/fig1_dose_response.png)

## Results

The analysis definitions and nine predictions were frozen as text in [FREEZE.txt](FREEZE.txt) (commit `ca11318`) before any census query; the analysis code was written afterwards and the referee checked it against that text. 8 of 9 passed.
Details are in [REPORT.md](REPORT.md).

- **Threshold by band.** F50 is the X-ray peak flux at which half of all flares wipe out at least half of the expected dayside reports.
  - 80 m: 6.3e-6 W/m² (about C6)
  - 40 m: 3.9e-5 (M4)
  - 20 m: 9.0e-5 (M9)
  - 10 m: 1.9e-4 (X1.9)
- **Frequency scaling.** F50 grows with frequency much more slowly than NOAA's D-RAP rule implies. A single power law fits poorly: f^1.55 with 80 m, f^1.11 without it. Exploratory.
- **Sun angle.** For flares of M5 and above on 20 m, paths with the Sun high (zenith angle under 45°) lose a median 60% of reports. Paths with a low Sun (60–75°) lose 31%.
- **Controls.**
  - Nightside paths show no detectable change during X-class flares (median D +0.02 on 20 m, −0.02 on 40 m).
  - Random quiet times give 1.3% false alarms on 20 m. The rate depends on the band: 0.2% on 40 m, about 7% on 15 m and 10 m.
  - C-class flares go dark on 20 m at the same 1.3% rate, so I found no "small flare, big blackout" events beyond chance.
- **Recovery.** The median is 42 minutes on 20 m. Recovery takes longer for flares that decay slowly. It does not take longer for brighter flares; that was the one prediction that failed.
- **Second instrument.** The Reverse Beacon Network agrees: ρ = 0.73 between the two networks' blackout depths for 79 X-class flares.
- **Known flares.** 6 Sep 2017, 10 Sep 2017, 13 May 2013 and 14 May 2024 took 20 m dayside reports down by 89–100%. The 3 Oct 2024 X9.0 took them down by 60%.

![superposed epoch](figures/fig2_superposed_epoch_20m.png)

## What this is and isn't

- **It measures lost reports, not absorption in dB.** F50 is a "most links lost" threshold, not a physical absorption value.
- **It is not peer-reviewed.** A blind clean-room referee re-measured 7 events on the live database and reproduced the numbers (verdict ACCEPT_WITH_EDITS, no fatal issues; edits applied). The report is in [`referee/`](referee/).
- **The physics is textbook.** The new part is the census itself: thousands of flares measured on real links across two networks, the per-band thresholds, the false-positive rate, and a comparison with NOAA's D-RAP rule. Earlier amateur-radio studies were case studies of a few flares, and a 2015 RBN poster (Squibb) already saw the band ordering qualitatively ([PRIOR_ART.md](PRIOR_ART.md)). Geomagnetic storms were not tested as a confound.
- **Only aggregates are published.** No callsigns.

## Reproduce

See REPORT.md §5. `src/analyze.py` re-runs every prediction from `results/metrics_wspr.csv.gz` in seconds.
The per-event server aggregates (360 MB, no callsigns) are in the [Zenodo deposit](https://doi.org/10.5281/zenodo.25127488); `src/unpack_wspr_agg.py` lays them out for `compute.py`.

## Credits

- **Data:** WSPRnet and the [wspr.live](https://wspr.live) mirror; WSPR by Joe Taylor, K1JT; the [Reverse Beacon Network](https://reversebeacon.net); NOAA/NCEI GOES XRS flare summaries; cty.dat by AD1C.
- **Earlier work:** the single-flare studies this builds on are Frissell et al. 2014 and 2019 (HamSCI) and Squibb 2015.
- **How it was made:** AI agents (Claude) did the analysis; I directed it.

License: CC-BY-4.0.

## Cite

Pinho, R. (2026). *How big must a solar flare be to black out shortwave radio? A flare-by-flare census from amateur radio networks (WSPR, Reverse Beacon Network), 2008-2026* (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.25127488 (all versions: https://doi.org/10.5281/zenodo.25127487)
