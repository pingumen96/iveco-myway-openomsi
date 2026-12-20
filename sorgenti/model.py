"""Iveco MyWay 12 m - model built from scratch. Writes Model/*.o3d"""
import sys, os
from geo import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
MS = {}
def M(name, pivot=None):
    if name not in MS: MS[name] = Mesh(name, pivot)
    return MS[name]

# ---------------------------------------------------------------- body surface
# quote dalla scheda GTT IL12: 12000 x 2550 x 3090, passo 6150, sbalzi 2500/3350, carreggiate 2035/1815
Z0 = .02; A = lambda z: round(z - Z0, 4)
W = 1.275; YF, YR = 6.0, -6.0; AX0, AX1 = 3.50, -2.65; RA = .56; ZC = .51; ZCB = ZC - Z0; FLOOR = .86
DF, PF, DR, PR = .42, 2.8, .22, 3.6
D1 = (4.71, 5.55); D2 = (-1.67, -.32); DZ = (A(.28), A(2.44))
def lerp(z, *kv): return np.interp(z + Z0, [k for k, _ in kv], [v for _, v in kv])
def wz(z): return lerp(z, (.28, 1.260), (.50, 1.275), (1.53, 1.275), (2.747, 1.243))
def yfz(z): return lerp(z, (.28, 5.935), (.36, 5.982), (.50, 6.0), (.80, 6.0), (.86, 5.992), (.90, 5.968), (.97, 5.955), (1.33, 5.955), (2.22, 5.945), (2.55, 5.928), (2.747, 5.89))
def yrz(z): return lerp(z, (.28, -5.94), (.36, -5.975), (.50, -6.0), (1.75, -6.0), (2.03, -5.99), (2.44, -5.95), (2.747, -5.88), (3.0, -5.80), (3.09, -5.74))
def front_y(x, w, yf, d=DF): return yf - d * (1 - (1 - min(1, abs(x) / w) ** PF) ** (1 / PF))
def rear_y(x, w, yr, d=DR): return yr + d * (1 - (1 - min(1, abs(x) / w) ** PR) ** (1 / PR))

WINL = [(-4.44, -3.54), (-3.48, -1.75), (-1.69, .11), (.17, 2.17), (2.23, 4.22)]      # left
WINR = [(-4.44, -3.54), (-3.48, -1.74), (-.25, .11), (.17, 2.17), (2.23, 4.22), (4.28, 4.64)]     # right
WTAIL = (-5.55, -4.44); WIND = (4.34, 5.58)   # last window (above the body wedge), driver's window
ZW = (A(1.53), A(2.73)); ZH = (A(2.40), A(2.44)); ZD = (A(1.33), A(2.40)); ZT = A(2.747); ZK = A(2.03)
xf = [W * v for v in (0, .12, .25, .40, .55, .68, .78, .86, .92, .950, .975, .988, .996)]
xr = [W * v for v in (0, .2, .4, .6, .75, .847, .90, .94, .97, .985, .995)]
ys = {-5.72, 5.58, -5.0, 4.75, 5.0, 5.25, -5.78 + .0}
VANI = {('L', 0): (-.08, 1.30), ('L', 1): (1.32, 2.88), ('R', 0): (.42, 1.95), ('R', 1): (1.97, 2.88)}; ZV = A(.878)
for a, b in WINL + WINR + [WIND, WTAIL, D1, D2] + list(VANI.values()): ys |= {a, b}
for ax in (AX0, AX1):
    ys |= {ax - RA, ax + RA, ax - RA * .9995, ax + RA * .9995} | {ax + RA * cos(radians(t)) for t in range(12, 180, 12)}
ys = np.array(sorted(ys)); keep = [0]
for i in range(1, len(ys)):
    if ys[i] - ys[keep[-1]] > 2e-4: keep.append(i)
ys = ys[keep]
NR, NS, NF = len(xr), len(ys), len(xf); NH = NR + NS + NF
zl = [A(v) for v in (.28, .30, .36, .50, .66, .80, .878, .90, .97, 1.10, 1.22, 1.33, 1.385, 1.53, 1.75, 2.03, 2.22, 2.40, 2.44, 2.55, 2.60, 2.66, 2.73, 2.747)]; NZ = len(zl)
th = [radians(t) for t in (12, 24, 36, 48, 60, 72, 82, 90)]; RF = .30; RI, RH = .20, .205     # roof: rounding at the windscreen, width and height of the side rounding (from five photos: flat from end to end, no rise at the front)
def dome(y): return float(np.interp(y, (-4.6, -4.1), (.105, RH)))      # lower where the raised tail covers it
def domei(y): return min(RH, .105 + float(np.interp(y, (4.50, 4.74, 5.30), (0, .045, .135))))      # ceiling
def archz(y):
    for ax in (AX0, AX1):
        if abs(y - ax) < RA * .9998: return ZCB + sqrt(max(0, RA ** 2 - (y - ax) ** 2))
    return zl[0] + .06 * float(np.clip((-4.7 - y) / 1.0, 0, 1))
def half(j, RI=RI, dome=dome):
    """right half outline, rear centre -> front centre, at level j"""
    if j < NZ: z = zl[j]; k = kf = 0; zz = z
    else: t = th[j - NZ]; k = RI * (1 - cos(t)); kf = RF * (1 - cos(t)); zz = ZT; z = None
    w, f, r = wz(zz) - k, yfz(zz) - kf * 1.25, yrz(zz) + kf; out = []; sc = w / W; hz = (lambda y: z) if j < NZ else (lambda y: ZT + dome(y) * sin(t))
    tail = lambda zq: zq if zq >= 1.28 else zl[0] + .06 + (zq - zl[0]) / (1.28 - zl[0]) * (1.22 - zl[0])
    for x in xr: out.append((x * sc, rear_y(x * sc, w, r), tail(z) if j < NZ else hz(-5.9)))
    for y in ys:
        yy = float(np.clip(y, r + DR + .002, f - DF - .002)) if j >= NZ else y; zb = archz(y); zv = hz(yy) if j >= NZ else z if z >= 1.28 else zb + (z - zl[0]) / (1.28 - zl[0]) * (1.28 - zb)
        out.append((wz(zv) if j < NZ else w, yy, zv))
    for x in xf[::-1]: out.append((x * sc, front_y(x * sc, w, f), hz(5.9)))
    return out
J = NZ + len(th)
def anello(**k):
    """full ring of points, closed at rear centre, with its normals"""
    H = np.array([half(j, **k) for j in range(J)]).transpose(1, 0, 2); G = np.concatenate([H, (H * [-1, 1, 1])[::-1][1:]]); n = len(G)          # [i, j, 3]
    di = np.gradient(G, axis=0); di[0] = di[-1] = G[1] - G[-2]; dj = np.gradient(G, axis=1); dj[:, NZ - 1] = G[:, NZ] - G[:, NZ - 2]; N = np.cross(di, dj)
    for i in range(n):                                       # arch columns: use the plain side normal
        if NR <= (i if i < NH else n - 1 - i) < NR + NS: N[i, :NZ] = [(1 if i < NH else -1, 0, .02)] * NZ
    return H, G, N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
