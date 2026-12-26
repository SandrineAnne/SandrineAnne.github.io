"""Photographie les pages de la base dans un vrai Grist, sur cette machine, pour les notices. Lecture seule.
Usage : python3 build/images_base.py http://localhost:8484 <document> <session.json>"""
import json, os, pathlib, re, sys
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent; I = R / 'docs/images'; site, doc, etat = sys.argv[1:4]; px = os.environ.get('HTTPS_PROXY')
def appel(f): f.fill('.appel input', 'arret maladie'); f.wait_for_timeout(1200)
def offres(f): f.fill('#autour', 'Juranville'); f.wait_for_timeout(1800)
def fiche(f): f.click('main .fic button[data-o]'); f.wait_for_timeout(500)
def maj(f): f.click('#ecrans details summary'); f.query_selector('#ecrans').scroll_into_view_if_needed(); f.wait_for_timeout(500)
L = [('10-grist-accueil', "RÉPONDRE", None), ('11-grist-appel', "RÉPONDRE", appel), ('12-grist-entretenir', 'ENTRETENIR', None), ('15-grist-ia', 'Mettre à jour', None), ('19-grist-carte', 'Communes et', None), ('21-grist-suivi', 'Suivi des', None), ('22-grist-complexe', 'Questions complexes', None), ('23-grist-offres', "Offres d'emploi", offres), ('24-grist-fiches', 'INFORMER', None), ('25-grist-change', 'Ce qui change', None), ('26-grist-seances', 'Séances', None), ('27-grist-fiche', 'INFORMER', fiche), ('28-grist-mise-a-jour', 'ENTRETENIR', maj)]
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'], **({'proxy': {'server': px, 'bypass': 'localhost,127.0.0.1'}} if px else {})); c = b.new_context(viewport=dict(width=1560, height=1000), locale='fr-FR', timezone_id='Europe/Paris', storage_state=etat, reduced_motion='reduce'); g = c.new_page()
    V = {x['fields']['name']: x['id'] for x in c.request.get(f'{site}/api/docs/{doc}/tables/_grist_Views/records', headers={'X-Requested-With': 'XMLHttpRequest'}).json()['records']}
    for nom, page, geste in L:
        g.goto('about:blank'); g.goto(f'{site}/doc/{doc}/p/' + str(next(i for k, i in V.items() if page in k)), wait_until='domcontentloaded'); g.wait_for_timeout(7000)
        for x in g.locator('.test-onboarding-close, [class*=onboarding] [class*=close]').all()[:1]: x.click()
        f = next(f for f in g.frames if f != g.main_frame and f.query_selector('body > header strong'))
        if geste: geste(f)
        g.mouse.move(900, 20); g.wait_for_timeout(300); g.screenshot(path=str(I / (nom + '.png'))); print(nom, flush=True)
    b.close()
