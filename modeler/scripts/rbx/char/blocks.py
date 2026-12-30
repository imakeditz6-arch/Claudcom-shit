"""Blocky Roblox bodies: 15 closed parts made of soft-edged boxes, all in one texture.

Units are studs, the body faces -Y, Z is up, the LowerTorso joint sits at 0,0,0.
The head is the head the 25 hairs were made on (1.2 studs).
"""
import math
import numpy as np

SIDES = ('Left', 'Right')
PARTS = ['Head', 'UpperTorso', 'LowerTorso'] + [s + p for s in SIDES for p in ('UpperArm', 'LowerArm', 'Hand', 'UpperLeg', 'LowerLeg', 'Foot')]
PARENT = {'HumanoidRootNode': 'Root', 'LowerTorso': 'HumanoidRootNode', 'UpperTorso': 'LowerTorso', 'Head': 'UpperTorso'}
for _s in SIDES: PARENT.update({_s + 'UpperArm': 'UpperTorso', _s + 'LowerArm': _s + 'UpperArm', _s + 'Hand': _s + 'LowerArm', _s + 'UpperLeg': 'LowerTorso', _s + 'LowerLeg': _s + 'UpperLeg', _s + 'Foot': _s + 'LowerLeg'})

# w/d = half width and half depth. torso rows from top to bottom: (height, half width, half depth)
BOY = dict(name='Boy', r=.052, top=1.68, waist=.19, low=-.18, torso=[(1.68, .93, .47), (.19, .93, .47), (-.18, .93, .47)], arm=(.462, .466), arm_x=1.402, elbow=.73, wrist=.07, hand=-.18, leg=(.4635, .466), leg_x=.465, knee=-1.07, ankle=-1.75, floor=-2.05)
# the girl uses exactly the boy's joint heights, so every character is the same height and one animation fits all; k = size of her skirt, collar and bow
GIRL = dict(name='Girl', r=.055, k=1.2, **{q: BOY[q] for q in ('top', 'waist', 'low', 'elbow', 'wrist', 'hand', 'knee', 'ankle', 'floor')}, torso=[(1.68, .918, .468), (1.19, .888, .462), (.56, .822, .444), (.19, .84, .45), (-.18, .90, .468)], arm=(.456, .462), arm_x=1.386, leg=(.4518, .462), leg_x=.4536, sock=-.95)


class Build:
    """collects faces: part, corner points, normals, texture coordinates inside an island, paint group"""
    def __init__(s): s.F, s.isl = [], []
    def island(s, w, h, dens=1.0): s.isl.append([w, h, dens]); return len(s.isl) - 1
    def face(s, part, P, N, UV, isl, grp): s.F.append((part, np.array(P, float), np.array(N, float), np.array(UV, float), isl, grp))


def rrect(a, b, r, c=3):
    """soft-cornered rectangle, counter-clockwise from above, starting at the middle of the back"""
    P, N = [(0, b)], [(0, 1)]
    for k, (sx, sy, a0, mid) in enumerate(((-1, 1, 90, (-a, 0)), (-1, -1, 180, (0, -b)), (1, -1, 270, (a, 0)), (1, 1, 0, None))):
        for i in range(c + 1): t = math.radians(a0 + 90 * i / c); P.append((sx * (a - r) + r * math.cos(t), sy * (b - r) + r * math.sin(t))); N.append((math.cos(t), math.sin(t)))
        if mid: P.append(mid); N.append((mid[0] / abs(mid[0]) if mid[0] else 0, mid[1] / abs(mid[1]) if mid[1] else 0))
    return np.array(P), np.array(N)


