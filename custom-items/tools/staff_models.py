"""지팡이 세트 고급 모델 모양 (staff_set.py 가 쓴다).

검 세트 고급판(sword_models.py)과 같은 방식: 텍스처 밀도 6칸/모델 1칸, 색은 모델 표면의 3차원 위치로 정한다
(나뭇결·불씨 금·은실·번개 홈·별자리 선이 면과 면 사이로 이어진다). 점 무늬는 쓰지 않고 선과 판으로만 그린다.
모두 세로로 세워 만들고, 부품마다 자기 회전(축 하나)을 써서 휜 가지·둥근 고리·초승달을 매끈하게 잇는다.
지팡이를 45도 눕히는 것은 모델 display 회전이 한다 (staff_set.py).
손에 쥐는 자리(y -1 ~ 4, 가운데 x 8.25)는 예전과 같고, 아래로 자루 끝이, 위로 지팡이 머리가 뻗는다.
자루는 네모 상자 셋을 30도씩 돌려 겹친 12각 기둥이라 둥글다. 보석은 기울인 세모 판으로 뾰족한 뿔을 만들고,
잎·깃·불꽃·별은 얇은 판에 모양을 오려 낸다 (바깥은 투명).
"""

import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cherry_sword as cs  # noqa: E402
import sword_models as sm  # noqa: E402

HQ_D = sm.HQ_D
mix, part, bevel, ring_steps, wrap, vnoise = cs.mix, cs.part, sm.bevel, sm.ring_steps, sm.wrap, sm.vnoise
CX, CZ = 8.25, 8.0


# ---------------------------------------------------------------- 공통 도구
# 부품마다 자기 회전(축 하나, 각도는 -45~45)을 쓴다 (26.x 클라이언트는 자유 각도). 지팡이 전체를 45도 눕히는 것은
# 모델이 아니라 display(손·인벤토리 등) 회전에서 한다 (staff_set.py).
FACES = ("north", "south", "east", "west", "up", "down")
ROT = {}          # 부품 이름 -> (축, 각도, 회전 중심)


def rot_pt(p, axis, ang, o):
    """점 p 를 o 를 지나는 축(x/y/z)으로 ang 도 돌린다 (마인크래프트와 같은 오른손 방향)."""
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    x, y, z = p[0] - o[0], p[1] - o[1], p[2] - o[2]
    if axis == "x":
        y, z = y * c - z * s, y * s + z * c
    elif axis == "y":
        x, z = x * c + z * s, -x * s + z * c
    else:
        x, y = x * c - y * s, x * s + y * c
    return x + o[0], y + o[1], z + o[2]


def box(name, frm, to, paint, axis=None, ang=0.0, origin=None):
    """상자 하나. paint(local, world, 면) -> 색 또는 None(투명). local 은 돌리기 전, world 는 돌린 뒤 위치."""
    if axis and abs(ang) > 1e-6:
        ROT[name] = (axis, round(ang, 4), origin)
    else:
        axis = None

    def mk(f):
        def g(x, y, w, h):
            pl = cs.face_point(frm, to, f, x, y, w, h)
            pw = rot_pt(pl, axis, ang, origin) if axis else pl
            return paint(pl, pw, f)
        return g
    return (name, tuple(frm), tuple(to), {"*": None, **{f: mk(f) for f in FACES}})


def W(fn3):
    """fn3(x, y, z, 면) 칠하기 (돌린 뒤 위치 기준)."""
    return lambda pl, pw, f: fn3(pw[0], pw[1], pw[2], f)


def cyl(prefix, y0, y1, r, fn3, cx=None, cz=None, n=3):
    """둥근 기둥: 네모 상자 n 개를 y 축으로 90/n 도씩 돌려 겹친다 (n=3 이면 12각, 2 면 8각)."""
    cx = CX if cx is None else cx
    cz = CZ if cz is None else cz
    a = r * math.cos(math.pi / (4 * n))
    out = []
    for k in range(n):
        ang = 90.0 * k / n
        if ang > 45:
            ang -= 90
        out.append(box(f"{prefix}{'abc'[k]}", (cx - a, y0, cz - a), (cx + a, y1, cz + a), W(fn3), "y", ang, (cx, y0, cz)))
    return out


def sphere(prefix, cy, r, fn3, layers=7, cx=None, cz=None):
    """구슬: 높이마다 반지름이 다른 둥근 기둥을 쌓는다."""
    out = []
    for i in range(layers):
        t0, t1 = -1 + 2 * i / layers, -1 + 2 * (i + 1) / layers
        tm = (t0 + t1) / 2
        rr = r * math.sqrt(max(0.0, 1 - tm * tm)) * 1.04
        out += cyl(f"{prefix}{i}", cy + t0 * r, cy + t1 * r, rr, fn3, cx, cz)
    return out


def seg(name, p0, p1, hw, hd, paint, plane="xy", off=0.0, ext=0.0, mask=None, uvpaint=None):
    """p0 에서 p1 로 가는 막대 (평면 xy 는 z 축, zy 는 x 축으로 돌린다).
    hw: 평면 안 반폭, hd: 평면 밖 반두께, off: 평면 밖으로 옮김, ext: 양 끝을 늘림 (이웃 마디와 겹치게).
    mask(u, v): u = 가로 -1~1, v = 길이 0~1 (p0 -> p1). False 면 투명."""
    if plane == "xy":
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    else:
        dx, dy = p1[2] - p0[2], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    m = [(p0[i] + p1[i]) / 2 for i in range(3)]
    lean = math.degrees(math.atan2(dx, dy))
    ang = -lean if plane == "xy" else lean
    a, b = hw, L / 2 + ext
    while ang > 45:
        ang -= 90
        a, b = b, a
    while ang < -45:
        ang += 90
        a, b = b, a
    if plane == "xy":
        m[2] += off
        frm, to, axis = (m[0] - a, m[1] - b, m[2] - hd), (m[0] + a, m[1] + b, m[2] + hd), "z"
    else:
        m[0] += off
        frm, to, axis = (m[0] - hd, m[1] - b, m[2] - a), (m[0] + hd, m[1] + b, m[2] + a), "x"

    def pt(pl, pw, f):
        if mask is not None or uvpaint is not None:
            qx = (pw[0] if plane == "xy" else pw[2]) - (p0[0] if plane == "xy" else p0[2])
            qy = pw[1] - p0[1]
            v = (qx * ux + qy * uy) / L
            u = (qx * uy - qy * ux) / max(hw, 1e-6)
            if mask is not None and not mask(u, v):
                return None
            if uvpaint is not None:
                return uvpaint(u, v, pw, f)
        return paint(pl, pw, f)
    return box(name, frm, to, pt, axis, ang, tuple(m))