H, G, N = anello(); NI = len(G); _, GI, NN_ = anello(RI=.30, dome=domei)         # outside, ceiling

# ---------------------------------------------------------------- livery atlas (metres -> uv), 4096 x 4096, 330 px/m
PX = 330; TS = 4096
def uv_side(p, right):
    u = ((p[..., 1] + 6.1) if right else (6.1 - p[..., 1])) * PX + 8; v = (3.2 - p[..., 2]) * PX + (4 if right else 1064)
    return np.stack([u, v], -1) / TS
def uv_end(p, front):
    u = ((1.28 - p[..., 0]) * PX + 8) if front else ((p[..., 0] + 1.28) * PX + 900); return np.stack([u, (3.2 - p[..., 2]) * PX + 2128], -1) / TS
def uv_roof(p): return np.stack([(p[..., 1] + 6.1) * PX + 8, (1.28 - p[..., 0]) * PX + 3200], -1) / TS
BODY, INT, BLK = 'mw_livrea.dds', 'mw_parete.dds', 'mw_nero.dds'

def zone(i):  # quad column -> section
    ih = i if i < NH - 1 else NI - 2 - i; right = i < NH - 1
    if ih < NR: return 'rear', ih, right
    if ih < NR + NS - 1: return 'side', ih - NR, right
    return 'front', NF - 1 - (ih - NR - NS + 1), right      # 0 = centre .. NF-1 = corner
def inr(a, b, R): return a >= R[0] - 1e-3 and b <= R[1] + 1e-3
def cell(i, j):
    """what a cell of the shell is: body / glass name / door hole / hopper bar"""
    k, n, right = zone(i)
    if j >= NZ - 1: return 'body'
    z0, z1 = zl[j], zl[j + 1]
    if k == 'side':
        y0, y1 = ys[n], ys[n + 1]
        for (q, m), R_ in VANI.items():
            if (q == 'R') == right and inr(y0, y1, R_) and inr(z0, z1, (A(.30), ZV)): return f'vano_{q}{m}'
        if right:
            for D in (D1, D2):
                if inr(y0, y1, D) and inr(z0, z1, DZ): return 'door'
        for w in (WINR if right else WINL):
            if inr(y0, y1, w) and inr(z0, z1, ZW): return 'bar' if inr(z0, z1, ZH) else 'gside'
        if inr(y0, y1, WTAIL) and inr(z0, z1, (ZK, ZW[1])): return 'bar' if inr(z0, z1, ZH) else 'gside'
        if not right and inr(y0, y1, WIND) and inr(z0, z1, ZD) and (y0 > 4.74 or z0 > A(1.52)): return 'gscorre' if y0 > 4.99 else 'gside'
    if k == 'front' and n <= 8 and inr(z0, z1, (A(1.385), A(2.73))): return 'gfront'
    if k == 'rear' and n <= 4 and inr(z0, z1, (A(2.03), A(2.60))): return 'grear'
    return 'body'
C = [[cell(i, j) for j in range(J - 1)] for i in range(NI - 1)]
T_ = .055; Q = GI - NN_ * T_; Q[..., 2] = np.where(GI[..., 2] > ZT + .001, GI[..., 2] - .045, GI[..., 2])
def emit(mesh, cells, surf, nrm, uvf, mat, flip=False):
    """shared-vertex patch from grid cells"""
    idx = {}; P = []; Nn = []; T = []
    for i, j in cells:
        q = []
        for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
            if (a, b) not in idx: idx[a, b] = len(P); P.append(surf[a, b]); Nn.append(nrm[a, b])
            q.append(idx[a, b])
        T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    if not P: return
    P = np.array(P); Nn = np.array(Nn); T = np.array(T)
    if flip: T = T[:, ::-1]; Nn = -Nn
    mesh.add(P, Nn, uvf(P), T, mat)
allc = [(i, j) for i in range(NI - 1) for j in range(J - 1)]
def sect(i):
    k, n, r = zone(i)
    if k == 'front' and n >= NF - 5: return 'side', r
    if k == 'rear' and n >= NR - 3: return 'side', r
    return k, r
def group(test):
    g = {}
    for i, j in allc:
        if test(i, j): k, r = sect(i); g.setdefault('roof' if j >= NZ + 2 else (k + ('R' if r else 'L') if k == 'side' else k), []).append((i, j))
    return g
UVF = {'sideR': lambda p: uv_side(p, True), 'sideL': lambda p: uv_side(p, False), 'front': lambda p: uv_end(p, True), 'rear': lambda p: uv_end(p, False), 'roof': uv_roof}
# the ring runs rear -> right -> front: di x dj points outward
for g, c in group(lambda i, j: C[i][j] in ('body', 'bar')).items(): emit(M('carrozzeria'), c, G, N, UVF[g], BODY)
VANO = {}
for (q, m), R_ in VANI.items():                                  # door with its inner face, and the dark bay behind it
    c = [(i, j) for i, j in allc if C[i][j] == f'vano_{q}{m}']; n_ = 'sportello_' + ('sx' if q == 'L' else 'dx') + '_' + ('post', 'ant')[m]; emit(M(n_), c, G, N, UVF['side' + q], BODY); emit(M(n_), c, G - N * .022, N, lambda p: p[..., 1:] * 2, 'mw_grigio.dds', flip=True); sx = 1 if q == 'R' else -1; x_ = sx * float(wz(ZV)); VANO[n_] = (x_, sum(R_) / 2, ZV)
    xa, xb, ya, yb, za, zb_ = sorted((sx * .30, sx * 1.235)) + list(R_) + [A(.315), A(.862)]
    for P_ in (((xa, ya, za), (xb, ya, za), (xb, yb, za), (xa, yb, za)), ((xa, yb, zb_), (xb, yb, zb_), (xb, ya, zb_), (xa, ya, zb_)), ((xa, ya, za), (xa, ya, zb_), (xb, ya, zb_), (xb, ya, za)), ((xa, yb, za), (xb, yb, za), (xb, yb, zb_), (xa, yb, zb_)), *([((xa, ya, za), (xa, yb, za), (xa, yb, zb_), (xa, ya, zb_))] if sx > 0 else [((xb, yb, za), (xb, ya, za), (xb, ya, zb_), (xb, yb, zb_))])): M('vani').quad(*P_, 'mw_montante.dds', two=True)
    for yv in (R_[0] + .30, R_[1] - .30): M('vani').box((xa, yv - .012, za), (xb, yv + .012, za + .008), 'mw_grigio.dds', skip='-z')
