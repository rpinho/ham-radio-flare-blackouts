#!/bin/sh
# cty.dat (AD1C, country-files.com) maps callsign prefixes to entity centroids for the RBN analysis.
# The run used the copy downloaded 2026-12-12; its checksum is in data/cty.dat.sha256 (newer copies differ slightly).
cd "$(dirname "$0")/.." || exit 1
curl -sL -o data/cty.dat https://www.country-files.com/cty/cty.dat && shasum -a 256 -c data/cty.dat.sha256
