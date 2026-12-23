#!/bin/sh
# Toutes les têtes, quatre à la fois : tools/perso/visages.sh python dossier_npz [noms…]
P=$1; D=$2; shift 2; cd "$(dirname "$0")/../.."
node -e "import('./src/data/figures.js').then(({FIG})=>{const o={};for(const k in FIG)if(!FIG[k].t.comme)o[k]={...FIG[k].t,ox:FIG[k].o.x,oy:FIG[k].o.y,by:FIG[k].b.y};require('fs').writeFileSync('tools/perso/tetes.json',JSON.stringify(o));console.log(Object.keys(o).join(' '))})" > /tmp/tetes.txt
[ $# -gt 0 ] && echo "$@" > /tmp/tetes.txt
tr ' ' '\n' < /tmp/tetes.txt | xargs -P 4 -I{} "$P" tools/perso/visages.py "$D/v_{}.npz" {}
