#!/bin/bash
# Fabrique la garde-robe pour les deux corps, quatre morceaux à la fois : tools/perso/habits.sh python dossier
PY=$1; D=$2/hab; mkdir -p "$D"; export OPENBLAS_NUM_THREADS=1; cd "$(dirname "$0")/../.."
for c in g f; do i=0; for G in "sweat blouson manteau" "blazer gilet cire" "tablier salopette jupe" "echarpe roule bottes col"; do i=$((i+1)); "$PY" tools/perso/habits.py $c "$D/$c$i.npz" $G > "$D/$c$i.log" 2>&1 & done; wait; done; cat "$D"/*.log | grep -v triangles