def limb(prefix, pts, r0, r1, fn3, plane="xy", flat=1.0):
    """점들을 잇는 휜 가지 (마디마다 굵기가 r0 에서 r1 로 줄어든다). flat: 평면 밖 두께 배율."""
    out = []
    n = len(pts) - 1
    for i in range(n):
        r = r0 + (r1 - r0) * (i + 0.5) / n
        out.append(seg(f"{prefix}{i}", pts[i], pts[i + 1], r, r * flat, W(fn3), plane, ext=r * 0.6))
    return out


def arc_pts(cx, cy, cz, r, a0, a1, n, plane="xy"):
    """원호 위의 점 n+1 개 (각도는 도, 0 = 오른쪽(+x/+z), 90 = 위)."""
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        h, v = r * math.cos(a), cy + r * math.sin(a)
        out.append((cx + h, v, cz) if plane == "xy" else (cx, v, cz + h))
    return out


def pyramid(prefix, cx, by, cz, w, h, fn3, down=False, edge=None):
    """네모 뿔: 기울인 세모 판 넷 (위 또는 아래로 뾰족). w = 밑면 반폭, h = 높이 (h >= w).
    edge 색을 주면 모서리를 따라 밝은 선."""
    L = math.hypot(w, h)
    th = math.degrees(math.atan2(w, h))
    sg = -1 if down else 1
    out = []

    def tri(along, across):
        def p(pl, pw, f):
            t = along(pl) / L
            if t < 0 or t > 1:
                return None
            k = abs(across(pl)) / w
            if k > 1 - t + 0.02:
                return None
            if edge is not None and k > 1 - t - 0.13:
                return edge
            return fn3(pw[0], pw[1], pw[2], f)
        return p
    y0, y1 = (by, by + L) if not down else (by - L, by)
    alg = (lambda pl: pl[1] - by) if not down else (lambda pl: by - pl[1])
    # 앞(z-), 뒤(z+): x 축으로 기울인다
    out.append(box(f"{prefix}f", (cx - w, y0, cz - w), (cx + w, y1, cz - w), tri(alg, lambda pl: pl[0] - cx),
                   "x", sg * th, (cx, by, cz - w)))
    out.append(box(f"{prefix}k", (cx - w, y0, cz + w), (cx + w, y1, cz + w), tri(alg, lambda pl: pl[0] - cx),
                   "x", -sg * th, (cx, by, cz + w)))
    # 왼(x-), 오른(x+): z 축으로 기울인다
    out.append(box(f"{prefix}l", (cx - w, y0, cz - w), (cx - w, y1, cz + w), tri(alg, lambda pl: pl[2] - cz),
                   "z", -sg * th, (cx - w, by, cz)))
    out.append(box(f"{prefix}r", (cx + w, y0, cz - w), (cx + w, y1, cz + w), tri(alg, lambda pl: pl[2] - cz),
                   "z", sg * th, (cx + w, by, cz)))
    return out


def crystal(prefix, base, lean, w, d, hp, ht, fn3, plane="xy", edge=None, hb=0.0, tri_uv=None):
    """기울어진 결정 하나 (평면 안에서 lean 도 기울임): 네모 기둥 + 끝은 쐐기 (평면 안 비탈 둘 + 앞뒤 세모 둘).
    hb 를 주면 아래로도 같은 쐐기."""
    a = math.radians(lean)
    dx, dy = math.sin(a), math.cos(a)

    def P(t, s):                     # 밑점에서 길이 방향 t, 평면 안 가로 s 만큼 간 점
        h, v = s * dy + t * dx, -s * dx + t * dy
        return (base[0] + h, base[1] + v, base[2]) if plane == "xy" else (base[0], base[1] + v, base[2] + h)
    out = [seg(f"{prefix}p", P(-0.01, 0), P(hp + 0.01, 0), w, d, W(fn3), plane)]
    tips = [(hp, ht, 1)] + ([(0, hb, -1)] if hb else [])
    for j, (t0, hh, sg) in enumerate(tips):
        apex = P(t0 + sg * hh, 0)
        for side in (-1, 1):
            out.append(seg(f"{prefix}t{j}{'lr'[side > 0]}", P(t0, side * w), apex, 0.0, d, W(fn3), plane))
        for side in (-1, 1):
            def msk(u, v):
                return abs(u) <= 1 - v + 0.02
            out.append(seg(f"{prefix}t{j}{'fb'[side > 0]}", P(t0, 0), apex, w, 0.0, W(fn3), plane, off=side * d, mask=msk,
                           uvpaint=tri_uv))
    return out


def plate(name, p0, p1, hw, uvpaint, mask, plane="xy", off=0.0, hd=0.0):
    """모양을 오려 낸 얇은 판 (잎, 깃, 불꽃, 별). mask(u, v) 바깥은 투명, uvpaint(u, v, 위치, 면) 로 칠한다."""
    return seg(name, p0, p1, hw, hd, None, plane, off=off, mask=mask, uvpaint=uvpaint)


def vedge(fn3, frm, to, col, ew=0.11):
    """네모 기둥의 세로 모서리를 따라 밝은 선 (보석 기둥의 깎은 모서리)."""
    def p(pl, pw, f):
        if f in ("north", "south"):
            d = min(pl[0] - frm[0], to[0] - pl[0])
        elif f in ("east", "west"):
            d = min(pl[2] - frm[2], to[2] - pl[2])
        else:
            d = 9
        return col if d < ew else fn3(pw[0], pw[1], pw[2], f)
    return p


def gem_prism(name, cx, y0, y1, cz, w, fn3, col):
    frm, to = (cx - w, y0, cz - w), (cx + w, y1, cz + w)
    return box(name, frm, to, vedge(fn3, frm, to, col))


