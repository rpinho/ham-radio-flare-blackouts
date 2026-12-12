# Referee report: "How big must a solar flare be to black out shortwave radio? A census of 4,400 flares from hobby radio beacons, 2009–2026"

Blind, independent audit of the package in this directory (commits `ca11318` freeze, `f23be61` results), carried out 2026-12-12.
All audit scripts, downloads and outputs are in `_referee_audit/`. I ran every check myself in the foreground.

## 1. Summary of the claims

1. **Census.** 5,270 events: 3,370 GOES M/X flares, 800 C, 300 B and 800 quiet times. 4,389 flares are measurable on at least one band.
2. **Blackout metric.** For each event, D = 1 − r_event/median(r_ref), where r is the ratio of dayside WSPR spot rates (effect window over pre-flare window) and r_ref is the same ratio on flare-free reference days within ±7 days.
3. **Pre-registration.** Nine predictions were frozen in FREEZE.txt before the census; 8 pass and P8 fails.
4. **Per-band thresholds (F50).** From a logistic fit: 80 m 6.3e-6, 40 m 3.9e-5, 30 m 6.2e-5, 20 m 9.0e-5, 17 m 1.1e-4, 15 m 1.3e-4, 10 m 1.9e-4 W m⁻² (science scale).
5. **Exploratory results.**
   - F50 ∝ f^1.55 (95% CI 1.45–1.65).
   - The measured F50 differs strongly from the D-RAP 1-dB HAF rule (24× at 40 m, ≈1× at 10 m).
6. **Controls.**
   - Nightside paths show no change during X flares.
   - The quiet-time false-positive rate (FPR) on 20 m is 1.3%.
   - C flares go dark on 20 m at the chance rate (8/612 vs 8/596).
7. **Sun angle.** For ≥M5 flares on 20 m, median D is 0.60 at SZA < 45° and 0.31 at 60–75°.
8. **Recovery.** Median T_rec is 42 min; it correlates with flare decay time but not with peak flux (P8 fails).
9. **RBN replication.** ρ(D_WSPR, D_RBN) = 0.73 for 79 X flares; 5/5 flares ≥ X5 are dark in RBN.
10. **Novelty.** This is claimed to be the first flare-by-flare census from amateur radio networks; earlier amateur work covered ≤ 3 flares.

## 2. What I reproduced (my numbers)

### 2.1 Pre-registration integrity (git)
- **What is in each commit.**
  - `ca11318` (2026-12-12 06:48 −0500) contains FREEZE.txt, PRIOR_ART.md, data/flares.csv, src/flares.py, src/wsprq.py and the GOES files' checksums.
  - `f23be61` (09:16, 2 h 28 min later) adds all results.
  - `git diff ca11318 f23be61` shows FREEZE.txt, PRIOR_ART.md, flares.csv and flares.py are **unchanged**.
  - The only change to frozen code is in `wsprq.py`, and it is the server URL only (db1 → db2, via an env var). The SQL is unchanged.
- **The analysis code was not frozen.** `events.py`, `metric.py`, `analyze.py` and `compute.py` were first committed *with* the results. They were written after the freeze, so the pre-registration is a text freeze, not a code freeze.
- **The code matches FREEZE.txt line by line.** I checked:
  - window origin and P = [s−60, s−5);
  - W = [peak, peak+20);
  - s clipped to [peak−60, peak−2], with peak−10 when the start is missing;
  - ±7 reference days, excluded if any ≥M1 flare overlaps [s−90, peak+180], with ≥3 required;
  - measurability: ≥100 spots in P on the event day and as the median over reference days;
  - D, "dark" = D ≥ 0.5, and the T_rec sliding 10-min/2-min rule with censoring at 180 min;
  - the logistic F50 with the 1e-7..1e-3 "above range" rule;
  - P1–P9 thresholds and tests (one-sided MWU for P4, two-sided for P5).
  - One small deviation: P9's "≥80% of those ≥ X5" counts flares ≥X5 measurable in RBN only, not "in both networks". One of the five (2011-08-09) is not WSPR-measurable. The outcome is the same either way (4/4 or 5/5).
  - The extra `rR > 0` measurability guard is harmless.
