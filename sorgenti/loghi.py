"""Marks of the maker and of the operators, as vector drawings. Every function returns an RGBA picture cut to its content."""
import json, os
from math import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
WF = 'C:/Windows/Fonts/'; LG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loghi.json')))
def rs(im, w, h): return im.convert('RGBa').resize((max(1, int(round(w))), max(1, int(round(h)))), Image.LANCZOS).convert('RGBA')
def cut(im, pad=2): b = im.getchannel('A').getbbox(); return im.crop((max(0, b[0] - pad), max(0, b[1] - pad), min(im.width, b[2] + pad), min(im.height, b[3] + pad)))
def flat(m, c, a=255): im = Image.new('RGBA', m.size, tuple(c) + (0,)); im.putalpha(m if a == 255 else m.point(lambda v: v * a // 255)); return im
def outline(P, h, pad=0, sx=1.0):
    """even-odd fill of outlines given in units of their height"""
    w = int(max(x for p in P for x, y in p) * h * sx) + 2 * pad + 2; m = Image.new('1', (w * 2, (h + 2 * pad) * 2))
    for p in P: t = Image.new('1', m.size); ImageDraw.Draw(t).polygon([((x * h * sx + pad) * 2, (y * h + pad) * 2) for x, y in p], fill=1); m = ImageChops.logical_xor(m, t)
    return m.convert('L').resize((w, h + 2 * pad), Image.BOX)
def text(t, f, px, c=(255, 255, 255), stretch=1.0, shear=0.0, stroke=0, sc=None, var=None, track=0):
    ft = ImageFont.truetype(WF + f, int(px))
    if var: ft.set_variation_by_axes(var)
    w = int(sum(ft.getlength(ch) + track for ch in t)) if track else int(ft.getlength(t)); H = int(px * 1.7); g = int(px * .45) + stroke; im = Image.new('RGBA', (w + 2 * g, H), tuple(sc or c) + (0,)); d = ImageDraw.Draw(im)
    def put(**k):
        if not track: d.text((g, H * .68), t, font=ft, anchor='ls', **k); return
        x = g
        for ch in t: d.text((x, H * .68), ch, font=ft, anchor='ls', **k); x += ft.getlength(ch) + track
    if stroke: put(fill=tuple(sc), stroke_width=stroke, stroke_fill=tuple(sc))
    put(fill=tuple(c))
    if shear: im = im.convert('RGBa').transform(im.size, Image.AFFINE, (1, shear, -shear * H * .5, 0, 1, 0), Image.BICUBIC).convert('RGBA')
    if stretch != 1: im = rs(im, im.width * stretch, H)
    return cut(im)
def row(*a, gap=0, valign=.5):
    h = max(x.height for x in a); im = Image.new('RGBA', (sum(x.width for x in a) + gap * (len(a) - 1), h)); x = 0
    for q in a: im.alpha_composite(q, (x, int((h - q.height) * valign))); x += q.width + gap
    return im
def stack(*a, gap=0, align=.5):
    w = max(x.width for x in a); im = Image.new('RGBA', (w, sum(x.height for x in a) + gap * (len(a) - 1))); y = 0
    for q in a: im.alpha_composite(q, (int((w - q.width) * align), y)); y += q.height + gap
    return im
def shadow(im, dx, dy, c=(10, 10, 12), blur=0, a=255):
    p = max(abs(dx), abs(dy)) + blur * 3 + 2; o = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), tuple(c) + (0,)); m = Image.new('L', o.size); m.paste(im.getchannel('A'), (p + dx, p + dy)); m = m.filter(ImageFilter.GaussianBlur(blur)) if blur else m
    o = flat(m, c, a); o.alpha_composite(im, (p, p)); return o