def bipyramid(prefix, cx, y0, y1, cz, w, ht, hb, fn3, col):
    """보석: 네모 기둥 + 위 뿔 + 아래 뿔, 모서리마다 밝은 선."""
    out = [gem_prism(prefix + "p", cx, y0, y1, cz, w, fn3, col)]
    out += pyramid(prefix + "t", cx, y1, cz, w, ht, fn3, edge=col)
    if hb:
        out += pyramid(prefix + "b", cx, y0, cz, w, hb, fn3, down=True, edge=col)
    return out


def around(x, z, face, cx=CX, cz=CZ):
    """둘레 방향 위치 (0~1). 자루를 한 바퀴 도는 무늬에 쓴다."""
    return (math.atan2(z - cz, x - cx) / (2 * math.pi)) % 1


def lit(c, face, hi=0.18, lo=0.25):
    """면 방향에 따른 명암: 위·왼쪽(west)·앞(north)은 밝게, 아래·오른쪽은 어둡게."""
    if face in ("up", "west", "north"):
        return mix(c, (255, 255, 255), hi * (0.6 if face == "north" else 1))
    if face in ("down", "east"):
        return mix(c, (0, 0, 0), lo)
    return c


def shade_round(c, x, z, hi=0.22, lo=0.3, cx=CX, cz=CZ):
    """둥근 기둥 명암: 왼쪽 앞(빛 쪽)이 밝고 오른쪽 뒤가 어둡다."""
    a = math.atan2(z - cz, x - cx)
    t = math.cos(a - math.radians(215))                                 # 빛 방향 (-x, -z 쪽)
    return mix(c, (255, 255, 255), hi * t) if t > 0 else mix(c, (0, 0, 0), -lo * t)


def wrap2(c_lo, c_mid, c_hi, period, starts=1, seam=0.16):
    """비스듬히 감은 끈·천 (나선): 띠 가장자리는 어둡고 가운데가 볼록하게 밝다."""
    def fn(x, y, z, face):
        if face in ("up", "down"):
            return c_lo
        a = around(x, z, face)
        k = (y / period + a * starts) % 1
        if k < seam:
            return c_lo
        t = (k - seam) / (1 - seam)
        return shade_round(mix(c_mid, c_hi, max(0.0, 1 - abs(t - 0.45) * 2.6)), x, z, 0.12, 0.25)
    return fn


def metal(lo, mid, hi, grain=3.0, seed=2):
    """두드려 편 금속: 결 + 둥근 명암."""
    def fn(x, y, z, face):
        if face == "up":
            return hi
        if face == "down":
            return lo
        v = vnoise(x * grain, y * 0.6, z * grain, seed)
        return shade_round(mix(mid, hi, 0.15 + 0.5 * v), x, z, 0.3, 0.35)
    return fn


def gem(lo, mid, hi, cx, cy, cz, bands=5.0, seed=9):
    """보석·수정: 가운데가 밝고 바깥으로 짙어진다. 빛 쪽(왼쪽 위 앞)은 밝게, 반대쪽은 짙게."""
    def fn(x, y, z, face):
        dx, dy, dz = x - cx, y - cy, z - cz
        r = math.sqrt(dx * dx + dy * dy * 0.5 + dz * dz)
        c = mix(hi, mid, min(1, r * 0.75))
        c = mix(c, lo, max(0, min(1, (dx + dz - dy * 0.3) * 0.4 + 0.15)))
        if face in ("up", "west", "north"):
            c = mix(c, hi, 0.18)
        if face in ("down", "east"):
            c = mix(c, lo, 0.2)
        return c
    return fn


def flat(c, top=None, bottom=None):
    return lambda x, y, z, face: (top or c) if face == "up" else ((bottom or c) if face == "down" else lit(c, face))


# ---------------------------------------------------------------- 1. 견습 지팡이 (비전)
OAK_DD, OAK_D, OAK, OAK_L, OAK_HI = (70, 44, 24), (104, 70, 40), (148, 104, 62), (176, 132, 84), (204, 164, 112)
CL_D, CL, CL_HI = (52, 70, 112), (82, 112, 166), (130, 162, 210)
TWINE_D, TWINE, TWINE_HI = (126, 100, 64), (178, 150, 104), (214, 192, 148)
AR_LO, AR_MID, AR_HI = (60, 120, 220), (140, 205, 255), (236, 250, 255)
LEAF_D, LEAF, LEAF_HI = (52, 110, 44), (88, 160, 70), (150, 210, 110)


def oak(x, y, z, face, dark=0.0):
    """참나무 결: 길이 방향으로 흐르는 결 줄 + 옹이 고리 (선)."""
    if face in ("up", "down"):
        r = math.hypot(x - CX, z - CZ)
        return OAK_D if int(r * 9) % 2 else OAK_L                     # 나이테
    a = around(x, z, face)
    g = math.sin((a * 9 + 0.9 * vnoise(x * 0.8, y * 0.15, z * 0.8, 3)) * 2 * math.pi)
    c = mix(OAK, OAK_L, 0.5 + 0.45 * g)
    if g > 0.93:
        c = mix(c, OAK_D, 0.6)
    for ky, ka in ((-7.3, 0.2), (9.2, 0.65), (14.6, 0.05)):           # 옹이: 타원 고리
        e = math.hypot((y - ky) / 0.55, ((a - ka + 0.5) % 1 - 0.5) / 0.07)
        if abs(e - 1) < 0.22:
            c = OAK_DD
        elif e < 0.78:
            c = mix(OAK_D, OAK, e)
    c = shade_round(c, x, z, 0.16, 0.3)
    return mix(c, OAK_DD, dark) if dark else c


