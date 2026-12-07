#!/usr/bin/env python3
"""Contrôle automatique des fichiers texte Anté Paris.

Formats reconnus : CSV Shopify (Handle…), fichier Shop Uploader Etsy (.xlsx/.csv avec listing_id),
CSV Pinterest (Media URL…), HTML d'article ou de page, texte brut (.txt, .md).

Usage : python3 check_texte.py FICHIER [FICHIER ...]   (option --etsy pour forcer les règles Etsy)
Sortie : rapport ; code 1 s'il reste une erreur bloquante. Aucun fichier ne part avec une erreur bloquante.
Chaque nouvelle règle de Fred ou erreur repérée s'ajoute ICI (listes ci-dessous), pas seulement en mémoire.
"""
import csv, re, sys, html, os
from datetime import datetime

csv.field_size_limit(10**9)

# ---------------------------------------------------------------------------
# 1. Vocabulaire interdit (fiche de vérité, grille 3.4 point 67, préférences de Fred)
# ---------------------------------------------------------------------------
MOTS_INTERDITS = [
    'chiner', 'chine', 'chiné', 'chinée', 'chinées', 'chinés', 'réédition', 'rééditions', 'reproduction',
    'reproductions', 'authentique', 'authentiques', 'vintage', 'signé', 'signée', 'signés', 'signées',
    'signature', 'signatures', 'unique', 'uniques', 'ivoire', 'mise en situation', 'façon', 'gratuit',
    'gratuite', 'gratuits', 'gratuites', 'gratuitement', 'moulage', 'moulages', 'pièce maîtresse',
    'antiquaire en ligne', 'magnifique', 'magnifiques', 'sublime', 'sublimes',
    'brader', 'serti au plomb', 'plomb', 'pièce unique', 'création contemporaine', 'fabrication actuelle',
    'sans frais de douane', "toute l'europe", "toute l'ue", "toute l'union européenne",
    "d'une pièce à l'autre", 'régule', 'dropshipping', 'baakman', 'decosite', 'wod',
    # formules « qui font IA » (règle du 23/11)
    'véritable invitation', 'témoigne', 'élégance intemporelle', 'un must', 'incontournable',
    # expressions qui se traduisent mal (grille point 78)
    'tout trouvé', 'toute trouvée', 'vise juste', 'donne de la voix', "jeter l'ancre", 'peps', 'faire fondre',
]
TOURNURES_INTERDITES = [
    (r'style Vienne\b', '« style Vienne » interdit : écrire « style bronze de Vienne »'),
    (r'style viennois', '« style viennois » interdit'),
    (r'de style bronze de Vienne', 'tournure fausse : « en bronze peint à froid, style bronze de Vienne »'),
    (r'style bronze de Vienne peint', 'ordre faux : « bronze peint à froid, style bronze de Vienne »'),
    (r'bronze, style bronze de Vienne, peint', 'ordre faux : « en bronze peint, style bronze de Vienne »'),
    (r'[—–]', 'tiret long interdit'),
    (r'environ\s+[\d,.]+\s*(kg|g)\b', '« environ » interdit devant un poids'),
    (r'\bMichel\b', 'ne pas nommer Michel : écrire « nos équipes »'),
    (r',\s*,|\s,(?=\S)|(?<!\.)\.\.(?!\.)|  +\S', 'ponctuation doublée, espace avant virgule ou double espace'),
    (r'/products/', 'lien vers une fiche produit interdit : viser une collection'),
    (r'\d+[,.]?\d*\s?€', 'prix interdit dans ce texte'),
    (r'\b[A-Z]{1,5}-\d{1,4}[A-Z]?\b', 'référence SKU visible dans le texte'),
    (r'(?i)(lampe|tiffany)[^.]{0,200}\bpied en bronze\b', 'lampe Tiffany : « pied en métal finition bronze à patine brune »'),
    (r'\bantiquités?\b', '« antiquités » interdit (objets anciens) ; « l\'Antiquité » (l\'époque) reste autorisé'),
    (r'gratuit', '« offert », jamais « gratuit »'),
]
VIENNE_SEUL = re.compile(r'\b(nos|notre|ce|cette|ces|en)\s+(petits?\s+)?bronzes?\s+(de Vienne|viennois)\b(?!,? style)', re.I)
ETSY_INTERDIT = [
    (r'retours? offerts?', 'Etsy : ne jamais écrire « retours offerts » (politique Etsy standard)'),
    (r'anteparis\.fr|www\.', 'Etsy : aucun lien vers le site'),
]
FINS_META = ('Livraison offerte.', 'Livraison et retours offerts.', 'Expédition sous 1 à 2 jours.')