- **The seeded sampling reproduces.** Re-running `src/events.py` gives a `data/events.csv` identical to the committed one (the same 5,270 IDs, kinds and times; only last-digit float differences). The C, B and quiet samples were not cherry-picked.
- **The freeze time cannot be verified independently.** Git author and committer dates are set by the author, and there is no external timestamp (a pushed remote, OSF or OpenTimestamps). The fetch logs (~6,800 s per fetch pass) fit in the 2.5 h between the commits, so the timeline is plausible but not proven.
- **Disclosure.** FREEZE.txt discloses one prior look at the data (2017-09-06). That is good practice.

### 2.2 Flare list (NCEI)
- **Fresh downloads match.** I downloaded fresh copies of the G15 (v2-3-0) and G16 (v2-2-2) XRS L2 science flare summaries from NCEI (HTTP 200). Their SHA-256 equals `data/goes/SHA256SUMS`, and all 7 local files pass `shasum -c`.
- **Parsed independently, the catalogue matches.**
  - G15 2010-04-07..2020-03-04: 20,740 NCEI peaks vs 20,739 in flares.csv, with M+ 1,226 = 1,226.
  - G16 2020-03-04..2025-04-07: 13,732 = 13,732, with M+ 1,631 = 1,631.
  - Maximum relative flux difference is 1e-12.
- **Named events (science-scale flux; ×0.7 gives the operational class):**

  | event | science flux | operational equivalent | published |
  |---|---|---|---|
  | 2017-09-06 12:02 | 1.337e-3 | X9.4 | X9.3 |
  | 2017-09-10 16:06 | 1.188e-3 | X8.3 | X8.2 |
  | 2013-05-13 16:05 | 4.106e-4 | X2.9 | X2.8 |
  | 2011-08-09 08:04 | 1.010e-3 | X7.1 | X6.9 |
  | 2024-05-14 16:51 (G16, no factor) | 8.688e-4 | — | X8.7 |
  | 2024-10-03 12:18 (G16) | 8.943e-4 (the summary rounds it to X8.9) | — | X9.0 (SWPC) |

- **Scaling.** The science-vs-operational scaling (÷0.7 for GOES 8–15; none for GOES-R) is handled correctly in code and stated correctly in REPORT §3.
- **Gap problem (see M2).** Using one primary satellite with no gap-filling drops flares that occur during primary data gaps. Against the backup satellites, the catalogue has no entry within 10 min for:
  - the **X6.3 of 2024-02-22 22:34** (in G18, absent from G16);
  - the **X2.2 (op) of 2017-09-06 09:10** (in G16, absent from G15);
  - the X1.8 of 2012-10-23 03:17 and the X1.6 of 2024-05-03 02:22.
  - Overall, 25 of 1,457 G18 M+ flares in 2022-06..2025-04 (1.7%) have no counterpart in the catalogue.

### 2.3 Independent re-measurement on db2.wspr.live
- **My own method.** I wrote my own ClickHouse SQL (`_referee_audit/remeasure.py`) with independent solar geometry, not `wsprq.py`:
  - Cooper declination and the Woolf equation of time;
  - the midpoint from a unit-vector mean;
  - counts of 20 m spots ≥ 300 km in P and W on the event day and all ±7 days;
  - my own reference-day validity from flares.csv.

  Every query returned HTTP 200, apart from one HTTP 504 that succeeded on retry.

| event | type | my pre0 / their n_pre | my n_ref / theirs | my D | package D |
|---|---|---|---|---|---|
| 20170906_1202 | X13.4 | 12,173 / 12,179 | 11 / 11 | **0.999** | 0.999 |
| 20240514_1651 | X8.7 | 36,710 / 36,637 | 4 / 4 | **0.886** | 0.886 |
| 20241003_1218 | X8.9 | 44,609 / 49,618 | 8 / 8 | **0.583** | 0.603 |
| 20150301_1309 | C1.4 (a "dark" C) | 1,466 / 1,681 | 13 / 13 | **0.754** | 0.716 |
| 20230327_0939 | C1.7 | 16,366 / 17,206 | 14 / 14 | **−0.132** | −0.124 |
| Q20170701_0712 | quiet (false positive) | 1,225 / 1,236 | 14 / 14 | **0.559** | 0.557 |
| Q20190201_1826 | quiet | 6,182 / 6,395 | 14 / 14 | **−0.373** | −0.380 |

