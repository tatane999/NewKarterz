#!/bin/bash
# équilibrage en quatre morceaux parallèles : test/equilibre.sh [n]
cd "$(dirname "$0")/.."; for p in "crabes|chantier" "goelands niv6" "goelands niv8|digues niv11" "digues niv9"; do node test/equilibre.mjs ${1:-40} "$p" & done; wait
