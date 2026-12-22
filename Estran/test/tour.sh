#!/bin/sh
# planche-contact en portrait : test/tour.sh sortie.png "rafale&a=malo" "forge&a=idris" … (une ligne par technique, 11 images)
out=$1; shift; S=$(mktemp -d); n=0; for q in "$@"; do node test/studio.mjs $S/$(printf %02d $n).png "c=$q&n=11&cols=11&w=172&h=372" 1892 372 & n=$((n+1)); done; wait; ffmpeg -v error -y $(for f in $S/*.png; do echo -i $f; done) -filter_complex "vstack=inputs=$n" $out; rm -r $S