def tube(B, rings, grp, dens=1.0, caps=('up', 'down'), isl=None, c=3):
    """rings from bottom to top: (part, z, a, b, r, slope of the normal, cx, cy). A new part name starts a new closed piece."""
    A0 = max(2 * (x[2] + x[3]) * 2 for x in rings); H = sum(math.dist((rings[i][1], rings[i][2]), (rings[i + 1][1], rings[i + 1][2])) for i in range(len(rings) - 1)); I = B.island(A0, H, dens) if isl is None else isl; v = 0; prev = None
    for q, (part, z, a, b, r, nz, cx, cy) in enumerate(rings):
        P, N = rrect(a, b, max(r, .002), c); full = np.vstack([P, P[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(full, axis=0), axis=1))]; s = s / s[-1] * A0; R = np.c_[P + (cx, cy), np.full(len(P), z)]; h = math.sqrt(max(0, 1 - nz * nz)); M = np.c_[N * h, np.full(len(P), nz)]
        if prev is not None:
            pr, R0, M0, s0, v0, z0, a0 = prev; v = v0 + math.dist((z, a), (z0, a0)); n = len(P)
            if pr == part:
                for i in range(n): j = (i + 1) % n; B.face(part, [R0[i], R0[j], R[j], R[i]], [M0[i], M0[j], M[j], M[i]], [(s0[i], v0), (s0[i + 1], v0), (s[i + 1], v), (s[i], v)], I, grp)
            else:       # joint: close both pieces
                v = v0; cap(B, pr, R0, 1, grp, dens * .25); cap(B, part, R, -1, grp, dens * .25)
        elif 'down' in caps: cap(B, part, R, -1, grp, dens * .7)
        prev = (part, R, M, s, v, z, a)
    if 'up' in caps: cap(B, prev[0], prev[1], 1, grp, dens * .7)
    return I


def cap(B, part, R, up, grp, dens):
    c = R.mean(0); lo = R.min(0); w = R.max(0) - lo; I = B.island(w[0], w[1], dens); n = len(R); f = lambda p: (p[0] - lo[0], (p[1] - lo[1]) if up > 0 else (lo[1] + w[1] - p[1]))
    for i in range(n): a, b = (R[i], R[(i + 1) % n]) if up > 0 else (R[(i + 1) % n], R[i]); B.face(part, [a, b, c], [(0, 0, up)] * 3, [f(a), f(b), f(c)], I, grp)


def ends(part, z, a, b, r, cx, cy, up, k=3):
    """rings of a soft end edge"""
    out = []
    for i in range(k + 1): t = math.pi / 2 * i / k; out.append((part, z - up * r + up * r * math.sin(t), a - r + r * math.cos(t), b - r + r * math.cos(t), r * math.cos(t), up * math.sin(t), cx, cy))
    return out if up > 0 else out[::-1]


def hinge(B, part, c, r, half, grp, axis=0, n=20, lay=None):
    """hidden round joint inside a limb, so no gap opens when it bends"""
    lay = lay or half; I = B.island(2 * math.pi * r, 2 * lay, .35); th = np.linspace(0, 2 * math.pi, n + 1); e = np.zeros(3); e[axis] = 1; u, w = ((0, 1, 0), (0, 0, 1)) if axis == 0 else ((1, 0, 0), (0, 1, 0)); u, w = np.array(u, float), np.array(w, float); c = np.array(c, float); ring = lambda t: u * math.cos(t) + w * math.sin(t); sgn = np.dot(np.cross(u, w), e)
    for i in range(n):
        a, b = ring(th[i]), ring(th[i + 1]); q = [c + a * r - e * half, c + b * r - e * half, c + b * r + e * half, c + a * r + e * half]; N = [a, b, b, a]; UV = [(th[i] * r, 0), (th[i + 1] * r, 0), (th[i + 1] * r, 2 * lay), (th[i] * r, 2 * lay)]
        if sgn < 0: q, N, UV = q[::-1], N[::-1], UV[::-1]
        B.face(part, q, N, UV, I, grp)
    for d in (1, -1):
        J = B.island(2 * r, 2 * r, .12)
        for i in range(n):
            a, b = ring(th[i]) * r, ring(th[i + 1]) * r
            if d * sgn < 0: a, b = b, a
            f = lambda p: (p.dot(u) + r, p.dot(w) + r); B.face(part, [c + a + e * half * d, c + b + e * half * d, c + e * half * d], [e * d] * 3, [f(a), f(b), (r, r)], J, grp)


