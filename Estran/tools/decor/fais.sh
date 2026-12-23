#!/bin/bash
# fais.sh port [taille] [rayons] : plan -> pièces détaillées -> lumière -> fichiers du jeu (assets/lieux). PY = python avec numpy, scipy, pillow, bpy ; D = dossier de travail
set -o pipefail; cd "$(dirname "$0")/../.."; PY=${PY:-python3}; D=${D:-/tmp/estran-lieux}; mkdir -p $D; n=$1
[ -f $D/$n.plan.json ] || node tools/decor/plan.mjs $n $D/$n.plan.json
(cd tools/decor && $PY lieu_${L:-$n}.py $D/$n.plan.json $D/$n.npz && $PY cuit.py $D/$n.npz $n ${2:-1024} ${3:-3}) 2>&1 | grep -v "Warning\|use_nodes\|^Info\|^$\|s.grp = gr" && node tools/decor/allege.mjs $n
