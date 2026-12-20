# Saloon of the MyWay: run inside model.py (same names). Shapes after the videos of the ARST bus no. 3800 (a 393E.12.35).
from comandi import *
it = M('arredo'); FL = 'mw_pavimento.dds'; TAP = 'mw_tappeto.dds'; PLG = 'mw_plastica.dds'; HR = 'mw_corrimano.dds'; XI = 1.205; NP = 'mw_plastica_nera.dds'; GR = 'mw_grigio.dds'; MT = 'mw_montante.dds'; DP = 'mw_cruscotto.dds'; BLU = 'mw_plancia_blu.dds'; GU = 'mw_guscio.dds'; SE = 'mw_sedile.dds'; GI = 'mw_giallo.dds'; RO = 'mw_rosso.dds'
CT = {}                                                                     # moving parts: mesh -> mouse event, animations, pivot, axis
def ctrl(mesh, ev=None, an=(), pv=None, ax=None, **kw):
    """an: (kind, variable, amount): 'rot' degrees right-handed about ax, 'tra' metres along ax"""
    CT[mesh] = dict(ev=ev, an=[(k, v, (-f if k == 'rot' else f)) for k, v, f in an], **kw)
    if pv is not None: M(mesh).pv = np.array(pv, float); M(mesh).axis = np.array(ax, float)
    return M(mesh)
class Fr:
    """flat working plane: U to the right, V up, n towards the viewer"""
    def __init__(s, O, U, V):
        s.O, s.U, s.V = (np.array(t, float) for t in (O, U, V)); s.U /= np.linalg.norm(s.U); s.V /= np.linalg.norm(s.V); s.n = np.cross(s.U, s.V); s.M = s.at(0, 0)
    def at(s, u, v, h=0.0): X = np.eye(4); X[:3, 0], X[:3, 1], X[:3, 2], X[:3, 3] = s.U, s.V, s.n, s.p(u, v, h); return X
    def p(s, u, v, h=0.0): return s.O + s.U * u + s.V * v + s.n * h
    def q(s, u0, v0, u1, v1, h=0.0): return [s.p(u0, v0, h), s.p(u1, v0, h), s.p(u1, v1, h), s.p(u0, v1, h)]
    def box(s, m, u0, v0, h0, u1, v1, h1, mat, skip='-z', **k): m.box((u0, v0, h0), (u1, v1, h1), mat, M=s.M, skip=skip, **k)
    def lathe(s, m, prof, u, v, mat, n=16, h=0.0): c = Mesh('c'); c.lathe(prof, (0, 0, 0), mat, n, axis='z'); m.merge(c, s.at(u, v, h))
def tile(k, nx, ny): a, b = (k % nx) / nx, 1 - (k // nx + 1) / ny; return ((a, b), (a + 1 / nx, b), (a + 1 / nx, b + 1 / ny), (a, b + 1 / ny))
def rotabout(P, c, ax, deg): ax = np.array(ax, float) / np.linalg.norm(ax); t = radians(deg); P = np.array(P, float) - c; return c + P * cos(t) + np.cross(ax, P) * sin(t) + ax * (P @ ax)[..., None] * (1 - cos(t))
# ---------------------------------------------------------------- floor, steps, wheel boxes
def floor(x0, y0, x1, y1, z=FLOOR, t=FL): it.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), t, ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))
SW = .62  # stairwells run from x = SW to the door
floor(-XI, -5.80, XI, D2[0]); floor(-XI, D2[0], SW, D2[1]); floor(-XI, D2[1], XI, 4.10); floor(-XI, 4.10, XI, D1[0], t=TAP); floor(-XI, D1[0], SW, D1[1], t=TAP); floor(-1.12, D1[1], 1.12, 5.64, t=TAP); floor(-1.0, 5.64, 1.0, 5.84, t=TAP)
it.box((-.36, 4.075, FLOOR), (XI, 4.125, FLOOR + .004), GR, skip='-z')
it = M('gradini')
for a, b in (D1, D2):
    xs = [SW, SW + .31, 1.210]; hz = [FLOOR, .62, .375]
    for k in (1, 2):
        x0, x1 = xs[k - 1], xs[k]; z = hz[k]; it.quad((x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z), TAP, ((x0, a), (x1, a), (x1, b), (x0, b)))
        it.quad((x0, a, z), (x0, b, z), (x0, b, hz[k - 1]), (x0, a, hz[k - 1]), MT); it.box((x0 - .035, a, hz[k - 1] - .002), (x0 + .004, b, hz[k - 1] + .004), GI)
        for y in np.linspace(a + .12, b - .12, 3): M('luci_gradini').quad((x0 + .002, y - .05, z + .11), (x0 + .002, y + .05, z + .11), (x0 + .002, y + .05, z + .14), (x0 + .002, y - .05, z + .14), 'mw_plafoniera.dds')
    for y, f in ((a, 1), (b, -1)): q = [(SW, y, .375), (1.210, y, .375), (1.210, y, FLOOR), (SW, y, FLOOR)]; it.quad(*(q if f < 0 else q[::-1]), MT)
    it.quad((1.210, a, .262), (1.210, b, .262), (1.210, b, .375), (1.210, a, .375), BLK); it.box((1.172, a, .373), (1.213, b, .379), GI)      # sill behind the door leaves