# ---------------------------------------------------------------- maker
def wave(m, h, dark=None):
    """chromed plastic letters: bevelled edges, sky above and ground below, short shadow on the panel"""
    p = int(h * .16); M = Image.new('L', (m.width + 2 * p, m.height + 2 * p)); M.paste(m, (p, p)); a = np.asarray(M, float) / 255; r = h * .045
    hgt = np.asarray(M.filter(ImageFilter.GaussianBlur(r)), float) / 255; gy, gx = np.gradient(hgt); L = -(gy * .85 + gx * .5) * r * 2.2; y = np.linspace(-p / h, 1 + p / h, M.height)[:, None]
    c = np.interp(y, [0, .12, .46, .54, .80, 1], [236, 214, 188, 150, 172, 205]) * np.ones_like(a); c = np.clip(c + L * 150, 48, 255)[..., None] * [.985, 1.0, 1.02]
    if dark is not None: D = np.asarray(Image.fromarray(np.pad(np.asarray(dark), p)), float)[:a.shape[0], :a.shape[1], None] / 255; c = c * (1 - D) + (c * .55 + 10) * D
    rim = np.clip((hgt - .5) * 5, 0, 1)[..., None]; c = c * (.45 + .55 * rim); im = Image.fromarray(np.uint8(np.clip(c, 0, 255))).convert('RGBA'); im.putalpha(M)
    return cut(shadow(im, int(h * .045), int(h * .06), (14, 16, 20), int(h * .02) or 1, 165))
def iveco(h=300): return wave(outline(LG['IVECO'], h), h)
def iveco_flat(h=300, c=(255, 255, 255)): return flat(outline(LG['IVECO'], h), c)
def myway_mask(h):
    V = [p for p in LG['IVECO'] if .45 < min(x for x, _ in p) < .75][0]; x0 = min(x for x, _ in V); M_ = [(0, 0), (.36, 0), (.54, .52), (.72, 0), (1.08, 0), (1.08, 1), (.77, 1), (.77, .44), (.63, .84), (.45, .84), (.31, .44), (.31, 1), (0, 1)]
    q = int(h * .05); m = Image.new('L', (int(1.08 * h) + 2 * q, h + 2 * q)); ImageDraw.Draw(m).polygon([(x * h + q, y * h + q) for x, y in M_], fill=255); m = m.filter(ImageFilter.GaussianBlur(h * .035)).point(lambda v: min(255, max(0, (v - 108) * 12))).crop((q, q, q + int(1.08 * h), q + h))
    v = outline([[((x - x0) * .84, y) for x, y in V]], h); w = Image.new('L', (int(v.width * 1.72), h)); w.paste(v, (0, 0)); t = Image.new('L', w.size); t.paste(v, (int(v.width * .72), 0)); w = ImageChops.lighter(w, t)
    L = [m, outline(LG['y'], h), w, outline(LG['a'], h), outline(LG['y'], h)]
    L = [x.crop((x.getbbox()[0], 0, x.getbbox()[2], h)) for x in L]; G = [int(h * g) for g in (.035, .0, .045, .0, 0)]; o = Image.new('L', (sum(x.width for x in L) + sum(G), h)); x = 0
    for g, l in zip(G, L): o.paste(l, (x, 0), l); x += l.width + g
    return o
