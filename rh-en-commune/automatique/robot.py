"""RH en commune, le robot de nuit. Il lit la base Grist, refait l'outil des communes, le contrôle, et ne le donne que si tout est vert.

Il refait exactement les gestes du centre, avec les mêmes pages : fabriquer le classeur (page « Envoyer aux mairies »), le charger dans la page du centre,
accepter les différences, laisser passer les contrôles, fabriquer l'outil. Une ligne non signée ne part pas : la page « Envoyer aux mairies » ne la met pas dans le classeur.

Réglages (variables d'environnement, voir README.md) :
  GRIST_SERVEUR  adresse du Grist, par défaut https://docs.getgrist.com
  GRIST_BASE     identifiant du document
  GRIST_LIEN     lien public de lecture, si la base en a un (sans clé)
  GRIST_CLE      clé d'accès, gardée dans les secrets du dépôt, jamais dans un fichier
  SORTIE         où écrire l'outil fabriqué
  ADRESSE        adresse publique de l'outil : chaque fichier la porte, une mairie vérifie ainsi d'un clic s'il existe plus récent
Rend 0 si tout va bien (publié ou rien de neuf), 1 si un contrôle refuse : l'ancienne version reste en ligne."""
import datetime, hashlib, html, json, os, pathlib, re, sys, tempfile, urllib.request, zoneinfo
from playwright.sync_api import sync_playwright
ICI = pathlib.Path(__file__).resolve().parent; SERVEUR = os.environ.get('GRIST_SERVEUR', 'https://docs.getgrist.com').rstrip('/'); BASE = os.environ.get('GRIST_BASE', ''); LIEN = os.environ.get('GRIST_LIEN', ''); CLE = os.environ.get('GRIST_CLE', ''); ADRESSE = os.environ.get('ADRESSE', '')
PAGE = pathlib.Path(os.environ.get('PAGE_DU_CENTRE', ICI.parent / 'centre/index.html')); SORTIE = pathlib.Path(os.environ.get('SORTIE', ICI.parent / 'a-jour/index.html')); JOURNAL = SORTIE.parent / 'journal.json'
# Seules ces tables sont lues. « Demandes », les questions des communes, n'en fait pas partie : elle ne quitte jamais Grist.
TABLES = 'Equipe Communes Situations Ce_qui_change Seances Rendez_vous Services Relectures Le_mot_du_centre Modeles Jurisprudence Reglages'.split()
VIDES = {'Demandes': 'Recue_le Commune Situation Question Par Confiee_a Repondre_avant Etat Reponse Repondue_le A_preciser Exemple Alerte', 'Entretien': 'Geste Pourquoi Comment Tous_les Fonction Suppleant Fait_le Prochaine_fois Etat', 'Envois': 'Fabrique_le Fabrique_par Precisions Regles Empreinte Envoye_le Note', 'Controles': 'Controle Defaut Gravite Que_faire Cle Constat Nombre Detail Etat', 'Consignes_IA': 'Consigne Tous_les Cle Etat', 'Veilles': 'Faite_le Consigne Par', 'Modeles': 'Titre Adresse Mots', 'Le_mot_du_centre': 'Message Montrer_jusqu_au', 'Rendez_vous': 'Date Quoi Detail Situation_concernee', 'Prompts_experts': 'Ordre Prompt Quand Texte Cle'}
dire = lambda *x: print(*x, flush=True)

def colonnes(lignes, vide=''):
    noms = sorted({k for r in lignes for k in r['fields']} or vide.split()); return {'id': [r['id'] for r in lignes], **{c: [r['fields'].get(c) for r in lignes] for c in noms}}
def lire(nav):
    if CLE:
        def une(t): return json.load(urllib.request.urlopen(urllib.request.Request(f'{SERVEUR}/api/docs/{BASE}/tables/{t}/records', headers={'Authorization': 'Bearer ' + CLE}), timeout=60))['records']
        return {t: colonnes(une(t), VIDES.get(t, '')) for t in TABLES}
    if not LIEN: raise SystemExit('Il manque GRIST_CLE, ou GRIST_LIEN pour une base ouverte en lecture.')
    p = nav.new_page(); adresse = []; p.on('request', lambda r: adresse.append(re.match(r'(.*/api/docs)/', r.url)[1]) if re.search(r'/api/docs/' + BASE[:12], r.url) and 'static' not in r.url else None); p.goto(LIEN, wait_until='domcontentloaded')
    for _ in range(40):
        if adresse: break
        p.wait_for_timeout(500)
    if not adresse: raise SystemExit('La base ne répond pas par son lien public.')
    T = p.evaluate("async ([a, b, L]) => Object.fromEntries(await Promise.all(L.map(async t => { const r = await fetch(`${a}/${b}/tables/${t}/records`, { credentials: 'omit', headers: { 'X-Requested-With': 'XMLHttpRequest' } }); if (!r.ok) throw new Error(t + ' : ' + r.status); return [t, (await r.json()).records]; })))", [adresse[0], BASE, TABLES]); p.close(); return {t: colonnes(l, VIDES.get(t, '')) for t, l in T.items()}