it = M('arredo')
for sx in (-1, 1):
    for ax in (AX0, AX1): lo, hi = sorted((sx * (XB[ax] - .02), sx * 1.2)); it.box((lo, ax - .60, FLOOR), (hi, ax + .60, 1.10), MT, skip='-z ' + ('+x' if sx > 0 else '-x'))
for y in (3.05, 1.45, .25, -2.15, -3.55, -4.60): it.quad((-.20, y - .36, FLOOR + .003), (.20, y - .36, FLOOR + .003), (.20, y + .36, FLOOR + .003), (-.20, y + .36, FLOOR + .003), 'mw_botola_pav.dds')
# heating convectors along the walls, window sills, pillars
for sx in (-1, 1):
    for a, b in ((-5.55, AX1 - .62), (AX1 + .62, AX0 - .62)) if sx < 0 else ((-5.55, AX1 - .62), (AX1 + .62, D2[0] - .04), (D2[1] + .04, AX0 - .62)):
        lo, hi = sorted((sx * 1.10, sx * 1.205)); it.box((lo, a, FLOOR + .02), (hi, b, FLOOR + .17), MT, skip='-z')
        for y in np.arange(a + .1, b - .5, .62): x = sx * 1.099; q = [(x, y, FLOOR + .05), (x, y + .5, FLOOR + .05), (x, y + .5, FLOOR + .13), (x, y, FLOOR + .13)]; u = ((0, 0), (0, 4), (.35, 4), (.35, 0)); it.quad(*(q if sx < 0 else q[::-1]), 'mw_griglia.dds', u if sx < 0 else u[::-1])
    for a, b in ((-5.55, 4.22),) if sx < 0 else ((-5.55, D2[0] - .02), (D2[1] + .02, 4.64)): lo, hi = sorted((sx * 1.185, sx * 1.222)); it.box((lo, a, A(1.495)), (hi, b, A(1.535)), NP)
    W_ = WINL if sx < 0 else WINR
    for (a0, a1), (b0, b1) in zip(W_, W_[1:]):
        if sx > 0 and a1 < D2[0] < b0: continue
        ym = (a1 + b0) / 2; wd = max(.05, b0 - a1 + .03) / 2; lo, hi = sorted((sx * 1.178, sx * 1.215)); it.box((lo, ym - wd, A(1.53)), (hi, ym + wd, 2.56), MT, skip='-z +z')
