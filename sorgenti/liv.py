"""Liveries of the MyWay: for each one the paint of the body (4096 x 4096, 330 px/m) and the picture of the marks (4096 x 2048, about 900 px/m).
usage: liv.py <bus folder> [names...]"""
import sys
ARG = sys.argv[:]; sys.argv = [ARG[0], ARG[1], ARG[1] + '/Fonts']
from com import *
import loghi as G
TS, K = 4096, 2; PX = I['PX'] * K
BAND = (.14, 2.20)                                     # the ARST panel takes exactly one bay: from joint to joint
# azienda: paint functions get the canvas Ch of a side ('R' 'L' 'F' 'B'); z in metres above ground
mix = lambda a, b, t: tuple(int(x + (y - x) * t) for x, y in zip(a, b))
def sporco():
    """road grime of a bus in service (videos of 83000 and 81499): tail lid and bumper, sides behind the wheels, speckled, with faint runs"""
    P_ = I['PX']; g = np.zeros((TS, TS)); r = np.random.default_rng(41); cl = lambda v: np.clip(v, 0, 1)
    def nub(h, w, n, m): return np.asarray(Image.fromarray(np.uint8(r.uniform(0, 255, (n, m)))).resize((w, h), Image.BICUBIC), float) / 255
    z = (3.2 - np.arange(1056) / P_)[:, None]
    for k, y0 in (('R', 4), ('L', 1064)):
        y = (np.arange(TS) - 8) / P_ - 6.1; y = (y if k == 'R' else -y)[None, :]; q = np.zeros((1056, TS))
        for ax, fo, al_, ln in ((I['AX1'], .66, 1.10, 3.0), (I['AX0'], .42, .85, 1.5)):                      # spray thrown back by the wheel
            d_ = ax - .35 - y; q = np.maximum(q, fo * cl(d_ / .25) * cl(1.15 - np.maximum(d_, 0) / ln) * cl((al_ + .10 * np.maximum(d_, 0) - z) / .75) ** 1.3)
        q = np.maximum(q, .16 * cl((-4.2 - y) / 1.8) * cl((2.0 - z) / 1.2)); g[y0:y0 + 1056] = q * (.55 + .75 * nub(1056, TS, 12, 46)) * (.82 + .36 * nub(1056, TS, 6, 700))
    x0, x1 = 900, 900 + int(2.56 * P_) + 16; w = x1 - x0; x = ((np.arange(w) - 0) / P_ - 1.28)[None, :]; q = .46 * cl((1.80 - z) / .75) ** .8 * (1 - .25 * np.abs(x)); q = np.maximum(q, .10 * cl((2.9 - z) / .9)); q[:] *= (.60 + .62 * nub(1056, w, 16, 14)) * (.80 + .40 * nub(1056, w, 5, 190)); g[2128:2128 + 1056, x0:x1] = q
    s = nub(TS, TS, TS // 3, TS // 3); return g * (.80 + .55 * cl((s - .60) / .25))                                                                     # speckles
SPORCO = sporco()
def paint(name, body, roof=None, bump=None, side=None, front=None, rear=None, top=None, porte=True, pannello=(44, 47, 53), **_):
    roof = roof or body; bump = bump or body
    im = Image.new('RGB', (TS * K, TS * K), body); al = Image.new('L', im.size, 42); d = ImageDraw.Draw(im); da = ImageDraw.Draw(al); blk = (16, 17, 19); seam = mix(body, (0, 0, 0), .60 if sum(body) < 560 else .68)
    class Ch:
        def __init__(s, kind): s.k = kind
        def p(s, a, z):
            z = z - I['Z0']
            if s.k == 'R': return ((a + 6.1) * PX + 8 * K, (3.2 - z) * PX + 4 * K)
            if s.k == 'L': return ((6.1 - a) * PX + 8 * K, (3.2 - z) * PX + 1064 * K)
            if s.k == 'F': return ((1.28 - a) * PX + 8 * K, (3.2 - z) * PX + 2128 * K)
            if s.k == 'B': return ((a + 1.28) * PX + 900 * K, (3.2 - z) * PX + 2128 * K)
        def rect(s, a0, a1, z0, z1, c, alpha=None, r=0):
            (x0, y0), (x1, y1) = s.p(a0, z1), s.p(a1, z0); q = [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)]
            d.rounded_rectangle(q, r * PX, fill=c)
            if alpha is not None: da.rounded_rectangle(q, r * PX, fill=alpha)
        def poly(s, pts, c, alpha=None):
            q = [s.p(*p) for p in pts]; d.polygon(q, fill=c)
            if alpha is not None: da.polygon(q, fill=alpha)
        def line(s, a0, z0, a1, z1, c=None, w=.008): d.line([s.p(a0, z0), s.p(a1, z1)], fill=c or seam, width=max(1, int(w * PX)))
        def box(s, a0, a1, z0, z1, c=None, w=.008):
            for q in ((a0, z0, a1, z0), (a1, z0, a1, z1), (a1, z1, a0, z1), (a0, z1, a0, z0)): s.line(*q, c, w)
        def outline(s, a0, a1, z0, z1, c, w, r): (x0, y0), (x1, y1) = s.p(a0, z1), s.p(a1, z0); d.rounded_rectangle([x0, y0, x1, y1], r * PX, outline=c, width=max(1, int(w * PX)))
        def text(s, a, z, t, f, size, c, anchor='mm', stretch=1.0):
            ft = F(f, size * PX); w = int(ft.getlength(t)) + 8; h = int(size * PX * 1.5); m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((4, h // 2), t, fill=255, font=ft, anchor='lm'); m = m.resize((int(w * stretch), h), Image.LANCZOS)
            x, y = s.p(a, z); x -= {'m': m.width / 2, 'l': 0, 'r': m.width}[anchor[0]]; im.paste(c, (int(x), int(y - h / 2)), m)
    OO = [(x, y, z + I['Z0']) for x, y, z in I['BOCCA']]                                          # outline of the windscreen surround (right half, bottom to top)
    PAN = (40, 43, 48); dark = mix(body, (0, 0, 0), .42); lt = mix(body, (255, 255, 255), .22); bd, bl = mix(bump, (0, 0, 0), .45), mix(bump, (255, 255, 255), .25)
    def corner(c, a0, a1):
        """lines of the front that run round the corner: lamp recess, top edge and step of the bumper"""
        c.rect(a0, a1, .546, .762, dark, None, .0); c.rect(a0, a1, .546, .556, bl); c.rect(a0, a1, .5560, .5665, (14, 14, 16), 12)
        c.rect(a0, a1, .4655, .4745, bd); c.rect(a0, a1, .4575, .4655, bl)
    for k in 'RL':
        c = Ch(k); side and side(c, k)
        c.rect(5.66, 6.1, .2, .562, bump)
        c.rect(-6.1 if k == 'R' else -5.02, 5.62, .8816, .90485, (34, 35, 38), 16)                                      # rub strip / flap gutter
        # continuous dark glazing with the body-coloured wedge at the tail
        c.poly([(-4.44, 1.505), (5.575, 1.505), (5.575, 2.752), (-5.76, 2.752), (-5.76, 2.03), (-5.0, 2.03)], blk, 105)
        for q in ((-5.76, 2.03, -5.0, 2.03), (-5.0, 2.03, -4.44, 1.505)): c.line(*q, seam, .010)
        c.rect(-6.1, 5.60, 2.752, 2.766, seam)                                                  # gutter
        if k == 'L':
            c.poly([(4.30, 1.507), (4.72, 1.30), (5.61, 1.30), (5.61, 2.50), (5.55, 2.50), (5.55, 1.60), (4.30, 1.60)], blk, 105)
            for q in ((4.24, .34, 4.24, 1.507), (5.575, .30, 5.575, 2.75), (4.24, .878, 5.575, .878), (4.24, 1.17, 5.575, 1.17)): c.line(*q, seam, .009)
            c.rect(4.86, 4.96, 1.02, 1.08, (24, 24, 26), 20, .01)
        W = I['WINR'] if k == 'R' else I['WINL']
        for y0, y1 in W + [I['WTAIL']]:
            for y in (y0 - .03, y1 + .03): c.line(y, 1.51 if y > -4.4 else 2.03, y, 2.75, (36, 38, 41), .010)
        for y in (-5.02, -3.30, -1.75, .14, 2.20, 4.24) if k == 'L' else (-5.02, -3.51, -.25, .14, 2.20, 4.66): c.line(y, .89, y, 1.505)      # panel joints
        for y0, y1 in (((-1.98, -.10), (-.08, 1.30), (1.32, 2.88)) if k == 'L' else ((-.28, .40), (.42, 1.95), (1.97, 2.88))):
            c.box(y0, y1, .30, .878); m = (y0 + y1) / 2; c.rect(m - .065, m + .065, .365, .43, (26, 26, 28), 20, .012); c.rect(m - .045, m + .045, .385, .41, (70, 72, 75), 20)
        c.box(-4.98, -3.26, .33, .878)
        if k == 'L': c.line(-5.02, .30, -5.02, .89); c.box(-4.2, -3.9, .42, .50, None, .005)
        else: c.box(4.12, 4.66, .30, .878); c.box(2.62, 2.78, .70, .86, None, .006)
        c.line(-5.02, 1.24, -5.9, 1.24); c.line(-5.02, 1.12, -5.9, 1.12)
        if k == 'R':
            c.rect(I['D1'][0] - .04, I['D1'][1] + .10, .28, 2.752, blk, 100); D = I['D2']; c.rect(D[0] - .04, D[1] + .04, 1.42, 2.752, blk, 100)
            for y in (D[0], D[1], sum(D) / 2): c.line(y, .3, y, 1.5, blk, .022)
            if porte: c.text(sum(I['D1']) / 2, 2.49, 'ENTRATA', 'arialbd.ttf', .05, (235, 235, 235)); c.text(sum(D) / 2, 2.58, 'USCITA', 'arialbd.ttf', .07, (235, 235, 235))
        pts = [(y, z) for x, y, z in OO if x > .9]; c.poly([(6.1, pts[0][1])] + pts + [(6.1, pts[-1][1])], blk, 110)      # windscreen mask wrapped round the corner
        corner(c, 5.70, 6.1)
    c = Ch('F'); front and front(c); c.rect(-1.3, 1.3, .2, .562, bump); c.rect(-.62, .62, .5, .665, bump)
    c.poly([(x, z) for x, y, z in OO] + [(-x, z) for x, y, z in OO[::-1]], blk, 110)
    q = [(x, z + .006) for x, y, z in OO if z < 1.36]; c.poly(q + [(q[-1][0], 1.376), (-q[-1][0], 1.376)] + [(-x, z) for x, z in q[::-1]], PAN, 24)       # matt panel below the glass
    for sg in (-1, 1):
        for dx, cc, w in ((0, seam, .010), (-.009, lt, .004)): c.line(sg * (.968 + dx), .75, sg * (.968 + dx), 1.186, cc, w)
        c.rect(*sorted((sg * .606, sg * 1.3)), .546, .762, dark, None, .030); c.rect(*sorted((sg * .640, sg * 1.3)), .546, .555, bl); c.rect(*sorted((sg * .622, sg * 1.3)), .5555, .7525, (12, 12, 14), 14, .026)
        c.rect(*sorted((sg * 1.10, sg * 1.3)), .5560, .5665, (14, 14, 16), 12)
        c.rect(*sorted((sg * .868, sg * 1.062)), .332, .452, mix(bump, (0, 0, 0), .34), None, .026); c.rect(*sorted((sg * .880, sg * 1.055)), .329, .339, bl, None, .004); c.rect(*sorted((sg * .888, sg * 1.054)), .344, .441, (12, 12, 14), 14, .020)      # fog lamp pocket
    c.rect(-.616, .616, .6585, .6705, (14, 14, 16), 12); c.rect(-.616, .616, .6520, .6585, bl)                                       # gap between bonnet and bumper
    c.rect(-1.3, 1.3, .4655, .4745, bd); c.rect(-1.3, 1.3, .4575, .4655, bl)                                                        # step of the bumper
    c.rect(-.437, .437, .709, .739, dark, None, .013); c.rect(-.425, .425, .7065, .7135, lt, None, .003); c.rect(-.425, .425, .725, .739, mix(body, (0, 0, 0), .62), None, .007)      # handle groove
    c.rect(-.263, .263, .485, .636, mix(bump, (0, 0, 0), .12), None, .012); c.rect(-.263, .263, .628, .636, bd, None, .004); c.rect(-.263, -.257, .485, .63, bl); c.rect(.257, .263, .485, .63, bd)      # plate recess
    c = Ch('B'); c.rect(-1.3, 1.3, .2, .755, bump); rear and rear(c)
    # rear (photos of 3800, 83000, 81499 from behind): window, body strip, charcoal panel up to the roof edge; sculpted groove above the engine lid
    c.rect(-1.085, 1.085, 1.985, 2.632, blk, 105, .018)
    for i in range(30):
        t = i / 29; c.rect(-1.085 + .012 * t, 1.085 - .012 * t, 1.806, 1.905 - .062 * t, mix(body, (0, 0, 0), .05 + .50 * t ** 1.3), None, .030)
    c.outline(-1.078, 1.078, .755, 1.800, seam, .010, .040); c.rect(-1.045, 1.045, 1.786, 1.797, lt, None, .004)
    if pannello: c.rect(-1.085, 1.085, 2.702, 3.25, pannello, 46)
    for sg in (-1, 1): c.line(sg * 1.086, 2.70, sg * 1.086, 3.25, seam, .009); c.rect(*sorted((sg * .67, sg * .74)), 2.700, 2.722, (14, 14, 16), 16, .006)
    c.line(-1.086, 2.702, 1.086, 2.702, (12, 12, 14), .010)
    c.line(-1.08, 1.165, 1.08, 1.165, seam, .010); c.line(-1.3, .755, 1.3, .755, seam, .012); c.line(-1.3, .435, 1.3, .435, bd, .012)
    c.rect(-.088, .088, .800, .892, (24, 24, 26), 20, .010); c.rect(-.074, .074, .846, .853, (70, 72, 76), None, .002); c.rect(-.30, .30, .495, .640, bd, None, .01); c.line(-.95, .735, .95, .735, bd, .014)
    for z in (.500, .557, .614): c.rect(-.82, -.38, z, z + .024, (18, 18, 20), 14, .011)                                             # air slots
    c.rect(.585, .855, .26, .405, (14, 14, 16), 12, .05)                                                                            # exhaust cut-out
    # roof: panel joints; only the brow above the windscreen is black, with rounded ends
    x = lambda y: (y + 6.1) * PX + 8 * K; y = lambda a: (1.28 - a) * PX + 3200 * K
    d.rectangle([0, y(1.29), TS * K, y(-1.29)], fill=roof); top and top(d, x, y); q = [(px, py) for px, py, z in OO if z - I['Z0'] >= I['ZTETTO'] - .006]; q = [(q[0][0], 6.2)] + q; q = [(x(b), y(a)) for a, b in q + [(-a, b) for a, b in q[::-1]]]; d.polygon(q, fill=blk); da.polygon(q, fill=110)
    for a in (-3.56, .50, 4.72): d.line([(x(a), y(1.3)), (x(a), y(-1.3))], fill=mix(roof, (0, 0, 0), .4), width=8)
    im = im.resize((TS, TS), Image.LANCZOS); al = al.resize((TS, TS), Image.LANCZOS)
    # road dirt rising from the skirt + faint paint variation
    A = np.asarray(im, float); g = np.zeros((TS, TS))
    for y0 in (4, 1064, 2128): v = np.arange(1056); z = 3.2 - v / I['PX']; g[y0:y0 + 1056] = np.maximum(g[y0:y0 + 1056], (np.clip((.95 - z) / .65, 0, 1) ** 1.8 * .17)[:, None])
    g = np.maximum(g, SPORCO * .98)
    bl_ = np.asarray(Image.fromarray(np.uint8(rng.uniform(0, 255, (22, 22)))).resize((TS, TS), Image.BICUBIC), float) / 255; g *= .75 + .5 * bl_; g = np.clip(g, 0, .6)[..., None]; al = Image.fromarray(np.uint8(np.asarray(al, float) * (1 - np.clip(g[..., 0] * 1.5, 0, .75))))
    A = A * (1 - g) + np.array([118, 108, 94]) * g; im = Image.fromarray(np.uint8(np.clip(A + rng.normal(0, .8, (TS, TS, 1)), 0, 255))); im.putalpha(al); dds(im, f'{T}/{name}.dds')
# ------------------------------------------------------------------ marks
class Dec:
    def __init__(s, body): s.im = Image.new('RGBA', (4096, 2048)); s.body = body
    def put(s, k, im, a, z, h=None, w=None, scrittura='m'):
        sd, a0, a1, z0, z1, x0, y0, x1, y1 = I['DEC'][k]; sx = (x1 - x0) / (a1 - a0); sz = (y1 - y0) / (z1 - z0); w = w or h * im.width / im.height; h = h or w * im.height / im.width
        q = G.rs(im, w * sx, h * sz); u = (a1 - a) * sx if sd in 'FL' else (a - a0) * sx; u -= {'m': q.width / 2, 'l': 0, 'r': q.width}[scrittura]; X, Y = int(round(x0 + u)), int(round(y0 + (z1 - z) * sz - q.height / 2))
        b = (max(0, x0 - X), max(0, y0 - Y), min(q.width, x1 - X), min(q.height, y1 - Y)); assert b[2] > b[0] and b[3] > b[1], (k, a, z); s.im.alpha_composite(q.crop(b), (X + b[0], Y + b[1]))
    def save(s, n): a = np.asarray(s.im).copy(); a[a[..., 3] == 0, :3] = s.body; dds(Image.fromarray(a), f'{T}/{n}.dds')
def marks(name, body, badge='iveco', dec=None, prov='TO', anno='01', scritta=True, **_):
    D = Dec(body); iv, mw, pu = G.iveco(300), G.myway(220), G.pulsante(200)
    if badge == 'iveco': D.put('F', iv, 0, 1.062, w=.405)
    elif badge == 'irisbus': D.put('F', G.delfino(420), 0, 1.055, h=.150)
    elif badge: D.put('F', iv, badge, 1.062, w=.405)
    D.put('R', mw, 4.215, 1.452, w=.245); D.put('R', pu, 4.470, 1.440, h=.082); D.put('L', mw, 4.085, 1.440, w=.245)
    D.put('B', iv, -.82, 1.670, w=.27) if badge != 'irisbus' else D.put('B', G.delfino(300), -.90, 1.690, h=.13); D.put('B', mw, .80, 1.670, w=.30) if scritta else None; D.put('B', G.limite(80), -.88, 1.315, h=.19); D.put('B', G.limite(100), .86, 1.315, h=.19)
    dec and dec(D); D.put('PF', G.targa('PF', prov, anno), 0, .558, w=.36); D.put('PB', G.targa('PB', prov, anno), 0, .568, w=.52); D.save(name)
WH = (250, 250, 250)
# ------------------------------------------------------------------ ARST (photos of 81100, 81299, 81600, 82100, 82800, 83200 and video of 81499)
AZ_A, RO = (52, 138, 212), (142, 34, 56)
def arst_side(c, k): c.rect(*BAND, .2, 1.51, RO); c.rect(*BAND, 2.75, 3.3, RO)
def arst_dec(D):
    for k in 'RL': D.put(k, G.arst(240, WH), 1.17, 1.262, w=1.30); D.put(k, G.text('trasporto pubblico', 'GILB____.TTF', 200, WH), 1.17, 1.000, w=.80)
    D.put('F', G.arst(240, WH), .622, .864, w=.505); D.put('B', G.arst(240, WH), .14, 1.660, w=.52); D.put('R', G.targhetta('SALITA', 160), 4.50, 1.325, h=.075)
# ------------------------------------------------------------------ SAB Bergamo (photo of 451)
BL_S, VE = (18, 104, 206), (44, 160, 62)
def sab_side(c, k): c.rect(-6.1, 6.1, 1.268, 1.508, VE); c.rect(-6.1, 5.66, .905, .960, (240, 242, 244)); c.rect(5.60, 6.1, .2, 1.268 if 0 else .940, BL_S); c.rect(5.60, 6.1, .940, 1.5, VE)
def sab_dec(D):
    D.put('F', G.sab(260), 0, .846, w=1.15, h=.172); D.put('F', G.disabili(220, VE, WH), .868, 1.055, h=.155)
    D.put('R', G.sab(240, True), 1.95, 1.385, w=2.05); D.put('R', G.disabili(160, VE, WH), .25, 1.405, h=.13); D.put('L', G.sab(240, True), 1.75, 1.385, w=2.05)
    for k in ('TR', 'TL'): pass
    D.put('B', G.sab(240, True), .0, 1.48, w=1.25); u = G.text('www.sab-autoservizi.it', 'arialbi.ttf', 120, WH); D.put('L', u, .35, 1.385, w=.95) if 0 else None
# ------------------------------------------------------------------ GTT Torino (photos of the 4000-4099 series)
BL_G, GI, AR = (48, 140, 212), (250, 218, 70), (240, 164, 40)
def gtt_side(c, k): c.rect(-6.1, 5.62 if k == 'R' else 4.24, 1.10, 1.275, GI); c.rect(-6.1, 5.62, .585, .625, AR); c.rect(5.66, 6.1, .815, .965, GI)
def gtt_front(c): [c.poly([(sg * 1.3, .815), (sg * 1.3, .965), (sg * .335 - .02, .965), (sg * .335 + .02, .815)], GI) for sg in (-1, 1)]
def gtt_dec(D):
    D.put('F', G.gtt(260), 0, .888, w=.50); [D.put(k, G.gtt(200), -5.38, 1.70, w=.36) for k in ('TR', 'TL')]; D.put('B', G.gtt(240), 0, 1.48, w=.70); D.put('R', G.tp(200), 3.86, 1.400, w=.30); D.put('L', G.tp(200), 3.74, 1.400, w=.30)
# ------------------------------------------------------------------ ATV Verona (photo of 2229)
SI, BV = (196, 200, 208), (34, 48, 148)
def atv_side(c, k): c.rect(-6.1, 5.66, .2, .89, BV)
def atv_dec(D):
    D.put('F', G.atv(260), 0, .842, w=.30); [D.put(k, G.atv(260), 3.35 if k == 'R' else 3.30, 1.295, w=.46) for k in 'RL']; D.put('B', G.atv(260), 0, 1.50, w=.44)
# ------------------------------------------------------------------ FER (photo of 914 in Rimini)
AG = (186, 190, 194)
def fer_side(c, k): c.rect(-.02 if k == 'R' else -1.74, 4.64 if k == 'R' else 4.22, .955, 1.470, (238, 241, 243))
def fer_dec(D):
    [D.put(k, G.fer_scritta(330), 2.06 if k == 'R' else 1.80, 1.205, w=3.55) for k in 'RL']; D.put('F', G.fer(330), 0, .940, h=.345); D.put('B', G.fer(330), 0, 1.50, h=.36)
# ------------------------------------------------------------------ AMI Pesaro e Urbino / Adriabus (photos of 157, 207, 319)
def ami_dec(D):
    D.put('F', G.adriabus(240), -.46, 1.055, w=.50); [D.put(k, G.adriabus(240), 3.52 if k == 'R' else 3.30, 1.405, w=.56) for k in 'RL']; [D.put(k, G.ami(240), 3.60 if k == 'R' else 3.30, 1.235, w=.30) for k in 'RL']; D.put('B', G.adriabus(240), 0, 1.50, w=.80)
# ------------------------------------------------------------------ AIR Avellino (photo of MW01)
BI, AZ_I = (238, 236, 226), (44, 132, 214)
def air_side(c, k):
    c.rect(-5.96 if k == 'R' else -5.96, 5.60 if k == 'R' else 4.24, .2, 3.3, BI); r = np.random.default_rng(5)
    for i in range(150):                                                                       # brush strokes of the wave behind the rear axle
        t = r.uniform(0, 1); y = -4.9 + 5.3 * t; z = 1.36 - .95 * (1 - (1 - t) ** 2.2) + r.normal(0, .055) + .10 * r.integers(-1, 2) * (1 - t); l = r.uniform(.05, .30); h = r.uniform(.006, .020); s = -.42 * (1 - t) ** 1.1
        c.poly([(y, z), (y + l * .5, z + l * .5 * s + h), (y + l, z + l * s), (y + l * .5, z + l * .5 * s - h)], (52, 136, 206))
def air_dec(D):
    D.put('F', G.air(220), .70, 1.055, w=.30); D.put('R', G.campania(200), 2.80, 1.385, w=1.02); D.put('R', G.air(220), 1.75, 1.385, w=.42); D.put('L', G.campania(200), 2.55, 1.385, w=1.02); D.put('L', G.air(220), 1.45, 1.385, w=.42)
# ------------------------------------------------------------------ Fratarcangeli Cocco (photo)
def frat_dec(D): D.put('F', G.frat(300), .16, .895, w=.92); [D.put(k, G.frat(300), 1.15, 1.205, w=1.50) for k in 'RL']; D.put('B', G.frat(300), 0, 1.48, w=1.20)
# ------------------------------------------------------------------ Arriva Italia (photo of GI5400, former SAB)
VA = (92, 204, 128)
def arr_side(c, k): c.rect(-6.1, 6.1, 1.268, 1.508, VA); c.rect(-6.1, 5.66, .905, .935, (226, 176, 40)); c.rect(5.60, 6.1, .2, .940, BL_A); c.rect(5.60, 6.1, .940, 1.5, VA)
BL_A = (34, 122, 222)
def arr_dec(D):
    D.put('F', G.disabili(220, VA, WH), .868, 1.055, h=.150); [D.put(k, G.arriva(260), -5.36, 1.665, w=.46) for k in ('TR', 'TL')]; [D.put(k, G.arriva(280), 1.17, 1.08, w=1.05) for k in 'RL']; D.put('B', G.arriva(260), 0, 1.50, w=.80)
V = (126, 178, 158); RB = (196, 34, 38)
def rosso_side(c, k): c.rect(-6.1, 6.1, .2, .89, RB); c.rect(-6.1, 6.1, 1.10, 1.275, RB)
def rosso_dec(D): [D.put(k, G.text('servizio di linea', 'arialbi.ttf', 200, WH), 1.2, 1.187, w=1.25) for k in 'RL']
# name in the game, file, number (place, kind: see mw_num_* in scr.py), paint and marks
LIV = {'': ('mw', 0, 0, dict(body=(32, 122, 206))),
       'ARST Sardegna': ('arst', 1, 1, dict(body=AZ_A, side=arst_side, top=lambda d, x, y: d.rectangle([x(BAND[0]), y(1.3), x(BAND[1]), y(-1.3)], fill=RO), dec=arst_dec, prov='CA', anno='01', porte=False, scritta=False)),
       'SAB Bergamo': ('sab', 3, 5, dict(body=BL_S, side=sab_side, front=lambda c: c.rect(-1.3, 1.3, .940, 1.4, VE), rear=lambda c: c.rect(-1.3, 1.3, 1.268, 1.508, VE), dec=sab_dec, prov='BG', anno='00')),
       'GTT Torino': ('gtt', 2, 2, dict(body=BL_G, side=gtt_side, front=gtt_front, rear=lambda c: c.rect(-1.3, 1.3, 1.10, 1.275, GI), badge='irisbus', dec=gtt_dec, prov='TO', anno='04', porte=False)),
       'ATV Verona': ('atv', 5, 4, dict(body=SI, bump=BV, side=atv_side, badge='irisbus', dec=atv_dec, prov='VR', anno='03')),
       'FER Emilia-Romagna': ('fer', 9, 0, dict(body=AG, side=fer_side, badge=None, dec=fer_dec, prov='BO', anno='01', porte=False)),
       'AMI Pesaro Adriabus': ('ami', 9, 0, dict(body=(54, 146, 222), badge=.34, dec=ami_dec, prov='PS', anno='00', porte=False)),
       'AIR Avellino': ('air', 0, 3, dict(body=AZ_I, side=air_side, roof=BI, badge='irisbus', dec=air_dec, prov='AV', anno='02', porte=False)),
       'Fratarcangeli Cocco': ('frat', 9, 0, dict(body=(48, 134, 216), badge=None, dec=frat_dec, prov='FR', anno='01', porte=False)),
       'AVM Forli': ('avm', 4, 0, dict(body=V, badge='irisbus', prov='FC', anno='04', porte=False)),
       'Arriva Italia': ('arriva', 9, 0, dict(body=BL_A, side=arr_side, front=lambda c: c.rect(-1.3, 1.3, .940, 1.4, VA), rear=lambda c: c.rect(-1.3, 1.3, 1.268, 1.508, VA), dec=arr_dec, prov='BG', anno='00', porte=False)),
       'Bianco e rosso': ('rossa', 1, 0, dict(body=(236, 237, 236), bump=RB, side=rosso_side, rear=lambda c: c.rect(-1.3, 1.3, 1.10, 1.275, RB), dec=rosso_dec, prov='RM', anno='02', scritta=False))}
def one(n):
    f, *_, o = LIV[n]; a, b = ('mw_livrea', 'mw_decal') if not n else (f'Livree/livrea_{f}', f'Livree/loghi_{f}'); paint(a, **o); marks(b, **o); return n or 'di serie'
if __name__ == '__main__':
    from multiprocessing import Pool
    L = [n for n in LIV if len(ARG) < 3 or LIV[n][0] in ARG[2:]]
    with Pool(min(5, len(L))) as p: [print(x, flush=True) for x in p.imap_unordered(one, L)]
    if len(ARG) < 3:
        o = ''.join(f'[item]\n{n}\nlivrea\nlivrea_{f}.dds\n\n[setvar]\nmw_num_pos\n{a}\n\n[setvar]\nmw_num_tipo\n{b}\n\n[item]\n{n}\nloghi\nloghi_{f}.dds\n\n' for n, (f, a, b, _) in LIV.items() if n); open(f'{T}/Livree/livree_myway.cti', 'w', encoding='cp1252', newline='\r\n').write(o)
