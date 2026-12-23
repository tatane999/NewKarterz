// Porte d'entrée de la page : le jeu, ou la tranche « La Lame de Fond » choisie depuis l'écran titre.
// Les deux ne tournent jamais ensemble (mémoire du téléphone) : on note le choix, on recharge la page, et une seule des deux démarre.
{
  const CLE = 'estran.tranche', ANCRE = '#lame-de-fond', D = document;
  const note = v => { try { if (v) sessionStorage.setItem(CLE, '1'); else sessionStorage.removeItem(CLE); } catch { } try { if (v) location.hash = ANCRE; else if (location.hash === ANCRE) history.replaceState(null, '', location.pathname + location.search); } catch { } };
  const demande = () => { try { if (sessionStorage.getItem(CLE)) return true; } catch { } return location.hash === ANCRE; };
  const script = (src, ok) => { const s = D.createElement('script'); s.src = src; if (ok) s.onload = ok; s.onerror = () => { D.querySelector('#demarre p')?.replaceChildren('Le jeu n’a pas pu se charger. Recharge la page.'); }; D.body.append(s); };
  const retour = () => { note(0); location.reload(); };
  const tranche = () => { const l = D.createElement('link'); l.rel = 'stylesheet'; l.href = 'tranche.css'; l.onload = l.onerror = () => script('tranche.js', () => { D.getElementById('app')?.remove(); globalThis.EstranTranche.ouvre({ quitte: retour }); }); D.head.append(l); };
  if (demande()) { note(0); tranche(); }
  else {
    // l'écran titre appartient au jeu : on lui ajoute un bouton quand il apparaît, sans toucher à ses fichiers ni à la sauvegarde
    const pose = () => { const B = D.querySelector('.tt-b:not([data-porte])'); if (!B || !B.querySelector('.btn')) return; B.dataset.porte = ''; const b = D.createElement('button'); b.className = 'btn b2 porte'; b.textContent = 'La Lame de Fond'; b.onclick = () => { B.classList.add('off'); b.disabled = true; note(1); location.reload(); }; B.append(b); };
    new MutationObserver(pose).observe(D.getElementById('ui') || D.body, { childList: true, subtree: true }); script('jeu.js');
  }
}