# ---------------------------------------------------------------- lofted cushions
def crom(p, n):
    """smooth curve through the points"""
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for u in np.linspace(0, len(p) - 1 - 1e-9, n): k = int(u); t = u - k; a, b, c, d = q[k:k + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def loft(m, sec, mat, n=16, p=3.2, uv=None):
    """sec: (z, y centre, half width, half thickness, bolster) bottom to top; closed rings of rounded rectangles"""
    a = np.linspace(0, 2 * pi, n + 1); f = lambda w: np.sign(w) * np.abs(w) ** (2 / p); P = np.zeros((n + 1, len(sec), 3))
    for j, s in enumerate(sec):
        z, yc, w, t = s[:4]; b = s[4] if len(s) > 4 else 0; x = w * f(np.cos(a)); y = yc + t * f(np.sin(a)); y = y + np.where(np.sin(a) > .2, b * (np.abs(x) / max(w, .01)) ** 3, 0); P[:, j] = np.stack([x, y, np.full(n + 1, z)], 1)
    m.grid(P, mat, np.stack([P[..., 0] * 2 + .5, 1 - P[..., 2] * 2], -1) if uv is None else uv(P), closed_u=True)
BACK = [(-.02, 0, .200, .040, .0), (.06, .004, .214, .050, .012), (.22, .010, .218, .046, .020), (.40, .006, .214, .042, .020), (.50, .002, .204, .040, .014), (.565, .002, .176, .038, .006), (.63, .006, .152, .040), (.74, .010, .146, .038), (.80, .010, .128, .030), (.822, .008, .105, .020), (.830, .008, .05, .006)]
SHELL = [(-.06, -.040, .205, .012), (.02, -.052, .222, .016), (.40, -.052, .222, .016), (.51, -.048, .212, .016), (.575, -.044, .184, .016), (.635, -.040, .160, .016), (.77, -.034, .152, .015), (.822, -.028, .128, .012), (.838, -.022, .08, .005)]
SEATS = []
def seat(x, y, z=FLOOR + .42, panca=False):
    o1, o2 = (x * 7.31 + y * 3.77) % 1, (y * 5.13 - x * 2.9) % 1; m = Mesh('t'); b = Mesh('b')          # every seat cut from another piece of cloth
    loft(b, BACK, SE, 16, 3.0, lambda P: np.stack([P[..., 0] * 1.6 + .5 + o1, 1 - P[..., 2] * 1.6 + o2], -1)); loft(b, SHELL, GU, 12, 4.0)
    for s in (-1, 1):                                                        # grey loops from the shoulders to the head part
        b.tube(crom([(s * .214, -.040, .40), (s * .222, -.034, .52), (s * .214, -.022, .66), (s * .196, -.016, .765), (s * .160, -.018, .822), (s * .112, -.022, .834)], 11), np.interp(np.linspace(0, 1, 11), [0, .2, .8, 1], [.008, .013, .013, .008]), GU, 6)
        if abs(x) < .6: b.lathe([(-.0508, 0), (-.0508, .006), (-.047, .008)], (s * .115, 0, .775), NP, 6, axis='y')
    P, Nn = rbox(0, .035, -.035, .435, .455, .125, p=4.5, n=5, m=4); P[..., 2] += .018 * np.clip((P[..., 1] - .12) / .14, 0, 1); m.grid(P, SE, np.stack([P[..., 0] * 1.6 + .5 + o2, P[..., 1] * 1.6 - P[..., 2] * 1.6 + o1], -1), Nn)
    m.box((-.185, -.17, -.125), (.185, .19, -.092), NP, skip='+z'); g_ = 1 if x < 0 else -1; zf = 1.10 if abs(y - AX0) < .62 or abs(y - AX1) < .62 else FLOOR
    if not panca and .3 < abs(x) < .6:
        m.box((g_ * .150 - .02, -.15, zf - z), (g_ * .150 + .02, .13, -.12), NP, skip='-z +z'); m.box((g_ * .150 - .03, -.20, zf - z), (g_ * .150 + .03, .20, zf - z + .02), NP, skip='-z')
        P, Nn = rbox(g_ * .238, .055, .205, .042, .34, .038, p=4, n=4, m=3); m.grid(P, NP, N=Nn); m.box((g_ * .238 - .012, -.13, -.06), (g_ * .238 + .012, -.06, .20), GU)
    if panca: m.box((-.23, -.20, -.42), (.23, .20, -.10), MT, skip='-z +z -y')
    m.merge(b, mv(0, -.215, .015) @ rot('x', 13)); M('sedili' if y > 1.9 else 'sedili_b' if y > -.6 else 'sedili_c' if y > -3.4 else 'sedili_d').merge(m, mv(x, y, z)); SEATS.append((x, y - .07, z + .06, .48, 0))
# rows after the GTT plan: 6+5 on the left, 7+4 on the right, bench of 5, 4 tip-up seats in the wheelchair bay = 53
YL = [3.64, 2.98, 2.25, 1.51, .80, .10, -2.02, -2.70, -3.38, -4.08, -4.78]; YR_ = [4.08, 3.42, 2.76, 2.10, 1.44, .78, .12]; YRb = [-2.64, -3.35, -4.07, -4.78]; YF_ = [-.62, -1.30]
for y in YL + YF_:
    for x in (-.955, -.51): seat(x, y)
for y in YR_ + YRb:
    for x in (.51, .955): seat(x, y)
for x in (-.94, -.47, 0, .47, .94): seat(x, -5.42, panca=True)
it.box((-1.14, -5.90, 1.49), (1.14, -5.64, 1.53), MT)                         # shelf behind the last row
# ---------------------------------------------------------------- luggage racks: perforated bottoms, lamp tubes on the inner edge
XR = .665; LI = M('luci_interne')
def rack(sx, a, b):
    xo = 1.185; prof = [(xo, 2.585), (1.10, 2.540), (.95, 2.505), (XR + .06, 2.470), (XR + .015, 2.470), (XR - .004, 2.485), (XR - .010, 2.530), (XR - .004, 2.600)]; P = np.array([[(sx * x, a, z), (sx * x, b, z)] for x, z in prof]); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]
    uv_ = np.stack([np.repeat([[a, b]], 4, 0), np.repeat(L_[:4, None], 2, 1) / L_[3]], -1); it.grid(P[:4], 'mw_cappelliera.dds', uv_, flip=sx < 0); it.grid(P[3:], GR, flip=sx < 0); it.grid(P + [0, 0, .010], MT, flip=sx > 0)
    it.tube([(sx * (XR + .006), a + .01, 2.615), (sx * (XR + .006), b - .01, 2.615)], .012, GR, 8); xa, xb = sorted((sx * (XR - .012), sx * xo))
    for e, f in ((a, 1), (b, -1)):                                            # end caps
        c = np.array([sx * .93, e, 2.56]); q = [np.array([sx * x, e, z]) for x, z in prof] + [np.array([sx * (XR + .03), e, 2.640]), np.array([sx * xo, e, 2.665])]
        for k in range(len(q)): it.quad(c, q[k], q[(k + 1) % len(q)], c, MT, ((0, 0),) * 4, two=True)
        it.box((xa, min(e, e + f * .03), 2.60), (xb, max(e, e + f * .03), 2.665), MT)
    for y in np.arange(a + .75, b - .3, 1.47): it.box((xa, y - .012, 2.49), (xb, y + .012, 2.60), MT)
    t = np.linspace(-pi * .95, pi * .12, 9); cx = sx * (XR - .030); G_ = np.zeros((2, 9, 3))
    for i, y in enumerate((a + .12, b - .12)): G_[i] = np.stack([cx - sx * .026 * np.cos(t), np.full(9, y), 2.505 + .026 * np.sin(t)], 1)
    LI.grid(G_, 'mw_plafoniera.dds', np.stack(np.meshgrid([0, 8], np.linspace(0, 1, 9), indexing='ij'), -1), flip=sx > 0)
    for y0, y1 in ((a + .06, a + .12), (b - .12, b - .06)): it.tube([(cx, y0, 2.508), (cx, y1, 2.508)], .028, GU, 8)
    for y in np.arange(a + 1.2, b - .2, 1.2): it.box((cx - .030, y - .012, 2.472), (cx + .030, y + .012, 2.53), GU)