def myway(h=200): return wave(myway_mask(h), h)
def delfino(h=400): m = outline(LG['delfino'], h); k = outline(LG['pancia'], h); d = Image.new('L', m.size); d.paste(k, (0, 0)); y = max(x for p in LG['delfino'] for x, _ in p); return wave(m, h, d)
# ---------------------------------------------------------------- operators
def arst(h=240, c=(250, 250, 250), sub=None, ink=None):
    """four signs joined by a line; the letters are cut out, so the colour of the body shows through"""
    k = 4; D = h * k; st = D * 1.49; w = int(3 * st + D); m = Image.new('L', (w, D)); d = ImageDraw.Draw(m); d.rectangle([D * .5, D * .44, w - D * .5, D * .56], fill=255)
    for i in (0, 1, 3): d.ellipse([i * st, 0, i * st + D, D], fill=255)
    x = 2 * st; d.polygon([(x - D * .03, D * .04), (x + D * .10, D * .075), (x + D * .99, D * .06), (x + D * .99, D * .97), (x + D * .03, D * .97), (x + D * .03, D * .20)], fill=255)
    f = ImageFont.truetype(WF + 'segoeuib.ttf', int(D * .80))
    for i, ch in enumerate('arst'): b = f.getbbox(ch, anchor='ls'); d.text((i * st + D * .5 - (b[0] + b[2]) / 2, D * .5 - (b[1] + b[3]) / 2), ch, font=f, anchor='ls', fill=0)
    o = flat(m.resize((w // k, h), Image.LANCZOS), c)
    return o if sub is None else stack(o, text(sub, 'GILB____.TTF', h * .34, c), gap=int(h * 1.06))
def gtt(h=240, c=(252, 252, 252)):
    t = text('GTT', 'ariblk.ttf', h * 1.35, c, 1.12, 0, track=-h * .07); t = rs(t, t.width * h / t.height, h); p = int(h * .62); im = Image.new('RGBA', (t.width + p + h, h), tuple(c) + (0,)); a = Image.new('L', im.size); a.paste(t.getchannel('A'), (p, 0)); d = ImageDraw.Draw(a)
    for y0, y1, x0 in ((.50, .56, .02), (.64, .70, .22)): d.polygon([(h * x0, h * (y0 + .03)), (p + h * .52, h * y0), (p + h * .52, h * y1), (h * x0, h * (y0 + .045))], fill=255)
    d.polygon([(p - h * .2, h * .585), (p + h * .50, h * .575), (p + h * .50, h * .625), (p - h * .2, h * .615)], fill=0); im.putalpha(a)
    return cut(im.convert('RGBa').transform(im.size, Image.AFFINE, (1, .22, -.22 * h * .5 - h * .2, 0, 1, 0), Image.BICUBIC).convert('RGBA'))
def sab(h=240, side=False):
    s = text('S.A.B.', 'ariblk.ttf', h * 1.35, (252, 252, 252), 1.32 if not side else 1.05, .06, track=-h * .03); s = rs(s, s.width * h / s.height, h); s = shadow(s, int(h * .05), int(h * .05), (12, 14, 18))
    if not side: return s
    b = text('BERGAMO', 'ARIALNB.TTF', h * 1.05, (252, 252, 252), .92, .16, int(h * .012) + 1, (252, 252, 252)); b = rs(b, b.width * h * .74 / b.height, h * .74); return row(s, shadow(b, int(h * .035), int(h * .035), (12, 14, 18)), gap=int(h * .10), valign=1)
def curve(d, pts, ws, c):
    P = np.array(pts, float); q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); n = 160; W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(ws)), ws)
    for i, u in enumerate(np.linspace(0, len(P) - 1 - 1e-9, n)): k = int(u); t = u - k; a, b, e, f = q[k:k + 4]; x, y = .5 * (2 * b + (e - a) * t + (2 * a - 5 * b + 4 * e - f) * t * t + (3 * b - a - 3 * e + f) * t ** 3); r = W[i] / 2; d.ellipse([x - r, y - r, x + r, y + r], fill=c)
def fer_marchio(h=300):
    S = h * 3; im = Image.new('RGBA', (int(S * 1.9), int(S * 1.15)), (20, 110, 74, 0)); d = ImageDraw.Draw(im); G, L, R = (22, 112, 76, 255), (112, 186, 60, 255), (206, 44, 52, 255); q = lambda *p: [(x * S + S * .1, y * S + S * .08) for x, y in p]; w = lambda *v: [x * S for x in v]
    curve(d, q((.22, 1.0), (.27, .62), (.44, .28), (.72, .03)), w(.15, .13, .09, .02), G); curve(d, q((.62, .98), (.60, .62), (.74, .26), (1.02, .07), (1.22, .20), (1.10, .40), (.86, .46)), w(.15, .13, .09, .08, .10, .09, .03), G)
    curve(d, q((.60, .38), (.92, .40), (1.22, .62), (1.56, .97)), w(.03, .10, .13, .10), L); curve(d, q((.0, .58), (.24, .42), (.50, .38), (.80, .52)), w(.015, .13, .16, .03), R); return cut(rs(im, im.width / 3, im.height / 3))
