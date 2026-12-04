#!/usr/bin/env python3
"""Audit complet d'un export ou d'un fichier d'import Shop Uploader, selon le guide
« Anté Paris : guide complet pour créer une fiche Etsy parfaite » (claude/guide-fiches-etsy-pour-claude.md).

Usage : python3 check_etsy.py FICHIER.xlsx [--import] [--shopify shopify.json]
  --import  : fichier destiné à l'import (vérifie aussi les colonnes interdites, action, photos).
  --shopify : JSON {listing_id: {"price":…, "titre":…, "H":…, "l":…, "P":…, "poids":…}} pour comparer au site.
Sortie : rapport par fiche ; code 1 si erreur bloquante.
"""
import sys, re, html, json, os
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_texte import MOTS_INTERDITS, TOURNURES_INTERDITES, VIENNE_SEUL, lit

FOOTER_LIVRAISON = ["· Offerte en France et dans 21 autres pays de l'UE",
                    "· Expédiée sous 1 à 2 jours, colis suivi et renforcé",
                    "· Retours acceptés sous 14 jours"]
FINITIONS = {
    'bronze': "· Édition d'atelier, fondue et patinée à la main dans la tradition des grands bronziers",
    'vienne': "· Édition d'atelier, fondue et peinte à froid à la main dans la tradition des bronzes de Vienne",
    'porcelaine_montee': "· Édition d'atelier, peinte et montée à la main dans la tradition des bronziers parisiens",
    'porcelaine': "· Édition d'atelier, dans la tradition des grands ateliers de porcelaine",
    'fonte': "· Édition d'atelier, fondue et peinte à la main dans la tradition des fondeurs d'art",
    'murano': "· Édition d'atelier, soufflée à la main dans la tradition des maîtres verriers",
    'camee': "· Édition d'atelier, gravée à l'acide dans la tradition de l'École de Nancy",
    'tiffany': "· Édition d'atelier, vitrail assemblé à la main dans la tradition des ateliers Tiffany",
}
ENTRETIEN = {
    'bronze': "· Dépoussiérez au chiffon doux et sec ou au pinceau",
    'vienne': "· Dépoussiérez au pinceau doux, sans eau ni frottement sur les couleurs",
    'porcelaine': "· Dépoussiérez au pinceau doux ou au chiffon sec, sans frotter la dorure",
    'murano': "· Chiffon doux et sec ; si besoin eau tiède et savon doux, jamais de lave-vaisselle",
    'camee': "· La surface satinée du verre retient la poussière : dépoussiérez au pinceau doux plutôt qu'au chiffon",
    'tiffany': "· Dépoussiérez l'abat-jour au chiffon sec. N'utilisez jamais de produit pour vitres : à la longue, il attaque les soudures du vitrail",
}
ENTRETIEN['porcelaine_montee'] = ENTRETIEN['porcelaine']
MARBRE = "· Marbre : chiffon sec, sans eau ni produit acide"
SECTIONS_OK = None  # pas de liste figée : on vérifie seulement qu'elle est remplie
JARGON = ['terrasse', 'fût', 'piètement', 'piédouche', 'balustre', 'rinceaux', 'bobèche', 'binet', 'putti', 'putto',
          'godrons', 'mascaron', 'cartouche', 'gradins', 'tripode', 'polylobé', 'guilloché', 'chryséléphantin']
INTERDITS_ETSY = ['ancien', 'ancienne', 'anciens', 'anciennes', 'type', 'incarne', 'raffinement absolu', 'daum', 'lalique',
                  'français', 'française', 'italien', 'italienne', 'viennois', 'viennoise', 'serti au plomb',
                  "nuances varient", 'retours offerts', 'retour offert']
TAGS_INTERDITS = ['tiffany', 'vintage', 'chandelier', 'antiquité', 'antiquités', 'antique']
FIXES = {
    'shipping_profile_id': 'ANTE PARIS (319181328201)',
    'readiness_state_id': 'readiness=ready_to_ship|mindays=1|maxdays=2 (1519269256888)',
    'return_policy_id': 'return=true|exchange=true|deadline=14 (1520518292201)',
    'type': 'physical', 'auto_renew': 'TRUE', 'is_customizable': 'FALSE', 'is_personalizable': 'FALSE',
}
COLONNES_INTERDITES_IMPORT = ['who_made', 'is_supply', 'is_made_to_order', 'year_made', 'is_vintage', 'when_made', 'sku']