CHAMPS_TEXTE = {'title', 'body (html)', 'body', 'description', 'seo title', 'seo description',
                'titre', 'tags', 'nouveau titre site', 'image alt text', 'keywords', 'summary',
                'meta description', 'texte', 'légende', 'caption', 'alt'}

def nettoie(v):
    v = re.sub(r'<style.*?</style>', ' ', v or '', flags=re.S)
    v = re.sub(r'(?i)</(p|li|h[1-6]|div|blockquote)>|<br\s*/?>', ' \n ', v)
    v = html.unescape(re.sub(r'<[^>]+>', ' ', v))
    # balises retirées : on recolle les espaces, sans masquer une vraie erreur de ponctuation
    v = re.sub(r'[ \t]+', ' ', v)
    v = re.sub(r' ?\n ?', '\n', v)
    return v.strip()

def verifie_texte(t, ou, err, warn, prix_ok=False, etsy=False, sku_ok=False):
    low = t.lower()
    for m in MOTS_INTERDITS:
        if re.search(r'(?<![\w-])' + re.escape(m) + r'(?![\w-])', low):
            err.append(f'{ou} : mot interdit « {m} »')
    for pat, msg in TOURNURES_INTERDITES:
        if prix_ok and '€' in pat:
            continue
        if sku_ok and 'SKU' in msg:
            continue
        if re.search(pat, t):
            err.append(f'{ou} : {msg}')
    if VIENNE_SEUL.search(t):
        err.append(f'{ou} : « bronze de Vienne » seul pour nos pièces (laisse croire à une pièce ancienne)')
    if etsy:
        for pat, msg in ETSY_INTERDIT:
            if re.search(pat, t, re.I):
                err.append(f'{ou} : {msg}')
    for ph in re.split(r'(?<=[.!?:;])\s+|\n', t):
        if len(ph.split()) > 42:
            warn.append(f'{ou} : phrase de plus de 42 mots')
            break

# ---------------------------------------------------------------------------
# 2. Lecture des fichiers
# ---------------------------------------------------------------------------
def lit(path):
    if path.lower().endswith('.xlsx'):
        import openpyxl
        ws = openpyxl.load_workbook(path, read_only=True).active
        rows = list(ws.iter_rows(values_only=True))
        h = [str(x) if x is not None else '' for x in rows[0]]
        return h, [{h[i]: ('' if r[i] is None else str(r[i])) for i in range(min(len(h), len(r)))} for r in rows[1:] if any(r)]
    rd = csv.DictReader(open(path, encoding='utf-8-sig'))
    rows = list(rd)
    return rd.fieldnames or [], rows

