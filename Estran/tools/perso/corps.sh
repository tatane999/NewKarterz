#!/bin/sh
# Refait les deux corps et leurs tenues de match, puis réassemble : tools/perso/corps.sh python dossier_npz
P=$1; D=$2; cd "$(dirname "$0")/../.."; export OPENBLAS_NUM_THREADS=2
for c in g f; do "$P" tools/perso/pieces.py $c "$D/$c.npz" > "$D/$c.log" 2>&1 & done; wait; grep -h "Error\|error" "$D"/[gf].log
"$P" tools/perso/emballe.py "$D" "$D/brut" | tail -1; node tools/perso/assemble.mjs "$D/brut" | cut -c1-60
