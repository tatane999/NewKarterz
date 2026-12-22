#!/bin/sh
# voir.sh nom "requête" pilote [colonnes] [largeur] : construit déjà fait ; captures + planche dans $S
S=${S:-/tmp/estran}; mkdir -p $S; rm -rf $S/$1; timeout ${T:-100} node test/match.mjs $S/$1 "$2" test/pilotes/$3.mjs 2>&1 | tail -${LOG:-12}
n=$(ls $S/$1/*.jpg 2>/dev/null | wc -l); [ $n -gt 0 ] && ffmpeg -y -loglevel error -pattern_type glob -i "$S/$1/*.jpg" -vf "scale=${5:-400}:-1,tile=${4:-5}x$(( (n + ${4:-5} - 1) / ${4:-5} ))" -frames:v 1 $S/$1.png; echo "$n images"