iw = lambda p: np.stack([p[..., 1] + p[..., 0], 1 - p[..., 2]], -1); ic = lambda p: np.stack([p[..., 1], p[..., 0]], -1)
for tx_, te_ in ((INT, lambda i, j: zl[j] < A(1.52) and C[i][j] == 'body'), ('mw_montante.dds', lambda i, j: zl[j] >= A(1.52) or C[i][j] == 'bar')): emit(M('interno'), [(i, j) for i, j in allc if C[i][j] in ('body', 'bar') and .60 < zl[min(j, NZ - 1)] < ZT - .001 and zone(i)[0] != 'front' and te_(i, j)], Q, N, iw, tx_, flip=True)
emit(M('interno'), [(i, j) for i, j in allc if zone(i)[0] == 'front' and C[i][j] == 'body' and .60 < zl[min(j, NZ - 1)] < ZT - .001], Q, N, iw, BLK, flip=True)
emit(M('interno'), [(i, j) for i, j in allc if j >= NZ - 1 and C[i][j] == 'body'], Q, N, ic, 'mw_soffitto.dds', flip=True)
gin = G - N * .006; pg = lambda p: np.stack([(1.30 - p[..., 0]) / 2.60, (A(2.75) - p[..., 2]) / 1.44], -1); pl = lambda p: np.stack([p[..., 1] * .4 + p[..., 0] * .4, 1 - p[..., 2] * .4], -1)
for g, mname in (('gside', 'vetri'), ('gscorre', 'finestrino'), ('gfront', 'parabrezza'), ('grear', 'vetri')):
    c = [(i, j) for i, j in allc if C[i][j] == g]
    tx = 'mw_vetro_ant.dds' if g == 'gfront' else 'mw_vetro.dds'
    off_ = .014 if g == 'gscorre' else 0; emit(M(mname + '_est'), c, gin - N * off_, N, pg if g == 'gfront' else pl, tx); emit(M(mname + '_int'), c, G - N * (.012 + off_), N, pl, 'mw_vetro_int.dds', flip=True)
# rain: a film on each side of the bus, both faces of the glass in one mesh (the scripts fade it in, the game draws its own drops on it)
FILM = lambda p: np.stack([p[..., 1] + p[..., 0], 2 - p[..., 2]], -1)
for nm, te_ in (('pioggia_ant', lambda i, j: C[i][j] == 'gfront'), ('pioggia_fin', lambda i, j: C[i][j] == 'gscorre'), ('pioggia_post', lambda i, j: C[i][j] == 'grear'), ('pioggia_sx', lambda i, j: C[i][j] == 'gside' and not zone(i)[2]), ('pioggia_dx', lambda i, j: C[i][j] == 'gside' and zone(i)[2])):
    c = [(i, j) for i, j in allc if te_(i, j)]; off_ = .014 if nm == 'pioggia_fin' else 0; t_ = 'mw_pioggia.dds'
    emit(M(nm), c, G - N * (off_ - (.004 if off_ else .003)), N, FILM, t_); emit(M(nm), c, G - N * (.016 + off_), N, FILM, t_, flip=True)
# reveals between outer and inner skins
hole = lambda i, j: C[i][j] not in ('body', 'bar')
for i, j in allc:
    if not hole(i, j): continue
    for (di_, dj_), (a, b) in {(-1, 0): ((i, j), (i, j + 1)), (1, 0): ((i + 1, j + 1), (i + 1, j)), (0, -1): ((i + 1, j), (i, j)), (0, 1): ((i, j + 1), (i + 1, j + 1))}.items():
        ni, nj = (i + di_) % (NI - 1), j + dj_
        if nj < 0 or (nj < J - 1 and hole(ni, nj) and C[ni][nj] == C[i][j]): continue
        M('interno').quad(G[a], G[b], Q[b], Q[a], BLK)