def head(B, zc, n=48, R=.6, H=.6, r=.20, rows=6, arc=7):
    """classic Roblox head: straight round block with soft top and bottom edges, no face.
    The front uses the whole texture square, so a normal face decal lands on the front."""
    prof = [(R - r + r * math.sin(t), -H + r - r * math.cos(t), math.sin(t), -math.cos(t)) for t in np.linspace(0, math.pi / 2, arc)]; prof += [(R, z, 1, 0) for z in np.linspace(-H + r, H - r, rows + 1)[1:-1]]; prof += [(R - r + r * math.cos(t), H - r + r * math.sin(t), math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi / 2, arc)]
    an = [2 * math.pi * i / n for i in range(n + 1)]; P = lambda q, i: np.array([q[0] * math.cos(an[i]), q[0] * math.sin(an[i]), q[1] + zc]); N = lambda q, i: np.array([q[2] * math.cos(an[i]), q[2] * math.sin(an[i]), q[3]]); tiny = lambda p: (.02 + .012 * p[0], .02 + .012 * p[1])
    for i in range(n):
        front = math.sin((an[i] + an[i + 1]) / 2) < 0; f = (lambda p: (.5 + p[0] / (2 * R), .5 + (p[2] - zc) / (2 * H))) if front else tiny
        for a, b in zip(prof, prof[1:]): q = [P(a, i), P(a, i + 1), P(b, i + 1), P(b, i)]; B.face('Head', q, [N(a, i), N(a, i + 1), N(b, i + 1), N(b, i)], [f(p) for p in q], -1, 'head')
        for q, up in ((prof[0], -1), (prof[-1], 1)): c = np.array([0, 0, q[1] + zc]); t = [P(q, i), P(q, i + 1), c] if up > 0 else [P(q, i + 1), P(q, i), c]; B.face('Head', t, [(0, 0, up)] * 3, [tiny(p) for p in t], -1, 'head')


def pillow(B, part, pts, fr, t, grp, dens=1.0, steps=((1, 0), (.90, .62), (.60, .94)), back=.35):
    """soft closed shape from a 2D outline; fr = (origin, right, up, out)"""
    o, ex, ey, ez = [np.array(q, float) for q in fr]; pts = np.array(pts, float); ar = np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - pts[:, 1] * np.roll(pts[:, 0], -1)); pts = pts if ar > 0 else pts[::-1]; c = pts.mean(0); n = len(pts); lo, hi = pts.min(0), pts.max(0); V = {}; faces = []
    X = lambda k, i: ('c', k) if i is None else (k, i % n)
    for sd, tt in ((1, t), (-1, t * back)):
        stp = steps if sd > 0 else steps[:1]
        for q, (f, h) in enumerate(stp):
            for i in range(n): V[(sd * q if q else 0, i)] = o + ex * (c[0] + (pts[i, 0] - c[0]) * f) + ey * (c[1] + (pts[i, 1] - c[1]) * f) + ez * tt * h * sd
        V[('c', sd)] = o + ex * c[0] + ey * c[1] + ez * tt * 1.02 * sd; I = B.island(*(hi - lo), dens if sd > 0 else dens * .3)
        for q in range(len(stp) - 1):
            for i in range(n): a, b = (sd * q if q else 0, i), (sd * q if q else 0, (i + 1) % n); d, e = (sd * (q + 1), (i + 1) % n), (sd * (q + 1), i); faces.append(([a, b, d, e] if sd > 0 else [e, d, b, a], I, sd))
        q = len(stp) - 1
        for i in range(n): a, b = (sd * q, i), (sd * q, (i + 1) % n); faces.append(([a, b, ('c', sd)] if sd > 0 else [b, a, ('c', sd)], I, sd))
    N = {}
    for ids, I, sd in faces:
        p = [V[i] for i in ids]; nn = np.cross(p[1] - p[0], p[2] - p[0]) if len(p) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
        for i in ids: N[i, sd] = N.get((i, sd), 0) + nn
    hand = np.dot(np.cross(ex, ey), ez)
    for ids, I, sd in faces:
        uv = [((V[i] - o).dot(ex) - lo[0], (V[i] - o).dot(ey) - lo[1]) for i in ids]; uv = [(u if sd > 0 else hi[0] - lo[0] - u, w) for u, w in uv]; P = [V[i] for i in ids]; fn = np.cross(P[1] - P[0], P[-1] - P[0]); fn /= np.linalg.norm(fn) + 1e-12; M = [N[i, sd] / (np.linalg.norm(N[i, sd]) + 1e-12) + .25 * fn for i in ids]; M = [q / np.linalg.norm(q) for q in M]
        if hand < 0: P, uv, M = P[::-1], uv[::-1], [-x for x in M[::-1]]
        B.face(part, P, M, uv, I, grp)


