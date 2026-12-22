"""Rassemble les repères (débuts, durées, boucles) dans src/data/sons.js. python table.py dossier_musiques dossier_bruits"""
import sys, json, glob, os
m, b = sys.argv[1:]; L = {}
for f in sorted(glob.glob(m + '/*.json') + [x for x in glob.glob(b + '/*.json') if not x.endswith('bruits.json')]): q = json.load(open(f)); L[os.path.basename(f)[:-5]] = [q['ls'], q['le']]
open(os.path.join(os.path.dirname(__file__), '../../src/data/sons.js'), 'w').write('// Fabriqué par tools/son/table.py — bruitages : [début, durée] dans bruits.mp3 ; boucles : [début, fin] en secondes.\nexport const BRUITS = ' + json.dumps(json.load(open(b + '/bruits.json')), separators=(',', ':')) + ';\nexport const BOUCLES = ' + json.dumps(L, separators=(',', ':')) + ';\n')