# roof cap and ceiling cap
YBOT = (2.05, -1.35); top, topi = H[:, -1], Q[:NH, -1]
def cap(T0, crown):
    """closes the roof between the two edges; extra rows and columns at the hatches. Returns points and the mask of open cells"""
    T = [T0[0]]
    for a, b in zip(T0, T0[1:]):
        T += [a + (b - a) * (v - a[1]) / (b[1] - a[1]) for v in sorted(y + d for y in YBOT for d in (-.30, .30)) if a[1] + 1e-3 < v < b[1] - 1e-3]; T.append(b)
    T = np.array(T); s = np.array(sorted([-1, -.9, -.75, -.6, -.2, 0, .2, .6, .75, .9, 1] + [-.36 / T[len(T) // 2, 0], .36 / T[len(T) // 2, 0]])); P = np.zeros((len(T), len(s), 3)); x = T[:, :1]
    P[..., 0] = x * s; P[..., 1] = T[:, 1:2]; P[..., 2] = T[:, 2:3] + crown * (x / .95) ** 2 * (1 - s ** 2); my = (P[1:, 0, 1] + P[:-1, 0, 1]) / 2; mx = np.abs(P[len(T) // 2, 1:, 0] + P[len(T) // 2, :-1, 0]) / 2
    return P, np.any([np.abs(my - y) < .30 for y in YBOT], axis=0)[:, None] & (mx < .36)[None]
def capgrid(mesh, P, aperto, mat, UV, Nn, flip=False):
    n, m = P.shape[:2]; J_ = np.arange(n * m).reshape(n, m); k = ~aperto; a, b, c, d = J_[:-1, :-1][k], J_[1:, :-1][k], J_[1:, 1:][k], J_[:-1, 1:][k]; T = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); mesh.add(P, -Nn if flip else Nn, UV, T[:, ::-1] if flip else T, mat)
P, ap = cap(top, .012); capgrid(M('carrozzeria'), P, ap, BODY, uv_roof(P), -(np.broadcast_to(np.array([0, 0, 1.0]), P.shape) + P * [.12, 0, 0]), True)
P, ap = cap(topi, .0); capgrid(M('interno'), P, ap, 'mw_soffitto.dds', ic(P), np.broadcast_to(np.array([0, 0, -1.0]), P.shape))

# ---------------------------------------------------------------- helpers on the surface
def S(side, a, z, off=0.0):
    """point + normal: side 'F'/'B' a=x, 'R'/'L' a=y"""
    w, yf, yr = wz(z), yfz(z), yrz(z)
    if side in 'FB':
        f = (lambda x: front_y(x, w, yf)) if side == 'F' else (lambda x: rear_y(x, w, yr))
        e = 1e-3; t = (f(min(a + e, w - 1e-4)) - f(max(a - e, 1e-4 - w))) / (min(a + e, w - 1e-4) - max(a - e, 1e-4 - w)); g = 1 if side == 'F' else -1
        n = np.array([-t * g, g, 0.0]); n /= np.linalg.norm(n); p = np.array([a, f(a), z])
    else: n = np.array([1.0 if side == 'R' else -1.0, 0, 0]); p = np.array([n[0] * w, a, z])
    return p + n * off, n
def patch(mesh, side, a0, a1, z0, z1, off, mat, uv=None, n=8, m=2, edge=True):
    """curved sticker; u runs left->right as seen from outside"""
    if side in 'FL': a0, a1 = a1, a0
    P = np.zeros((n + 1, m + 1, 3)); Nn = np.zeros_like(P); al = np.linspace(a0, a1, n + 1)
    if side in 'FB':
        fa = np.linspace(a0, a1, 400); q = np.array([S(side, a, (z0 + z1) / 2)[0][:2] for a in fa]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; al = np.interp(np.linspace(0, L[-1], n + 1), L, fa)
    for i, a in enumerate(al):
        for j, z in enumerate(np.linspace(z0, z1, m + 1)): P[i, j], Nn[i, j] = S(side, a, z, off)
    u0, v0, u1, v1 = uv or (0, 0, 1, 1)
    UV = np.stack(np.meshgrid(np.linspace(u0, u1, n + 1), np.linspace(v1, v0, m + 1), indexing='ij'), -1)
    mesh.grid(P, mat, UV, Nn)
    if edge and off > .004:
        for Ae, B in ((P[:, 0], 1), (P[:, -1], -1)):
            b = Ae - Nn[:, 0] * off
            for i in range(n): q = (Ae[i], b[i], b[i + 1], Ae[i + 1]); mesh.quad(*(q if B > 0 else q[::-1]), BLK)
        for A, Nk, B in ((P[0], Nn[0], 1), (P[-1], Nn[-1], -1)):
            b = A - Nk * off
            for j in range(m): q = (b[j], A[j], A[j + 1], b[j + 1]); mesh.quad(*(q if B < 0 else q[::-1])[::-1], BLK)
# outline of the black windscreen surround, unrolled from three photographs: s = distance along the skin from the centre line
_fg = G[NR + NS - 14:NH][::-1]; _fs = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_fg[:, 8], axis=0), axis=1))]
def FP(s, z):
    i = int(np.clip(np.searchsorted(_fs, s) - 1, 0, len(_fs) - 2)); t = (s - _fs[i]) / (_fs[i + 1] - _fs[i]); c = _fg[i] * (1 - t) + _fg[i + 1] * t; return [float(np.interp(z, c[:, 2], c[:, k])) for k in (0, 1)] + [float(z)]
_c = np.linspace(0, pi / 2, 26); BOCCA = [FP(s, A(1.187)) for s in (0, .3, .6, .9)] + [FP(.96 + .302 * sin(a) ** .9, A(1.187 + .208 * (1 - cos(a) ** .9))) for a in _c] + [FP(1.262, A(z)) for z in (1.6, 1.9, 2.2, 2.45)] + [FP(1.262 - .33 * (1 - cos(a) ** .9), A(2.58) + (A(2.905) - A(2.58)) * sin(a) ** .9) for a in _c] + [FP(s, A(2.905)) for s in (.7, .4, .2, 0)]
# ---------------------------------------------------------------- exterior details
ext = M('esterni')
# headlamps: inner black panel, clear lens, amber indicator round the corner; fog lamps; rear clusters round the corner
# front measured on three photos (bundle of cameras, scale from the 360 mm plate): housing .564-.744 m above ground, lens .757-1.104 m from the axis
HX = (.630, 1.222); HZ = (A(.564), A(.744)); RX = (1.085, 1.268); RZ = (A(.755), A(1.315)); FGX = (.895, 1.047); FGZ = (A(.351), A(.434))
_fa = np.linspace(*HX, 600); _q = np.array([S('F', a, HZ[0])[0][:2] for a in _fa]); _L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_q, axis=0), axis=1))]; LH = float(_L[-1]); SX = lambda x: float(np.interp(x, _fa, _L))
FARO = dict(L=LH, H=HZ[1] - HZ[0], z1=HZ[1] + Z0, **{k: SX(x) for k, x in dict(pan=.745, l0=.757, l1=1.104, i0=1.112, i1=1.206).items()})
FRONTI = {1: [(y, A(.770)) for y in (4.08, 1.08, -1.87, -3.43, -5.36)], -1: [(y, A(.770)) for y in (4.12, 1.08, -1.93, -3.56)] + [(-5.37, A(.785))]}        # side marker lamps, below the rub strip (measured on photos); the last one on the left sits on the engine louvre
def HL(sx, x0, x1, z0, z1, mesh, off=.010, tex='mw_fari_ant_on.dds', n=10, edge=False):
    """piece of the headlamp unit between two distances from the axis; the picture is drawn in metres along the surface"""
    u0, u1 = SX(x0) / LH, SX(x1) / LH; v0, v1 = (HZ[1] - A(z1)) / (HZ[1] - HZ[0]) / 2, (HZ[1] - A(z0)) / (HZ[1] - HZ[0]) / 2
    patch(M(mesh), 'F', *sorted((sx * x0, sx * x1)), A(z0), A(z1), off, tex, (u0, v0, u1, v1) if sx < 0 else (u1, v0, u0, v1), n=n, edge=edge)
MX, MXZ = {1: (4.24, A(1.38)), -1: (4.105, A(1.30))}, .055
for sx in (-1, 1):
    HL(sx, *HX, .564, .744, 'esterni', .006, 'mw_fari_ant.dds', 24, True)
    patch(ext, 'F', *sorted((sx * FGX[0], sx * FGX[1])), *FGZ, .004, 'mw_fari_ant.dds', (0, .5, .4, 1) if sx < 0 else (.4, .5, 0, 1), n=6, edge=False)
    patch(ext, 'B', *sorted((sx * RX[0], sx * RX[1])), *RZ, .010, 'mw_fari.dds', (.5, .5, .75, 1) if sx < 0 else (1, .5, .75, 1), n=12)
    patch(ext, 'B', *sorted((sx * .90, sx * .985)), A(.53), A(.565), .006, 'mw_fari.dds', (.76, .26, .99, .34), n=2)
    for y, z in FRONTI[sx]: patch(ext, 'R' if sx > 0 else 'L', y - .04, y + .04, z - .018, z + .018, .022, 'mw_fari.dds', (.76, .01, .99, .09), n=1, m=1)
    y, z = MX[sx]; patch(ext, 'R' if sx > 0 else 'L', y - MXZ, y + MXZ, z - .022, z + .022, .022, 'mw_fari.dds', (.76, .01, .99, .09), n=1, m=1)
