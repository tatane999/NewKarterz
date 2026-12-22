#!/bin/sh
# planche-contact d'une technique : test/cine.sh rafale sortie.png "0.2,0.5,…" [options]
n=$(echo "$3" | tr ',' '\n' | wc -l); node test/studio.mjs "$2" "c=$1&ts=$3&$4" 1860 $(( (n + 2) / 3 * 286 ))
