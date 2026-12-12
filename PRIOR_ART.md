# Prior art: flare radio blackouts (short-wave fadeout) seen by amateur radio networks

Searched 2026-12-12 (web search, HamSCI publication list, AGU Space Weather, arXiv).

## Verdict: NOT DONE. Proceed.

No published study has measured shortwave fadeout (SWF) flare by flare across the WSPR and/or RBN archives, or given a dose-response by flare class, band, solar zenith angle and path.
- The amateur-network work so far is case studies.
- The multi-flare statistics that do exist come from professional instruments: SuperDARN radars, over-the-horizon (OTH) radar noise, ionosondes and riometers.

The new part here is scale (2008–2026: two solar cycles, every M/X flare plus a C-class sample), the instruments (two independent citizen networks), and pre-registered predictions taken from the operational NOAA D-RAP model.

## What exists

| Work | Instrument | Flares | What it found / what it does not do |
|---|---|---|---|
| Frissell et al. 2014, *Space Weather* 10.1002/2014SW001132 | RBN | 1 (X2.9, 13 May 2013) | Global RBN paths fell to <35% of pre-flare levels. Single event. |
| Frissell et al. 2019, *Space Weather* 10.1029/2018SW002008 | RBN + WSPRNet | Sep 2017 (X9.3, X1.3, X8.2) | Dayside blackouts in the Caribbean, recovery from tens of minutes to hours, all HF bands. Case study of one fortnight. |
| Redmon et al. 2018, *Space Weather* (Sep 2017 Caribbean) | HF comms + models | Sep 2017 | Case study. |
| Squibb, Virginia Tech REU poster, 2015 (ARRL news 20 Aug 2015) | RBN + SuperDARN | several X-class (number not stated) | Lower bands fade earlier, lose more and recover later; recovery depends on intensity and decay rate. Qualitative; poster only. This is the qualitative precedent for P2 and P8. |
| Chakraborty et al. 2018, *Radio Science* 10.1002/2017RS006488 | SuperDARN ground scatter | dozens of M/X | SWF depth depends on SZA, frequency and flare intensity. Radar network only; few paths at mid/high latitude. |
| Berngardt et al. 2018 (arXiv 1709.01259, 1812.08878) | 35 OTH radars, sky noise 8–20 MHz | ~80 (2013–2017) | Absorption ∝ f^−1.6±0.3. Noise, not links; radars only. |
| *Earth Planets Space* 2020, 10.1186/s40623-020-01278-z | Japanese ionosondes (fmin) | long record | fmin shift rises with class (C1 ~2.1 MHz → X1 ~3.5 MHz), peaks at local noon. Four stations in one longitude sector. |
| Fiori et al. 2022, *Radio Science* 10.1029/2021RS007285 | riometers vs D-RAP | 21 X + 37 M (2011–2017) | D-RAP underestimates HF absorption. 30 MHz riometers, no link outcomes. |
| *SWSC* 2022 (aviation HF impact occurrence) | indices | 40 yr | Occurrence rates of SWF/PCA/auroral absorption. Not measured link loss. |
| Gerzoff & Frissell, HamSCI 2022 | WSPR 20 m SNR pairs (2.3M) | none | Sequential WSPR SNR scatter ~6 dB: the noise floor for our SNR metric. |
| Chakraborty et al., HamSCI 2024 | multipoint HF | few | Doppler flash, not blackout statistics. |

## The gap
1. No flare-by-flare census in any amateur network: amateur work so far is case studies of a few flares.
2. No dose-response curve from link outcomes (could two stations hear each other?) against GOES peak flux, by band.
3. No test of the operational NOAA D-RAP "highest affected frequency" rule on real links, at scale:
   HAF(1 dB) ≈ 10·log10(Ix) + 65 MHz, with Ix the GOES 0.1–0.8 nm peak in W m⁻². That gives about 15 MHz for M1 and about 25 MHz for X1.
4. No measured C-class sensitivity floor, and no measured false-positive rate against random times.

## Added after referee round 1 (2026-12-12)
- Chakraborty et al., probabilistic SWF detection in SuperDARN (many flares; monthly SWF counts vs flare counts).
- HamSCI 2024 posters: LeVeque (WSPR 40 m, single X flare); Collins (Grape Doppler, multiple events 2021–2023).
- Liu et al. 2026, Space Weather, 10.1029/2026SW005116 (ionosonde fmin, four X flares of Nov 2025).
- Classical SWF occurrence vs flare class (e.g. Mitra 1974, *Ionospheric Effects of Solar Flares*).
- D-RAP: Sauer & Wilkinson 2008, Space Weather; NOAA D-RAP2 documentation.
None of these is a multi-flare census from amateur link outcomes.

## Scoop risk
- HamSCI (Frissell group, Scranton/VT) owns this area and could have work in prep.
- Our defence: pre-registration (FREEZE.txt), both networks, open code, and full credit/citation to HamSCI.
- science-publish credit gate: cite Frissell 2014/2019, Chakraborty 2018 and Gerzoff & Frissell 2022, and offer the result to HamSCI as a contribution, not a rival claim.

## Sources
- https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2018SW002008
- https://hamsci.org/sites/default/files/article/file/Frissell%202014a%20-%20Ionospheric%20Sounding%20Using%20Real-Time%20Amateur%20Radio%20Reporting%20Networks.pdf
- https://www.arrl.org/news/undergrad-radio-amateur-uses-reverse-beacon-network-in-research-project
- https://zendy.io/title/10.1002/2017rs006488
- https://arxiv.org/pdf/1812.08878 , https://arxiv.org/pdf/1709.01259
- https://link.springer.com/article/10.1186/s40623-020-01278-z
- https://par.nsf.gov/servlets/purl/10326993
- https://www.swsc-journal.org/articles/swsc/full_html/2022/01/swsc220003/swsc220003.html
- https://hamsci.org/publications/2022/short-term-variability-associated-with-20-meter-sequential-matched-wspr