# ---------------------------------------------------------------------------
# 3. Contrôles par type de fichier
# ---------------------------------------------------------------------------
def check_shopify(h, rows, err, warn, info):
    cols = [c.lower() for c in h]
    if 'option1 name' not in cols or 'option1 value' not in cols:
        err.append('CSV Shopify sans colonnes Option1 Name / Option1 Value')
    images = any(c.startswith('image') for c in cols)
    contenu = 'body (html)' in cols or 'title' in cols
    if images and contenu:
        err.append('CSV de contenu avec colonnes image : interdit (séparer contenu et images)')
    if images:
        par = {}
        for r in rows:
            par.setdefault(r.get('Handle'), []).append(r.get('Image Position', ''))
        for hd, pos in par.items():
            p = sorted(int(x) for x in pos if x.strip().isdigit())
            if p and p[0] != 1:
                err.append(f'{hd} : photos sans position 1 (avec « Écraser », la photo principale serait supprimée)')
    handles = [r.get('Handle') for r in rows]
    dup = {x for x in handles if handles.count(x) > 1}
    if dup and not images:
        err.append(f'handles en double : {sorted(dup)[:5]}')
    if any(c in cols for c in ('variant price', 'variant sku')) and contenu:
        warn.append('prix/stock et contenu dans le même fichier : la routine prix/stock doit rester séparée')
    titres = {}
    for i, r in enumerate(rows, 2):
        cle = (r.get('Handle') or f'ligne {i}')[:45]
        t = r.get('Title', '')
        if t:
            titres.setdefault(t, []).append(cle)
            if not re.search(r' - (H|L)\. [\d,]+ cm$', t):
                warn.append(f'L{i} {cle} : titre sans mesure finale « - H. xx cm » ou « - L. xx cm »')
        st, sd = r.get('SEO Title'), r.get('SEO Description')
        if st is not None and st:
            if len(st) > 60: err.append(f'L{i} {cle} : titre SEO > 60 caractères ({len(st)})')
            if not st.endswith('| Anté Paris'): err.append(f'L{i} {cle} : titre SEO sans « | Anté Paris »')
        if sd is not None and sd:
            if len(sd) > 155: err.append(f'L{i} {cle} : méta-description > 155 caractères ({len(sd)})')
            if not sd.endswith(FINS_META): err.append(f'L{i} {cle} : méta sans une des 3 fins validées (coupée ?)')
        if (st is None) != (sd is None):
            warn.append('une seule des deux colonnes SEO présente : vérifier que l\'autre ne sera pas vidée')
        alt = r.get('Image Alt Text')
        if alt:
            if not alt.endswith(' - Anté Paris'): err.append(f'L{i} {cle} : texte alternatif sans « - Anté Paris »')
            if len(alt) > 125: err.append(f'L{i} {cle} : texte alternatif > 125 caractères')
        b = r.get('Body (HTML)', '')
        if b:
            if b.count('<') != b.count('>'): err.append(f'L{i} {cle} : HTML mal fermé')
            if re.search(r'&(?![a-z]+;|#\d+;)', b): err.append(f'L{i} {cle} : « & » non encodé')
            if 'Finition' not in b: warn.append(f'L{i} {cle} : pas de ligne « Finition »')
    for t, hs in titres.items():
        if len(hs) > 1: err.append(f'titre en double sur {len(hs)} fiches : {t[:60]}')
    info.append('Rappel import : cocher « Écraser les produits existants » ; ne jamais changer un handle par CSV (crée un doublon) : passer par l\'API + redirection')

def mots_titre_etsy(t):
    t = html.unescape(t)
    t = re.sub(r'\s*[-,]?\s*((H|L|l|P|D|Ø)\.?\s*)?[\d,]+\s*cm\s*$', '', t)
    return len(re.findall(r"[\wÀ-ÿ'’]+", t))