RL = lambda sx, v0, v1, mesh: patch(M(mesh), 'B', *sorted((sx * RX[0], sx * RX[1])), RZ[1] - (RZ[1] - RZ[0]) * (v1 - 512) / 512, RZ[1] - (RZ[1] - RZ[0]) * (v0 - 512) / 512, .013, 'mw_fari_on.dds', (.5, v0 / 1024, .75, v1 / 1024) if sx < 0 else (1, v0 / 1024, .75, v1 / 1024), n=12, edge=False)
for sx, q in ((-1, 'sx'), (1, 'dx')):
    HL(sx, .757, 1.104, .584, .715, 'luce_anabb'); HL(sx, .757, .868, .584, .715, 'luce_fern', .012); HL(sx, .880, .930, .588, .612, 'luce_pos', .013, n=3); HL(sx, 1.112, 1.206, .572, .726, 'luce_freccia_' + q, n=6)
    RL(sx, 516, 638, 'luce_freccia_' + q); RL(sx, 644, 764, 'luce_pos'); RL(sx, 770, 892, 'luce_stop')       # amber / tail / brake / (left: rear fog, right: reverse)
    RL(sx, 898, 1019, 'luce_retro' if sx > 0 else 'luce_nebbia')
    for y, z in FRONTI[sx]: patch(M('luce_pos'), 'R' if sx > 0 else 'L', y - .04, y + .04, z - .018, z + .018, .025, 'mw_fari_on.dds', (.76, .01, .99, .09), n=1, m=1, edge=False)
    y, z = MX[sx]; patch(M('luce_freccia_' + q), 'R' if sx > 0 else 'L', y - MXZ, y + MXZ, z - .022, z + .022, .025, 'mw_fari_on.dds', (.76, .01, .99, .09), n=1, m=1, edge=False)
# roof marker lamps
_rp = np.concatenate([G[:, NZ - 1:].reshape(-1, 3), cap(top, .012)[0].reshape(-1, 3)]); roofz = lambda x, y: float(_rp[np.hypot(_rp[:, 0] - x, _rp[:, 1] - y).argsort()[:3], 2].mean())
for x in (-.98, .98): z_ = roofz(x, 5.40); ext.box((x - .032, 5.375, z_ - .02), (x + .032, 5.425, z_ + .028), BLK)
# plates: 360 x 110 mm in front, 520 x 110 mm behind; the coloured bands sit in the picture of the marks (province changes with the livery)
for sd, k, hw, tw in (('F', A(.558), .180, .128), ('B', A(.568), .260, .213)):
    patch(ext, sd, -hw - .006, hw + .006, k - .061, k + .061, .006, BLK, n=4); u = (0, .0, 1, .5) if sd == 'F' else (0, .5, 1, 1)
    patch(M('targa'), sd, -hw, hw, k - .055, k + .055, .010, 'mw_targa.dds', u, n=4, edge=False)
    patch(M('targa_txt_' + sd.lower()), sd, -tw, tw, k - .042, k + .042, .013, 'mw_testo.dds', n=4, edge=False)
# marks: one picture per livery (4096 x 2048), drawn in metres on these areas
DEC = {'F': ('F', -1.0, 1.0, .670, 1.165, 0, 0, 2000, 495, .0035, 24, 16), 'B': ('B', -1.06, 1.06, 1.17, 1.90, 2060, 0, 3968, 657, .004, 12, 3), 'R': ('R', .16, 4.66, .90, 1.50, 0, 690, 4050, 1230, .004, 1, 1), 'L': ('L', -.26, 4.22, .90, 1.50, 0, 1250, 4032, 1790, .004, 1, 1),
       'TR': ('R', -5.74, -4.96, 1.55, 1.81, 0, 1806, 702, 2040, .004, 1, 2), 'TL': ('L', -5.74, -4.96, 1.55, 1.81, 720, 1806, 1422, 2040, .004, 1, 2), 'PF': ('F', -.180, .180, .503, .613, 1450, 1830, 2098, 2028, .0115, 4, 2), 'PB': ('B', -.260, .260, .513, .623, 2120, 1830, 3056, 2028, .0115, 4, 2)}
for k, (sd, a0, a1, z0, z1, x0, y0, x1, y1, of, n, m) in DEC.items(): patch(M('decalc'), sd, a0, a1, A(z0), A(z1), of, 'mw_decal.dds', (x0 / 4096, y0 / 2048, x1 / 4096, y1 / 2048), n=n, m=m, edge=False)
# fleet number: place and colour follow the livery (variable mw_num_pos)
NUM = {'0': (-.94, -.58, 1.035, 1.115), '1': (-.97, -.55, .985, 1.095), '2': (.47, .83, .985, 1.085), '3': (.985, 1.160, .780, .870), '4': (-1.160, -.985, 1.050, 1.130), '5': (-.58, -.24, .577, .652)}
for k, (x0, x1, z0, z1) in NUM.items(): patch(M('numero_' + k), 'F', x0, x1, A(z0), A(z1), .006, 'mw_testo.dds', n=6, m=3, edge=False)
for k in '0124': patch(M('numero_' + k), 'B', *((.58, .96, A(1.615), A(1.70)) if k == '1' else (-.98, -.62, A(1.535), A(1.615))), .006, 'mw_testo.dds', n=3, edge=False)
# louvres: above door and driver's window, engine (left: tail corner; right: behind the wheel), black scoops under the belt
G8 = lambda w, h: (0, 0, w, h)
for sd in 'RL': patch(ext, sd, 4.76, 5.30, A(2.535), A(2.695), .007, 'mw_griglia.dds', (0, .0, 1, .75), n=1, m=1)
def lamelle(sd, y0, y1, z0, z1, n, k=5):
    """engine louvre: n blades in the colour of the body (they carry the livery), leaning out at the bottom, over a dark opening"""
    patch(ext, sd, y0, y1, A(z0), A(z1), .003, BLK, n=k, m=2, edge=False); h = (z1 - z0) / n; Y = np.linspace(y0, y1, k + 1); rt = sd == 'R'; q = lambda y, z, o: S(sd, y, A(z), o)[0]
    for j in range(n):
        zt = z1 - j * h; zb = zt - .56 * h
        for a, b in zip(Y, Y[1:]):
            for (za, oa), (zc, oc), mt in (((zt, .004), (zb, .013), BODY), ((zb, .013), (zb - .004, .003), BLK)):
                p = np.array([q(a, zc, oc), q(b, zc, oc), q(b, za, oa), q(a, za, oa)]); nn = S(sd, (a + b) / 2, A(zt))[1] + [0, 0, .10 if mt == BODY else -1]; nn = nn / np.linalg.norm(nn)
                ext.add(list(p), [nn] * 4, uv_side(p, rt), [(0, 1, 2), (0, 2, 3)] if rt else [(0, 2, 1), (0, 3, 2)], mt)