def classeur(nav, T, ou):
    """La page « Envoyer aux mairies », avec la base en mémoire."""
    D = {**{t: {'id': [], **{c: [] for c in k.split()}} for t, k in VIDES.items()}, **T}; c = nav.new_context(locale='fr-FR', timezone_id='Europe/Paris', accept_downloads=True); p = c.new_page(); erreurs = []; p.on('pageerror', lambda e: erreurs.append(str(e)))
    faux = (ICI / 'grist-en-memoire.js').read_text(encoding='utf-8').replace('__DONNEES__', json.dumps(D, ensure_ascii=False)); page = (ICI / 'envoyer-widget.html').read_text(encoding='utf-8')
    c.route('**/*', lambda r: r.fulfill(body=page, content_type='text/html; charset=utf-8') if r.request.url == 'http://robot.local/' else r.fulfill(body=faux, content_type='text/javascript; charset=utf-8') if r.request.url.endswith('/grist-plugin-api.js') else r.abort())
    p.goto('http://robot.local/'); p.wait_for_selector('#fabriquer'); p.select_option('#qui', index=1)
    try:
        with p.expect_download(timeout=30000) as d:
            p.click('#fabriquer'); p.wait_for_timeout(800); m = p.inner_text('#faux').replace('\u00a0', ' ')
            if 'seconde fois' in m: dire('  à savoir :', m); p.click('#fabriquer')
    except Exception: raise SystemExit('Le classeur n’a pas pu être fabriqué. La page dit : ' + (p.inner_text('#faux') or p.inner_text('#mot') or str(erreurs[:2]) or 'rien'))
    d.value.save_as(ou); c.close(); assert not erreurs, erreurs[:2]

def outil(nav, xlsx, ou):
    """La page du centre : charger, accepter, contrôler, fabriquer. Rend (ce qui change, ce que disent les contrôles, fabriqué ou non)."""
    c = nav.new_context(locale='fr-FR', timezone_id='Europe/Paris', accept_downloads=True); p = c.new_page(); erreurs = []; p.on('pageerror', lambda e: erreurs.append(str(e))); p.goto(PAGE.resolve().as_uri() + '#/centre/a-jour'); p.wait_for_selector('.gestes')
    with p.expect_file_chooser() as f: p.click('text=Charger le classeur corrigé')
    f.value.set_files(xlsx); p.wait_for_selector('.apercu', timeout=60000); L = p.evaluate("[...document.querySelectorAll('.apercu tbody tr')].map(r => [...r.cells].map(c => c.innerText.trim().split('\\n')[0]))"); L = [x for x in L if len(x) >= 5]; pris = [x for x in L if x[-1].startswith('Sera appliqué')]; reste = [x for x in L if 'attente' in x[-1]]
    # Le journal est public : il donne les titres de ce qui paraît, jamais le texte d'une ligne qui attend sa signature.
    t = '\n'.join([f'{x[0]} : {x[1]}' for x in pris] + ([f'Pas encore signé, donc pas publié : {len(reste)}'] if reste else [])) or p.inner_text('.apercu').strip()[:200]; bouton = p.locator('[data-a=accepter-maj]')
    if not bouton.count(): c.close(); return t, '', False
    bouton.first.click(); p.wait_for_selector('.garde', timeout=120000)
    if ADRESSE: p.fill('#adresse-o', ADRESSE); p.dispatch_event('#adresse-o', 'change'); p.wait_for_function("!document.querySelector('.garde').innerText.includes('n’est pas écrite')", timeout=20000)
    g = p.inner_text('.garde').replace('\u00a0', ' ').strip(); b = p.locator('[data-a=fabriquer][data-v=mairie]')
    if 'Ne pas publier' in g or b.is_disabled(): c.close(); return t, g, False
    with p.expect_download(timeout=120000) as d: b.click()
    d.value.save_as(ou); c.close(); assert not erreurs, erreurs[:2]; return t, g, True

def essayer(nav, fichier):
    """Dernière précaution : le fichier fabriqué s'ouvre, sans internet, et répond."""
    c = nav.new_context(offline=True, locale='fr-FR'); p = c.new_page(); erreurs = []; p.on('pageerror', lambda e: erreurs.append(str(e))); p.goto(pathlib.Path(fichier).resolve().as_uri() + '#/mairie/45175'); p.wait_for_selector('#q'); p.fill('#q', 'arrêt maladie'); p.wait_for_timeout(400); ok = 'arrêt maladie' in p.inner_text('main').lower() and not erreurs; c.close(); return ok