- **Agreement.** All seven agree to |ΔD| ≤ 0.04. The count differences of up to ~10% come from my slightly cruder solar formulas near the class boundaries.
- **Nightside.** D agrees too: 2024-10-03 −0.001 vs −0.018; 2024-05-14 0.024 vs 0.024.
- **SZA classification on raw rows.** I took 1,564 random raw 20 m spots from four epochs and compared the package's SZA formula (ported from the SQL) with the full NOAA solar-calculator ephemeris:
  - maximum SZA error is 0.45° (median 0.21°);
  - the midpoint formula is exact;
  - D0/D1/D2/D3/N/X classes agree for **99.87%** of rows (2 D2↔D3 boundary flips).
- **Local pipeline.** Re-running `metric.event_metrics` on the local per-event aggregates (`data/wspr/`) reproduces `metrics_wspr.csv.gz` exactly for 20 m DAY.

### 2.4 Re-running analyze.py and my own statistics
`analyze.py` and `robustness.py` re-run from `results/metrics_wspr.csv.gz` (pandas 2.3/scipy 1.13). They reproduce every value in RESULTS.json and ROBUSTNESS.json to optimizer precision. My own code (`own_stats.py`, `controls.py`, `rbn_check.py`) gives:

- **P1:** n = 2,670, ρ = 0.5177, p = 5.5e-183 (my own rank-correlation code). PASS.
- **P3 and the F50 table.** An independent IRLS logistic fit gives the same F50s to four digits: 80 m 6.31e-6, 40 m 3.86e-5, 30 m 6.16e-5, 20 m **8.99e-5** (delta-method 95% CI 8.1e-5–1.0e-4), 17 m 1.065e-4, 15 m 1.29e-4, 10 m 1.90e-4. Zero inversions, so P2 passes; 20 m is in [1e-5, 3e-4], so P3 passes.
- **P4:** 305 vs 331 events, medians 0.596 vs 0.309, p = 2.1e-27. PASS.
- **P5:**
  - 20 m: n = 122, median 0.021, MWU p = 0.69.
  - 40 m: n = 145, median −0.017, p = 0.86.
  - PASS. The nightside D distribution is wide (IQR −0.25..0.19 on 20 m), so this null test has limited power.
- **P6:** 8/596 = 1.34% (Clopper–Pearson 95% 0.6–2.6%). PASS.
- **P7:** D = 0.999, 1.000, 0.886, 0.603, 0.977. 2011-08-09 has only 56 pre-window spots, so it is untestable. PASS 5/5.
- **P8:** n = 341, median T_rec 42 min, 26 censored. ρ(decay) = 0.239 (p = 1.9e-5); ρ(flux) = −0.072 (p = 0.19). FAIL, as reported.
- **P9:**
  - ρ = 0.735 (n = 79), so the correlation threshold passes.
  - The partial rank correlation controlling for flux is still 0.67, so the agreement is not just a shared flux trend.
  - 5/5 flares ≥X5 are dark. PASS.
- **Small flares:** 8/612 C and 0/202 B are dark on 20 m, against 8/596 quiet times. `n_tested = 814` in RESULTS.json is C + B.
- **Sample sizes:**
  - 262,835 rows, 34.4% measurable.
  - 20 m DAY measurable: 2,670 M+, 612 C, 202 B, 596 quiet.
  - Two 2008 B events have no WSPR data, so 5,268 of the 5,270 events have metrics.
- **Robustness values:**
  - 20 m F50 is 9.57e-5 in cycle 24 and 8.61e-5 in cycle 25.
  - The F50/D-RAP ratio is 24.2 at 40 m and 0.93 at 10 m.
  - The exponent fit gives k = 1.553 (1.454–1.655).

### 2.5 Controls and confounds (my tests)
- **Quiet times cluster at solar minimum.** 450 of 800 (56%) fall in 2016–2021, while the M+ flares sit at 2011–2015 and 2022–2026. Three checks show this does not break P6:
  - the FPR is flat across eras: 1.0% before 2015, 1.5% in 2015–2021, 1.0% from 2022;
  - reweighting the quiet FPR to the M+ year mix gives **0.9%**;
  - the quiet-time D spread is wider in the sparse early network (sd 0.27 before 2020 vs 0.17 after).