rack(-1, -5.62, 4.02); rack(1, -5.62, D2[0] - .03); rack(1, D2[1] + .05, 4.62)
# air duct at the back with its black grille, header above the windscreen side of the saloon, door gear covers
it.box((-.60, -5.79, 2.56), (.60, -4.62, 2.83), PLG, skip='+z'); it.quad((.30, -4.618, 2.60), (-.30, -4.618, 2.60), (-.30, -4.618, 2.78), (.30, -4.618, 2.78), 'mw_bocchetta.dds')
it.box((-.15, -3.40, 2.765), (.15, -2.95, 2.81), PLG, skip='+z'); it.quad((-.12, -3.36, 2.764), (-.12, -2.99, 2.764), (.12, -2.99, 2.764), (.12, -3.36, 2.764), 'mw_bocchetta.dds')
it.box((-1.02, 4.05, 2.625), (1.02, 4.13, 2.815), PLG, skip='+z')
for sx in (-1, 1): it.box((min(sx * 1.02, sx * 1.19), 4.05, 2.625), (max(sx * 1.02, sx * 1.19), 4.13, 2.765), PLG, skip='+z')   # below the curve of the roof
for D in (D1, D2): it.box((.93, D[0] + .01, 2.435), (1.225, D[1] - .01, 2.64), MT); it.box((.90, D[0] + .01, 2.60), (1.2, D[1] - .01, 2.70), MT, skip='+z')
LI.quad((-.30, 4.45, 2.775), (-.30, 5.0, 2.775), (-.12, 5.0, 2.775), (-.12, 4.45, 2.775), 'mw_plafoniera.dds', two=True)
# ---------------------------------------------------------------- roof hatches (the roof is open under them): they tilt about the rear edge
for k, yh in enumerate(YBOT):
    m = M(f'botola_{k}'); P, Nn = rbox(0, yh, A(2.975), .86, .62, .075, p=8, n=5, m=3); m.grid(P, 'mw_bianco_op.dds', N=Nn); m.box((-.34, yh - .28, 2.822), (.34, yh + .28, 2.838), PLG); m.box((-.07, yh + .18, 2.800), (.07, yh + .205, 2.812), NP)
    for x in (-.06, .06): m.box((x - .01, yh + .18, 2.80), (x + .01, yh + .205, 2.83), NP)
    ctrl(f'botola_{k}', ('Botola_anteriore', 'Botola_posteriore')[k], [('rot', f'botola_{k}', 13)], (0, yh - .30, A(2.90)), (1, 0, 0))
    for x0, y0, x1, y1 in ((-.40, yh - .34, .40, yh - .30), (-.40, yh + .30, .40, yh + .34), (-.40, yh - .30, -.36, yh + .30), (.36, yh - .30, .40, yh + .30)): it.box((x0, y0, 2.772), (x1, y1, 2.946), GR)