def oeuvre(d):
    return d.split("L'ŒUVRE", 1)[1].split('DIMENSIONS')[0].lower() if "L'ŒUVRE" in d else ''

def famille(t, d):
    """Famille de la pièce (ligne Finition et Entretien). 'peint' = bronze peint hors style bronze de Vienne,
    'autre' = matière hors guide (bois…), sans ligne imposée."""
    s = (t + ' ' + d).lower(); tl = t.lower(); oe = oeuvre(d)
    if 'tiffany' in s: return 'tiffany'
    if 'camée' in s or 'camee' in s: return 'camee'
    if 'murano' in s: return 'murano'
    if 'style bronze de vienne' in tl or 'vienne' in tl: return 'vienne'
    l1 = oe.strip().split('\n')[0] if oe.strip() else ''
    if 'bois' in l1: return 'autre'
    if 'fonte' in tl or 'fonte' in oe: return 'fonte'
    if 'porcelaine' in tl or 'porcelaine' in oe:
        return 'porcelaine_montee' if re.search(r'bronze|laiton|monture', oe) else 'porcelaine'
    if 'bronze' in s or 'laiton' in s:
        return 'peint' if re.search(r'peint|polychrom', oe) else 'bronze'
    return None

def mots_titre(t):
    t = re.sub(r'\s*[-,]?\s*((H|L)\.\s*)?[\d,]+\s*cm\s*$', '', t)
    return re.findall(r"[\wÀ-ÿ'’]+", t)