def shape_apprentice():
    P = []
    P += cyl("shaft", -11.6, -1.0, 0.52, oak)
    P += cyl("upper", 4.0, 17.4, 0.52, oak)
    P += cyl("knotA", -7.6, -6.8, 0.62, lambda x, y, z, f: oak(x, y, z, f, 0.15))
    P += cyl("knotB", 9.0, 9.9, 0.63, lambda x, y, z, f: oak(x, y, z, f, 0.15))
    P += cyl("butt", -12.5, -11.6, 0.66, lambda x, y, z, f: oak(x, y, z, f, 0.25))
    P += cyl("buttb", -12.9, -12.5, 0.48, lambda x, y, z, f: oak(x, y, z, f, 0.4))
    # 손잡이: 하늘빛 천을 비스듬히 감고 위아래를 삼끈으로 묶었다. 매듭에서 천 자락이 늘어진다
    P += cyl("grip", -1.0, 4.0, 0.64, wrap2(CL_D, CL, CL_HI, 0.5))
    for j, y in enumerate((-1.35, 3.9)):
        P += cyl(f"tie{j}", y, y + 0.42, 0.72, wrap2(TWINE_D, TWINE, TWINE_HI, 0.14, 1, 0.25))
    P.append(seg("tail0", (CX + 0.66, 4.05, CZ - 0.3), (CX + 0.95, 2.6, CZ - 0.42), 0.16, 0.03, W(flat(CL))))
    P.append(seg("tail1", (CX + 0.95, 2.7, CZ - 0.42), (CX + 1.0, 1.6, CZ - 0.5), 0.13, 0.03, W(flat(CL_D))))
    # 머리: 옹이 마디에서 네 갈래 가지가 벌어졌다가 안으로 굽어 수정을 감싼다
    P += cyl("crown0", 17.4, 18.3, 0.62, lambda x, y, z, f: oak(x, y, z, f, 0.1))
    P += cyl("crown1", 18.3, 19.2, 0.8, lambda x, y, z, f: oak(x, y * 0.5, z, f, 0.2))
    br = lambda x, y, z, f: oak(x, y, z, f, 0.08)
    R = [0.5, 1.12, 1.52, 1.62, 1.42, 1.0, 0.5]
    Y = [18.9, 19.95, 21.2, 22.5, 23.7, 24.6, 25.15]
    for tag, sx, plane, dy in (("l", -1, "xy", 0.0), ("r", 1, "xy", -0.25), ("f", -1, "zy", -0.5), ("b", 1, "zy", -0.35)):
        k = 1.0 if plane == "xy" else 0.85
        pts = [((CX + sx * r * k, y + dy * (i / 6), CZ) if plane == "xy" else (CX, y + dy * (i / 6), CZ + sx * r * k))
               for i, (r, y) in enumerate(zip(R, Y))]
        P += limb(f"prong{tag}", pts, 0.3, 0.12, br, plane)
    # 잎 세 장: 가지에서 돋아난 잎 (가운데 잎맥 + 비스듬한 곁맥)
    def leaf_mask(u, v):
        return 0 <= v <= 1 and abs(u) <= (math.sin(math.pi * v) ** 0.75) * (1 - 0.25 * v)

    def leaf_col(u, v, pw, f):
        if abs(u) < 0.09 and v < 0.92:
            return LEAF_D
        if ((v * 6 - abs(u) * 1.6) % 1) < 0.14 and abs(u) < 0.8:
            return mix(LEAF, LEAF_D, 0.5)
        c = mix(LEAF_HI, LEAF, abs(u) + 0.2 * v)
        return c if u < 0 else mix(c, LEAF_D, 0.2)
    for i, (p0, p1, hw, plane) in enumerate((((CX - 1.55, 21.0, CZ), (CX - 3.5, 22.6, CZ), 0.62, "xy"),
                                             ((CX + 1.5, 20.3, CZ), (CX + 3.2, 20.8, CZ), 0.55, "xy"),
                                             ((CX, 20.6, CZ - 1.3), (CX, 22.0, CZ - 2.8), 0.5, "zy"))):
        P.append(plate(f"leaf{i}", p0, p1, hw, leaf_col, leaf_mask, plane))
    # 하늘빛 수정: 네모 기둥 + 길게 뾰족한 위 뿔 + 짧은 아래 뿔, 모서리를 따라 밝은 선
    cr = gem(AR_LO, AR_MID, AR_HI, CX, 22.6, CZ)
    P += bipyramid("crys", CX, 21.1, 23.3, CZ, 0.6, 2.3, 1.1, cr, AR_HI)
    # 수정 둘레를 도는 작은 조각 둘
    for i, (x, y, lean) in enumerate(((CX - 1.0, 24.6, -20), (CX + 1.1, 22.9, 25))):
        P += crystal(f"crys_s{i}", (x, y, CZ - 0.4), lean, 0.14, 0.14, 0.35, 0.35, cr, hb=0.35)
    return P


# ---------------------------------------------------------------- 2. 화염 지팡이
CH_DD, CH_D, CH, CH_L = (24, 16, 14), (40, 28, 26), (62, 44, 38), (86, 64, 54)
EMB_D, EMB, EMB_HI = (150, 40, 14), (240, 110, 40), (255, 200, 110)
IR_DD, IR_D, IR, IR_HI = (46, 46, 54), (84, 84, 94), (128, 128, 138), (186, 186, 198)
LE_D, LE, LE_HI = (70, 34, 22), (110, 60, 40), (148, 90, 60)
RB_LO, RB_MID, RB_HI = (140, 18, 20), (226, 52, 34), (255, 196, 120)


def char(x, y, z, face):
    """그을린 나무: 검은 결 사이로 붉은 불씨 금이 갈라져 흐른다 (선)."""
    if face in ("up", "down"):
        return CH_D
    a = around(x, z, face)
    n = vnoise(a * 7, y * 0.55, 0.5, 11)
    c = mix(CH, CH_L, 0.4 * vnoise(a * 14, y * 0.2, 1.5, 12))
    if abs(n - 0.5) < 0.035:
        return EMB_HI if abs(n - 0.5) < 0.012 else EMB              # 갈라진 불씨 금 (밝은 가운데 줄)
    if abs(n - 0.5) < 0.06:
        c = mix(c, EMB_D, 0.6)
    return shade_round(c, x, z, 0.12, 0.3)