# luggage doors on the sides and the opening button beside the front door
for n_, c_ in VANO.items(): s_ = 1 if c_[0] > 0 else -1; ctrl(n_, 'Vano_bagagli_' + {'sx': 'sinistro', 'dx': 'destro'}[n_[10:12]] + '_' + {'ant': 'anteriore', 'post': 'posteriore'}[n_[13:]], [('rot', n_, -82 * s_)], c_, (0, 1, 0))
xp = float(wz(A(1.12))); m = ctrl('pulsante_est', 'bus_doorfront0_external', [('tra', 'pt_est', -.004)], (xp, 4.615, A(1.12)), (1, 0, 0)); m.lathe([(xp + .012, 0), (xp + .011, .016), (xp, .018)], (0, 4.615, A(1.12)), RO, 14, axis='x'); M('pulsante_est_base').lathe([(xp + .006, .019), (xp + .006, .027), (xp - .002, .030)], (0, 4.615, A(1.12)), GR, 16, axis='x')
# ---------------------------------------------------------------- poles, door rails, stop buttons, hammers, emergency valves
def palo(p, r=.018, mat=HR): it.tube(p, r, mat, 8)
def ring_box(y, x0, x1):
    """box-section rail beside a door, yellow strip on top"""
    for x in (x0, x1): it.box((x - .026, y - .020, FLOOR), (x + .026, y + .020, 1.80), GU, skip='-z')
    it.box((x0, y - .021, 1.755), (x1, y + .021, 1.80), GU); it.box((x0 + .03, y - .010, 1.80), (x1 - .03, y + .010, 1.808), GI); it.box((x0, y - .016, 1.36), (x1, y + .016, 1.395), GU); it.box((x0 + .03, y - .010, 1.395), (x1 - .03, y + .010, 1.403), GI); it.box((x0, y - .008, FLOOR), (x1, y + .008, 1.30), PLG)
RB = (D2[0] - .055, D2[1] + .055, D1[0] - .055)
for y in RB: ring_box(y, SW + .01, 1.15); palo([(SW + .01, y, 1.78), (SW + .01, y, 2.63)])
palo([(SW - .06, D1[0] - .02, 1.02), (SW - .06, D1[0] - .02, 1.50), (SW - .05, D1[0] + .06, 1.62), (.78, D1[0] + .18, 1.56), (1.12, D1[0] + .20, 1.24)], .020, GU)
FE = M('pulsanti_fermata')
for sx, y in [(-1, y) for y in (2.20, .14, -1.72, -3.51)] + [(1, y) for y in (2.20, .14, -3.51)]: lo, hi = sorted((sx * 1.150, sx * 1.180)); FE.box((lo, y - .028, 1.66), (hi, y + .028, 1.78), NP, scale=None, mats={'-x' if sx > 0 else '+x': 'mw_fermata.dds'})
for y in RB: FE.box((SW - .030, y - .03, 1.60), (SW - .012, y + .03, 1.72), NP, scale=None, mats={'-x': 'mw_fermata.dds'})
def scritta(sx, x, y, z, w, h, k): q = [(x, y - w, z), (x, y + w, z), (x, y + w, z + h), (x, y - w, z + h)]; it.quad(*(q if sx < 0 else [q[1], q[0], q[3], q[2]]), 'mw_targhette.dds', tile(k, 4, 2))     # sticker on a side, read from inside
for sx, y in ((-1, 2.20), (-1, -3.51), (1, 2.20), (1, -3.51), (-1, .14), (-1, -1.72)):     # emergency hammers on the pillars
    lo, hi = sorted((sx * 1.172, sx * 1.150)); it.box((lo, y - .035, 2.02), (hi, y + .035, 2.20), RO); it.tube([(sx * 1.140, y, 2.03), (sx * 1.140, y, 2.19)], .010, NP, 6); it.box((sx * 1.140 - .012, y - .03, 2.165), (sx * 1.140 + .012, y + .03, 2.19), GR)
