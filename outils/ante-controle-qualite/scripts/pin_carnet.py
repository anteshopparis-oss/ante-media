"""Générateur validé des épingles Carnet et des bannières d'article Anté Paris.

Usage (en Python) : from pin_carnet import banner, pin
  PIN_SRC = dossier des photos produits (fichiers carrés de préférence), PIN_OUT = dossier de sortie.
  banner([p1, p2, p3], sortie_jpg)  -> 3000x600, 3 photos
  pin([grande, petite1, petite2], titre, sous_titre, sortie_jpg) -> 1000x1500, VRAI logo en bas
Toujours passer ensuite check_visuel.py pin-carnet sur le résultat.
"""
from PIL import Image, ImageDraw, ImageFont
import os
D = os.path.dirname(os.path.abspath(__file__))
A_DIR = os.path.join(D, '..', 'assets')
F = A_DIR + '/'
SRC = os.environ.get('PIN_SRC', os.getcwd())
OUT = os.environ.get('PIN_OUT', os.getcwd())
BG = (240, 239, 237); INK = (28, 26, 24); GOLD = (168, 132, 72); GREY = (95, 90, 85)

def font(name, size, wght=None):
    f = ImageFont.truetype(F + name, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

def tile(code, side, r=18):
    ph = Image.open(os.path.join(SRC, code)).convert('RGB')
    s = min(ph.size); ph = ph.crop(((ph.width - s)//2, (ph.height - s)//2, (ph.width + s)//2, (ph.height + s)//2))
    ph = ph.resize((side, side), Image.LANCZOS)
    m = Image.new('L', (side, side), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, side, side), r, fill=255)
    return ph, m

def star(d, cx, cy, r, col):
    pts = [(cx, cy-r), (cx+r*.22, cy-r*.22), (cx+r, cy), (cx+r*.22, cy+r*.22), (cx, cy+r), (cx-r*.22, cy+r*.22), (cx-r, cy), (cx-r*.22, cy-r*.22)]
    d.polygon(pts, fill=col)

def banner(codes, out):
    W, H, S, G = 3000, 600, 470, 24
    im = Image.new('RGB', (W, H), BG)
    x = (W - 3*S - 2*G)//2
    for c in codes:
        ph, m = tile(c, S, 22); im.paste(ph, (x, 65), m); x += S + G
    im.save(out, 'JPEG', quality=90, optimize=True, progressive=True)

def pin(codes, title, sub, out):
    W, H = 1000, 1500
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    lab = font('Assistant-variable.ttf', 24, 600); lt = ' '.join("LE CARNET D'ANTÉ PARIS")
    tw = d.textlength(lt, font=lab); d.text((W/2 - tw/2, 74), lt, font=lab, fill=GOLD)
    star(d, W/2 - tw/2 - 26, 88, 10, GOLD); star(d, W/2 + tw/2 + 26, 88, 10, GOLD)
    size = 76
    while True:
        tf = font('Assistant-variable.ttf', size, 300)
        if d.textlength(title, font=tf) <= 880 or size <= 54: break
        size -= 2
    d.text((W/2 - d.textlength(title, font=tf)/2, 118), title, font=tf, fill=INK)
    sf = font('Assistant-variable.ttf', 34, 300)
    d.text((W/2 - d.textlength(sub, font=sf)/2, 214), sub, font=sf, fill=GREY)
    ph, m = tile(codes[0], 600, 14); im.paste(ph, (200, 290), m)
    ph, m = tile(codes[1], 430, 14); im.paste(ph, (62, 906), m)
    ph, m = tile(codes[2], 430, 14); im.paste(ph, (508, 906), m)
    # VRAI logo anté. (règle Pinterest : jamais le mot tapé dans une police)
    from PIL import ImageOps
    L = Image.open(os.path.join(A_DIR, 'logo_ante.png')).convert('L'); A = ImageOps.invert(L); A = A.crop(A.point(lambda v: 255 if v > 40 else 0).getbbox())
    lw = 130; lh = int(A.height * lw / A.width); am = A.resize((lw, lh), Image.LANCZOS)
    im.paste(Image.new('RGB', (lw, lh), INK), (W//2 - lw//2, 1448 - lh), am)
    im.save(out, 'JPEG', quality=95, optimize=True, progressive=True, subsampling=0)