def shape_fire():
    P = []
    iron = metal(IR_D, IR, IR_HI)
    P += cyl("shaft", -11.0, -1.0, 0.55, char)
    P += cyl("upper", 4.0, 17.0, 0.55, char)
    # 쇠 송곳 자루 끝
    P += cyl("butt", -12.2, -11.0, 0.7, iron)
    P += pyramid("spike", CX, -12.2, CZ, 0.46, 1.9, iron, down=True, edge=IR_HI)
    P += cyl("grip", -1.0, 4.0, 0.67, wrap2(LE_D, LE, LE_HI, 0.38))
    # 쇠 띠: 가운데 새긴 줄 하나
    band = lambda x, y, z, f: IR_DD if f not in ("up", "down") and abs((y * 4) % 1 - 0.5) < 0.12 else iron(x, y, z, f)
    for i, y in enumerate((-6.6, -1.4, 3.9, 9.6, 15.0)):
        P += cyl(f"band{i}", y, y + (0.75 if i not in (1, 2) else 0.5), 0.7, band)
    # 받침: 세 단 쇠 깃
    P += cyl("collar0", 17.0, 17.7, 0.8, iron)
    P += cyl("collar1", 17.7, 18.9, 1.02, band)
    P += cyl("collar2", 18.9, 19.3, 0.88, iron)
    # 발톱 넷: 바깥으로 벌어져 올라가다 끝이 안으로 굽는다. 가운데에 뒤로 뻗은 가시
    R = [0.72, 1.32, 1.72, 1.8, 1.58, 1.12, 0.6]
    Y = [19.0, 20.0, 21.2, 22.4, 23.5, 24.4, 24.95]
    for tag, sx, plane in (("l", -1, "xy"), ("r", 1, "xy"), ("f", -1, "zy"), ("b", 1, "zy")):
        k = 1.0 if plane == "xy" else 0.9
        pts = [(CX + sx * r * k, y, CZ) if plane == "xy" else (CX, y, CZ + sx * r * k) for r, y in zip(R, Y)]
        P += limb(f"claw{tag}", pts, 0.3, 0.1, iron, plane)
        a = pts[2]
        b = (a[0] + sx * 0.75, a[1] - 0.5, a[2]) if plane == "xy" else (a[0], a[1] - 0.5, a[2] + sx * 0.7)
        P.append(seg(f"thorn{tag}", a, b, 0.12, 0.12, W(flat(IR_HI)), plane))
    # 루비: 네모 기둥 + 긴 위 뿔 + 짧은 아래 뿔
    gm = gem(RB_LO, RB_MID, RB_HI, CX, 21.4, CZ)
    P += bipyramid("gem", CX, 20.4, 22.0, CZ, 0.72, 2.5, 1.0, gm, RB_HI)
    # 불꽃: 루비를 감싸고 위로 넘실대는 불꽃 판 둘 (십자로 엇갈림)
    def fl_shape(u, v):
        if v < 0 or v > 1:
            return None
        s_ = 0.14 * math.sin(v * 7.5)
        hwv = math.sqrt(v / 0.22) if v < 0.22 else (1 - (v - 0.22) / 0.78) ** 1.15 * (0.86 + 0.14 * math.cos(v * 19))
        return s_, hwv

    def fl_mask(u, v):
        r = fl_shape(u, v)
        return r is not None and abs(u - r[0]) <= r[1]

    def fl_col(u, v, pw, f):
        s_, hwv = fl_shape(u, v)
        t = abs(u - s_) / max(hwv, 1e-3)
        if t < 0.42 and v < 0.78:
            return mix((255, 246, 200), EMB_HI, v * 1.1)
        if t < 0.78:
            return mix(EMB_HI, EMB, (t - 0.42) / 0.36)
        return EMB_D if v > 0.15 else EMB
    for i, plane in enumerate(("xy", "zy")):
        P.append(plate(f"flame{i}", (CX, 20.2, CZ), (CX, 27.9, CZ), 1.3, fl_col, fl_mask, plane))
    return P


# ---------------------------------------------------------------- 3. 서리 지팡이
PA_D, PA, PA_HI = (168, 180, 196), (214, 222, 232), (240, 244, 250)
WI_D, WI, WI_HI = (50, 90, 160), (96, 140, 210), (170, 205, 245)
SV_DD, SV_D, SV, SV_HI = (110, 120, 140), (150, 160, 178), (200, 208, 222), (240, 244, 250)
IC_LO, IC_MID, IC_HI = (80, 156, 226), (150, 218, 250), (236, 252, 255)


def silverwood(x, y, z, face):
    """은빛 나무에 푸른 은실을 비스듬히 두 가닥 감았다."""
    if face in ("up", "down"):
        return PA_D
    a = around(x, z, face)
    for ph in (0.0, 0.5):
        k = ((y * 0.32 + a + ph) % 1)
        if k < 0.045:
            return WI_HI if k < 0.015 else WI
        if k < 0.065:
            return WI_D
    g = vnoise(a * 10, y * 0.25, 2.5, 21)
    return shade_round(mix(PA, PA_HI, 0.3 + 0.5 * g), x, z, 0.1, 0.22)


def silver(x, y, z, face):
    if face == "up":
        return SV_HI
    if face == "down":
        return SV_D
    return shade_round(mix(SV, SV_HI, 0.4 * vnoise(x * 4, y * 4, z * 4, 22)), x, z, 0.25, 0.3)