def audit_ligne(r, imp, shop):
    e, w = [], []
    lid = r.get('listing_id', '')
    t = html.unescape(r.get('title') or '').replace('’', "'")
    d = html.unescape(r.get('description') or '').replace('’', "'")
    dl = d.lower()
    fam = famille(t, d)
    # --- Titre
    if t:
        mt = mots_titre(t)
        if len(mt) >= 15: e.append(f'titre de {len(mt)} mots (15 max hors mesure)')
        if len(t) > 140: e.append('titre > 140 caractères')
        if not re.search(r', (H|L)\. \d+ cm$', t): e.append('titre sans « , H. xx cm » ou « , L. xx cm » à la fin')
        rep = [m for m, n in Counter(x.lower() for x in mt if len(x) > 3).items() if n > 1 and not (m == 'bronze' and 'style bronze de vienne' in t.lower())]
        if rep: e.append(f'mot répété dans le titre : {", ".join(rep)}')
        nv = t.count(',')
        if nv < 2 or nv > 4: w.append(f'titre avec {nv} virgule(s) (2 ou 3 conseillées)')
        if re.search(r'[$^`;%]', t) or t.count('&') > 1: e.append('symbole interdit dans le titre')
        if re.search(r'\b(Tiffany|Murano|Gallé)\b', t) and not re.search(r'style (Tiffany|Murano|Gallé)', t): e.append('Tiffany, Murano ou Gallé sans « style »')
        if re.search(r'Art Déco|Art Nouveau', t): e.append('« Art déco » / « Art nouveau » en minuscule')
    # --- Vocabulaire (titre, description, tags, textes des photos)
    alts = [(k, html.unescape(r.get(k) or '')) for k in r if k and k.startswith('image_alt_text_') and r.get(k)]
    tags = [html.unescape((r.get(f'tag_{i}') or '').strip()) for i in range(1, 14)]
    for lieu, txt in [('titre', t), ('description', d)] + alts + [('tags', ' | '.join(tags))]:
        low = txt.lower()
        for m in MOTS_INTERDITS + INTERDITS_ETSY + JARGON:
            if lieu == 'tags' and m in ('viennois',):
                continue
            if re.search(r'(?<![\w-])' + re.escape(m) + r'(?![\w-])', low):
                if m == 'type' and re.search(r'\btype (de|d\')', low): continue
                e.append(f'{lieu} : mot interdit « {m} »')
        for pat, msg in TOURNURES_INTERDITES:
            if '€' in pat and lieu != 'description': continue
            if lieu == 'tags' and 'Vienne' in pat: continue
            if re.search(pat, txt): e.append(f'{lieu} : {msg}')
        if lieu != 'tags' and VIENNE_SEUL.search(txt): e.append(f'{lieu} : « bronze de Vienne » seul')
    # --- Description : structure galerie + bas de fiche
    if d:
        if '━━━━━━━━━━━━━━━━' not in d: e.append('bas de fiche : trait ━━━ absent')
        for rub in ("L'ŒUVRE", 'DIMENSIONS', 'ENTRETIEN', 'LIVRAISON ET RETOURS'):
            if rub not in d: e.append(f'bas de fiche : rubrique « {rub} » absente')
        for l in FOOTER_LIVRAISON:
            if l not in d: e.append(f'LIVRAISON ET RETOURS : ligne absente ou modifiée « {l[2:40]}… »')
        if fam == 'peint':
            if FINITIONS['bronze'] not in d and FINITIONS['vienne'] not in d:
                e.append('bronze peint : ligne Finition « grands bronziers » ou « bronzes de Vienne » absente')
            if ENTRETIEN['bronze'] not in d and ENTRETIEN['vienne'] not in d:
                e.append('bronze peint : ligne Entretien du guide absente')
        else:
            if fam in FINITIONS and FINITIONS[fam] not in d:
                e.append(f'ligne Finition de la famille « {fam} » absente ou modifiée')
            if fam in ENTRETIEN and ENTRETIEN[fam] not in d:
                e.append(f'ligne Entretien de la famille « {fam} » absente ou modifiée')
        if 'marbre' in oeuvre(d) and fam in ('bronze', 'vienne', 'peint') and MARBRE not in d:
            w.append('socle en marbre : ligne d\'entretien du marbre absente')
        if fam == 'tiffany':
            if 'pied en métal finition bronze à patine brune' not in dl: e.append('lampe : « pied en métal finition bronze à patine brune » absent')
            if 'ampoule non fournie' not in dl: e.append('lampe : « Ampoule non fournie » absent')
        if re.search(r'Le saviez-vous', d, re.I): e.append('bloc « Le saviez-vous » interdit')
        if not re.search(r'· H\. \d+ × l\. \d+ × P\. \d+ cm|· Ø \d+|· H\. \d+ ×|· H\. \d+ cm', d): w.append('DIMENSIONS : format « · H. xx × l. xx × P. xx cm » non reconnu')
        if not re.search(r'· Poids : \d', d): e.append('DIMENSIONS : ligne « · Poids : » absente')
        haut = d.split('━')[0]
        if t:
            cle = mots_titre(t)[:2]
            premiere = haut.strip().split('\n')[0].lower()
            if cle and not any(c.lower() in premiere for c in cle):
                w.append('première phrase sans les premiers mots du titre')
    # --- Tags
    vides = sum(1 for x in tags if not x)
    if t and vides: e.append(f'{vides} mot(s)-clé(s) manquant(s) sur 13')
    for x in tags:
        if not x: continue
        if len(x) > 20: e.append(f'tag > 20 caractères « {x} »')
        if x != x.lower(): e.append(f'tag avec majuscule « {x} »')
        if re.search(r"[^a-zà-ÿœæç0-9 '\-]", x): e.append(f'caractère non autorisé dans le tag « {x} »')
        if x.lower() in TAGS_INTERDITS: e.append(f'tag interdit « {x} »')
    tl = [x.lower() for x in tags if x]
    if len(set(tl)) != len(tl): e.append('tag en double')
    if fam == 'vienne':
        for n in ('bronze de vienne', 'bronze viennois', 'bronze peint à froid'):
            if n not in tl: e.append(f'bronze peint à froid : tag conseillé « {n} » absent')
    # --- Paramètres fixes
    for k, v in FIXES.items():
        if k in r and (r.get(k) or '') != v and not (imp and not r.get(k)):
            e.append(f'{k} = « {r.get(k)} », attendu « {v} »')
    if r.get('quantity') not in ('1', 1, None, '') and not (r.get('listing_state') == 'sold_out' and str(r.get('quantity')) == '0'):
        e.append(f'quantité {r.get("quantity")} (attendu 1)')
    if r.get('sku'): e.append('SKU renseigné (doit être vide)')
    if not (imp and 'shop_section_id' not in r) and not r.get('shop_section_id'): e.append('section de boutique vide')
    cat = r.get('category') or ''
    if not cat: e.append('catégorie vide')
    sans_mat = imp and not any(r.get(k) for k in ('material_1', '_material_multi'))  # import : colonne vide = inchangé
    if sans_mat: pass
    elif cat.startswith('Figurines'):  # Figurines (130) seulement, pas Glass Sculptures & Figurines
        if r.get('_occasion'): e.append('Figurines : pas d\'occasion (_occasion)')
        rooms = [x for x in (r.get('_room') or '').split(',') if x.strip()]
        if len(rooms) > 2: e.append('Figurines : 2 pièces maximum dans _room')
        if not (r.get('material_1') or r.get('_material_multi')): e.append('matériaux vides')
    else:
        if not r.get('_material_multi') and not r.get('material_1'): e.append('matériaux vides')
    if 'Bookends' in cat and 'Office' in (r.get('_room') or ''): e.append('Serre-livres : Office refusé')
    for k in ('_primary_color', '_holiday'):
        if k in r and not r.get(k): w.append(f'attribut {k} vide')
    if r.get('_art_medium'): e.append('_art_medium rempli (libellé parasite)')
    nimg = sum(1 for i in range(1, 21) if r.get(f'image_{i}'))
    if imp and nimg > 10: e.append(f'{nimg} photos (10 max à l\'import)')
    if not imp:
        if nimg and nimg < 10: w.append(f'{nimg} photos (objectif 10)')
        for i in range(1, nimg + 1):
            if not r.get(f'image_alt_text_{i}'): e.append(f'photo {i} sans texte alternatif'); break
    # --- Import
    if imp:
        if r.get('action') != 'partial_update': e.append('action doit être partial_update')
        for c in COLONNES_INTERDITES_IMPORT:
            if r.get(c): e.append(f'colonne {c} remplie (à vider pour l\'import)')
        if (r.get('delete_all_images') or '').upper() == 'TRUE' or (r.get('overwrite_images') or '').upper() == 'TRUE':
            e.append('delete_all_images / overwrite_images à TRUE')
        if not cat: e.append('category obligatoire à l\'import')
    # --- Comparaison avec le site
    s = shop.get(str(lid)) if shop else None
    if s:
        try:
            if abs(float(r.get('price') or 0) - float(s['price'])) > 0.5 and r.get('listing_state') != 'sold_out':
                w.append(f'prix Etsy {r.get("price")} ≠ site {s["price"]}')
        except ValueError: pass
        for lab, key in (('H', 'H'), ('l', 'l'), ('P', 'P')):
            if s.get(key) and d:
                m = re.search(r'· H\. (\d+) × l\. (\d+) × P\. (\d+)', d)
                if m:
                    v = {'H': int(m.group(1)), 'l': int(m.group(2)), 'P': int(m.group(3))}[lab]
                    if abs(v - round(s[key])) > 1: e.append(f'dimension {lab}. {v} cm ≠ site {s[key]}')
        if s.get('poids') and d:
            m = re.search(r'· Poids : ([\d,]+) kg', d)
            if m and abs(float(m.group(1).replace(',', '.')) - s['poids']) > 0.05: e.append(f'poids {m.group(1)} kg ≠ site {s["poids"]}')
        if s.get('titre') and t and t.strip().lower() == s['titre'].strip().lower(): e.append('titre identique au titre du site')
    return fam, e, w

