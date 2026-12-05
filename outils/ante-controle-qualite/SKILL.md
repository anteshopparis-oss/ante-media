---
name: ante-controle-qualite
description: Contrôle qualité obligatoire avant toute livraison ou modification pour Anté Paris (CSV Shopify ou Shop Uploader, fiches, articles du Carnet, épingles Pinterest, visuels réseaux, thème, écritures Shopify, flyers). À charger au début de chaque tâche Anté.
---

# Contrôle qualité Anté Paris

Objectif fixé par Fred (4/12/2026) : **aucune erreur** sur l'ensemble des tâches. Fred ne vérifie plus après Claude : il regarde seulement l'aperçu final. Une erreur livrée coûte une reprise, ce qu'il ne veut plus.

Toujours répondre en français, concis, sans tiret long. Les points à faire sont numérotés à la suite.

## 1. Avant de commencer une tâche

1. **Relire les règles à jour**, jamais de mémoire :
   - mémoire du projet : `preferences.md`, `learnings.md` et le fichier `areas/` du sujet (catégories, réseaux sociaux, compta, Shopify) ;
   - documents du projet, avec `project_read` : `claude/fiche-de-verite-ante-paris.md`, `claude/grille-controle-fiches-ante.md` (grille complète, à lancer sur chaque fiche) et `claude/guide-fiches-etsy-pour-claude.md` pour Etsy ;
   - la compétence du domaine si elle existe (ex. `ante-reseaux-sociaux`).
2. **Vérifier l'état réel** (boutique, to-do, export reçu) avant de proposer ou refaire une tâche. Ne jamais revenir sur un point déjà fait.
3. **Ne jamais recopier un ancien script ou fichier** sans vérifier qu'il respecte les règles du jour. Utiliser les outils de cette compétence, mis à jour à chaque correction.
4. **Annoncer et obtenir l'accord** de Fred avant toute action sur la boutique, le thème, les réductions ou les comptes, en disant exactement ce qui change.
5. **Sauvegarder avant de modifier** (export, JSON des valeurs « avant »), et le dire.

## 2. Contrôle automatique obligatoire avant chaque livraison

Lancer les scripts sur **le fichier final exact** envoyé à Fred, jamais sur une version intermédiaire :