def shape_frost():
    P = []
    ice = gem(IC_LO, IC_MID, IC_HI, CX, 21.5, CZ)
    P += cyl("shaft", -11.0, -1.0, 0.53, silverwood)
    P += cyl("upper", 4.4, 16.4, 0.53, silverwood)
    P += cyl("butt", -12.0, -11.0, 0.66, silver)
    P += pyramid("ice_butt", CX, -12.0, CZ, 0.4, 2.0, ice, down=True, edge=IC_HI)
    P += cyl("grip", -1.0, 4.0, 0.64, wrap2(WI_D, WI, WI_HI, 0.32, 2))
    for j, y in enumerate((-1.45, 3.95)):
        P += cyl(f"gripcap{j}", y, y + 0.5, 0.74, silver)
    for j, y in enumerate((-7.0, 10.6)):
        P += cyl(f"band{j}", y, y + 0.4, 0.64, silver)
    # 은 받침: 위로 벌어지는 잔 (눈꽃을 새김) + 바깥으로 말려 올라가는 서리 가지 넷
    def cup(x, y, z, face):
        if face not in ("up", "down"):
            a = around(x, z, face)
            u, v = ((a * 6) % 1 - 0.5) * 1.2, y - 18.0
            for k in range(3):
                ang = math.pi / 3 * k
                if abs(u * math.sin(ang) - v * math.cos(ang)) < 0.05 and math.hypot(u, v) < 0.34:
                    return SV_DD                                       # 새긴 눈꽃 (세 줄)
        return silver(x, y, z, face)
    P += cyl("cup0", 16.4, 17.0, 0.72, silver)
    P += cyl("cup1", 17.0, 17.6, 0.92, silver)
    P += cyl("cup2", 17.6, 18.4, 1.1, cup)
    P += cyl("cup3", 18.4, 18.75, 1.22, silver)
    for tag, sx, plane in (("l", -1, "xy"), ("r", 1, "xy"), ("f", -1, "zy"), ("b", 1, "zy")):
        R, Y = [1.05, 1.55, 1.85, 1.8, 1.55], [18.5, 19.3, 20.3, 21.2, 21.8]
        pts = [(CX + sx * r, y, CZ) if plane == "xy" else (CX, y, CZ + sx * r) for r, y in zip(R, Y)]
        P += limb(f"frond{tag}", pts, 0.2, 0.08, silver, plane)
    # 가운데 큰 얼음 수정 + 둘레에 비스듬히 솟은 작은 수정 넷
    P += bipyramid("ice", CX, 18.6, 23.0, CZ, 0.68, 3.4, 0, ice, IC_HI)
    for i, (base, lean, w, hp, ht, plane) in enumerate((
            ((CX - 0.8, 18.6, CZ), -24, 0.36, 2.3, 1.1, "xy"), ((CX + 0.8, 18.6, CZ), 20, 0.32, 1.9, 0.95, "xy"),
            ((CX, 18.6, CZ - 0.8), -22, 0.3, 1.7, 0.9, "zy"), ((CX, 18.6, CZ + 0.8), 26, 0.28, 1.5, 0.8, "zy"))):
        P += crystal(f"ice_s{i}", base, lean, w, w, hp, ht, ice, plane)
    return P


# ---------------------------------------------------------------- 4. 뇌전 지팡이
DK_DD, DK_D, DK, DK_HI = (26, 26, 34), (40, 40, 52), (58, 58, 72), (92, 92, 110)
GD_DD, GD_D, GD, GD_HI = (128, 88, 28), (184, 136, 48), (236, 196, 84), (255, 236, 150)
OR_LO, OR_MID, OR_HI = (226, 150, 24), (255, 216, 70), (255, 252, 220)
VL = (255, 240, 140)


def darkiron(x, y, z, face):
    """검은 쇠 자루: 자루를 따라 감아 오르는 금빛 번개 홈 한 줄 (지그재그 선)."""
    if face in ("up", "down"):
        return DK_D
    a = around(x, z, face)
    zig = abs(((y * 0.55) % 1) - 0.5) * 0.22                         # 지그재그
    k = (a - y * 0.06 - zig) % 1
    if k < 0.035:
        return GD if k > 0.012 else GD_HI
    if k < 0.055:
        return DK_DD
    return shade_round(mix(DK, DK_HI, 0.35 * vnoise(a * 12, y * 0.5, 3.3, 31)), x, z, 0.25, 0.3)


def goldp(x, y, z, face):
    if face == "up":
        return GD_HI
    if face == "down":
        return GD_D
    v = vnoise(x * 1.5, y * 1.5, z * 1.5, 4)
    return shade_round(mix(GD, GD_HI, 0.2 + v * 0.5), x, z, 0.25, 0.3)


def orb_paint(x, y, z, face):
    """번개 구슬: 가운데가 하얗고 바깥이 금빛. 구슬을 휘감아 도는 물결 번개 띠 두 줄 (이어진 선)."""
    dx, dy, dz = x - CX, y - 23.0, z - CZ
    r = math.sqrt(dx * dx + dy * dy + dz * dz)
    c = mix(OR_HI, OR_MID, min(1, max(0, (r - 0.6) / 0.9)))
    c = mix(c, OR_LO, max(0, min(0.7, (dx + dz - dy) * 0.3)))
    a = math.atan2(dz, dx)
    for ph, h0 in ((0.0, 0.35), (2.1, -0.4)):
        w = math.sin(a * 3 + ph) * 0.32 + h0
        if abs(dy - w) < 0.08:
            return (255, 255, 236)
        if abs(dy - w) < 0.15:
            c = mix(c, (255, 250, 200), 0.5)
    return c