- **The FPR depends on the band.**
  - Quiet-time FPR is 2.2% (80 m), 0.2% (40 m), 1.5% (30 m), 1.3% (20 m), **5.2% (17 m), 7.6% (15 m), 7.0% (10 m)**.
  - In RBN it is 6.7% (20 m DAY), 11% (15 m) and 17.6% (20 m night, n = 17).
  - The headline "1.3% false alarms" holds for 20 m only.
- **Overlapping flares.**
  - 640 of the 2,670 measurable M+ events have another M+ flare peaking inside [s−60, peak+20).
  - Excluding them, P1 is ρ = 0.527 (n = 2,030), essentially unchanged.
  - Of the 8 dark C flares, one (2015-06-13 C8.4) follows an M1.3 flare that peaked 45 min earlier. The rest have only ≤C3 neighbours or none.
- **Network growth.**
  - P1 within eras: ρ = 0.45 (2008–14, n = 441), 0.48 (2015–19, n = 179), 0.54 (2020–26, n = 2,050).
  - In an OLS fit of D on log flux, year and log n_pre, the year and log n_pre coefficients are about 0 (−0.0015/yr and 0.009).
  - The dose-response is therefore not an artefact of network growth.
- **Reference-day selection.**
  - Dropping the ≥M1 reference-day exclusion entirely (all 14 days used) gives P1 ρ = 0.524 (n = 2,699), FPR 9/596 and 20 m F50 = 8.8e-5. These are insensitive.
  - Fewer valid reference days go with slightly lower D (median 0.15 at n_ref ≤ 5 vs 0.20 at 12–14), which reflects active periods; it is not a bias that drives the result.
- **Geomagnetic storms.**
  - I could not test this with the allowed services; there is no Kp/Dst source among them.
  - The within-day ratio-of-ratios and the median over up to 14 reference days should absorb slow storm-time changes, so this is unlikely to drive a 20-minute effect.
  - It remains untested and should be stated as such. CME arrivals 1–3 days after big flares fall on reference days.
- **RBN.**
  - The instrument (CW skimmers) and the spot data are independent of WSPR.
  - The analysis is not independent: it uses the same flare list, the same windows and the same D.
  - Centroid positions misclassify some paths (CONUS spans about 4 h of solar time). That should dilute D toward 0, so the replication is if anything conservative.
  - RBN's day class uses SZA < 60° at both ends with no midpoint. That was pre-registered, so it is fine.

### 2.6 Novelty and literature
I searched the web, HamSCI, AGU/Wiley, arXiv and NCEI pages (sources below).
- **No prior census found.** I found no published multi-flare statistical study of short-wave fadeout built on WSPR, RBN or PSKReporter link outcomes, and no published per-band flare-class threshold of this kind.
- **Professional-instrument statistics are described accurately.** PRIOR_ART.md covers SuperDARN, OTH-radar noise, Japanese ionosondes and riometers versus D-RAP fairly.
- **The amateur-network novelty claim is credible** when scoped "from amateur networks, as far as we found".
- **Inaccuracies and omissions are listed in §3 (M4, m7).**

## 3. Issues

### FATAL
None. Every pre-registered result and every headline number I checked reproduces, from the shipped table, from the local aggregates and from an independent live-database re-measurement of 7 events.

### MAJOR (fix before release)

**M1. The frequency-scaling claim "F50 ∝ f^1.55 (95% CI 1.45–1.65)" is not robust, and its CI is too narrow.** (README, REPORT §1, LAUNCH_FACTS)
- The exponent is set by the single 80 m point, which REPORT §4 itself calls weak ("daytime 80 m paths are few and short").
  - Without 80 m, a power-law fit to 40–10 m gives **k = 1.11** (rms residual 0.018 dex).
  - With 80 m, the residuals curve systematically (−0.17, +0.16, +0.12, +0.06, −0.03, −0.05, −0.08 dex; rms 0.11 dex). The power law is not a good description.
- The quoted CI only propagates the per-band bootstrap widths. It ignores this lack of fit.
- **Fix:** report k with and without 80 m (about 1.1–1.55), drop the 1.45–1.65 CI or replace it with a misfit-aware interval (e.g. a residual bootstrap or leave-one-band-out), and call this result exploratory.
- The qualitative D-RAP contrast still stands: the measured slope over 40–10 m is 0.033 dex/MHz against D-RAP's 0.1 dex/MHz.

