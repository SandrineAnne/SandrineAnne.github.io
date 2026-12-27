// La journée passe dans l'ouverture : on fait glisser le soleil, le ciel et la rue suivent. Aucune donnée ne sort de la page.
(() => {
  const J = __JOUR__, D = J.length - 1, O = document.getElementById('journee'), q = s => O.querySelector(s);
  const soleil = q('.soleil'), heure = q('.heure'), mot = heure.firstChild, astuce = q('.astuce'), phrase = q('.phrase'), ouvrir = q('.ouvrir'), rue = q('.rue'), nuit = q('.nuitee'), jour = q('.jour'), arc = q('.arc-en-ciel'), gros = q('.gros-nuage'), crat = q('.crateres'), curseur = q('.heure-jour'), lecture = q('.lecture'), titre = q('.titre-jour'), nuages = [...O.querySelectorAll('.nuage-c')], toile = q('.ciel-vivant'), c = toile.getContext('2d'), trip = q('.trip'), fil = q('.fil');
  const jambes = [1, 2].map(k => [q('.t-cu' + k), q('.t-ti' + k), k === 2 ? Math.PI : 0]), rayons = [...O.querySelectorAll('.t-tourne')], phare = q('.phare'), parapluie = q('.parapluie');
  // Les couleurs du ciel, de l'astre, des nuages et de la lumière, à chaque moment. 4,5 : l'éclaircie après l'orage. 5,5 : le crépuscule.
  const REP = [0, 1, 2, 3, 4, 4.5, 5, 5.5, 6], K = {
    haut: ['#a3c8f3', '#8accf6', '#74bdf3', '#5cb0f0', '#454e72', '#86bdee', '#f39a86', '#40337f', '#0d0f33'],
    bas: ['#ffd9c4', '#e6f5ea', '#e2f2fd', '#d3ebfd', '#8088aa', '#ffeccb', '#ffdca6', '#f08a78', '#33387f'],
    astre: ['#ffb84a', '#ffd04c', '#ffdb5e', '#ffe271', '#ffd95a', '#ffd257', '#ff8149', '#ffc08a', '#fff3cc'],
    nuage: ['#fff1e6', '#ffffff', '#ffffff', '#ffffff', '#69739a', '#ffffff', '#ffcdb4', '#7a4f86', '#262b63'],
    teinte: ['#fff6ea', '#ffffff', '#ffffff', '#ffffff', '#a4adca', '#fffaf0', '#ffe2cb', '#d8bcd6', '#ffffff'] };
  // Le ciel d'un instant : celui du moment en cours, qui glisse vers celui du suivant.
  const ciels = x => { const a = Math.min(D - 1, Math.max(0, Math.floor(x))); return x <= 0 ? x : J[a][5] + (J[a + 1][5] - J[a][5]) * (x - a); };
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); for (const k in K) K[k] = K[k].map(rgb);
  const borne = (x, a, b) => Math.min(b, Math.max(a, x)), doux = k => k * k * (3 - 2 * k), bosse = (i, m, l) => doux(borne(1 - Math.abs(i - m) / l, 0, 1));
  const teinte = (k, i) => { const x = borne(i, 0, 6); let a = 0; while (a < REP.length - 2 && REP[a + 1] <= x) a++; const f = (x - REP[a]) / (REP[a + 1] - REP[a]), u = K[k][a], v = K[k][a + 1]; return 'rgb(' + u.map((n, j) => Math.round(n + (v[j] - n) * f)).join(' ') + ')'; };
  const calme = matchMedia('(prefers-reduced-motion:reduce)').matches, facettes = [...O.querySelectorAll('.aiguille[data-c]')];
  let vu = null, i = calme ? 0 : -.75, cible = null, n = -1, W = 0, H = 0, g = {}, saisi = false, visible = true, dernier = 0, film = calme ? null : -1.5, rappel = null, sous = false, bruit = [];
  const PAS = 5, REPOS = 3.5, FIN = D * PAS + REPOS + .6;

  function mesurer() {
    const b = O.getBoundingClientRect(), r = soleil.offsetWidth / 2, petit = b.width <= 800, R = rue.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1), t = titre.getBoundingClientRect();
    W = b.width; H = R.bottom - b.top; const sol = R.top - b.top + R.height * (petit ? .3 : .26), large = petit ? W - 2 * r - 50 : Math.min(W * .43, 640), haut = petit ? t.bottom - b.top + r + 26 : Math.max(74, r * 1.5) + 20;
    // le soleil du matin affleure les collines, sans que l'heure soit cachée
    const base = Math.min(sol + 26, (sol - r * (petit ? .75 : .6) - .233 * haut) / .767);
    g = { r, petit, cx: petit ? W / 2 : W - Math.max(W * .055, W / 2 - 640) - r * .5 - large / 2, base, rx: large / 2, ry: base - haut, sol, bulle: astuce.offsetWidth / 2, trip: trip.getBoundingClientRect().width, texte: petit ? [W, t.bottom - b.top] : [W * .4, H] };
    toile.width = W * dpr; toile.height = H * dpr; toile.style.height = H + 'px'; c.setTransform(dpr, 0, 0, dpr, 0, 0);
    let s = 7; const h = () => (s = (s * 16807) % 2147483647) / 2147483647; bruit = Array.from({ length: 190 }, () => [h(), h(), h(), h()]); vu = null;
  }
  const angle = x => Math.PI * (1 - (.075 + .85 * x / D)), place = x => { const a = angle(x); return [g.cx + g.rx * Math.cos(a), g.base - g.ry * Math.sin(a)]; };

  function raconter(k) {
    if (k === n) return; const premier = n < 0; n = k; const [, , p, lien, nom] = J[k];
    const ecrire = () => { phrase.textContent = p; ouvrir.href = lien; ouvrir.textContent = 'Ouvrir «\u00a0' + nom + '\u00a0»'; phrase.classList.remove('change'); };
    if (premier || calme) ecrire(); else { phrase.classList.add('change'); clearTimeout(rappel); rappel = setTimeout(ecrire, 220); }
    curseur.value = k; curseur.setAttribute('aria-valuetext', J[k][1] + '. ' + p);
  }

  function ciel(t) {
    c.clearRect(0, 0, W, H); const z = ciels(i), [sx, sy] = place(i), clair = O.style.getPropertyValue('--mot'), n6 = doux(borne((z - 5.15) / .75, 0, 1)), pluie = bosse(z, 4, .62), oiseaux = bosse(z, .9, 1.7);
    // le chemin du soleil, en pointillé, et ses arrêts
    c.fillStyle = clair; for (let k = 0; k <= 10 * D; k++) { const x = k / 10, [a, b] = place(x), arret = k % 10 === 0; if (g.petit && k % 2 || Math.hypot(a - sx, b - sy) < g.r * 1.62 || b > g.sol) continue; c.globalAlpha = arret ? .8 : .34; c.beginPath(); c.arc(a, b, arret ? 5.5 : 2.4, 0, 7); c.fill(); }
    if (n6 > 0) { c.fillStyle = '#fff'; for (const [a, b, d, e] of bruit) { const x = a * W, y = b * g.sol * .96; if (Math.hypot(x - sx, y - sy) < g.r * 1.7 || x < g.texte[0] && y < g.texte[1]) continue; /* pas d'étoile sur les mots */ c.globalAlpha = n6 * (.35 + .65 * d) * (calme ? 1 : .72 + .28 * Math.sin(t * (.7 + d) + e * 9)); c.beginPath(); c.arc(x, y, .8 + e * 1.7, 0, 7); c.fill(); }
      const f = (t % 7) / .9; if (f < 1 && !calme) { const x = W * (.2 + .5 * f), y = 40 + 130 * f, l = c.createLinearGradient(x, y, x - 130, y - 40); l.addColorStop(0, '#fff'); l.addColorStop(1, 'rgb(255 255 255 / 0)'); c.globalAlpha = n6 * Math.sin(Math.PI * f); c.strokeStyle = l; c.lineWidth = 2.5; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 130, y - 40); c.stroke(); } }
    if (oiseaux > 0) { c.strokeStyle = '#1b1e55'; c.lineWidth = 2.6; c.lineCap = 'round'; for (let k = 0; k < 5; k++) { const [a, b, d] = bruit[k], x = ((a + t * .012 * (1 + d)) % 1.1 - .05) * W, y = g.sol * (.62 + b * .26), s = 8 + d * 7, v = calme ? .7 : .72 + .5 * Math.sin(t * 7 + k * 2); c.globalAlpha = oiseaux * .7; c.beginPath(); c.moveTo(x - s, y - s * .7 * v); c.quadraticCurveTo(x - s * .4, y - s * .5 * v, x, y); c.quadraticCurveTo(x + s * .4, y - s * .5 * v, x + s, y - s * .7 * v); c.stroke(); } }
    if (pluie > 0) { c.strokeStyle = '#dfe9ff'; c.lineWidth = 1.7; c.lineCap = 'round'; const m = Math.floor(bruit.length * pluie); c.globalAlpha = .55 * pluie; c.beginPath(); for (let k = 0; k < m; k++) { const [a, b, d] = bruit[k], v = 620 + 380 * d, l = 16 + 16 * d, y = ((b * H + (calme ? 0 : t) * v) % (H + 60)) - 30, x = (a * (W + 160) - y * .2) % (W + 60); c.moveTo(x, y); c.lineTo(x - l * .2, y + l); } c.stroke(); }
    c.globalAlpha = 1;
  }

  // Le triporteur va d'une mairie à l'autre avec le soleil : il pédale, se retourne s'il revient, ouvre son parapluie sous l'orage et allume sa lampe la nuit.
  let ici = null, route = 0, sens = 1;
  function rouler(orage, n6) {
    // au matin il arrive de la gauche, puis il suit le soleil
    const l = g.trip, sous = k => borne(place(k)[0] + (g.petit ? 0 : l * .14 * (1 - k / D)), l / 2 + 4, W - l * .8), x = i < 0 ? sous(0) + i / .75 * (sous(0) + l) : sous(i), dx = ici === null ? 0 : x - ici; ici = x;
    if (Math.abs(dx) > .4) sens = dx < 0 ? -1 : 1; route += Math.abs(dx); const e = l / 320, tour = route / (32 * e), p = tour / 2.4;
    trip.style.transform = 'translateX(' + (x - l / 2).toFixed(1) + 'px) scaleX(' + sens + ')'; fil.style.width = Math.max(0, x - sens * 158 * e).toFixed(1) + 'px';
    for (const r of rayons) r.style.transform = 'rotate(' + (tour * 57.3 % 360).toFixed(1) + 'deg)';
    for (const [cuisse, tibia, decal] of jambes) { // hanche, genou, pédale : les mêmes longueurs que dans triporteur.py
      const u = 26 + 14 * Math.cos(p + decal), v = 62 + 14 * Math.sin(p + decal), d = Math.min(Math.hypot(u, v), 82.5), a = Math.atan2(v, u) - Math.acos((41 * 41 + d * d - 42 * 42) / (82 * d));
      cuisse.style.transform = 'rotate(' + (a * 57.2958).toFixed(1) + 'deg)'; tibia.style.transform = 'rotate(' + ((Math.atan2(v - 41 * Math.sin(a), u - 41 * Math.cos(a)) - a) * 57.2958).toFixed(1) + 'deg)'; }
    trip.style.setProperty('--vent', (calme ? 0 : Math.sin(route / 9) * Math.min(8, Math.abs(dx) * 2)).toFixed(1) + 'deg');
    const o = doux(borne((orage - .25) / .4, 0, 1)); parapluie.style.opacity = o; parapluie.style.transform = 'scale(' + (.3 + .7 * o).toFixed(3) + ')'; phare.style.opacity = n6.toFixed(3);
  }

  function peindre(t) {
    if (vu !== i) decor(); vu = i; const d = calme ? 0 : t;
    nuages.forEach(e => { const v = +e.dataset.v, X = +e.dataset.x, x = (((X + 200 + i * v * 5 + d * v * .12) % 2000) + 2000) % 2000 - 200 - X; e.setAttribute('transform', 'translate(' + x.toFixed(1) + ' 0)'); });
    ciel(t);
  }
  function decor() {
    const z = ciels(i), S = O.style, sombre = (z > 3.5 && z < 4.27) || z > 5.24, [x, y] = place(i), n6 = doux(borne((z - 5.2) / .7, 0, 1)), orage = bosse(z, 4, .7), p = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)';
    for (const k in K) S.setProperty('--' + k, teinte(k, z)); S.setProperty('--mot', sombre ? '#ffffff' : '#1b1e55'); O.classList.toggle('sombre', sombre);
    soleil.style.transform = heure.style.transform = p; heure.style.opacity = borne((i + .3) / .3, 0, 1); heure.style.setProperty('--heure', orage > .5 || (z > 5.25 && z < 5.72) ? '#ffffff' : z > 4.5 && z < 5.6 ? '#4a1230' : '#1b1e55');
    const bx = borne(x, g.bulle + 12, W - g.bulle - 12) - x; astuce.style.setProperty('--dx', bx.toFixed(1) + 'px'); astuce.classList.toggle('dessous', y < g.sol * .5);
    gros.style.transform = 'translate(' + (x + (1 - orage) * W * .22).toFixed(1) + 'px,' + y.toFixed(1) + 'px)'; gros.style.opacity = orage.toFixed(3); crat.style.opacity = n6.toFixed(3); arc.style.opacity = (bosse(z, 4.52, .36) * .62).toFixed(3); nuit.style.opacity = n6.toFixed(3); rue.classList.toggle('soir', z > 4.72); rouler(orage, n6);
    const a = borne(Math.floor(i), 0, D - 1), f = borne(i - a, 0, 1), min = Math.round((J[a][0] + (J[a + 1][0] - J[a][0]) * f) / 5) * 5, h = Math.floor(min / 60), m = min % 60; mot.textContent = h + '\u00a0h' + (m ? '\u00a0' + String(m).padStart(2, '0') : '');
    facettes.forEach(e => e.setAttribute('transform', 'rotate(' + (e.classList.contains('grande') ? min % 60 * 6 : min / 2 % 360) + ' ' + e.dataset.c + ')'));
    raconter(borne(Math.round(i), 0, D));
  }

  // La journée se joue seule une fois, puis revient au matin ; un geste l'arrête.
  function avancer(dt) {
    if (film !== null && !saisi && !sous) { film += dt;
      if (film < 0) i = -.75 * (1 - doux(borne((film + 1.5) / 1.5, 0, 1)));
      else if (film < FIN) { const a = Math.min(D, Math.floor(film / PAS)), r = film - a * PAS; i = Math.min(D, a + doux(borne((r - REPOS) / (PAS - REPOS), 0, 1))); }
      else { i = D * (1 - doux(borne((film - FIN) / 2.6, 0, 1))); if (film > FIN + 2.6) finir(); } }
    if (cible !== null) { const e = cible - i; if (Math.abs(e) < .004 || calme) { i = cible; cible = null; } else i += e * (1 - Math.exp(-dt * (saisi ? 22 : 5))); }
  }
  function finir() { film = null; lecture.textContent = 'Rejouer'; }
  function prendre() { finir(); astuce.classList.add('vue'); }

  const viser = e => { const b = O.getBoundingClientRect(), x = e.clientX - b.left - g.cx, y = g.base - (e.clientY - b.top), a = Math.atan2(Math.max(0, y) / g.ry, x / g.rx); cible = borne((1 - a / Math.PI - .075) / .85 * D, 0, D); if (calme) reveiller(); };
  heure.addEventListener('pointerdown', e => { if (e.button) return; e.preventDefault(); prendre(); saisi = true; O.classList.add('saisi'); heure.setPointerCapture(e.pointerId); });
  heure.addEventListener('pointermove', e => { if (saisi) viser(e); });
  for (const n of ['pointerup', 'pointercancel']) heure.addEventListener(n, () => { saisi = false; O.classList.remove('saisi'); });
  curseur.addEventListener('input', () => { prendre(); cible = +curseur.value; if (calme) reveiller(); });
  O.querySelector('.recit').addEventListener('pointerover', e => { if (e.pointerType === 'mouse') sous = true; }); O.querySelector('.recit').addEventListener('pointerout', () => { sous = false; });
  O.querySelector('.recit').addEventListener('focusin', () => { sous = true; }); O.querySelector('.recit').addEventListener('focusout', () => { sous = false; });
  let garde = null; lecture.addEventListener('click', () => { if (film !== null) { garde = film; film = null; lecture.textContent = 'Reprendre'; } else { cible = null; film = garde === null || garde > FIN ? 0 : garde; if (garde === null) i = 0; garde = null; lecture.textContent = 'Pause'; } });

  function image(ms) { const t = ms / 1000, dt = Math.min(.05, t - dernier || .016); dernier = t; avancer(dt); peindre(t); if (!calme && visible) requestAnimationFrame(image); }
  const reveiller = () => requestAnimationFrame(image);
  curseur.hidden = astuce.hidden = false; lecture.hidden = calme; mesurer(); addEventListener('resize', () => { mesurer(); if (calme) reveiller(); }); if (document.fonts) document.fonts.ready.then(() => { mesurer(); if (calme) reveiller(); });
  new IntersectionObserver(e => { const v = e[0].isIntersecting; if (v && !visible) { visible = true; reveiller(); } visible = v; }).observe(O);
  reveiller();
})();