def shape_thunder():
    P = []
    P += cyl("shaft", -11.0, -1.0, 0.56, darkiron)
    P += cyl("upper", 4.0, 17.0, 0.56, darkiron)
    P += cyl("butt", -12.4, -11.0, 0.7, goldp)
    P += pyramid("spike", CX, -12.4, CZ, 0.44, 1.7, goldp, down=True, edge=GD_HI)
    P += cyl("grip", -1.0, 4.0, 0.67, wrap2((24, 22, 28), (44, 40, 50), (74, 68, 84), 0.36))
    for i, y in enumerate((-8.2, -3.4, -1.3, 3.9, 5.6, 12.6)):
        P += cyl(f"band{i}", y, y + 0.5, 0.7, goldp)
    P += cyl("collar0", 17.0, 17.6, 0.84, goldp)
    P += cyl("collar1", 17.6, 18.6, 1.06, goldp)
    P += cyl("stem", 18.6, 20.3, 0.36, goldp)
    # 날개 장식: 양옆으로 부채처럼 펼친 금 깃 넷 (깃대 선 + 비스듬한 깃결)
    def fe_mask(u, v):
        return 0 <= v <= 1 and abs(u) <= min(1, v / 0.12) * (1 - v) ** 0.55

    def fe_col(u, v, pw, f):
        if abs(u) < 0.09:
            return GD_HI                                               # 깃대
        c = mix(GD_HI, GD, abs(u) * 0.8 + v * 0.3)
        if abs(u) > 0.78 * min(1, v / 0.12) * (1 - v) ** 0.55:
            c = GD_D                                                   # 깃 가장자리
        return c if f != "south" else mix(c, GD_D, 0.4)
    for side in (-1, 1):
        for j, (ang, ln) in enumerate(((30, 2.4), (52, 3.0), (74, 3.1), (96, 2.5))):
            a = math.radians(ang)
            p0 = (CX + side * 0.85, 18.3 + j * 0.05, CZ)
            p1 = (p0[0] + side * ln * math.sin(a), p0[1] + ln * math.cos(a), CZ)
            P.append(plate(f"wing{'lr'[side > 0]}{j}", p0, p1, 0.55, fe_col, fe_mask, off=0.07 * j - 0.1, hd=0.06))
    # 둥근 금 고리 (가운데 홈) + 대각선 네 곳의 장식 못
    RY, RR = 23.0, 2.85
    pts = arc_pts(CX, RY, CZ, RR, -90, 270, 28)
    def ring_uv(u, v, pw, f):
        if f in ("north", "south") and abs(u) < 0.22:
            return GD_DD                                               # 고리 가운데를 따라 새긴 홈
        if f in ("north", "south") and abs(u) < 0.4:
            return GD_HI
        return goldp(pw[0], pw[1], pw[2], f)
    for i in range(28):
        P.append(seg(f"ring{i}", pts[i], pts[i + 1], 0.32, 0.36, None, ext=0.12, uvpaint=ring_uv))
    for i, ang in enumerate((45, 135, 225, 315)):
        a = math.radians(ang)
        cx_, cy_ = CX + (RR + 0.25) * math.cos(a), RY + (RR + 0.25) * math.sin(a)
        P += crystal(f"stud{i}", (cx_, cy_, CZ), 90 - ang, 0.16, 0.2, 0.05, 0.4, goldp)
    # 번개 구슬 + 구슬에서 고리로 튀는 전기 넷
    P += sphere("orb", RY, 1.45, orb_paint, 11)
    for i, ang in enumerate((20, 160, 250, 300)):
        a = math.radians(ang)
        r_pts = [1.35, 1.8, 2.15, 2.6]
        zz = [0, 0.25, -0.2, 0]
        pp = [(CX + r * math.cos(a + zj), RY + r * math.sin(a + zj), CZ) for r, zj in zip(r_pts, zz)]
        for j in range(3):
            P.append(seg(f"arc{i}{j}", pp[j], pp[j + 1], 0.06, 0.06, W(flat(VL)), ext=0.05))
    # 꼭대기 번개 장식 (지그재그)
    zz = [(CX, RY + RR + 0.1), (CX + 0.6, RY + RR + 1.3), (CX - 0.15, RY + RR + 1.75), (CX + 0.45, RY + RR + 3.4)]
    for j, w in enumerate((0.26, 0.22, 0.15)):
        P.append(seg(f"bolt{j}", (*zz[j], CZ), (*zz[j + 1], CZ), w, 0.16, W(goldp if j < 2 else flat(VL)), ext=0.12))
    return P


# ---------------------------------------------------------------- 5. 성좌 지팡이 (전설)
NV_DD, NV_D, NV, NV_HI = (14, 12, 34), (26, 22, 58), (44, 36, 92), (72, 62, 138)
SL_DD, SL_D, SL, SL_HI = (120, 120, 150), (170, 172, 200), (214, 216, 236), (246, 246, 255)
ST_LO, ST_MID, ST_HI = (226, 150, 70), (255, 218, 120), (255, 255, 240)
MOON_LO, MOON, MOON_HI = (160, 168, 214), (226, 230, 252), (255, 255, 255)
AM_LO, AM, AM_HI = (90, 40, 160), (160, 96, 230), (230, 200, 255)
CONST = [  # 자루에 새긴 별자리: (둘레 위치 0~1, 높이) 별들을 선으로 잇는다
    [(0.10, -10.2), (0.18, -8.6), (0.12, -7.1), (0.27, -6.0)],
    [(0.55, -9.4), (0.62, -8.0), (0.74, -8.3)],
    [(0.30, 5.6), (0.38, 7.4), (0.33, 9.0), (0.45, 10.1), (0.52, 8.8)],
    [(0.80, 11.6), (0.88, 13.2), (0.97, 12.4), (0.05, 14.6)],
    [(0.60, 14.2), (0.66, 15.9)],
]


def nightwood(x, y, z, face):
    """밤하늘 나무: 짙은 남보라 결 위에 은빛 선으로 이은 별자리. 별은 작은 십자 (점 대신 선)."""
    if face in ("up", "down"):
        return NV_D
    a = around(x, z, face)
    c = mix(NV, NV_HI, 0.45 * vnoise(a * 9, y * 0.18, 4.4, 41))
    c = shade_round(c, x, z, 0.12, 0.3)
    circ = 2 * math.pi * 0.6                                            # 둘레 길이 (모델 단위, 대략)
    for chain in CONST:
        for (a0, y0), (a1, y1) in zip(chain, chain[1:]):                 # 별을 잇는 선
            da = ((a1 - a0 + 0.5) % 1 - 0.5) * circ
            dy = y1 - y0
            pa = ((a - a0 + 0.5) % 1 - 0.5) * circ
            py_ = y - y0
            L2 = da * da + dy * dy
            t = max(0, min(1, (pa * da + py_ * dy) / L2))
            if math.hypot(pa - t * da, py_ - t * dy) < 0.045:
                c = mix(c, SL_D, 0.85)
        for a0, y0 in chain:                                            # 별: 작은 십자
            pa = ((a - a0 + 0.5) % 1 - 0.5) * circ
            py_ = y - y0
            if (abs(pa) < 0.05 and abs(py_) < 0.32) or (abs(py_) < 0.05 and abs(pa) < 0.32):
                c = ST_HI if abs(pa) + abs(py_) < 0.16 else SL_HI
    return c


def silverp(x, y, z, face):
    if face == "up":
        return SL_HI
    if face == "down":
        return SL_D
    return shade_round(mix(SL, SL_HI, 0.45 * vnoise(x * 5, y * 5, z * 5, 42)), x, z, 0.3, 0.3)


def moon_paint(x, y, z, face):
    """초승달: 은빛 판, 안쪽 테두리를 따라 밝은 선 한 줄, 바깥 테는 살짝 어둡게."""
    if face not in ("north", "south"):
        return MOON_LO if face in ("down", "east") else MOON
    r = math.hypot(x - CX, y - 23.0)
    if abs(r - 2.62) < 0.08:
        return MOON_HI
    if r > 3.3:
        return MOON_LO
    return mix(MOON, MOON_HI, max(0, 0.5 - abs(r - 2.9)))