def skirt(B, part, z0, z1, a0, b0, a1, b1, grp, pleats=15, th=.022):
    """closed pleated skirt"""
    n = pleats * 4; rows = 2; I = B.island(5.2, abs(z0 - z1) * 1.15, .9); J = B.island(5.2, abs(z0 - z1), .35); V = {}; F = []
    def se(a, b, t, e=5.0): c, s = math.cos(t), math.sin(t); k = (abs(c / a) ** e + abs(s / b) ** e) ** (-1 / e); return np.array([c * k, s * k])
    for i in range(n):
        t = math.pi / 2 + 2 * math.pi * i / n; ph = i % 4; fold = (-.004, .078, .066, -.030)[ph]
        for r in range(rows + 1):
            f = r / rows; p = se(a0 + (a1 - a0) * f ** .8, b0 + (b1 - b0) * f ** .8, t + (.030 * f if ph == 2 else 0)); d = p / np.linalg.norm(p); g = fold * min(1, f * 1.6 + .12); z = z0 + (z1 - z0) * f - (.016 * math.cos(i / n * 2 * math.pi * 3) * f); V['o', i, r] = np.array([*(p + d * g), z]); V['i', i, r] = np.array([*(p + d * (g - th)), z + (.002 if r == rows else 0)])
    for i in range(n):
        j = (i + 1) % n; u0, u1 = i / n * 5.2, (i + 1) / n * 5.2; H = abs(z0 - z1); W = lambda r: (1 - r / rows) * H
        for r in range(rows): F.append((['o', i, r + 1], ['o', j, r + 1], ['o', j, r], ['o', i, r], [(u0, W(r + 1)), (u1, W(r + 1)), (u1, W(r)), (u0, W(r))], I)); F.append((['i', i, r], ['i', j, r], ['i', j, r + 1], ['i', i, r + 1], [(u0, W(r)), (u1, W(r)), (u1, W(r + 1)), (u0, W(r + 1))], J))
        F.append((['i', i, rows], ['i', j, rows], ['o', j, rows], ['o', i, rows], [(u0, 0), (u1, 0), (u1, .02), (u0, .02)], J)); F.append((['o', i, 0], ['o', j, 0], ['i', j, 0], ['i', i, 0], [(u0, H), (u1, H), (u1, H - .02), (u0, H - .02)], J))
    N = {}
    for *ids, uv, I_ in F:
        p = [V[tuple(q)] for q in ids]; nn = np.cross(p[2] - p[0], p[3] - p[1]); nn /= np.linalg.norm(nn) + 1e-12
        for q in ids: N[tuple(q)] = N.get(tuple(q), 0) + nn
    for *ids, uv, I_ in F:
        p = [V[tuple(q)] for q in ids]; fn = np.cross(p[2] - p[0], p[3] - p[1]); fn /= np.linalg.norm(fn) + 1e-12; B.face(part, p, [(lambda m: m / np.linalg.norm(m))(N[tuple(q)] / np.linalg.norm(N[tuple(q)]) * .45 + fn * .55) for q in ids], uv, I_, grp)


