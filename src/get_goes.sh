#!/bin/sh
# Download the GOES XRS flare summaries used by src/flares.py into data/goes/
cd "$(dirname "$0")/../data/goes" || exit 1
B=https://www.ncei.noaa.gov/data/goes-space-environment-monitor/access/science/xrs
N=https://data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes
curl -sLO $B/goes14/xrsf-l2-flsum_science/sci_xrsf-l2-flsum_g14_s20090919_e20200304_v2-3-0.nc
curl -sLO $B/goes15/xrsf-l2-flsum_science/sci_xrsf-l2-flsum_g15_s20100407_e20200304_v2-3-0.nc
curl -sLO $N/goes16/l2/data/xrsf-l2-flsum_science/sci_xrsf-l2-flsum_g16_s20170209_e20250407_v2-2-2.nc
# GOES-18 is not used by the pre-registered list (kept for a gap-filled sensitivity run)
curl -sLO $N/goes18/l2/data/xrsf-l2-flsum_science/sci_xrsf-l2-flsum_g18_s20220617_e20261211_v2-2-2.nc
curl -sLO $N/goes19/l2/data/xrsf-l2-flsum_science/sci_xrsf-l2-flsum_g19_s20240920_e20261211_v2-2-2.nc
for y in 2008 2009; do curl -sLO https://www.ngdc.noaa.gov/stp/space-weather/solar-data/solar-features/solar-flares/x-rays/goes/xrs/goes-xrs-report_$y.txt; done