def shape_celestial():
    P = []
    st = gem(ST_LO, ST_MID, ST_HI, CX, 23.3, CZ)
    P += cyl("shaft", -11.5, -1.0, 0.56, nightwood)
    P += cyl("upper", 4.0, 16.8, 0.56, nightwood)
    # 자루 끝: 은 마개 + 아래로 뾰족한 별 수정
    P += cyl("butt", -12.4, -11.5, 0.72, silverp)
    P += pyramid("star_b", CX, -12.4, CZ, 0.4, 1.7, gem(ST_LO, ST_MID, ST_HI, CX, -13, CZ), down=True, edge=ST_HI)
    P += cyl("grip", -1.0, 4.0, 0.67, wrap2((40, 26, 80), (78, 52, 150), (130, 100, 210), 0.36))
    for j, y in enumerate((-1.45, 3.95)):
        P += cyl(f"gripcap{j}", y, y + 0.5, 0.77, silverp)
    P += cyl("gripmid", 1.3, 1.62, 0.71, goldp)
    for i, (y, p) in enumerate(((-6.4, silverp), (-6.0, goldp), (10.3, silverp), (10.7, goldp))):
        P += cyl(f"band{i}", y, y + 0.35, 0.68, p)
    # 받침: 금 왕관 (두 단 고리 + 뾰족 장식 넷 + 사이사이 자수정)
    P += cyl("crown0", 16.8, 17.5, 0.9, goldp)
    P += cyl("crown1", 17.5, 18.4, 1.15, goldp)
    am = gem(AM_LO, AM, AM_HI, CX, 18.0, CZ)
    for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        P += pyramid(f"crownspike{i}", CX + dx * 0.95, 18.4, CZ + dz * 0.95, 0.2, 1.25, goldp, edge=GD_HI)
        a, b = CX + (dx - dz) * 0.83, CZ + (dz + dx) * 0.83
        P += bipyramid(f"amethyst{i}", a, 17.85, 18.05, b, 0.2, 0.3, 0.3, am, AM_HI)
    # 초승달: 받침에서 솟아 아래쪽으로 둥글게 감싸고 양 끝이 위로 뾰족하게
    MCY, R0, R1 = 23.0, 2.5, 3.45
    N = 22
    pts = []
    for k in range(N + 1):
        am_ = math.radians(-205 + k * 230 / N)
        th = (R1 - R0) * (0.22 + 0.78 * math.sin(math.pi * k / N) ** 0.8)
        pts.append((CX + (R0 + th / 2) * math.cos(am_), MCY + (R0 + th / 2) * math.sin(am_), th))
    for k in range(N):
        a, b = pts[k], pts[k + 1]
        P.append(seg(f"moon{k}", (a[0], a[1], CZ), (b[0], b[1], CZ), (a[2] + b[2]) / 4, 0.3, W(moon_paint), ext=0.08))
    P += cyl("moon_stem", 18.4, MCY - R0 + 0.2, 0.3, silverp)
    # 별 수정: 여덟 갈래 별. 갈래마다 두께 있는 쐐기 (앞뒤 세모는 깎은 면 두 쪽을 밝게 / 어둡게) + 가운데 팔면체
    SY = 23.3

    def spike_uv(u, v, pw, f):
        if abs(u) < 0.12 * (1 - v) + 0.04:
            return ST_HI                                               # 갈래 가운데 등줄
        c = mix(ST_MID, ST_LO, v * 0.8)
        return mix(c, ST_HI, 0.3) if (u > 0) == (f == "north") else mix(c, ST_LO, 0.3)
    for k in range(8):
        ln, wd = (2.4, 0.42) if k % 2 == 0 else (1.45, 0.3)
        P += crystal(f"star{k}", (CX, SY, CZ), k * 45, wd, 0.2 if k % 2 == 0 else 0.15, 0.3, ln - 0.3, st,
                     tri_uv=spike_uv)
    P += pyramid("star_ct", CX, SY + 0.2, CZ, 0.45, 0.6, st, edge=ST_HI)
    P += pyramid("star_cb", CX, SY - 0.2, CZ, 0.45, 0.6, st, down=True, edge=ST_HI)
    P.append(gem_prism("star_cp", CX, SY - 0.21, SY + 0.21, CZ, 0.45, st, ST_HI))
    # 달 끝에 매달린 작은 별 둘 (금줄 + 네 갈래 별 판)
    def s4_mask(u, v):
        x, y = u, (v - 0.5) * 2
        return abs(x) + abs(y) * 4 <= 1 or abs(y) + abs(x) * 4 <= 1 or abs(x) + abs(y) <= 0.38

    def s4_col(u, v, pw, f):
        x, y = u, (v - 0.5) * 2
        return ST_HI if abs(x) + abs(y) < 0.3 else (ST_MID if x * y > 0 else mix(ST_MID, ST_LO, 0.35))
    for side in (-1, 1):
        tag = "lr"[side > 0]
        a = pts[0] if side < 0 else pts[-1]
        mx, my = a[0] + side * 0.1, a[1] - 0.1
        P.append(seg(f"chain{tag}", (mx, my, CZ), (mx, my - 1.6, CZ), 0.05, 0.05, W(flat(GD)), ext=0.05))
        P.append(plate(f"starlet{tag}", (mx, my - 2.5, CZ), (mx, my - 1.55, CZ), 0.48, s4_col, s4_mask))
        P.append(plate(f"starlet{tag}z", (mx, my - 2.5, CZ), (mx, my - 1.55, CZ), 0.48, s4_col, s4_mask, "zy"))
    return P


def _wrap(fn):
    def build():
        ROT.clear()
        return fn()
    return build


SHAPES = {"apprentice": _wrap(shape_apprentice), "fire": _wrap(shape_fire), "frost": _wrap(shape_frost),
          "thunder": _wrap(shape_thunder), "celestial": _wrap(shape_celestial)}

# 빛나는 부품 (이름 앞부분, 밝기)
GLOW = {
    "apprentice": (("crys",), 12),
    "fire": (("gem", "flame"), 12),
    "frost": (("ice",), 11),
    "thunder": (("orb", "arc", "bolt2"), 12),
    "celestial": (("star", "moon"), 13),
}
