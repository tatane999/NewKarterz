#!/bin/sh
# acces.sh : à chaque étape de l'histoire, tout le monde est-il joignable à pied ?
E=${*:-"reveil rozenn crabes suzon digues5 soir recrues onze goelands maree fonds digues fin"}
for e in $E; do case $e in fonds|digues|fin) m='&maree=1';; *) m='';; esac; printf '%-10s ' $e; timeout 100 node test/match.mjs /tmp/acces "p=$e&niv=5$m" test/pilotes/acces.mjs 2>&1 | tail -12; done