**M2. The completeness claim "every GOES M- and X-class flare since 2009" is false.** (README, REPORT §1)
- Using the primary satellite alone with no backup-satellite gap filling (pre-registered) drops flares that fall in primary data gaps. Examples:
  - the X6.3 of 2024-02-22 (one of the largest of cycle 25);
  - the X2.2 (op) of 2017-09-06 09:10;
  - the X1.8 of 2012-10-23;
  - the X1.6 of 2024-05-03;
  - about 1.7% of M+ flares in 2022–2025.
- Such gaps also leave a few reference days and quiet times "valid" when they are not.
- The effect on results is very small, but the claim must be reworded, e.g. "every M/X flare in the NCEI science flare summary of the primary GOES satellite". Ideally also add an exploratory gap-filled sensitivity run.

**M3. Overstated verification status, and broken references to files that do not exist.**
- README says "A blind clean-room referee audited it; the reports are in [`referee/`](referee/)". No `referee/` directory exists, and no audit had been completed when the README was committed.
- REPORT §6 points to `REFEREE_REPORT_R*.md`, which does not exist.
- REPORT cites "RULES.md §2/§3", which is not in the package.
- **Fix:** link the actual referee report(s), or say "pending", and remove or ship RULES.md.

**M4. The prior-art statement that "earlier amateur-radio studies looked at three flares or fewer" is not verified, and PRIOR_ART.md has a factual error.**
- The Squibb RBN/SuperDARN work ("Dayside Ionospheric Response to X-Class Solar Flare Events Observed with RBN HF Communication Links") is a **2015** Virginia Tech REU poster (ARRL news, 20 Aug 2015), not "~2022".
- It analysed an unstated number of "X-class events" (plural, possibly more than 3).
- It already reported, qualitatively, the frequency ordering and a recovery dependence on intensity and decay rate. Those are the hypotheses behind P2 and P8 and should be credited as such.
- **Fix:** say "earlier amateur-network studies were case studies of a few flares", correct the date, and credit Squibb 2015 for the qualitative band ordering.

**M5. "Pre-registered" needs exact scoping.**
- Only the text (FREEZE.txt) and the flare-list and query code were frozen. The metric and analysis code were written after the freeze.
- The freeze time rests on author-controlled git dates with no external timestamp.
- My audit found the code faithful to the text. That one deviation (P9 "of those") should be disclosed.
- **Fix:** state this plainly in REPORT §1, §2 and §3, e.g. "analysis definitions frozen in text; code written afterwards and audited for conformity". If possible, push the freeze commit to a public remote or timestamp it.

### MINOR

- **m1. Band-scope the false-positive rate.** "Random quiet times give 1.3% false alarms" is a 20 m figure. Quiet-time FPR is 5–7.6% on 17/15/10 m, and 6.7–11% in RBN. Give the per-band FPR (it is already in RESULTS.json `FPR_by_band`), and note that the high-band F50s sit above a ~7% floor.
- **m2. Disclose the quiet-time year mix.** 56% of quiet times fall in 2016–2021 (solar minimum), and the control conditions (no ≥C1 flare within 4.5 h) are stricter than for any flare. My reweighting shows the FPR is unaffected (0.9%), and that should be reported.
- **m3. Inconsistent class labels and counts.**
  - REPORT's P3 row calls 9.0e-5 "≈ X0.9"; it is M9.0, as the F50 table says.
  - The fig1 title says "4389 flares … dayside paths", but only 3,599 flares are measurable on DAY paths; 4,389 counts any group.
  - The README and REPORT say "2009–2026", but the census includes 2008 events (7 events before 2009-09-19 come from the NGDC operational reports).
- **m4. Archive size.** The archive size is "13.3 billion"; I measured `count()` = 13,150,700,667 on db2 today.
  "WSPR grew 300-fold from 2010 to 2025" is unverified. On a single matched day (1 June) I count 58,346 (2010) vs 4,117,700 (2025) spots, about 70×. Cite the basis or soften.
- **m5. D-RAP comparison.**
  - It is properly marked exploratory.
  - Add that D-RAP's HAF refers to the subsolar point and scales with cos(SZA)^0.75, while F50 pools midpoint SZA 0–60°. Under that scaling, D-RAP's threshold for these paths would sit above its subsolar 1-dB value.
  - The phrase "D-RAP is defined on the operational GOES scale" is ambiguous. Since GOES-16 became primary (2020), the operational and science scales are the same. Converting a GOES 13–15-era calibration would shift the ratios by about ×0.7.
  - Cite the D-RAP source (Sauer & Wilkinson 2008, and the NOAA D-RAP2 documentation).