FG = (70, 128, 116)
def fer(h=300): m = fer_marchio(h); t = text('Ferrovie Emilia Romagna', 'TCCM____.TTF', h * .34, (34, 108, 78)); return stack(m, t, gap=int(h * .05))
def fer_scritta(h=300): return text('Ferrovie Emilia Romagna', 'trebucit.ttf', h, FG, .86, 0, 1 + h // 90, FG)
def hook(d, x, y, s, c): curve(d, [(x, y), (x + .16 * s, y + .05 * s), (x + .30 * s, y + .42 * s), (x + .44 * s, y + .60 * s), (x + .56 * s, y + .40 * s)], [.20 * s, .24 * s, .26 * s, .22 * s, .10 * s], c)
def adriabus(h=200, c=(34, 58, 140)):
    S = h * 3; im = Image.new('RGBA', (int(S * 1.5), int(S * 1.1)), (34, 58, 140, 0)); d = ImageDraw.Draw(im); hook(d, S * .16, S * .22, S * .95, (34, 58, 140, 255)); hook(d, S * .72, S * .22, S * .95, (238, 120, 40, 255)); m = cut(rs(im, im.width / 3, im.height / 3))
    return row(m, row(text('adria', 'trebuc.ttf', h * .72, c), text('bus', 'trebucbd.ttf', h * .72, c), gap=int(h * .01), valign=1), gap=int(h * .02))
def ami(h=200, c=(252, 252, 252)):
    t = text('ami', 'GOTHICB.TTF', h, c); im = Image.new('RGBA', (int(t.width * 1.12), int(t.height * 1.5)), tuple(c) + (0,)); im.paste(t, (0, 0)); curve(ImageDraw.Draw(im), [(t.width * .74, t.height * 1.30), (t.width * .9, t.height * 1.16), (t.width * 1.06, t.height * 1.14)], [h * .02, h * .10, h * .05], tuple(c) + (255,)); return cut(im)
def atv(h=240, c=(38, 60, 140)):
    k = 3; S = h * k; im = Image.new('RGBA', (int(S * 1.5), int(S * 1.06)), tuple(c) + (0,)); d = ImageDraw.Draw(im); l = tuple(int(v + (200 - v) * .45) for v in c) if sum(c) < 600 else c
    d.ellipse([S * .02, S * .02, S * .82, S * .92], outline=l + (255,), width=int(S * .045)); d.ellipse([S * .34, S * .10, S * 1.10, S * 1.0], outline=tuple(c) + (255,), width=int(S * .045)); m = cut(rs(im, im.width / k, im.height / k)); t = text('atv', 'trebucbi.ttf', h * .80, c)
    o = Image.new('RGBA', (m.width + t.width, h + int(h * .1)), tuple(c) + (0,)); a = np.asarray(m).copy(); a[int(h * .40):int(h * .86), int(h * .52):, 3] = 0; o.alpha_composite(Image.fromarray(a), (0, 0)); o.alpha_composite(t, (int(h * .56), int(h * .86) - t.height)); return cut(o)
def arriva(h=220, c=(252, 252, 252), icon=True):
    t = text('arriva', 'GOTHIC.TTF', h * .86, c, 1.0, 0, max(1, int(h * .012)), c, track=h * .02)
    if not icon: return t
    k = 3; S = h * k; im = Image.new('RGBA', (int(S * 1.2), int(S * 1.25)), tuple(c) + (0,)); d = ImageDraw.Draw(im); C = tuple(c) + (255,); w = [S * .075] * 3
    loop = lambda cx, cy, a, l, b: curve(d, [(cx + l * t * cos(a) - b * sin(pi * t) * sin(a) * s, cy + l * t * sin(a) + b * sin(pi * t) * cos(a) * s) for s, T in ((1, np.linspace(0, 1, 7)), (-1, np.linspace(1, 0, 7))) for t in T], w, C)
    for a, l in ((-pi / 2, .50), (pi * .36, .62), (pi * .64, .62), (pi * .04, .30), (pi * .96, .30)): loop(S * .58, S * .60, a, l * S, .075 * S)
    return row(cut(rs(im, im.width / k, im.height / k)), t, gap=int(h * .06))
def frat(h=200):
    y, b = (246, 226, 70), (36, 52, 120); t = text('FRATARCANGELI', 'ARIALNB.TTF', h * .62, b, .86, .24, int(h * .035), y, track=h * .012); k = 3; S = h * k; im = Image.new('RGBA', (S, S), y + (0,)); d = ImageDraw.Draw(im)
    for i in range(5):
        a = -pi / 2 + 2 * pi * i / 5 + .16; n = (-sin(a), cos(a))
        for j in (-1, 0, 1): d.line([(S * .5 + cos(a) * S * r + n[0] * j * S * .062, S * .5 + sin(a) * S * r + n[1] * j * S * .062) for r in (.04, .46 - .07 * abs(j))], fill=y + (255,), width=int(S * .034))
    s = rs(im, h, h); g = (206, 210, 214); u = text('TURISMO', 'arialbi.ttf', h * .20, b); w = text('COCCO', 'arialbi.ttf', h * .20, b); col = Image.new('RGBA', (t.width, h), b + (0,))
    for q, yy in ((u, .0), (w, .78)): bx = Image.new('RGBA', (q.width + int(h * .12), int(h * .22)), g + (150,)); bx.alpha_composite(q, (int(h * .06), (bx.height - q.height) // 2)); col.alpha_composite(bx, (int(t.width * .38), int(h * yy)))
    col.alpha_composite(t, (0, int(h * .25))); return row(s, col, gap=-int(h * .06) if 0 else 0)
def air(h=200):
    g = (206, 178, 92); t = text('AIR', 'ariblk.ttf', h, g, 1.25, .25); a = np.asarray(t).copy(); n = t.height
    for k in range(5): a[int(n * (.16 + k * .17)):int(n * (.21 + k * .17)), :, 3] = 0
    return shadow(Image.fromarray(a), 1, 1, (60, 60, 50))
def campania(h=160):
    t = text('REGIONE CAMPANIA', 'ARIALNB.TTF', h * .62, (250, 250, 250)); im = Image.new('RGBA', (t.width + int(h * .3), h), (40, 44, 50, 255)); im.alpha_composite(t, (int(h * .15), (h - t.height) // 2)); k = 2 * h; e = Image.new('RGBA', (k * 2, k * 2), (40, 44, 50, 0)); d = ImageDraw.Draw(e); d.ellipse([4, 4, 2 * k - 4, 2 * k - 4], fill=(40, 44, 50, 255)); d.ellipse([k * .3, k * .3, k * 1.7, k * 1.7], fill=(246, 246, 246, 255)); d.polygon([(k * .5, k * .62), (k * .72, k * .5), (k * 1.5, k * 1.38), (k * 1.28, k * 1.5)], fill=(196, 40, 44, 255)); return row(im, rs(e, int(h * 1.35), int(h * 1.35)), gap=-int(h * .1) if 0 else 0)
# ---------------------------------------------------------------- stickers
def disabili(h=200, fondo=(24, 84, 170), c=(250, 250, 250)):
    k = 4; S = h * k; im = Image.new('RGBA', (S, S), c + (255,)); d = ImageDraw.Draw(im); d.rectangle([S * .05, S * .05, S * .95, S * .95], fill=fondo + (255,)); w = int(S * .075); C = c + (255,)
    d.ellipse([S * .40, S * .12, S * .54, S * .26], fill=C); d.line([(S * .47, S * .28), (S * .49, S * .55), (S * .70, S * .55), (S * .78, S * .80), (S * .86, S * .77)], fill=C, width=w, joint='curve'); d.line([(S * .48, S * .40), (S * .66, S * .40)], fill=C, width=int(w * .8)); d.arc([S * .22, S * .42, S * .66, S * .88], 35, 250, fill=C, width=int(w * .9)); return rs(im, h, h)
def pulsante(h=200):
    k = 3; S = h * k; im = Image.new('RGBA', (S, S), (20, 20, 22, 0)); d = ImageDraw.Draw(im); e = lambda r, c: d.ellipse([S * (.5 - r), S * (.5 - r), S * (.5 + r), S * (.5 + r)], fill=c + (255,))
    e(.5, (30, 28, 22)); e(.47, (236, 190, 40)); e(.33, (60, 44, 20)); e(.30, (196, 60, 44)); e(.16, (226, 150, 130)); d.rectangle([S * .46, S * .22, S * .54, S * .78], fill=(150, 40, 34, 255)); return shadow(rs(im, h, h), int(h * .06), int(h * .08), (12, 12, 14), 2, 170)
def limite(n, h=200):
    """speed disc on the tail (80 on ordinary roads, 100 on motorways)"""
    k = 4; S = h * k; im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im); e = lambda r, c: d.ellipse([S * (.5 - r), S * (.5 - r), S * (.5 + r), S * (.5 + r)], fill=c + (255,)); e(.5, (244, 244, 242)); e(.485, (198, 30, 34)); e(.385, (244, 244, 242))
    t = text(str(n), 'arialbd.ttf', int(S * .40), (18, 18, 20), .86 if n < 100 else .70); im.alpha_composite(t, ((S - t.width) // 2, (S - t.height) // 2)); return rs(im, h, h)
def targhetta(t, h=120, c=(20, 22, 26), bg=(250, 250, 248), f='arial.ttf'): x = text(t, f, h * .66, c); im = Image.new('RGBA', (x.width + int(h * .5), h), bg + (255,)); im.alpha_composite(x, (int(h * .25), (h - x.height) // 2)); return im
def tp(h=160): im = Image.new('RGBA', (int(h * 2.5), h), (246, 208, 44, 255)); d = ImageDraw.Draw(im); C = (24, 24, 26, 255); d.polygon([(h * .12, h * .18), (h * .86, h * .18), (h * .80, h * .36), (h * .56, h * .36), (h * .44, h * .84), (h * .26, h * .84), (h * .38, h * .36), (h * .07, h * .36)], fill=C); im.alpha_composite(text('trasporto pubblico', 'arial.ttf', h * .14, (24, 24, 26)), (int(h * 1.02), int(h * .62))); return im
def targa(posto, prov, anno, sx=1800):
    """white-edged blue bands of the Italian plate; posto 'PF' 360 mm, 'PB' 520 mm; the middle stays empty"""
    mm = sx / 1000; W = int((360 if posto == 'PF' else 520) * mm); H = int(110 * mm); im = Image.new('RGBA', (W, H), (236, 238, 236, 0)); d = ImageDraw.Draw(im); B = (20, 92, 190, 255); b = 45 * mm; Y = (248, 206, 50, 255); Q = (250, 250, 250, 255)
    d.rounded_rectangle([3 * mm, 3 * mm, b + 8 * mm, H - 3 * mm], 5 * mm, fill=B); d.rounded_rectangle([W - b - 8 * mm, 3 * mm, W - 3 * mm, H - 3 * mm], 5 * mm, fill=B); a = np.asarray(im).copy(); a[:, int(b):int(W - b), 3] = 0; im = Image.fromarray(a); d = ImageDraw.Draw(im); cx, cy = 24 * mm, 33 * mm
    for k in range(12): t = 2 * pi * k / 12; x, y = cx + 14.5 * mm * sin(t), cy - 14.5 * mm * cos(t); d.polygon([(x + (2.7 if j % 2 == 0 else 1.1) * mm * sin(j * pi / 5), y - (2.7 if j % 2 == 0 else 1.1) * mm * cos(j * pi / 5)) for j in range(10)], fill=Y)
    d.rectangle([cx - 4 * mm, 62 * mm, cx + 4 * mm, 94 * mm], fill=Q); cx = W - 24 * mm; d.ellipse([cx - 15 * mm, cy - 15 * mm, cx + 15 * mm, cy + 15 * mm], outline=Y, width=int(2.2 * mm))
    for t, y, h, c in ((anno, 33, 15, (248, 206, 50)), (prov, 78, 27, (250, 250, 250))): q = text(t, 'bahnschrift.ttf', h * 1.4 * mm, c, var=[700, 80]); q = rs(q, min(q.width * h * mm / q.height, 34 * mm), h * mm); im.alpha_composite(q, (int(cx - q.width / 2), int(y * mm - q.height / 2)))
    d = ImageDraw.Draw(im)
    for x in (13, W / mm - 13):
        for y in (9, 101): d.ellipse([(x - 3) * mm, (y - 3) * mm, (x + 3) * mm, (y + 3) * mm], fill=(26, 28, 32, 255))
    return im
if __name__ == '__main__':
    A = [iveco(200), myway(160), delfino(260), arst(130, sub='trasporto pubblico'), gtt(180), sab(160), sab(140, True), fer(220), adriabus(150), ami(130), adriabus(120, (250, 250, 250)), atv(180), arriva(170), frat(170), air(120), campania(80), disabili(140), pulsante(140), targhetta('SALITA', 80), tp(120), targa('PF', 'CA', '01', 1200), targa('PB', 'BG', '00', 1200), fer_scritta(110)]
    s = Image.new('RGB', (1900, 2200), (62, 132, 204)); x = y = 10; hh = 0
    for a in A:
        if x + a.width > 1890: x = 10; y += hh + 14; hh = 0
        s.paste(a, (x, y), a); x += a.width + 24; hh = max(hh, a.height)
    s.crop((0, 0, 1900, y + hh + 10)).save('../shots/loghi.png')
