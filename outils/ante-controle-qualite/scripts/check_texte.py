#!/usr/bin/env python3
"""Contrôle automatique des fichiers texte Anté Paris (CSV Shopify, Shop Uploader, Pinterest, HTML d'article).

Usage : python3 check_texte.py FICHIER [FICHIER ...]
Sortie : rapport lisible ; code de sortie 1 s'il reste une erreur bloquante.
Le rapport doit être joint au fichier livré à Fred. Aucun fichier ne part avec une erreur bloquante.
"""
import csv, re, sys, html, os

csv.field_size_limit(10**9)

# Mots et tournures interdits (fiche de vérité, règles Anté). Mettre à jour ici à chaque nouvelle règle.
MOTS_INTERDITS = [
    'chiner', 'chine', 'chiné', 'chinée', 'réédition', 'reproduction', 'authentique', 'vintage',
    'signé', 'signée', 'signature', 'unique', 'ivoire', 'mise en situation', 'façon', 'gratuit',
    'gratuite', 'gratuits', 'gratuites', 'moulage', 'pièce maîtresse', 'antiquités', 'antiquité',
    'magnifique', 'sublime', 'brader', 'serti au plomb', 'pièce unique',
]
TOURNURES_INTERDITES = [
    (r'style Vienne\b', '« style Vienne » interdit : écrire « style bronze de Vienne »'),
    (r'style viennois', '« style viennois » interdit'),
    (r'de style bronze de Vienne', 'tournure fausse : « en bronze peint à froid, style bronze de Vienne »'),
    (r'style bronze de Vienne peint', 'ordre faux : « bronze peint à froid, style bronze de Vienne »'),
    (r'[—–]', 'tiret long interdit'),
    (r'environ\s+[\d,.]+\s*(kg|g)\b', '« environ » interdit devant un poids'),
    (r'\bMichel\b', 'ne pas nommer Michel : écrire « nos équipes »'),
    (r',\s*,|\s,(?=\S)|\.\.(?!\.)', 'ponctuation doublée ou mal placée'),
    (r'/products/', 'lien vers une fiche produit interdit : viser une collection'),
    (r'\d+[,.]?\d*\s?€', 'prix interdit dans ce texte (sauf fichier de prix)'),
]
# « bronze de Vienne » seul, présenté comme notre produit = interdit (faits historiques autorisés)
VIENNE_SEUL = re.compile(r'\b(nos|notre|ce|cette|ces)\s+(petits?\s+)?bronzes?\s+(de Vienne|viennois)\b', re.I)

CHAMPS_TEXTE = {'title', 'body (html)', 'body', 'description', 'seo title', 'seo description',
                'titre', 'tags', 'nouveau titre site', 'materials', 'image alt text', 'keywords'}

def nettoie(v):
    return html.unescape(re.sub(r'<[^>]+>', ' ', v or ''))

def verifie_texte(t, ou, err, warn, prix_ok=False):
    low = t.lower()
    for m in MOTS_INTERDITS:
        if re.search(r'(?<![\w-])' + re.escape(m) + r'(?![\w-])', low):
            err.append(f'{ou} : mot interdit « {m} »')
    for pat, msg in TOURNURES_INTERDITES:
        if prix_ok and '€' in pat:
            continue
        if re.search(pat, t):
            err.append(f'{ou} : {msg}')
    if VIENNE_SEUL.search(t):
        err.append(f'{ou} : « bronze de Vienne » seul pour nos pièces (laisse croire à une pièce ancienne)')

def check_csv(path):
    err, warn, info = [], [], []
    rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
    if not rows:
        return ['fichier vide'], [], []
    cols = [c.lower() for c in rows[0].keys()]
    info.append(f'{len(rows)} lignes, colonnes : {", ".join(rows[0].keys())}')
    shopify = 'handle' in cols
    pinterest = 'media url' in cols and 'pinterest board' in cols
    if shopify:
        if 'option1 name' not in cols or 'option1 value' not in cols:
            err.append('CSV Shopify sans colonnes Option1 Name / Option1 Value')
        if any(c.startswith('image') for c in cols) and 'body (html)' in cols:
            err.append('CSV de contenu avec colonnes image : interdit (séparer contenu et images)')
        handles = [r.get('Handle') or r.get('handle') for r in rows]
        dup = {h for h in handles if handles.count(h) > 1}
        if dup and not any(c.startswith('image') for c in cols):
            err.append(f'handles en double : {sorted(dup)[:5]}')
        info.append('Rappel import : cocher « Écraser les produits existants »')
    prix_ok = any('price' in c or 'prix' in c for c in cols)
    for i, r in enumerate(rows, 2):
        cle = r.get('Handle') or r.get('handle') or r.get('Title') or f'ligne {i}'
        for k, v in r.items():
            if k is None or v is None or k.lower() not in CHAMPS_TEXTE:
                continue
            verifie_texte(nettoie(v), f'L{i} {cle[:45]} [{k}]', err, warn, prix_ok)
        t = r.get('Title') or r.get('title') or ''
        if shopify and t and not re.search(r' - (H|L|D|l|P)\. [\d,]+ cm$', t):
            warn.append(f'L{i} {cle[:45]} : titre sans mesure finale « - H. xx cm »')
        if 'SEO Title' in r and len(r['SEO Title']) > 60:
            err.append(f'L{i} {cle[:45]} : titre SEO > 60 caractères')
        if 'SEO Description' in r and len(r['SEO Description']) > 155:
            err.append(f'L{i} {cle[:45]} : méta-description > 155 caractères')
        if pinterest:
            check_pin_row(i, r, err, warn)
    return err, warn, info