for sx, y, k in ((-1, 1.0, 0), (-1, -.9, 0), (1, 1.0, 0), (-1, 3.2, 1), (1, 3.2, 1), (-1, -2.6, 1), (1, -2.6, 1)): scritta(sx, sx * 1.222, y, 2.29, .10, .10, k)
it.quad((.10, -5.80, 2.36), (-.10, -5.80, 2.36), (-.10, -5.80, 2.46), (.10, -5.80, 2.46), 'mw_targhette.dds', tile(0, 4, 2))
for k, (D, nm) in enumerate(((D1, 'anteriore'), (D2, 'centrale'))):            # emergency opening valves above the doors
    y = D[0] + .16; it.box((.915, y - .055, 2.475), (.932, y + .055, 2.585), GI); scritta(1, .929, y + .20, 2.48, .10, .10, 2)
    m = ctrl(f'valvola_{k}', f'Emergenza_porta_{nm}', [('rot', f'valvola_{k}', 80)], (.915, y, 2.53), (-1, 0, 0)); m.lathe([(.897, 0), (.897, .016), (.915, .020)], (0, y, 2.53), NP, 12, axis='x'); m.box((.885, y - .010, 2.49), (.900, y + .010, 2.57), RO)
# ticket validator
palo([(.52, 4.58, FLOOR), (.52, 4.58, 1.52)], .02); VB = M('obliteratrice'); P, Nn = rbox(.52, 4.60, 1.66, .17, .12, .30, p=7, n=5, m=5); VB.grid(P, GR, N=Nn); VB.quad((.595, 4.6615, 1.535), (.445, 4.6615, 1.535), (.445, 4.6615, 1.785), (.595, 4.6615, 1.785), 'mw_obliteratrice.dds'); ctrl('obliteratrice', 'Obliteratrice')
# ---------------------------------------------------------------- partition behind the driver
it.box((-1.20, 4.065, FLOOR), (-.36, 4.095, 1.74), PLG, skip='-z'); it.box((-1.20, 4.065, 1.74), (-.36, 4.095, 2.64), 'mw_soffitto.dds', skip='-z'); it.box((-1.20, 4.060, 1.725), (-.36, 4.100, 1.750), MT); palo([(-.345, 4.08, FLOOR), (-.345, 4.08, 2.64)], .022, GU)
it.quad((-.72, 4.062, 1.95), (-.51, 4.062, 1.95), (-.51, 4.062, 2.25), (-.72, 4.062, 2.25), 'mw_avvisi.dds', ((0, 0), (.5, 0), (.5, 1), (0, 1))); it.quad((-1.02, 4.062, 2.02), (-.81, 4.062, 2.02), (-.81, 4.062, 2.17), (-1.02, 4.062, 2.17), 'mw_avvisi.dds', ((.5, .5), (1, .5), (1, 1), (.5, 1)))
it.box((-.46, 4.095, 1.50), (-.37, 4.19, 1.92), NP); it.box((-.45, 4.19, 1.56), (-.38, 4.215, 1.74), GR); it.tube([(-1.02, 4.16, FLOOR + .02), (-1.02, 4.16, FLOOR + .40), (-1.02, 4.16, FLOOR + .46)], [.062, .062, .022], RO, 12); it.tube([(-1.02, 4.16, FLOOR + .46), (-1.02, 4.16, FLOOR + .52)], .018, NP, 8)