def check_etsy(h, rows, err, warn, info):
    if len(h) < 211:
        err.append(f'fichier Shop Uploader incomplet : {len(h)} colonnes (modèle complet requis, sinon « Column is missing »)')
    if 'action' not in h:
        err.append('colonne « action » absente (partial_update attendu)')
    titres = {}
    for i, r in enumerate(rows, 2):
        cle = (r.get('title') or r.get('listing_id') or f'ligne {i}')[:45]
        t = r.get('title', '')
        if t:
            titres.setdefault(t, []).append(i)
            if mots_titre_etsy(t) >= 15: err.append(f'L{i} {cle} : titre Etsy de 15 mots ou plus (hors mesure)')
            if len(t) > 140: err.append(f'L{i} {cle} : titre Etsy > 140 caractères')
        if r.get('sku') or r.get('parent_sku', '').strip() not in ('', r.get('listing_id', '')):
            if r.get('sku'): err.append(f'L{i} {cle} : SKU renseigné sur Etsy (interdit)')
        tags = [r.get(f'tag_{k}', '').strip() for k in range(1, 14)]
        tags = [x for x in tags if x]
        if t and len(tags) < 13: warn.append(f'L{i} {cle} : {len(tags)} tags sur 13')
        for x in tags:
            if len(x) > 20: err.append(f'L{i} {cle} : tag > 20 caractères « {x} »')
        if len(set(x.lower() for x in tags)) != len(tags): err.append(f'L{i} {cle} : tag en double')
        if r.get('action') and r['action'] != 'partial_update':
            warn.append(f'L{i} {cle} : action « {r["action"]} » (partial_update attendu pour une mise à jour)')
        if not r.get('shop_section_id'): err.append(f'L{i} {cle} : section de boutique vide')
        if any(r.get(f'image_{k}') for k in range(1, 21)) and r.get('action') == 'partial_update' and r.get('overwrite_images', '').upper() == 'TRUE':
            err.append(f'L{i} {cle} : overwrite_images=TRUE sur une mise à jour de texte')
        if 'description' in r and r['description']:
            d = html.unescape(r['description'])
            for rub in ("L'ŒUVRE", 'DIMENSIONS', 'ENTRETIEN', 'LIVRAISON ET RETOURS'):
                if rub not in d: warn.append(f'L{i} {cle} : rubrique « {rub} » absente du bas de fiche')
    for t, ls in titres.items():
        if len(ls) > 1: err.append(f'titre Etsy en double (lignes {ls[:4]}) : {t[:60]}')
    info.append('Rappel : prix, quantité, catégorie et attributs recopiés depuis un export Shop Uploader récent, jamais modifiés')

TABLEAUX = {'Idées cadeaux de Noël', 'Intérieurs & Inspiration', 'Bronzes & Sculptures', 'Lampes style Tiffany',
            'Porcelaines & Faïences', 'Arts du verre', 'Black Friday'}

def check_pinterest(h, rows, err, warn, info):
    attendu_cols = ['Title', 'Media URL', 'Pinterest board', 'Thumbnail', 'Description', 'Link', 'Publish date', 'Keywords']
    if h != attendu_cols:
        err.append(f'colonnes Pinterest attendues : {", ".join(attendu_cols)}')
    repo = os.environ.get('ANTE_MEDIA', '/home/claude/ante-media')
    for i, r in enumerate(rows, 2):
        url, link, board = r.get('Media URL', ''), r.get('Link', ''), r.get('Pinterest board', '')
        if not url.startswith('https://anteshopparis-oss.github.io/ante-media/'):
            err.append(f'L{i} : image hors GitHub Pages ante-media')
        rel = url.split('/ante-media/', 1)[-1]
        if os.path.isdir(repo) and not os.path.exists(os.path.join(repo, rel)):
            err.append(f'L{i} : {rel} absent du dépôt ante-media (pas poussé ?)')
        if '/products/' in link or not (link.startswith('https://anteparis.fr/collections/') or link.rstrip('/') == 'https://anteparis.fr'):
            err.append(f'L{i} : le lien doit viser une collection ou la boutique')
        if 'utm_source=pinterest' not in link:
            warn.append(f'L{i} : lien sans utm Pinterest')
        nom = url.rsplit('/', 1)[-1].lower()
        if board not in TABLEAUX:
            warn.append(f'L{i} : tableau « {board} » inconnu (vérifier le nom exact sur Pinterest)')
        if 'carnet' in nom:
            txt = (r.get('Title', '') + nom).lower()
            # Noces et mariage (7/12/2026) : sujet intemporel, même si le titre dit « cadeau »
            evenement = re.search(r'no[eë]l|black|cadeau|f[eê]te', txt) and not re.search(r'noces|mariage', txt)
            attendu = 'Idées cadeaux de Noël' if evenement else 'Intérieurs & Inspiration'
            if board != attendu:
                err.append(f'L{i} : épingle Carnet dans « {board} », attendu « {attendu} »')
        elif 'produit' in nom and board in ('Intérieurs & Inspiration', 'Idées cadeaux de Noël'):
            err.append(f'L{i} : épingle produit à ranger dans le tableau de sa catégorie')
        try:
            if datetime.fromisoformat(r.get('Publish date', '')) < datetime.now():
                err.append(f'L{i} : date de publication passée')
        except ValueError:
            err.append(f'L{i} : date invalide (AAAA-MM-JJTHH:MM:SS)')
        if len(r.get('Title', '')) > 100: err.append(f'L{i} : titre Pinterest > 100 caractères')
        if len(r.get('Description', '')) > 500: err.append(f'L{i} : description Pinterest > 500 caractères')
    info.append('Import : sur Pinterest (Créer > Créer des épingles en masse), pas dans Metricool')

