#!/bin/bash
# Déroule tout le chapitre 1 en trois morceaux parallèles : test/chapitre.sh dossier
cd "$(dirname "$0")/.."; D=$1; mkdir -p $D; i=0
for z in "auto1|recrues|42" "p=recrues&niv=7&auto1&savoir|maree|42" "p=maree&niv=11&auto1&savoir&j=soizic,basile,come,lubin,idris,titouan|fin|42" ${2:+"$2"}; do i=$((i+1)); IFS='|' read q j s <<< "$z"; rm -rf $D/c$i; (JUSQUA=$j SEC=$s timeout 72 node test/match.mjs $D/c$i "$q" test/pilotes/chapitre.mjs > $D/c$i.txt 2>&1) & done; wait; tail -n ${N:-40} $D/c?.txt | cut -c1-300
