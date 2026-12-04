---
name: ante-controle-qualite
description: Contrôle qualité obligatoire avant toute livraison ou modification pour Anté Paris (CSV Shopify ou Shop Uploader, fiches, articles du Carnet, épingles Pinterest, visuels réseaux, écritures Shopify). À charger au début de chaque tâche Anté.
---

# Contrôle qualité Anté Paris

Objectif fixé par Fred (4/12/2026) : **aucune erreur** sur l'ensemble des tâches. Fred ne vérifie plus après Claude : il regarde seulement l'aperçu final. Une erreur livrée coûte une reprise, ce qu'il ne veut plus. Toujours répondre en français, concis, sans tiret long.

## 1. Avant de commencer une tâche
1. Lire les règles à jour, pas de mémoire :
   - mémoire du projet : `preferences.md`, `learnings.md`, et le fichier `areas/` du sujet (réseaux sociaux, catégories, compta…) ;
   - documents du projet : `claude/fiche-de-verite-ante-paris.md` et `claude/grille-controle-fiches-ante.md` (avec `project_read`).
2. Si une compétence dédiée existe (ex. `ante-reseaux-sociaux`), la charger aussi.
3. Ne jamais recopier un ancien script ou fichier sans vérifier qu'il respecte les règles du jour. Pour les épingles Carnet et les bannières, utiliser uniquement `scripts/pin_carnet.py` de cette compétence.
4. Vérifier l'état réel (boutique, to-do, fichiers reçus) avant de proposer ou refaire une tâche.

## 2. Contrôle automatique obligatoire avant chaque livraison
Lancer les scripts sur **le fichier final exact** envoyé à Fred (jamais sur une version intermédiaire) :

- Fichiers texte (CSV Shopify, Shop Uploader, Pinterest, HTML d'article) :
  `python3 scripts/check_texte.py FICHIER`
- Visuels :
  `python3 scripts/check_visuel.py pin-carnet|pin-evenement|pin-produit|ig|fb FICHIER(S)`

Règles :
- Résultat « BLOQUANT » = corriger puis relancer. Ne jamais livrer un fichier bloquant.
- Relire chaque avertissement ; le corriger ou expliquer pourquoi il est acceptable.
- Joindre à la réponse une ligne de rapport : « Contrôle automatique : OK (N lignes, 0 erreur) ».
- Si une nouvelle règle apparaît (décision de Fred, erreur repérée), l'ajouter **dans les scripts** (`MOTS_INTERDITS`, `TOURNURES_INTERDITES`, tableaux Pinterest…) en plus de la mémoire, pour qu'elle soit vérifiée à chaque fois.

## 3. Contrôles manuels qui restent obligatoires
Les scripts ne voient pas tout. Avant de livrer, vérifier aussi :
- **Sens et faits** : chaque phrase est vraie et vérifiable (fiche produit, source historique). Pas d'invention.
- **Rendu réel** : ouvrir ou recomposer le visuel et le regarder (logo, texte lisible, détourage, aucune signature d'artiste).
- **Après une écriture Shopify** (import, API) : relire sur la boutique quelques fiches modifiées et le compte total, puis l'annoncer à Fred.
- **Accord de Fred** avant toute action sur la boutique, le thème ou les réductions, en disant exactement ce qui change.
- **Report Etsy** : toute modification du site est notée pour Etsy.

## 4. Pinterest (règles validées le 1/12/2026)
- 3 modèles seulement :
  1. **Produit** : photo produit Shopify brute, **sans logo** ;
  2. **Carnet** : label « LE CARNET D'ANTÉ PARIS », titre, sous-titre, une grande photo et deux petites, **vrai logo anté. en bas** (`pin_carnet.py`) ;
  3. **Événement** : événement en haut à gauche, logo en haut à droite.
- Le logo est toujours le **vrai logo** (`assets/logo_ante.png`), jamais le mot tapé dans une police.
- Tableaux :
  - Carnet lié à un événement (Noël, cadeaux, Black Friday) : tableau de l'événement, par exemple « Idées cadeaux de Noël » ;
  - Carnet intemporel : « Intérieurs & Inspiration » ;
  - photo produit : tableau de sa catégorie.
- L'import se fait **dans Pinterest** (Créer > Créer des épingles en masse), pas dans Metricool. Colonnes : Title, Media URL, Pinterest board, Thumbnail, Description, Link, Publish date (AAAA-MM-JJTHH:MM:SS), Keywords.
- Images hébergées sur GitHub Pages (`anteshopparis-oss/ante-media`, dossier `pin/AAAA-MM/`), poussées avant l'envoi du CSV. Une image corrigée prend un nouveau nom (`-v2`).
- Liens vers une collection ou la boutique (jamais une fiche produit), avec `utm_source=pinterest`.
- Ne jamais montrer de prix ni de signature d'artiste.

## 5. Rappels de contenu fréquents
- Bronzes peints à froid : « … en bronze peint à froid, style bronze de Vienne - H. xx cm ». Jamais « style Vienne », « style viennois », ni « bronze de Vienne » seul pour nos pièces. Les faits historiques restent autorisés.
- « nos équipes », jamais Michel ; mots simples ; pas d'« environ » devant un poids ; aucun prix dans les textes ; liens vers les collections.
- Plus de 30 descriptions à changer = CSV importé par Fred, avec « Écraser les produits existants » coché.
