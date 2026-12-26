"""Lire les offres d'emploi publiées et les ranger par commune et par type de poste. Sert à build/postes_donnees.py (la carte entière) et à automatique/offres.py (la mise à jour de nuit).
Une offre compte si elle vient d'une commune ou de son centre d'action sociale, si son lieu se retrouve, et si ce n'est pas une promotion interne : celle-là ne cherche personne."""
import collections, csv, datetime, re, unicodedata
def plat(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', (s or '').replace('œ', 'oe')) if not unicodedata.combining(c)).lower()
    return re.sub(r'\bste\b', 'sainte', re.sub(r'\bst\b', 'saint', re.sub(r'[^a-z0-9]+', ' ', s).strip()))
FAM = [('secretariat', 'Secrétariat de mairie', ['Secrétaire de mairie']),
    ('accueil', 'Accueil et administration', ["Chargée / Chargé d'accueil, de relation et de service à l'usager", 'Chargée / Chargé de gestion administrative et/ou de paie', 'Assistante / Assistant de direction', "Chargée / Chargé de l'instruction et de la délivrance des titres", 'Gestionnaire de comptabilité']),
    ('technique', 'Technique et espaces verts', ['Agente / Agent des interventions techniques polyvalent en milieu rural', "Chargée / Chargé d'aménagement des espaces verts et de production végétale", 'Chargée / Chargé de propreté des espaces publics', 'Chargée / Chargé de maintenance générale des bâtiments', 'Plombière, opératrice, chauffagiste / Plombier, opérateur, chauffagiste en froid et ventilation']),
    ('entretien', 'Entretien des locaux', ["Chargée / Chargé d'entretien des locaux"]),
    ('cantine', 'Cantine', ["Chargée / Chargé de restauration, d'intendance", 'Cuisinière / Cuisinier ou commise / commis', "Responsable d'un service de restauration collective ou d'un site de distribution des repas"]),
    ('enfance', 'École et périscolaire', ['Animatrice / Animateur enfance-jeunesse', 'Animatrice éducative / Animateur éducatif accompagnement périscolaire', "Responsable de structure d'accueil de loisirs", 'Animatrice / Animateur de relais assistantes maternelles', "Assistante / Assistant d'éducation de la petite enfance", 'Éducatrice / Educateur de jeunes enfants', "Coordonnatrice / Coordonnateur enfance, jeunesse et éducation"]),
    ('police', 'Police municipale', ['Agente locale / Agent local de tranquillité publique']),
    ('culture', 'Musique, culture et sport', ['Enseignante / Enseignant', 'Bibliothécaire', 'Chargée / Chargé de bibliothèque', "Responsable d'une unité de bibliothèque", "Chargée / Chargé d'animation auprès des publics", 'Entraîneuse sportive / Entraîneur sportif', 'Technicienne / Technicien du spectacle', "Directrice / Directeur d'établissement d'enseignement artistique", "Chargée / Chargé des d'exploitation des équipements sportifs et ludiques"]),
    ('sante', 'Santé et social', ['Psychologue', 'Médecin', 'Infirmière / Infirmier', 'Aide-soignante / Aide-soignant', 'Auxiliaire de vie - Aide à domicile', 'Travailleuse sociale / Travailleur social', "Chargée / Chargé d'intervention sociale et familiale", 'Psychomotricienne / Psychomotricien']),
    ('expertise', 'Urbanisme et gestion', ["Chargée / Chargé des activités d'urbanisme", "Responsable de l'urbanisme et de l'aménagement durable", 'Responsable budgétaire', 'Chargée / Chargé de la comptabilité publique', 'Responsable des ressources humaines', 'Technicienne / Technicien support utilisateurs', 'Chargée / Chargé de communication', 'Responsable de la communication', 'Chargée / Chargé de prévention des risques', 'Chargée / Chargé de la prévention des risques professionnels', 'Chargée / Chargé de mission numérique', 'Archiviste', 'Acheteuse spécialisée / Acheteur spécialisé', 'Chargée / Chargé du recrutement', 'Déléguée / Délégué à la protection des données numériques', 'Chargée / Chargé de développement territorial', 'Responsable des affaires juridiques'])]
famille = {m: i for i, (_, _, l) in enumerate(FAM) for m in l}
jour = lambda s: datetime.date(int(s[6:]), int(s[3:5]), int(s[:2])) if re.match(r'\d\d/\d\d/\d{4}$', s or '') else None
def heures(t):  # les rares heures écrites dans l'intitulé
    m = re.search(r'\b(\d{1,2})\s*(?:h(?:eures?)?)\s*(\d{2})?\b(?!\s*/\s*f)', t, re.I); v = int(m[1]) + int(m[2] or 0) / 60 if m else 0
    return round(v * 4) / 4 if 3 <= v < 35 else 0
def titre(t, commune):  # l'intitulé sans le nom de la commune ni « h/f », déjà dits ailleurs
    t = re.sub(r"\s*[(\[]?\s*\b[hf]\s*/\s*[fh]\b(?:\s*/\s*x)?\s*[)\]]?", ' ', t.strip(), flags=re.I); m = re.match(r"(.+?)\s+-\s+([^-].*)$", t)
    while m:  # « - COMMUNE DE X », « - Mairie de X », « - X »
        q = plat(re.sub(r"^(?:la |le )?(?:commune|mairie|ville|ccas|cias|centre communal d'action sociale)\b\s*(?:de la |de l'|des |du |de |d')?", '', m[2].replace('’', "'"), flags=re.I)); q0 = plat(commune)
        if re.match(r'(?:la |le )?(?:commune|mairie|ville|ccas|cias|c\.c\.a\.s|centre communal)\b', m[2], re.I) or q in (q0, re.sub(r'^(la|le|les|l) ', '', q0)): t = m[1]; break
        n = re.match(r"(.{" + str(len(m[1]) + 1) + r",}?)\s+-\s+([^-].*)$", t); m = n
    t = re.sub(r"\s+", ' ', t).strip(' -,;'); L = [c for c in t if c.isalpha()]; t = t.capitalize() if L and sum(c.isupper() for c in L) > .6 * len(L) and len(L) > 6 else t[:1].upper() + t[1:]
    t = re.sub(r'\b(rh|dgs|dga|ccas|cias|vrd|atsem|alsh|sig|cni|dst)\b', lambda m: m[0].upper(), re.sub(r'\s*\[\.\.\.\]', '…', t), flags=re.I)
    return t.replace("'", '’')[:110].strip()

def national(flux, deps):
    """Le fichier national, réduit aux départements utiles : {département: [lignes]}."""
    csv.field_size_limit(10 ** 9); V = {d: [] for d in deps}
    for x in csv.DictReader(flux, delimiter=';'):
        m = re.search(r'\(\s*(\w+)\s*\)\s*$', x['Localisation du poste'] or '')
        if m and m[1] in V: V[m[1]].append(x)
    return V

def ranger(dep, voisins, brutes, COM, lignes, AN):
    """brutes : {département: toutes ses communes} ; COM : les communes gardées, par code Insee. Rend (toutes les offres, celles qui ont une famille, le compte des écartées, la dernière date)."""
    # Pour retrouver un lieu, il faut toutes les communes du département, pas seulement les proches : sinon une offre lointaine serait prise pour une voisine.
    IDX = {}
    for d in [dep] + voisins:
        nm, cp = {}, collections.defaultdict(list)
        for c in brutes[d]:
            nm[plat(c['nom'])] = c['code']
            for x in c['codesPostaux']: cp[x].append(c['code'])
        IDX[d] = (nm, cp)
    def lieu(x, d):
        nm, cp = IDX[d]; m = re.search(r"-\s*(?:commune|mairie|ville) (?:de |d ?['’]|du |des |de la |de l ?['’])?(.+)$", x['Intitulé du poste'], re.I)
        if m and plat(m[1]) in nm: return nm[plat(m[1])]
        v = plat(x["Lieu d'affectation (sans géolocalisation)"])
        if v in nm: return nm[v]
        for c, n in re.findall(r'(\d{5})\s+([^:]+?)\s*$', x["Lieu d'affectation"] or ''):
            if plat(n) in nm: return nm[plat(n)]
            if len(cp.get(c, [])) == 1: return cp[c][0]
    FE, FP = ([x[0] for x in FAM].index(c) for c in ('enfance', 'police')); O = []; TOUT = []; vus = set(); compte = collections.Counter(); dernier = AN
    for d, l in lignes.items():
        if d != dep and d not in voisins: continue
        for x in l:
            j = jour(x['Date de première publication']); f = jour(x['Date de fin de publication par défaut'])
            if x['Organisme de rattachement'] not in ('Communes', "Centres communaux d'Action Sociale") or not j or j < AN or x['Référence'] in vus: continue
            vus.add(x['Référence']); k = lieu(x, d); m = x['Métier'].strip('* '); t = x['Intitulé du poste']; dernier = max(dernier, j)
            if re.search(r'promotion interne|avancement de grade', t, re.I): compte['promotion interne'] += 1; continue
            if re.search(r'\bapprenti|\bstagiaire\b|\bstage\b|service civique', t, re.I): compte['apprentissage, stage'] += 1; continue
            if not k: compte['sans lieu'] += d == dep; continue
            if k not in COM: compte['voisine trop loin'] += 1; continue
            if re.search(r'secr[ée]taire\s+(g[ée]n[ée]rale?\s+)?de\s+mairie', t, re.I): fa = 0
            elif m in famille: fa = famille[m]
            else: fa = len(FAM)
            n = x["Nature de l'emploi"]; fb = FE if re.search(r'\batsem\b', t, re.I) else FP if fa == len(FAM) and re.search(r'police municipale', t, re.I) else fa  # deux métiers mal rangés par quelques annonces, corrigés dans la liste seulement
            TOUT.append((k, fb, 1 if x['Temps Plein'].strip() == 'Non' else 0, (j - AN).days, (f - AN).days if f else (j - AN).days + 30, heures(t), 'c' if 'uniquement' in n else 'f' if 'réservé' in n else '', titre(t, COM[k]['n']) or (FAM[fb][1] if fb < len(FAM) else 'Poste à découvrir'), x['Durée du contrat'].strip(), x['Référence']))
            if fa == len(FAM): compte['métier hors familles'] += d == dep; continue
            O.append((k, fa, 1 if x['Temps Plein'].strip() == 'Non' else 0, (j - AN).days, (f - AN).days if f else (j - AN).days + 30, heures(t), 'c' if 'uniquement' in n else 'f' if 'réservé' in n else '', x['Référence']))
    return TOUT, O, compte, dernier