lamelle('L', -5.72, -5.06, .425, 1.030, 14); lamelle('R', -4.86, -3.70, .385, .835, 13)
for sx, sd in ((1, 'R'), (-1, 'L')):
    q = [S(sd, y, z, .004)[0] for y, z in ((-5.74, A(1.335)), (-5.08, A(1.335)), (-5.27, A(1.470)), (-5.74, A(1.470)))]; ext.quad(*(q if sx > 0 else q[::-1]), 'mw_rete.dds', [((p[1] + 5.8) * 14, p[2] * 14) for p in (q if sx > 0 else q[::-1])])
# raised rear roof (cooling pod), height 3.09 m, full width
def wp(z): t = np.clip((z - A(2.70)) / .39, 0, 1); return 1.2445 - .15 * (1 - sqrt(1 - t ** 3.6))
ZP = [A(v) for v in (2.70, 2.76, 2.845, 2.90, 2.95, 3.0, 3.035, 3.06, 3.077, 3.087, 3.09)]
YP = lambda z: lerp(z, (2.70, -3.22), (2.93, -3.26), (2.96, -3.32), (3.0, -3.46), (3.05, -3.70), (3.077, -3.90), (3.09, -4.10))
xp = [0, .25, .5, .7, .82, .90, .95, .98, .995]; sy = np.linspace(0, 1, 14)
def podring(z):
    w, yr = wp(z), yrz(z) + .10 * (1 - sqrt(max(0, 1 - np.clip((z - A(3.0)) / .09, 0, 1) ** 2))); yf = YP(z); o = [(x * w, rear_y(x * w, w, yr) - .008 * (1 - x ** 6), z) for x in xp]; a, b = yr + DR + .01, yf - .13      # the rear panel stands 8 mm proud of the body
    o += [(w, a + (b - a) * t, z) for t in sy]; o += [(x * w, yf - .12 * (1 - (1 - x ** 3) ** (1 / 3)), z) for x in xp[::-1]]; return o
Hp = np.array([podring(z) for z in ZP]).transpose(1, 0, 2); Gp = np.concatenate([Hp, (Hp * [-1, 1, 1])[::-1][1:]]); ni = len(Gp); di = np.gradient(Gp, axis=0); di[0] = di[-1] = Gp[1] - Gp[-2]; Np = np.cross(di, np.gradient(Gp, axis=1)); Np /= np.maximum(np.linalg.norm(Np, axis=2, keepdims=True), 1e-9); nh = len(Hp)
g = {}
for i in range(ni - 1):
    ih = i if i < nh - 1 else ni - 2 - i; r_ = i < nh - 1
    for j in range(len(ZP) - 1):
        if j < 2 and ih >= len(xp) + len(sy) + 2: continue                   # under the roof skin: would show below the ceiling
        k = 'rear' if ih < 6 else 'roof' if ih >= len(xp) + len(sy) - 1 or j >= 7 else 'sideR' if r_ else 'sideL'; g.setdefault(k, []).append((i, j))
for k, c in g.items(): emit(M('carrozzeria'), c, Gp, Np, UVF[k], BODY)
K_ = 8; s_ = np.linspace(-1, 1, K_ + 1); P = np.zeros((nh, K_ + 1, 3))
for i in range(nh): P[i, :, 0] = Hp[i, -1, 0] * s_; P[i, :, 1] = Hp[i, -1, 1]; P[i, :, 2] = Hp[i, -1, 2]
M('carrozzeria').grid(P, BODY, uv_roof(P), N=np.broadcast_to(np.array([0, 0, 1.0]), P.shape), flip=True)
for sx in (-1, 1):                                                       # red marker lamps on the upper rear corners
    xm = wp(A(3.0)); lo, hi = sorted((sx * (xm - .03), sx * (xm + .004))); ext.box((lo, -5.70, A(2.978)), (hi, -5.63, A(3.032)), BLK)
    for m_, t_, e_ in ((ext, 'mw_fari.dds', .020), (M('luce_pos'), 'mw_fari_on.dds', .022)):
        lo, hi = sorted((sx * (xm + .002), sx * (xm + e_))); i_ = e_ - .020; m_.box((lo, -5.693 - i_, A(2.984) - i_), (hi, -5.637 + i_, A(3.026) + i_), t_, scale=None, uv=((.78, .275), (.97, .275), (.97, .325), (.78, .325)))
for sx in (-1, 1):                                                       # pod louvres
    q = [np.array([sx * (wp(z) + .006), y, z]) for y, z in ((-5.14, A(2.845)), (-4.02, A(2.845)), (-3.99, A(2.900)), (-4.36, A(3.018)), (-5.03, A(3.018)))]; c = np.mean(q, axis=0); q = q if sx > 0 else q[::-1]; uv = [(((p[1] + 5.1) / 1.05), (A(3.03) - p[2]) / .195 * .75) for p in q + [c]]
    n_ = np.array([sx, 0, .25]); ext.add(q + [c], [n_] * 6, uv, [(5, k, (k + 1) % 5) for k in range(5)], 'mw_griglia.dds')
# roof hatches, gutter
# underbody, bumpers' inside, arch liners
XB = {AX0: .66, AX1: .53}                                 # inner side of the wheel houses
for a, b in ((-5.70, AX1 - RA), (AX1 + RA, AX0 - RA), (AX0 + RA, 5.50)): ext.box((-1.2, a, A(.30)), (1.2, b, A(.36)), BLK, skip='+z')
for ax in (AX0, AX1):
    for sx in (-1, 1):
        t = np.linspace(-.28, pi + .28, 25); L = np.zeros((25, 2, 3))
        for i, a in enumerate(t): L[i, 0] = (sx * 1.268, ax + RA * cos(a), ZCB + RA * sin(a)); L[i, 1] = (sx * XB[ax], ax + RA * cos(a), ZCB + RA * sin(a))
        ext.grid(L, BLK, flip=sx < 0); c = np.array([sx * XB[ax], ax, ZCB]); ext.tube([(sx * 1.272, ax + (RA + .006) * cos(a), ZCB + (RA + .006) * sin(a)) for a in np.linspace(-.32, pi + .32, 29)], .013, BLK, 6); ext.box((min(sx * .80, sx * 1.25), ax - RA - .03, A(.16)), (max(sx * .80, sx * 1.25), ax - RA - .015, A(.50)), BLK)
        for i in range(24): q = (c, L[i, 1], L[i + 1, 1]); ext.quad(c, *((L[i, 1], L[i + 1, 1]) if sx > 0 else (L[i + 1, 1], L[i, 1])), c, BLK, two=True)
    ext.tube([(-.95, ax, ZCB), (.95, ax, ZCB)], .09, BLK, 10); ext.box((-.5, ax - RA, .75), (.5, ax + RA, .80), BLK)