def check_lignes(h, rows, err, warn, etsy):
    prix_ok = any(('price' in c.lower() or 'prix' in c.lower()) for c in h)
    for i, r in enumerate(rows, 2):
        cle = (r.get('Handle') or r.get('title') or r.get('Title') or f'ligne {i}')[:45]
        for k, v in r.items():
            if not k or not v: continue
            kl = k.lower()
            if kl in CHAMPS_TEXTE or kl.startswith('tag_') or kl.startswith('image_alt_text'):
                verifie_texte(nettoie(v), f'L{i} {cle} [{k}]', err, warn, prix_ok, etsy)
                for noeud in re.findall(r'(?:^|>)([^<]+)', v):
                    if re.search(r'\S {2,}\S', noeud):
                        err.append(f'L{i} {cle} [{k}] : double espace')
                        break

def check_fichier(p, force_etsy=False):
    err, warn, info = [], [], []
    if p.lower().endswith(('.csv', '.xlsx')):
        h, rows = lit(p)
        info.append(f'{len(rows)} lignes, {len(h)} colonnes')
        if not rows:
            return ['fichier vide'], warn, info
        etsy = force_etsy or 'listing_id' in h
        if etsy: check_etsy(h, rows, err, warn, info)
        elif 'Media URL' in h: check_pinterest(h, rows, err, warn, info)
        elif 'Handle' in h: check_shopify(h, rows, err, warn, info)
        check_lignes(h, rows, err, warn, etsy)
    else:
        s = open(p, encoding='utf-8').read()
        t = nettoie(s)
        info.append(f'{len(t.split())} mots')
        verifie_texte(t, 'texte', err, warn, etsy=force_etsy)
        for a in re.findall(r'href="([^"]+)"', s):
            if '/products/' in a: err.append(f'lien vers une fiche produit : {a}')
        for m in re.findall(r'<img [^>]*>', s):
            if 'alt="' not in m or 'alt=""' in m: err.append('image sans texte alternatif')
        if s.count('<h1') > 1: err.append('plus d\'un titre H1')
    return err, warn, info

def main(args):
    force = '--etsy' in args
    paths = [a for a in args if not a.startswith('--')]
    bloque = False
    for p in paths:
        e, w, i = check_fichier(p, force)
        e = list(dict.fromkeys(e)); w = list(dict.fromkeys(w))
        print(f'=== Contrôle {os.path.basename(p)} ===')
        for x in i: print('  i ', x)
        for x in w[:60]: print('  ⚠ ', x)
        if len(w) > 60: print(f'  ⚠  … {len(w) - 60} autres avertissements')
        for x in e: print('  ✗ ', x)
        print('  RÉSULTAT :', f'BLOQUANT ({len(e)} erreur(s)), ne pas livrer' if e else f'OK, 0 erreur ({len(w)} avertissement(s) relus)')
        bloque |= bool(e)
    sys.exit(1 if bloque else 0)

if __name__ == '__main__':
    main(sys.argv[1:])