def page_du_journal(J):
    """Ce que le robot a fait, lisible par n'importe qui."""
    e = lambda t: html.escape(str(t)); mois = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split(); quand = lambda t: (lambda d: f"{d.day}{'er' if d.day == 1 else ''} {mois[d.month - 1]} {d.year} à {d.hour} h {d.minute:02d}")(datetime.datetime.fromisoformat(t).astimezone(zoneinfo.ZoneInfo('Europe/Paris')))
    L = ''.join(f"<li><h2>{quand(x['le'])}</h2><h3>Ce qui a changé</h3><p>{e(x['changements'])}</p><h3>Les contrôles</h3><p>{e(x['controles'])}</p></li>" for x in J[:20])
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Le journal des mises à jour</title><style>body {{ font: 1.05rem/1.55 system-ui, sans-serif; color: #1a2145; background: #f3f5fc; margin: 0; }} main {{ max-width: 52rem; margin: auto; padding: 2rem 1.4rem 3rem; }} h1 {{ font-size: 2rem; line-height: 1.15; margin: 0 0 .4rem; }} ol {{ list-style: none; padding: 0; margin: 1.6rem 0; display: grid; gap: 1rem; }} li {{ background: #fff; border: 1px solid #d5daee; border-radius: 16px; padding: 1.2rem 1.4rem; }} h2 {{ font-size: 1.2rem; margin: 0; }} h3 {{ font-size: 1rem; margin: .9rem 0 .1rem; color: #505a80; }} li p {{ margin: 0; white-space: pre-line; }} a {{ color: #283583; }}</style></head><body><main><h1>Le journal des mises à jour</h1><p>Chaque nuit, le robot lit la base du centre. S’il trouve du nouveau, relu et signé, il refait l’outil des communes, le contrôle, puis le met en ligne. Si un contrôle refuse, l’ancienne version reste.</p><p><a href="./">Ouvrir l’outil des communes</a></p><ol>{L}</ol><p>Prototype non officiel. Questions inventées, données publiques.</p></main></body></html>"""

def main():
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        nav = pw.chromium.launch(**({'executable_path': os.environ['NAVIGATEUR'], 'args': ['--no-sandbox'], 'proxy': {'server': os.environ['HTTPS_PROXY']}} if os.environ.get('NAVIGATEUR') else {})); T = lire(nav); dire('1. Base lue :', ', '.join(f"{len(v['id'])} {t}" for t, v in T.items()))
        # Rien de neuf dans la base depuis la dernière fois : on s'arrête là.
        marque = hashlib.sha256((json.dumps(T, sort_keys=True, ensure_ascii=False) + PAGE.read_text(encoding='utf-8')).encode()).hexdigest()[:16]; avant = json.loads(JOURNAL.read_text(encoding='utf-8')) if JOURNAL.exists() else []
        if avant and avant[0]['marque'] == marque and SORTIE.exists() and '--forcer' not in sys.argv: dire('Rien de neuf dans la base. L’outil en ligne est le bon.'); return 0
        x, h = pathlib.Path(tmp) / 'classeur.xlsx', pathlib.Path(tmp) / 'outil.html'; classeur(nav, T, x); dire('2. Classeur fabriqué, avec les seules lignes signées.'); quoi, garde, fait = outil(nav, x, h)
        if not fait and not garde: dire('3. Aucune différence avec l’outil :', quoi[:200]); return 0
        dire('3. Ce qui change :\n  ', quoi[:1500].replace('\n', '\n   ')); dire('4. Les contrôles :\n  ', garde[:1200].replace('\n', '\n   '))
        if not fait or not essayer(nav, h): dire('REFUSÉ. L’ancienne version reste en ligne. Lire les contrôles ci-dessus.'); return 1
        SORTIE.parent.mkdir(parents=True, exist_ok=True); SORTIE.write_bytes(h.read_bytes()); maintenant = datetime.datetime.now(datetime.timezone.utc); J = [dict(le=maintenant.isoformat(timespec='minutes'), marque=marque, changements=quoi[:1500], controles=garde[:600])] + avant[:59]; JOURNAL.write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding='utf-8'); JOURNAL.with_suffix('.html').write_text(page_du_journal(J), encoding='utf-8'); dire('5. Fabriqué, contrôlé, essayé :', SORTIE.name, SORTIE.stat().st_size // 1024, 'Ko'); return 0
if __name__ == '__main__': sys.exit(main())
