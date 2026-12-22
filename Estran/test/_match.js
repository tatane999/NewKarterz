import { Match } from '../src/match/sim.js'; import { completeLineup } from '../src/match/rules.js'; import { filler } from '../src/data/players.js'; import { teamSide } from '../src/data/teams.js';
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const ours = ['zelie', 'gwendal', 'soizic', 'titouan', 'basile', 'come', 'nour', 'malo', 'lubin', 'idris', 'youna'];
export const other = seed => completeLineup([], ['GB', 'DEF', 'DEF', 'DEF', 'DEF', 'MIL', 'MIL', 'MIL', 'MIL', 'ATT', 'ATT'].map((p, i) => filler(seed * 20 + i, p)), '4-4-2');
export const mk = (seed, o = {}) => new Match({ rnd: rng(seed), half: 150, teams: [{ ids: ours, form: '4-4-2', niv: 5, human: !!o.human }, { ...teamSide(['goelands', 'digues'][seed % 2], { niv: seed % 2 ? 4 : 5, boost: 1, fa: 1 }) }], ...o });
export const run = (m, max = 4000, dt = 1 / 20) => { let n = 0; while (!m.over && n++ < max / dt) { m.step(dt); if (m.jeune) m.deferle(0); if (m.pend) m.decide(m.auto(m.pend), m.jeune ? 1 + m.rnd() * .12 : 1); if (m.wait) m.resume(); } return m; };