TABLEAUX = {'Idées cadeaux de Noël', 'Intérieurs & Inspiration', 'Bronzes & Sculptures', 'Luminaires',
            'Porcelaines', 'Arts du verre', 'Art déco', 'Black Friday'}

def check_pin_row(i, r, err, warn):
    from datetime import datetime
    url, link, board = r.get('Media URL', ''), r.get('Link', ''), r.get('Pinterest board', '')
    if not url.startswith('https://anteshopparis-oss.github.io/ante-media/'):
        err.append(f'L{i} : image hors GitHub Pages ante-media')
    nom = url.rsplit('/', 1)[-1]
    repo = os.environ.get('ANTE_MEDIA', '/home/claude/ante-media')
    rel = url.split('/ante-media/', 1)[-1]
    if os.path.isdir(repo) and not os.path.exists(os.path.join(repo, rel)):
        err.append(f'L{i} : {rel} absent du dépôt ante-media (pas poussé ?)')
    if '/collections/' not in link and link.rstrip('/') not in ('https://anteparis.fr', 'https://anteparis.fr/collections/all'):
        err.append(f'L{i} : le lien doit viser une collection ou la boutique')
    if 'utm_source=pinterest' not in link:
        warn.append(f'L{i} : lien sans utm Pinterest')
    if 'carnet' in nom:
        evenement = re.search(r'no[eë]l|black|cadeau', (r.get('Title', '') + nom).lower())
        attendu = 'Idées cadeaux de Noël' if evenement else 'Intérieurs & Inspiration'
        if board != attendu:
            err.append(f'L{i} : épingle Carnet dans « {board} », attendu « {attendu} »')
    elif 'produit' in nom and board in ('Intérieurs & Inspiration', 'Idées cadeaux de Noël'):
        warn.append(f'L{i} : épingle produit à ranger dans le tableau de sa catégorie')
    try:
        d = datetime.fromisoformat(r.get('Publish date', ''))
        if d < datetime.now():
            err.append(f'L{i} : date de publication passée')
    except ValueError:
        err.append(f'L{i} : date de publication invalide (AAAA-MM-JJTHH:MM:SS)')
    if len(r.get('Title', '')) > 100:
        err.append(f'L{i} : titre Pinterest > 100 caractères')
    if len(r.get('Description', '')) > 500:
        err.append(f'L{i} : description Pinterest > 500 caractères')

def check_html(path):
    err, warn, info = [], [], []
    s = open(path, encoding='utf-8').read()
    t = nettoie(re.sub(r'<style.*?</style>', ' ', s, flags=re.S))
    info.append(f'{len(t.split())} mots')
    verifie_texte(t, 'texte', err, warn)
    for a in re.findall(r'href="([^"]+)"', s):
        if '/products/' in a:
            err.append(f'lien vers une fiche produit : {a}')
    for m in re.findall(r'<img [^>]*>', s):
        if 'alt="' not in m or 'alt=""' in m:
            err.append('image sans texte alternatif')
    return err, warn, info

def main(paths):
    bloque = False
    for p in paths:
        if p.lower().endswith('.csv'):
            e, w, i = check_csv(p)
        else:
            e, w, i = check_html(p)
        print(f'=== Contrôle {os.path.basename(p)} ===')
        for x in i: print('  i ', x)
        for x in w: print('  ⚠ ', x)
        for x in e: print('  ✗ ', x)
        print('  RÉSULTAT :', 'BLOQUANT, ne pas livrer' if e else f'OK ({len(w)} avertissement(s) à relire)')
        bloque |= bool(e)
    sys.exit(1 if bloque else 0)

if __name__ == '__main__':
    main(sys.argv[1:])