- **m6. P5 has limited power.** The nightside 20 m D distribution is broad (IQR about ±0.2, with a pile-up at D ≤ −1 in fig3), so "show no change" should read "no detectable change (median +0.02, n = 122)".
- **m7. PRIOR_ART omissions.** Add:
  - Chakraborty et al. on probabilistic SWF detection in SuperDARN (many flares, monthly SWF counts vs flare counts);
  - the HamSCI 2024 posters (LeVeque, a WSPR 40 m single X flare; Collins, Grape Doppler, multiple events 2021–2023);
  - Liu et al. 2026 (Space Weather, ionosonde fmin for the four X flares of November 2025);
  - the classical SWF-occurrence-vs-flare-class literature (e.g. Mitra 1974).

  None of these undermines the scoped novelty claim.
- **m8. Small code and doc inconsistencies.**
  - FREEZE.txt names db1.wspr.live, but db2 was used.
  - `get_goes.sh` downloads G18, which is never used.
  - `requirements.txt` pins versions (e.g. pandas 3.1.2, numpy 2.5.5) that won't install on the common Python 3.9; the analysis runs fine on pandas 2.3/scipy 1.13.
  - Two 2008 B events have no data.
- **m9. LAUNCH_FACTS.md.** It is deleted in the working tree but still in HEAD. If it is kept, fix "Pre-2017 operational classes are about 0.7×"; it should be pre-2020 (GOES 13–15 primary until 2020-03-04).
- **m10. State that geomagnetic storms are an untested confound.** The ratio-of-ratios design makes them unlikely to matter. CME arrivals 1–3 days after large flares fall on reference days.

## 4. Wording audit
Generally careful and honest. The P8 failure is reported prominently, "not peer-reviewed" and "counts, not dB" are stated, and the D-RAP comparison is flagged exploratory. Sentences that overstate:

- "F50 grows as f^1.55 (95% CI 1.45–1.65)": see M1.
- "every GOES M- and X-class flare since 2009": see M2.
- "A blind clean-room referee audited it; the reports are in referee/": see M3.
- "Earlier amateur-radio studies looked at three flares or fewer": see M4.
- "Random quiet times give 1.3% false alarms" (unqualified by band): see m1.
- "Nightside paths show no change": see m6.
- "WSPR grew 300-fold": see m4.

## 5. Sources consulted
- NCEI GOES XRS science flare summaries (G15 v2-3-0, G16 v2-2-2), downloaded and SHA-matched.
- db2.wspr.live: 13 queries, 11 HTTP 200 and 2 HTTP 504.
- Frissell et al. 2019, Space Weather, 10.1029/2018SW002008.
- ARRL news, 20 Aug 2015, on Squibb's RBN undergraduate project: https://www.arrl.org/news/undergrad-radio-amateur-uses-reverse-beacon-network-in-research-project
- Squibb's 2015 REU poster: https://www.hamsci.org/sites/default/files/article/file/Csquibb_REU2015_Poster.pdf
- Earth Planets Space 2020, 10.1186/s40623-020-01278-z.
- SWSC 2022 aviation HF impact study.
- Berngardt et al.: arXiv 1709.01259 and 1812.08878.
- Chakraborty et al., SuperDARN SWF work (PMC9286435; par.nsf.gov 10412916).
- HamSCI 2024 posters P23 (Collins) and P24 (LeVeque).
- Liu et al. 2026, Space Weather, 10.1029/2026SW005116.
- NOAA D-RAP2 documentation (NCEI).

## 6. Recommendation
The core measurements are sound and reproducible:
- the dose-response;
- the per-band F50 table;
- the SZA dependence;
- the null and false-positive controls;
- the named-flare positive controls;
- the honest P8 failure;
- the RBN replication.

I reproduced them from the shipped table, from the local aggregates, and independently on the live WSPR database. The remaining problems are presentation and scoping: the fragile frequency exponent and its CI, the completeness wording, the missing referee and RULES files, and the prior-art details. None needs new data. Fix M1–M5 before release; the minor issues are recommended.

VERDICT: ACCEPT_WITH_EDITS