def body(D, outfit):
    """all faces of one body and its joints"""
    B = Build(); r = D['r']; J = {'Root': (0, 0, 0), 'HumanoidRootNode': (0, 0, 0), 'LowerTorso': (0, 0, 0), 'UpperTorso': (0, 0, D['waist']), 'Head': (0, 0, D['top'])}; T = D['torso']; hc = D['top'] + .588; D['head'] = hc
    head(B, hc); m = len(B.F); hinge(B, 'Head', (0, 0, D['top'] + .02), .30, .10, 'head', 2)
    B.F[m:] = [(p, P, N, .02 + UV * .01, -1, g) for p, P, N, UV, _, g in B.F[m:]]; B.isl.clear()
    # torso: bottom edge, rows, joint at the waist, top edge
    z, a, b = T[-1]; R = ends('LowerTorso', z, a, b, r, 0, 0, -1)
    for z, a, b in T[-2:0:-1]:
        if abs(z - D['waist']) < 1e-6: R += [('LowerTorso', z, a, b, r, 0, 0, 0), ('UpperTorso', z, a, b, r, 0, 0, 0)]
        else: R.append(('UpperTorso', z, a, b, r, 0, 0, 0))
    z, a, b = T[0]; R += ends('UpperTorso', z, a, b, r, 0, 0, 1); tube(B, R, 'torso'); w = D['waist']; a, b = next((p[1], p[2]) for p in T if p[0] == w); q = min(.13, (w - D['low']) * .4)
    tube(B, ends('LowerTorso', w - q, a - .03, b - .03, .05, 0, 0, -1, 1) + ends('LowerTorso', w + q, a - .03, b - .03, .05, 0, 0, 1, 1), 'torso', .2, c=1)
    for s, sd in zip(SIDES, (1, -1)):
        a, b = D['arm']; x = D['arm_x'] * sd; e, wr = D['elbow'], D['wrist']; J.update({s + 'UpperArm': (x - sd * a * .45, 0, D['top'] - a), s + 'LowerArm': (x, 0, e), s + 'Hand': (x, 0, wr)})
        g = .0015; tube(B, ends(s + 'Hand', D['hand'], a - 2 * g, b - 2 * g, r, x, 0, -1) + [(s + 'Hand', wr, a - 2 * g, b - 2 * g, r, 0, x, 0), (s + 'LowerArm', wr, a - g, b - g, r, 0, x, 0), (s + 'LowerArm', e, a - g, b - g, r, 0, x, 0), (s + 'UpperArm', e, a, b, r, 0, x, 0)] + ends(s + 'UpperArm', D['top'], a, b, r, x, 0, 1), s + 'arm')
        hinge(B, s + 'UpperArm', (x, 0, e), b - .016, a - .016, s + 'arm'); hinge(B, s + 'LowerArm', (x, 0, wr), min(b - .02, wr - D['hand'] - .03), a - .02, s + 'arm')
        a, b = D['leg']; x = D['leg_x'] * sd; k, an = D['knee'], D['ankle']; J.update({s + 'UpperLeg': (x, 0, D['low'] - .02), s + 'LowerLeg': (x, 0, k), s + 'Foot': (x, 0, an)})
        tube(B, ends(s + 'Foot', D['floor'], a - 2 * g, b - 2 * g, r, x, 0, -1) + [(s + 'Foot', an, a - 2 * g, b - 2 * g, r, 0, x, 0), (s + 'LowerLeg', an, a - g, b - g, r, 0, x, 0), (s + 'LowerLeg', k, a - g, b - g, r, 0, x, 0), (s + 'UpperLeg', k, a, b, r, 0, x, 0)] + ends(s + 'UpperLeg', D['low'] + .004, a, b, r, x, 0, 1), s + 'leg')
        hinge(B, s + 'UpperLeg', (x, 0, k), b - .016, a - .016, s + 'leg'); hinge(B, s + 'LowerLeg', (x, 0, an), min(b - .02, an - D['floor'] - .03), a - .02, s + 'leg'); hinge(B, s + 'UpperLeg', (x, 0, D['low'] - .02), b - .02, min(a - .03, min(w for _, w, _ in D['torso']) - .014 - abs(x)), s + 'leg', lay=a - .03)     # stays inside the narrow waist
    if outfit == 'school' and D['name'] == 'Girl':
        L = D['low']; k = D['k']; skirt(B, 'LowerTorso', D['waist'] + .02, L - .42 * k, .715 * k, .39 * k, .94 * k, .64 * k, 'skirt')
        for s, sd in zip(SIDES, (1, -1)):
            a, b = D['arm']; x = D['arm_x'] * sd; z = D['wrist']; tube(B, ends(s + 'LowerArm', z + .005, a + .028, b + .028, .03, x, 0, -1) + ends(s + 'LowerArm', z + .13, a + .028, b + .028, .03, x, 0, 1), 'cuff', .8)
            a, b = D['leg']; x = D['leg_x'] * sd; z = D['sock'] - .085; tube(B, ends(s + 'UpperLeg', z, a + .0005, b + .022, .025, x, 0, -1) + ends(s + 'UpperLeg', z + .085, a + .0005, b + .022, .025, x, 0, 1), 'sock', .8)
        z = D['top']; y = -T[0][2]; out = (0, -1, 0); G = lambda P: [(p * k, q * k) for p, q in P]
        for sd in (1, -1):      # collar and bow
            pillow(B, 'UpperTorso', G([(.02 * sd, .02), (.14 * sd, .045), (.33 * sd, .035), (.37 * sd, -.05), (.30 * sd, -.17), (.20 * sd, -.15), (.09 * sd, -.075)]), ((0, y - .010, z - .01), (1, 0, 0), (0, -.06, 1), out), .035, 'white')
            pillow(B, 'UpperTorso', G([(.02 * sd, .035), (.09 * sd, .075), (.20 * sd, .125), (.27 * sd, .115), (.285 * sd, .02), (.275 * sd, -.085), (.20 * sd, -.11), (.09 * sd, -.065), (.02 * sd, -.035)]), ((0, y - .045 * k, z - .235 * k), (1, 0, 0), (0, 0, 1), out), .072, 'bow')
            pillow(B, 'UpperTorso', G([(.01 * sd, .02), (.07 * sd, -.02), (.135 * sd, -.16), (.17 * sd, -.30), (.105 * sd, -.275), (.05 * sd, -.315), (.03 * sd, -.16)]), ((0, y - .022 * k, z - .255 * k), (1, 0, 0), (0, 0, 1), out), .03, 'bow')
        pillow(B, 'UpperTorso', [(.055 * k * math.cos(t), .06 * k * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], ((0, y - .075 * k, z - .235 * k), (1, 0, 0), (0, 0, 1), out), .05, 'bow')
    return B, J


def pack(B, pad=.006):
    """place all islands in the unit square"""
    I = B.isl; o = sorted(range(len(I)), key=lambda i: -I[i][1] * I[i][2])
    def fit(k):
        x = y = h = pad; h = 0; pos = {}
        for i in o:
            w, hh = I[i][0] * I[i][2] * k, I[i][1] * I[i][2] * k
            if x + w + pad > 1: x = pad; y += h + pad; h = 0
            if x + w + pad > 1 or y + hh + pad > 1: return None
            pos[i] = (x, y); x += w + pad; h = max(h, hh)
        return pos
    lo, hi = .001, 1.0
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if fit(m) else (lo, m)
    return lo, fit(lo)