ext.tube([(.72, -5.4, .33), (.72, -5.9, .32), (.72, -6.0, .31)], .055, BLK, 12)
import math
EYE = np.array([-.67, 4.58, 2.08]); MIR = {-1: (np.array([-1.405, 5.66, A(2.21)]), (.26, .12, .46), (-.19, -1, -.105)), 1: (np.array([1.41, 6.00, A(2.37)]), (.25, .13, .47), (.16, -1, -.105))}; MYAW = {}   # placed by resection of a GTT photo (posa.py)
for sx, (c, sz, tg) in MIR.items():
    d = c - EYE; d /= np.linalg.norm(d); r = np.array(tg, float); r /= np.linalg.norm(r); n = r - d; n /= np.linalg.norm(n); yaw = math.degrees(atan2(n[0], n[1])) % 360; MYAW[sx] = (yaw, math.degrees(asin(n[2]))); yd = 180 - yaw
    if sx > 0: ext.tube([(1.06, 5.78, A(2.60)), (1.20, 5.88, A(2.635)), (1.325, 5.965, A(2.665)), (1.395, 6.00, A(2.66)), (1.41, 6.01, A(2.58))], [.066, .054, .040, .034, .032], 'mw_plastica_nera.dds', 12)       # broad arm from the front corner
    else: ext.box((-1.285, 5.60, A(2.40)), (-1.235, 5.72, A(2.52)), 'mw_plastica_nera.dds'); ext.tube([(-1.26, 5.66, A(2.475)), (-1.34, 5.665, A(2.485)), (-1.395, 5.67, A(2.47)), (-1.405, 5.67, A(2.42))], [.040, .036, .032, .030], 'mw_plastica_nera.dds', 12)     # short arm on the side, beside the driver's window
    h_ = Mesh('h'); P, Nn = rbox(0, 0, 0, *sz, p=6, n=8, m=8); h_.grid(P, 'mw_plastica_nera.dds', N=Nn); ext.merge(h_, mv(*c) @ rot('z', yd)); ry = radians(yd); rr = np.array([cos(ry), sin(ry), 0]); b = np.array([sin(ry), -cos(ry), 0])
    w = sz[0] / 2 - .020; h = sz[2] / 2 - .024; o = c + b * (sz[1] / 2 + .004); t = np.linspace(0, 2 * pi, 49)[:-1]; e_ = lambda v: np.sign(v) * np.abs(v) ** .34      # glass with rounded corners in a black rim
    R = lambda k, dy: np.array([o + b * dy + rr * (w + k) * e_(np.cos(a)) + np.array([0, 0, (h + k) * e_(np.sin(a))]) for a in t]); G = R(0, 0); fan = [(48, k, (k + 1) % 48) for k in range(48)]
    M('specchio_sx' if sx < 0 else 'specchio_dx').add(np.vstack([G, o]), [b] * 49, [((1 - e_(np.cos(a))) / 2, (1 - e_(np.sin(a))) / 2) for a in t] + [(.5, .5)], fan, 'reflexion0.bmp' if sx < 0 else 'reflexion1.bmp')
    rim = np.stack([R(.007, -.030), R(.007, .001), R(0, .001)], 1); ext.grid(np.vstack([rim, rim[:1]]), 'mw_plastica_nera.dds', closed_u=True, smooth=False)
# wipers (pivoted at their spindles)
for k, (x, xe, b0, b1, of, zb_) in enumerate(((.86, .42, .78, -.387, .022, 1.475), (-.92, -.46, -.80, .363, .034, 1.395))):
    p, n = S('F', x, A(1.237), .035); m = M(f'tergi_{k}'); pts = [p] + [S('F', x + (xe - x) * t, A(1.237 + (zb_ - 1.237) * t), .050)[0] for t in (.35, .7, 1)]
    m.tube(pts, [.018, .015, .012, .010], 'mw_plastica_nera.dds', 8); m2 = M(f'wiperblade_{k}'); m2.tube([S('F', q, A(zb_), of)[0] for q in np.linspace(b0, b1, 11)], .010, BLK, 5); m2.pv = p           # the rubber alone, under the name by which openOMSI looks for it
    m.lathe([(-.03, .0), (-.03, .035), (.02, .03), (.02, 0)], p, BLK, 12, axis='y'); m.pv = p
# Iveco style lettering plate is part of the livery texture
# ---------------------------------------------------------------- wheels (own meshes, modelled at their place)
def wheel(name, x, y, sx, dual):
    m = M(name); c = (0, y, ZC + .0); R = .51
    def prof(p): return [(sx * a, r) for a, r in p]
    fl = sx < 0
    tyre = [(-.145, .30), (-.15, .40), (-.145, .47), (-.12, .505), (.12, .505), (.145, .47), (.15, .40), (.135, .30)]
    for off in ((0, -.33) if dual else (0,)): m.lathe(prof([(x + off + a, r) for a, r in tyre]), c, 'mw_gomma.dds', 36, uv='planar', rad=.51, flip=fl)
    rim = [(x + .135, .30), (x + .125, .285), (x + (.02 if dual else .09), .27), (x + (-.02 if dual else .10), .17), (x + (.06 if dual else .16), .13), (x + (.10 if dual else .18), .10), (x + (.10 if dual else .18), 0.0)]
    m.lathe(prof(rim), c, 'mw_cerchio.dds', 36, rad=.30, flip=fl)
    for k in range(10):
        a = 2 * pi * k / 10; r = .165; b = x + (-.005 if dual else .105); m.lathe(prof([(b, .013), (b + .03, .011), (b + .03, 0)]), (0, y + r * cos(a), ZC + r * sin(a)), 'mw_cerchio.dds', 6, rad=.30, flip=fl)
XW = {0: 1.0175, 1: 1.075}
wheel('ruota_al', XW[0], AX0, -1, False); wheel('ruota_ar', XW[0], AX0, 1, False); wheel('ruota_pl', XW[1], AX1, -1, True); wheel('ruota_pr', XW[1], AX1, 1, True)