- fichiers texte (CSV Shopify, fichier Shop Uploader `.xlsx` ou `.csv`, CSV Pinterest, HTML d'article, texte de post) :
  `python3 scripts/check_texte.py FICHIER` (ajouter `--etsy` pour un texte destiné à Etsy) ;
- visuels :
  `python3 scripts/check_visuel.py pin-carnet|pin-evenement|pin-produit|ig|ig-typo|ig-photo|fb FICHIER(S)` (ig = visuel texte, logo en haut à droite ; ig-typo = visuel du dimanche, logo en bas ; ig-photo = photo de carrousel).

Règles :
- Résultat « BLOQUANT » : corriger, puis relancer. On ne livre jamais un fichier bloquant.
- Relire chaque avertissement ; le corriger ou expliquer pourquoi il est acceptable.
- Joindre à la réponse la ligne : « Contrôle automatique : OK (N lignes, 0 erreur) ». Sans cette ligne, Fred considère que le fichier n'est pas prêt.
- **Chaque nouvelle règle ou erreur repérée s'ajoute dans les scripts** (`MOTS_INTERDITS`, `TOURNURES_INTERDITES`, contrôles par format) et dans le registre ci-dessous, en plus de la mémoire.

## 3. Contrôles manuels qui restent obligatoires

Les scripts ne voient pas tout. Avant de livrer, vérifier aussi :

1. **Faits** : chaque phrase est vraie et vérifiable (pièce identifiée sur la photo, source historique). Ne rien inventer. En cas de doute sur une affirmation faite à Fred (ex. « l'Instagram est faux »), vérifier avant de la dire.
2. **Rendu réel** : regarder le visuel ou la page rendue (logo, texte lisible, détourage, aucune signature d'artiste, mobile).
3. **Après une écriture Shopify** (import, API) : relire sur la boutique un échantillon et le compte total, puis l'annoncer.
4. **Report Etsy** : toute modification du site est notée pour Etsy (fichier de report à chaque séance).
5. **To-do** : mise à jour du doc « To-do Anté » (seule référence) à la fin de chaque tâche.

## 4. Registre des erreurs déjà commises (à ne jamais refaire)

### Fichiers d'import Shopify
1. **Contrôle fait sur une version intermédiaire** : le CSV « Vienne » importé le 4/12 contenait « en bronze de style bronze de Vienne peint à froid » sur 57 titres et 42 textes. Seul le fichier final se contrôle.
2. **Changer un handle par CSV crée un doublon** (TA-169, TA-172, fiches « ivoire » du 23/11, doublons à 0 €). Pour changer une adresse : API, puis redirection.
3. Colonnes **Option1 Name / Option1 Value** toujours présentes ; aucune colonne image dans un CSV de contenu ; routine prix et stock séparée des CSV de contenu.
4. **Import de photos** : déclarer toutes les positions, y compris la 1. Importer seulement les positions 2 et suivantes avec « Écraser » supprime la photo principale.
5. **« Écraser les produits existants »** à cocher à chaque import (oubli récurrent) ; l'avertissement de catégorie de Shopify est un faux problème connu.
6. **Apostrophe** droite ou typographique dans les chemins de catégorie : une différence casse l'import en silence.
7. Taxonomie : handles anglais courts (`porcelain`), pas `material__porcelain` ni libellés français.
8. **Plus de 30 descriptions à changer** : CSV importé par Fred, pas l'API.

### Écritures Shopify par l'API
9. **`productUpdate` avec `seo` : toujours envoyer `title` ET `description`.** Envoyer seulement la description a effacé 21 titres SEO le 23/11.
10. Arguments à jour pour l'API 2026-10 : `collectionUpdate(collection: {id, …})`, `collectionCreate(collection: …)` avec `sources` (pas `ruleSet`), `collectionByIdentifier` (pas `collectionByHandle`), `catalog { title }` (pas `Publication.name`). Un article programmé se crée avec `isPublished: false` et `publishDate`.
11. **Collection automatique par étiquette** : vérifier que les pièces **en ligne** portent l'étiquette, pas seulement les brouillons (4/12 : 1 pièce en ligne sur 23). Exclure les nus artistiques. Relire le compte après le recalcul.
12. Ne jamais retirer une étiquette qui sert de règle de collection (`grand-bronze`, `verre-murano`, `vases-camee`, `nouveaute`).
13. Brouillons : ne pas toucher à leurs canaux de vente. Au moment de la mise en ligne, publier sur les 5 canaux.

### Thème
14. **Espace insécable** : l'écrire avec `printf '\302\240'`, jamais `\xc2\xa0` dans sed (le texte « xc2xa0 » est apparu sur le site).
15. Un commit sur le thème en ligne attend `theme_publish` : ne jamais publier sans le oui de Fred. Vérifier sur le site après publication (mobile compris).
16. Le bouton « Découvrir les collections » passait devant le menu mobile (z-index) : tester l'ouverture du menu mobile après chaque changement de l'accueil.
17. Aucun lien mort vers un article ou une collection.

### Textes : vocabulaire et faits
18. Mots interdits, fiche de vérité et grille point 67 : la liste complète est dans `check_texte.py`. Rappels :
    - « offert », jamais « gratuit » ; « crème », jamais « ivoire » ;
    - jamais d'« environ » devant un poids ;
    - « nos équipes », jamais Michel ;
    - aucun prix dans les textes, posts, épingles et articles ;
    - aucun SKU visible ;
    - « l'Antiquité » (l'époque) est autorisé, « antiquités » (les objets) ne l'est pas.
19. **Bronzes peints à froid** (4/12) : « … en bronze peint à froid, style bronze de Vienne - H. xx cm ». Jamais « style Vienne », « style viennois », ni « bronze de Vienne » seul pour nos pièces. Les faits historiques restent autorisés (« les ateliers de Vienne »).
20. **Lampes Tiffany** : « pied en métal finition bronze à patine brune », jamais « pied en bronze ». La mention de l'ampoule est obligatoire. Jamais « serti au plomb ».
21. **Renvoi vers un autre produit** (« forme une paire avec notre vase ») : interdit.
22. **Identifier la pièce sur la photo avant d'écrire** : « Le Cri » de Munch avait été décrit comme une fillette ; photo principale d'une autre pièce sur 5 grands bronzes ; « lampe » classée en Nus artistiques (VG-112).
23. **Poids** : vérifier la cohérence taille et poids (grue de 172 cm à 311,5 kg). Le poids de Baakman fait foi. Jamais « environ ».
24. **Faits historiques** : uniques dans la boutique (doublons repérés : Kändler/Meissen sur 10 fiches Etsy, taureau Osborne, Brancusi). Vérifiés et liés à la pièce.
25. **Règle du nu** : Nus artistiques seulement si un organe est visible ; un enfant n'y va jamais ; les nus artistiques ne sont dans aucune autre collection (ni Nouveautés, ni Grands bronzes, ni nouvelle catégorie).
26. **SEO** : titre de 60 caractères maximum terminé par « | Anté Paris » ; méta de 155 caractères maximum, jamais coupée, avec une des 3 fins validées ; titres raccourcis automatiquement à relire (adjectif laissé en suspens).
27. **Style humain** : débuts de fiche variés, aucune phrase identique sur plus de 20 fiches, pas de formules « IA » (véritable invitation, témoigne, élégance intemporelle…), mots simples compréhensibles par un néophyte.

### Etsy (Shop Uploader)
28. Le fichier reprend **toutes les colonnes du modèle Shop Uploader** (sinon « Column is missing »), action `partial_update`. Prix, quantité, catégorie et attributs sont recopiés d'un export récent, jamais modifiés.
29. Titre de **moins de 15 mots** (mesure finale non comptée), 140 caractères au maximum ; 13 tags de 20 caractères au maximum, sans doublon ; jamais de SKU ; section de boutique toujours renseignée.
30. Jamais « retours offerts » sur Etsy. Rubriques du bas de fiche : L'ŒUVRE, DIMENSIONS, ENTRETIEN, LIVRAISON ET RETOURS.
31. **Ne pas gaspiller de crédits** Shop Uploader (pas de tests inutiles). Nouvelle fiche : Fred la crée à la main, puis on la complète par import.
32. Claude ne modifie jamais Etsy par le navigateur. Un article vendu reste « Épuisé » deux semaines et n'est pas renouvelé.
33. **Export Shop Uploader** : filtrer tous les états (Active, Draft, Inactive, Sold out, Expired) pour avoir tout le catalogue.
33 bis. **Fichier d'import** : en-têtes de l'export complets, mais seules les colonnes à changer remplies (listing_id, action, category, shop_section_id, title, description, tag_1 à 13, shipping_profile_id). who_made, is_supply, is_made_to_order, year_made, is_vintage, when_made, sku, photos et vidéo **vides** (4/12 : un fichier de 16 lignes recopiait l'export, refusé avant import). Une fiche test d'abord, puis le reste. Contrôle : `scripts/check_etsy.py FICHIER --import` à 0 erreur.
33 ter. **Audit complet du catalogue** : `scripts/check_etsy.py export.xlsx` (guide `claude/guide-fiches-etsy-pour-claude.md` : jargon, Finition et Entretien par famille, lignes lampe, formule et tags Vienne, poids, quantité, profil). Un poids « emballé » n'est pas le poids : reprendre celui de la fiche Shopify.
33 quater. **Style bronze de Vienne sur Etsy** : seulement les pièces taguées « style bronze de Vienne » sur Shopify ; titre « Sujet, bronze peint à froid, style bronze de Vienne, …, H. xx cm », tags bronze de vienne, bronze viennois, bronze peint à froid. Un bronze simplement peint (Napoléon, motard, danseuse Art déco) n'en est pas : ligne Finition des grands bronziers ou des bronzes de Vienne, entretien au pinceau.
33 quinquies. **Textes des photos** : on ne peut les changer par import qu'en renvoyant toutes les photos (10 au maximum : une fiche de 13 photos en perdrait 3). On les corrige donc à la main. « Pas d'occasion » ne concerne que Figurines (130), pas Glass Sculptures & Figurines.

### Pinterest
34. **Vrai logo anté.** sur les épingles Carnet et Événement (fichier `assets/logo_ante.png`), **jamais le mot tapé dans une police** (4/12 : 4 épingles refaites). Les épingles Produit n'ont pas de logo.
35. **Tableaux** : un Carnet lié à un événement va dans le tableau de l'événement, un Carnet intemporel dans « Intérieurs & Inspiration », une photo produit dans le tableau de sa catégorie (4/12 : « Bronzes & Sculptures » utilisé à tort).
36. **L'import se fait dans Pinterest** (Créer > Créer des épingles en masse), pas dans Metricool. Les épingles programmées se suppriment dans Pinterest, onglet « Créés ».
37. Images sur GitHub Pages (`anteshopparis-oss/ante-media`, `pin/AAAA-MM/`), poussées avant l'envoi du CSV. Une image corrigée prend un nouveau nom (`-v2`).
38. Liens vers une collection ou la boutique, jamais une fiche produit (Pinterest refuse de modifier le lien d'une épingle publiée). Utiliser `utm_source=pinterest`.
39. Ne pas renommer après coup une épingle publiée avec un mot devenu interdit : prévenir Fred pour qu'il la renomme à la main (ex. « Les bronzes style Vienne »).

### Réseaux sociaux (Instagram, Facebook)
40. Suivre la compétence `ante-reseaux-sociaux` et `areas/reseaux-sociaux.md`. Instagram en 4:5 (1080×1350), Facebook carré (1080×1080) sans vignettage.
41. Images Instagram hébergées sur GitHub Pages, pas sur le CDN Shopify (échecs « media could not be fetched »). Les fichiers sont en JPEG, jamais en WebP.
42. Angle de photo lisible : le post du cheval était illisible. Même pièce jamais à moins de 7 jours d'intervalle. Aucune signature d'artiste visible.

### Visuels imprimés et graphiques
43. Flyer et fichiers d'impression : vérifier le format exact (fonds perdus, marge de sécurité), la conversion en CMJN (FOGRA39) et le texte noir en noir pur, puis demander le gabarit de l'imprimeur.
44. Vignette d'article : texte coupé visible sur le bord (Black Friday). Bannières Carnet : jamais une pièce déjà montrée dans un autre article, fonds cohérents, photo la plus claire au centre.

### Navigateur, comptes et admin
45. Le Chrome de Fred est sur Mac : `cmd`, pas `ctrl`. Ne jamais taper dans une visionneuse (un « a » a mis une facture en favori dans Drive).
46. Claude in Chrome : `tabs_context_mcp` avec `createIfEmpty`, puis fermer les onglets. Fred saisit lui-même ses identifiants et ses mots de passe.
47. Sur une commande pour un tiers (ex. Helloprint pour Baakman) : vérifier que l'**adresse de facturation** est celle d'Anté (au nom d'Anté, en France), et pas l'adresse de livraison.
48. Vérifier les faits donnés à Fred : pays de la commande (Hongrie et non Bulgarie), SIRET du siège (913 513 529 00028, vérifié sur l'annuaire des entreprises), nom exact des outils (Pinterest et non Metricool).

### Organisation et livraison
49. Un seul document de référence par sujet (to-do, SEO) : le compléter au lieu d'en créer un autre.
50. Quand Fred doit agir : une seule étape à la fois, avec le fichier renvoyé à chaque étape.
51. Une affirmation de « terminé » ne vient qu'après vérification réelle (boutique relue, fichier contrôlé).

## 5. Pinterest : modèles validés (1/12/2026)

1. **Produit** : photo produit Shopify brute, sans logo.
2. **Carnet** : label « LE CARNET D'ANTÉ PARIS », titre, sous-titre, une grande photo et deux petites, vrai logo en bas. Seul générateur autorisé : `scripts/pin_carnet.py`.
3. **Événement** : événement en haut à gauche, logo en haut à droite.

Colonnes du fichier d'import : Title, Media URL, Pinterest board, Thumbnail, Description, Link, Publish date (AAAA-MM-JJTHH:MM:SS), Keywords.

## 6. Outils de cette compétence

- `scripts/check_texte.py` : vocabulaire, tournures, SEO, structure Shopify, Shop Uploader et Pinterest, HTML.
- `scripts/check_etsy.py` : audit Etsy complet selon le guide (export ou fichier d'import avec `--import`).
- `scripts/check_visuel.py` : format, vrai logo, qualité JPEG.
- `scripts/pin_carnet.py` : bannières d'article (3000×600) et épingles Carnet (1000×1500) avec le vrai logo.
- `assets/logo_ante.png` : logo officiel. `assets/Assistant-variable.ttf` : police des épingles.
- Une copie à jour se trouve dans le dépôt `anteshopparis-oss/ante-media`, dossier `outils/`.