def main(a):
    imp = '--import' in a
    shop = {}
    if '--shopify' in a:
        shop = json.load(open(a[a.index('--shopify') + 1]))
    paths = [x for x in a if x.endswith(('.xlsx', '.csv'))]
    bloque = False
    for p in paths:
        h, rows = lit(p)
        print(f'=== Audit Etsy {os.path.basename(p)} : {len(rows)} fiches ===')
        titres = Counter(html.unescape(r.get('title') or '') for r in rows)
        debuts = Counter(' '.join(html.unescape(r.get('description') or '').split()[:5]).lower() for r in rows if r.get('description'))
        tot = Counter(); nb_err = 0
        for r in rows:
            fam, e, w = audit_ligne(r, imp, shop)
            if titres[html.unescape(r.get('title') or '')] > 1: e.append('titre en double dans la boutique')
            deb = ' '.join(html.unescape(r.get('description') or '').split()[:5]).lower()
            if deb and debuts[deb] > 1: w.append('début de description identique à une autre fiche')
            for x in e: tot[re.sub(r'« [^»]*»|\d+', '…', x)] += 1
            if e:
                nb_err += 1
                print(f"✗ {r.get('listing_id')} [{r.get('listing_state')}] {html.unescape(r.get('title') or '')[:70]}")
                for x in e: print('     ✗', x)
                for x in w: print('     ⚠', x)
        print('\n--- Synthèse des erreurs ---')
        for k, n in tot.most_common(): print(f'{n:4d}  {k}')
        print('RÉSULTAT :', f'BLOQUANT : {nb_err} fiche(s) en erreur' if nb_err else f'OK, 0 erreur sur {len(rows)} fiches')
        bloque |= bool(nb_err)
    sys.exit(1 if bloque else 0)

if __name__ == '__main__':
    main(sys.argv[1:])
