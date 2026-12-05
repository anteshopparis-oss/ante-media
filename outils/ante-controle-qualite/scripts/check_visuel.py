#!/usr/bin/env python3
"""Contrôle des visuels Anté Paris (épingles Pinterest, posts Instagram et Facebook).

Usage : python3 check_visuel.py TYPE FICHIER [FICHIER ...]
TYPE : pin-carnet | pin-evenement | pin-produit | ig | ig-typo | ig-photo | fb
Vérifie : dimensions, présence du VRAI logo anté. (comparaison avec assets/logo_ante.png),
absence de logo sur les épingles produit, JPEG 4:4:4 qualité haute pour les visuels avec texte.
Code de sortie 1 si une erreur bloquante.
"""
import sys, os
import numpy as np
from PIL import Image, ImageOps

D = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(D, '..', 'assets', 'logo_ante.png')
TAILLES = {'pin-carnet': (1000, 1500), 'pin-evenement': (1000, 1500), 'ig': (1080, 1350), 'ig-typo': (1080, 1350), 'ig-photo': (1080, 1350), 'fb': (1080, 1080)}
# zone où le logo doit se trouver (fractions x0, y0, x1, y1)
ZONES = {'pin-carnet': (0.3, 0.9, 0.7, 1.0), 'pin-evenement': (0.6, 0.0, 1.0, 0.15), 'ig': (0.6, 0.0, 1.0, 0.10), 'ig-typo': (0.6, 0.88, 1.0, 1.0)}
# 05/12/2026 : zone ig ramenée à 10 % de hauteur (le grand mot entrait dans la zone et faussait le score) ;
# ig-typo = visuel typographique du dimanche, logo en bas à droite ; ig-photo = photo de carrousel, sans logo

def gabarit():
    a = ImageOps.invert(Image.open(LOGO).convert('L'))
    return a.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox())

def score_logo(im, zone):
    """Meilleure corrélation entre la zone et le vrai logo, sur plusieurs tailles."""
    W, H = im.size
    z = im.convert('L').crop((int(zone[0]*W), int(zone[1]*H), int(zone[2]*W), int(zone[3]*H)))
    za = np.asarray(z, float); fond = np.median(za)
    enc = np.abs(za - fond) > 50
    if enc.sum() < 30:
        return 0.0, None
    ys, xs = np.nonzero(enc)
    bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    enc_c = enc[bb[1]:bb[3], bb[0]:bb[2]].astype(float)
    g = gabarit()
    gm = np.asarray(g.resize((enc_c.shape[1], enc_c.shape[0]), Image.LANCZOS), float) > 100
    a, b = enc_c.ravel() - enc_c.mean(), gm.ravel().astype(float) - gm.mean()
    den = np.sqrt((a*a).sum() * (b*b).sum())
    return (float((a*b).sum() / den) if den else 0.0), bb

def main(kind, paths):
    bloque = False
    for p in paths:
        e, w = [], []
        im = Image.open(p)
        if kind in TAILLES and im.size != TAILLES[kind]:
            e.append(f'taille {im.size}, attendu {TAILLES[kind]}')
        if kind in ZONES:
            s, bb = score_logo(im.convert('RGB'), ZONES[kind])
            if s < 0.80:
                e.append(f'vrai logo anté. non reconnu dans sa zone (score {s:.2f}) : jamais le mot tapé dans une police')
        if kind == 'pin-produit':
            s, _ = score_logo(im.convert('RGB'), (0.0, 0.0, 1.0, 1.0))
            if s > 0.8:
                e.append('une épingle produit ne porte pas de logo')
        if p.lower().endswith(('.jpg', '.jpeg')) and kind != 'pin-produit':
            q = getattr(im, 'quantization', None)
            if q and sum(q[0]) / len(q[0]) > 8:
                w.append('compression JPEG forte : exporter en qualité 92 à 95')
            if getattr(im, 'layer', None) and len({l[1:3] for l in im.layer}) > 1:
                e.append('JPEG sous-échantillonné : exporter avec subsampling=0 (4:4:4) pour un texte net')
        print(f'=== {os.path.basename(p)} ({kind}) ===')
        for x in w: print('  ⚠ ', x)
        for x in e: print('  ✗ ', x)
        print('  RÉSULTAT :', 'BLOQUANT' if e else 'OK')
        bloque |= bool(e)
    sys.exit(1 if bloque else 0)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
