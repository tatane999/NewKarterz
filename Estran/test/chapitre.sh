#!/bin/bash
# Déroule tout le chapitre 1 en quatre morceaux qui se recouvrent, trois à la fois : test/chapitre.sh dossier [morceau]
# Chaque morceau : départ|étape à atteindre|secondes. « ATTEINT » ou « INCOMPLET » dit s'il a vraiment fini.
cd "$(dirname "$0")/.."; export DIST=${DIST:-dist}; D=$1; mkdir -p $D; i=0
for z in "auto1|digues5|48" "p=digues5&niv=3&auto1|recrues|48" "p=recrues&niv=7&auto1&savoir|maree|56" "p=maree&niv=11&auto1&savoir&j=soizic,basile,come,lubin,idris,titouan|fin|48" ${2:+"$2"}; do i=$((i+1)); IFS='|' read q j s <<< "$z"; rm -rf $D/c$i; while [ $(jobs -rp | wc -l) -ge 3 ]; do wait -n; done; (JUSQUA=$j SEC=$s timeout 80 node test/match.mjs $D/c$i "$q" test/pilotes/chapitre.mjs > $D/c$i.txt 2>&1; grep -qE "^[0-9.]+ $j |\"e\":\"$j\"" $D/c$i.txt && ! grep -q ERREURS $D/c$i.txt && echo "ATTEINT $j" >> $D/c$i.txt || echo "INCOMPLET ou erreur avant $j" >> $D/c$i.txt) & done; wait; tail -n ${N:-40} $D/c?.txt | cut -c1-300; grep -h "ATTEINT\|INCOMPLET" $D/c?.txt