# ---------------------------------------------------------------- doors
def leaf(name, y0, y1, hinge_rear, lower):
    m = M(name); g = M(name + '_vetro'); F = .055; Y = [y0 + .006, y0 + F, y1 - F, y1 - .006]; Z = [A(.30), A(.36), A(1.44), A(1.52), A(2.36), A(2.425)] if lower else [A(.30), A(.36), A(.98), A(1.02), A(2.36), A(2.425)]; TH = .038
    p = lambda y, z, d: np.array([wz(z) - .004 - d, y, z])
    for a in range(3):
        for b in range(5):
            pane = a == 1 and b in (1, 3); q = [p(Y[a], Z[b], 0), p(Y[a + 1], Z[b], 0), p(Y[a + 1], Z[b + 1], 0), p(Y[a], Z[b + 1], 0)]; qi = [v - [TH, 0, 0] for v in q]
            if pane and not (b == 1 and lower):
                qq = [v - [.008, 0, 0] for v in q]; uv = ((0, 0), (.4, 0), (.4, .6), (0, .6)); g.quad(*qq, 'mw_vetro.dds', uv); g.quad(*[v - [.004, 0, 0] for v in qq[::-1]], 'mw_vetro_int.dds', uv); fq = [(v[1], 2 - v[2]) for v in q]; g.quad(*[v - [.005, 0, 0] for v in q], 'mw_pioggia.dds', fq); g.quad(*[v - [.015, 0, 0] for v in q[::-1]], 'mw_pioggia.dds', fq[::-1])
                for k in range(4): m.quad(q[(k + 1) % 4], q[k], qi[k], qi[(k + 1) % 4], BLK)
            else:
                uu = uv_side(np.array(q), True); m.add(q, [(1, 0, 0)] * 4, uu, [(0, 1, 2), (0, 2, 3)], BODY if b < 2 and lower else 'mw_plastica_nera.dds'); m.quad(*qi[::-1], BLK)
    c = [p(Y[0], Z[0], 0), p(Y[-1], Z[0], 0), p(Y[-1], Z[-1], 0), p(Y[0], Z[-1], 0)]
    for k in range(4): a, b = c[k], c[(k + 1) % 4]; m.quad(b, a, a - [TH, 0, 0], b - [TH, 0, 0], 'mw_gomma_nera.dds')
    L, d_ = .016, TH + (.002 if name[-1] != 'p' else .004); g_ = 'mw_gomma_nera.dds'          # labbro
    for ya, yb in ((y0 - L, y0 + .02), (y1 - .02, y1 + L)):
        for za, zb in zip(Z[:-1], Z[1:]): m.quad(p(ya, za, d_), p(yb, za, d_), p(yb, zb, d_), p(ya, zb, d_), g_, two=True)
    for za, zb in ((Z[0] - L, Z[0] + .02), (Z[-1] - .02, Z[-1] + L)): m.quad(p(y0 - L, za, d_), p(y1 + L, za, d_), p(y1 + L, zb, d_), p(y0 - L, zb, d_), g_, two=True)
    yh = y0 + .16 if hinge_rear else y1 - .16; x = wz(1.3) - .10
    m.tube([(x + .06, yh, .95), (x, yh, 1.0), (x, yh, 1.95), (x + .06, yh, 2.0)], .016, 'mw_corrimano.dds', 8)
leaf('porta_1', *D1, True, False); mid = sum(D2) / 2; leaf('porta_2a', mid, D2[1], False, True); leaf('porta_2p', D2[0], mid, True, True)

# ---------------------------------------------------------------- interior
for _f in ('interno_a.py', 'interno_b.py'): exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), _f), encoding='utf-8').read(), _f, 'exec'))
# shadow blob
M('ombra').quad((-1.55, -6.3, 0), (1.55, -6.3, 0), (1.55, 6.3, 0), (-1.55, 6.3, 0), 'mw_ombra.dds')

# ---------------------------------------------------------------- write
def pivot(p, ax):
    """o3d pivot matrix: row 0 = axis, row 3 = origin, in file axes (x, up, forward)"""
    f = lambda v: np.array([v[0], v[2], v[1]], float); a = f(ax) / np.linalg.norm(ax); h = np.array([0, 1., 0]) if abs(a[1]) < .9 else np.array([1., 0, 0]); c = np.cross(a, h); c /= np.linalg.norm(c); b = np.cross(c, a); o = np.eye(4); o[0, :3], o[1, :3], o[2, :3], o[3, :3] = a, b, c, f(p); return o
for n, m in MS.items():
    if n.startswith('ruota') or n == 'ombra': continue
    for v in m.V: v[:, 2] += Z0
    if hasattr(m, 'pv'): m.pv = np.array(m.pv, float) + [0, 0, Z0]
for n, m in MS.items():
    if hasattr(m, 'axis') or n.startswith(('tergi_', 'wiperblade_')): m.pivot = pivot(m.pv, getattr(m, 'axis', (0, 1, 0)))
for n in ('finestrino_est', 'finestrino_int', 'pioggia_fin'): MS[n].pivot = pivot((0, 5.2, 1.8), (0, 1, 0))
for n in ('porta_1', 'porta_1_vetro', 'porta_2a', 'porta_2a_vetro', 'porta_2p', 'porta_2p_vetro'): MS[n].pivot = pivot((1.25, sum(D1) / 2 if '1' in n else sum(D2) / 2, 1.5), (0, 1, 0))
for n, sx, ax in (('al', -1, AX0), ('ar', 1, AX0), ('pl', -1, AX1), ('pr', 1, AX1)): MS['ruota_' + n].pivot = pivot((sx * XW[0 if ax > 0 else 1], ax, ZC), (1, 0, 0))
tot = [0, 0]
for n, m in MS.items():
    a, b = m.write(f'{OUT}/{n}.o3d'); tot[0] += a; tot[1] += b
    P = np.vstack(m.V)[:, :3]; print(f'{n:20s} v{a:6d} t{b:6d}  {np.round(P.min(0),2)} {np.round(P.max(0),2)} {m.mats}')
print('TOTAL', tot, 'seats', len(SEATS))
import json
json.dump(dict(seats=SEATS, ctrl=CT, pv={n: list(map(float, m.pv)) for n, m in MS.items() if hasattr(m, 'pv')}, 
     gauges=GAUGES, ip=(IPW, IPH), console=(CW, CH), lu=[list(map(float, q)) for q in LU], lamps=LAMPS, meshes={n: m.mats for n, m in MS.items()}, AX0=AX0, AX1=AX1, ZC=ZC, Z0=Z0, RA=RA, YL=YL, YR=YR_ + YRb, D1=D1, D2=D2, FLOOR=FLOOR, WINL=WINL, WINR=WINR, PX=PX, WTAIL=WTAIL, WIND=WIND, XW=[XW[0], XW[1]], MYAW={str(k): v for k, v in MYAW.items()}, MIR={str(k): list(map(float, v[0])) for k, v in MIR.items()}, W=W, DF=DF, PF=PF, DR=DR, PR=PR, FARO=FARO, BOCCA=BOCCA, ZTETTO=float(ZT + RH * sin(th[1])), DEC={k: v[:9] for k, v in DEC.items()}, NUM=list(NUM)), open(os.path.dirname(os.path.abspath(__file__)) + '/info.json', 'w'))
