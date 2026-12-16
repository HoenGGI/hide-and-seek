"""검 세트 고급 모델 모양 (sword_set.py 가 쓴다).

벚꽃 검(cherry_sword.py)의 고급판과 같은 방식: 텍스처 밀도 6칸/모델 1칸, 색은 모델 표면의 3차원 위치로 정한다
(나뭇결, 강철 연마 자국, 다이아몬드 결정면, 뼈 구멍과 핏자국이 면과 면 사이로 이어진다).
모두 세로로 세워 만든 뒤 cherry_sword.build 가 (8, 8, 8) 을 축으로 -45도 돌린다.
손잡이는 예전처럼 y -1 ~ 3.5 근처, 가운데 x 8.25 에 있어서 손에 쥐는 자리는 바뀌지 않는다.
"""

import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cherry_sword as cs  # noqa: E402

HQ_D = 6
mix = cs.mix
part = cs.part


# ---------------------------------------------------------------- 공통 도구
def h3(x, y, z, s=0):
    """정수 격자 위의 0~1 난수 (같은 자리는 늘 같은 값)."""
    n = (int(x) * 73856093) ^ (int(y) * 19349663) ^ (int(z) * 83492791) ^ (s * 2654435761)
    n &= 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535


def vnoise(x, y, z, s=0):
    """부드러운 값 노이즈 0~1."""
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z)
    u, v, w = (t * t * (3 - 2 * t) for t in (x - xi, y - yi, z - zi))
    acc = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                wt = (u if dx else 1 - u) * (v if dy else 1 - v) * (w if dz else 1 - w)
                acc += wt * h3(xi + dx, yi + dy, zi + dz, s)
    return acc


def texel(x, y, z, s=0):
    """텍스처 한 칸마다 다른 난수."""
    return h3(round(x * HQ_D), round(y * HQ_D), round(z * HQ_D), s)


def face_uv(frm, to, x, y, z, face):
    """면 위의 점 -> 그 면 안에서 가장자리까지의 거리 (모델 단위)."""
    (x0, y0, z0), (x1, y1, z1) = frm, to
    if face in ("north", "south"):
        a, b = (x - x0, x1 - x), (y - y0, y1 - y)
    elif face in ("east", "west"):
        a, b = (z - z0, z1 - z), (y - y0, y1 - y)
    else:
        a, b = (x - x0, x1 - x), (z - z0, z1 - z)
    return min(min(a), min(b))


def bevel(name, frm, to, inner, edge, hi, ew=0.09):
    """작은 금속 부품: 가장자리 한 줄은 어둡게(edge), 그 안쪽 한 줄은 밝게(hi), 나머지는 inner(x, y, z, 면)."""
    def fn(x, y, z, face):
        d = face_uv(frm, to, x, y, z, face)
        if d < ew:
            return edge
        if d < 2 * ew:
            return hi
        return inner(x, y, z, face)
    return part(name, frm, to, fn)


def ring_steps(name, cx, cy, cz, r, plane, y0, y1, paint):
    """상자 여섯 개를 겹친 둥근 판 (cherry_sword 쓰바와 같은 16각).
    plane "xz": 바닥과 나란한 판 (y0~y1 두께), "xy": 앞을 보는 판 (z 로 y0~y1 두께).
    paint(dx, dy, r_rel, 면, 옆면인지) -> 색 / None."""
    parts = []
    for i, (a, b) in enumerate(cs.TSUBA_STEPS):
        if plane == "xz":
            frm, to = (cx - a * r, y0, cz - b * r), (cx + a * r, y1, cz + b * r)
        else:
            frm, to = (cx - a * r, cy - b * r, y0), (cx + a * r, cy + b * r, y1)

        def fn(x, y, z, face, plane=plane):
            if plane == "xz":
                dx, dy = x - cx, z - cz
                side = face not in ("up", "down")
            else:
                dx, dy = x - cx, y - cy
                side = face not in ("north", "south")
            rr = math.hypot(dx, dy) / r
            if rr > 1.0:
                return None
            if side and rr < 0.88:
                return None
            return paint(dx, dy, rr, face, side)
        parts.append(part(f"{name}{i}", frm, to, fn))
    return parts


def wrap(c_lo, c_mid, c_hi, period, lean, seam=0.14):
    """비스듬히 감은 끈·가죽: 둘레 방향 u 와 높이 y 로 띠를 만든다. 띠 가장자리는 어둡고 가운데가 볼록하게 밝다."""
    def fn(x, y, z, face):
        if face in ("up", "down"):
            return c_lo
        u = x if face in ("north", "south") else z
        if face in ("north", "east"):
            u = -u
        k = ((y + u * lean) / period) % 1
        if k < seam:
            return c_lo
        t = (k - seam) / (1 - seam)
        return mix(c_mid, c_hi, max(0.0, 1 - abs(t - 0.45) * 2.6))
    return fn


# ---------------------------------------------------------------- 1. 목도
W_DD, W_D, W_M, W_L, W_HI = (82, 54, 32), (122, 84, 50), (170, 126, 78), (196, 152, 98), (220, 182, 128)
LAC, LAC_HI, LAC_D = (46, 32, 24), (92, 66, 46), (26, 18, 14)
HEMP, HEMP_D, HEMP_HI = (196, 170, 120), (140, 116, 76), (226, 206, 160)


def grain(x, y, z, dark=0.0):
    """나뭇결: 길이 방향(y)으로 흐르는 결, 군데군데 짙은 결 선."""
    g = math.sin((x * 2.0 + z * 1.3 + 1.4 * vnoise(x * 0.7, y * 0.12, z * 0.7, 3)) * 8.5)
    c = mix(W_M, W_L, 0.5 + 0.4 * g)
    if g > 0.9:
        c = mix(c, W_D, 0.55)
    if texel(x, y, z, 1) < 0.04:
        c = mix(c, W_D, 0.35)
    return mix(c, W_DD, dark) if dark else c


B_Y0, B_Y1, B_TIP = 4.6, 19.5, 20.9


def bk_back(y):
    t = (y - B_Y0) / (B_TIP - B_Y0)
    return 7.3 - 0.8 * t * t


def bk_width(y):
    return 2.0 - 0.3 * (y - B_Y0) / (B_TIP - B_Y0)


def bk_blade(x, y, z, face, x0, w):
    f = min(0.999, max(0.0, (x - x0) / w))
    if face == "west" or f < 0.05:
        return mix(grain(x, y, z), W_D, 0.45)                         # 칼등
    if face == "east" or f > 0.95:
        return mix(grain(x, y, z), W_HI, 0.55)                        # 둥글게 다듬은 날
    if abs(f - 0.36) < 0.035:
        return mix(grain(x, y, z), W_D, 0.3)                          # 능선
    c = grain(x, y, z)
    return mix(c, W_HI, 0.18) if 0.45 < f < 0.7 else c                # 손때로 반들반들한 면


def shape_bokken():
    parts = []
    n = 14
    ys = [B_Y0 + (B_Y1 - B_Y0) * i / n for i in range(n + 1)]
    for i in range(n):
        y0, y1 = ys[i], ys[i + 1]
        x0, w = bk_back((y0 + y1) / 2), bk_width((y0 + y1) / 2)
        xm = x0 + w * 0.6

        def fn(x, y, z, face, x0=x0, w=w):
            return bk_blade(x, y, z, face, x0, w)
        parts.append(part(f"blade{i}", (x0, y0, 7.45), (xm, y1, 8.55), fn))
        parts.append(part(f"edge{i}", (xm, y0, 7.6), (x0 + w, y1, 8.4), fn))
    # 둥근 칼끝: 날 쪽이 둥글게 깎여 칼등으로 모인다
    x0, w = bk_back(B_Y1), bk_width(B_Y1)
    for i, (y0, y1, fr, z0, z1) in enumerate(((B_Y1, 19.95, 0.95, 7.48, 8.52), (19.95, 20.3, 0.84, 7.52, 8.48),
                                              (20.3, 20.6, 0.66, 7.58, 8.42), (20.6, B_TIP, 0.42, 7.66, 8.34))):
        def kfn(x, y, z, face, x0=x0, w=w):
            return bk_blade(x, y, z, face, x0, w)
        parts.append(part(f"tip{i}", (x0, y0, z0), (x0 + w * fr, y1, z1), kfn))

    # 쓰바: 검게 옻칠한 둥근 판 (가운데 밝은 테, 바깥 테두리)
    def tsuba(dx, dy, rr, face, side):
        if side:
            return LAC_HI
        if rr > 0.9:
            return LAC_HI if rr < 0.95 else LAC
        if abs(rr - 0.62) < 0.05:
            return LAC_HI
        return LAC_D if rr < 0.4 else LAC
    parts += ring_steps("tsuba", 8.25, 0, 8.0, 1.65, "xz", 4.05, 4.55, tsuba)
    parts.append(part("seppa", (7.4, 4.55, 7.35), (9.1, 4.75, 8.65), lambda x, y, z, f: LAC_HI if f == "up" else LAC))
    parts.append(part("seppa_b", (7.4, 3.85, 7.35), (9.1, 4.05, 8.65), lambda x, y, z, f: LAC))

    # 손잡이: 나뭇결 + 낙인(둥근 표식) + 삼끈 두 줄 + 둥근 자루 끝
    def tsuka(x, y, z, face):
        if face in ("up", "down"):
            return W_D
        if face in ("south", "north") and abs(math.hypot(x - 8.25, y - 1.55) - 0.32) < 0.07:
            return W_DD
        if face in ("south", "north") and math.hypot(x - 8.25, y - 1.55) < 0.1:
            return W_DD
        return grain(x, y * 0.6, z, 0.12)
    parts.append(part("tsuka", (7.35, -1.5, 7.45), (9.15, 3.85, 8.55), tsuka))
    cord = wrap(HEMP_D, HEMP, HEMP_HI, 0.22, 0.5)
    parts.append(part("band1", (7.25, 0.0, 7.35), (9.25, 0.55, 8.65), cord))
    parts.append(part("band2", (7.25, 2.6, 7.35), (9.25, 3.15, 8.65), cord))

    def kashira(x, y, z, face):
        if face == "down":
            r = math.hypot(x - 8.25, z - 8.0)
            return W_D if int(r * 7) % 2 else W_M                     # 나이테
        return grain(x, y, z, 0.3)
    parts.append(part("kashira", (7.45, -1.95, 7.5), (9.05, -1.5, 8.5), kashira))
    parts.append(part("kashira2", (7.7, -2.15, 7.7), (8.8, -1.95, 8.3), kashira))
    return parts


# ---------------------------------------------------------------- 2. 철 롱소드
S_DD, S_D, S_M, S_L, S_HI, S_EDGE = (70, 74, 84), (110, 116, 126), (168, 174, 184), (200, 205, 214), (228, 232, 238), (250, 252, 255)
FUL_D, FUL = (96, 102, 114), (138, 146, 158)
LEA_D, LEA, LEA_HI = (58, 34, 20), (104, 64, 40), (140, 92, 58)
GEM_D, GEM, GEM_HI = (110, 18, 24), (178, 36, 44), (246, 150, 150)
L_CX = 8.25
L_Y0, L_Y1, L_TIP = 4.85, 20.4, 23.3


def ls_hw(y):
    return 1.25 - 0.3 * (y - L_Y0) / (L_Y1 - L_Y0)


def steel_polish(x, y, z):
    """연마 자국: 길이 방향 가는 줄."""
    return vnoise(x * 9, y * 0.4, z * 9, 7)


def ls_blade(x, y, z, face, hw):
    if face in ("east", "west"):
        return S_EDGE
    a = min(1.0, abs(x - L_CX) / hw)
    p = steel_polish(x, y, z)
    if face in ("up", "down"):
        return S_L
    if a < 0.17 and 6.1 < y < 17.6 - 1.4 * (a / 0.17) ** 2:          # 가운데 홈(풀러), 끝은 둥글게 닫힌다
        return mix(FUL_D, FUL, (a / 0.17) ** 0.7)
    if y < 6.1 and abs(x - L_CX) < 0.32 and abs(y - 5.45) < 0.32:     # 밑동의 대장장이 각인 (십자)
        if abs(x - L_CX) < 0.05 or abs(y - 5.45) < 0.05:
            return S_D
    if a > 0.93:
        return S_EDGE
    if a > 0.62:                                                       # 날 쪽 경사면: 날로 갈수록 밝게
        return mix(S_L, S_HI, (a - 0.62) / 0.31)
    if 0.17 <= a < 0.22:
        return S_D if y < 17.6 else S_M                                # 홈 가장자리
    return mix(S_M, S_L, 0.35 + 0.4 * p)


def shape_longsword():
    parts = []
    n = 8
    ys = [L_Y0 + (L_Y1 - L_Y0) * i / n for i in range(n + 1)]
    for i in range(n):
        y0, y1 = ys[i], ys[i + 1]
        hw = ls_hw((y0 + y1) / 2)

        def fn(x, y, z, face, hw=hw):
            return ls_blade(x, y, z, face, hw)
        parts.append(part(f"blade{i}", (L_CX - hw * 0.62, y0, 7.6), (L_CX + hw * 0.62, y1, 8.4), fn))
        parts.append(part(f"edgeL{i}", (L_CX - hw, y0, 7.78), (L_CX - hw * 0.62, y1, 8.22), fn))
        parts.append(part(f"edgeR{i}", (L_CX + hw * 0.62, y0, 7.78), (L_CX + hw, y1, 8.22), fn))
    # 칼끝: 양쪽에서 고르게 좁아진다
    steps = 6
    for i in range(steps):
        y0 = L_Y1 + (L_TIP - L_Y1) * i / steps
        y1 = L_Y1 + (L_TIP - L_Y1) * (i + 1) / steps
        t = (i + 0.5) / steps
        hw = ls_hw(L_Y1) * (1 - t) ** 0.85 + 0.06
        th = 0.4 * (1 - 0.7 * t)

        def tfn(x, y, z, face, hw=hw):
            return ls_blade(x, y, z, face, hw)
        parts.append(part(f"point{i}", (L_CX - hw, y0, 8 - th), (L_CX + hw, y1, 8 + th), tfn))

    # 십자 가드: 가운데 보석 장식판 + 점점 가늘어지는 팔 + 끝이 벌어진 마개
    def steel_body(x, y, z, face):
        if face == "up":
            return S_HI
        if face == "down":
            return S_D
        return mix(S_M, S_L, vnoise(x * 3, y * 3, z * 3, 2))

    def center(x, y, z, face):
        if face in ("south", "north"):
            r = math.hypot(x - L_CX, y - 4.15)
            if r < 0.36:
                if r < 0.12 and x < L_CX:
                    return GEM_HI
                return mix(GEM, GEM_D, (x - L_CX + y - 4.15 + 0.5) / 1.0) if r < 0.3 else S_DD
            if r < 0.46:
                return S_HI
        return steel_body(x, y, z, face)
    parts.append(bevel("guard_c", (7.2, 3.45, 7.25), (9.3, 4.85, 8.75), center, S_DD, S_HI))

    def arm(x, y, z, face, yc=4.15):
        if face in ("south", "north") and abs(y - yc) < 0.05:
            return S_D                                                 # 팔 가운데 새긴 줄
        return steel_body(x, y, z, face)
    for side in (-1, 1):
        def X(a, b, side=side):
            return (L_CX + side * a, L_CX + side * b) if side > 0 else (L_CX - b, L_CX - a)
        for j, (a, b, h, t) in enumerate(((1.05, 2.05, 0.45, 0.55), (2.05, 2.95, 0.36, 0.5), (2.95, 3.5, 0.3, 0.45))):
            xa, xb = X(a, b)
            parts.append(bevel(f"arm{j}{'lr'[side > 0]}", (xa, 4.15 - h, 8 - t), (xb, 4.15 + h, 8 + t), arm, S_DD, S_HI, 0.07))
        xa, xb = X(3.5, 4.0)
        parts.append(bevel(f"quillon{'lr'[side > 0]}", (xa, 3.5, 7.35), (xb, 4.8, 8.65), steel_body, S_DD, S_HI))
        xa, xb = X(4.0, 4.2)
        parts.append(part(f"finial{'lr'[side > 0]}", (xa, 3.85, 7.6), (xb, 4.45, 8.4), lambda x, y, z, f: S_L))

    # 손잡이: 가죽을 비스듬히 감고 가운데 두 줄 마디, 위아래 쇠고리
    parts.append(part("grip", (7.6, -0.5, 7.6), (8.9, 3.2, 8.4), wrap(LEA_D, LEA, LEA_HI, 0.38, 0.8)))
    for j, yc in enumerate((0.75, 1.95)):
        parts.append(part(f"riser{j}", (7.52, yc - 0.1, 7.52), (8.98, yc + 0.1, 8.48),
                          lambda x, y, z, f: LEA_HI if f == "up" else LEA_D))
    for j, (y0, y1) in enumerate(((3.2, 3.45), (-0.75, -0.5))):
        parts.append(bevel(f"ferrule{j}", (7.45, y0, 7.45), (9.05, y1, 8.55), steel_body, S_DD, S_HI, 0.06))

    # 바퀴 모양 폼멜: 둥근 판 가운데 붉은 보석
    def pommel(dx, dy, rr, face, side):
        if side:
            return S_L if dy > 0 else S_D
        if rr > 0.86:
            return S_HI if dy - dx > 0 else S_D                        # 바깥 테 (빛 받는 쪽 밝게)
        if rr > 0.78:
            return S_DD
        if rr < 0.4:
            if math.hypot(dx + 0.12, dy - 0.12) < 0.12:
                return GEM_HI
            return mix(GEM, GEM_D, (rr / 0.4) ** 1.5)
        if rr < 0.48:
            return S_HI
        return mix(S_M, S_L, 0.5 + 0.5 * math.sin(math.atan2(dy, dx) * 8))   # 방사형 결
    parts += ring_steps("pommel", L_CX, -1.6, 0, 0.95, "xy", 7.4, 8.6, pommel)
    parts.append(part("pommel_cap", (7.95, -2.8, 7.7), (8.55, -2.5, 8.3), lambda x, y, z, f: S_L))
    return parts


# ---------------------------------------------------------------- 3. 다이아 레이피어
D_DEEP, D_D, D_M, D_HI, D_W = (26, 104, 120), (54, 150, 160), (110, 220, 226), (200, 250, 252), (244, 255, 255)
G_DD, G_D, G_M, G_HI = (112, 70, 18), (168, 114, 34), (224, 172, 60), (255, 226, 128)
WIRE_D, WIRE, WIRE_HI = (20, 84, 92), (40, 140, 148), (120, 210, 214)
R_CX = 8.25
R_Y0, R_Y1, R_TIP = 5.6, 24.8, 27.2


def rp_hw(y):
    return 0.42 - 0.24 * (y - R_Y0) / (R_Y1 - R_Y0)


def crystal(x, y, z, face, hw):
    """다이아몬드 칼날: 가운데 능선 왼쪽 면은 밝고 오른쪽 면은 어둡다. 비스듬한 결정 결, 반짝이."""
    if texel(x, y, z, 5) > 0.975:
        return D_W
    if face in ("up", "down"):
        return D_HI
    if face == "west":
        return D_HI
    if face == "east":
        return D_D
    f = (x - R_CX) / hw
    if abs(f) < 0.12:
        return D_W                                                     # 능선
    streak = ((y * 1.1 + f * 1.6 + (1 if face == "north" else 0)) % 2.6) < 0.22
    c = mix(D_HI, D_M, (f + 1) / 2) if f < 0 else mix(D_M, D_D, f)
    if streak:
        c = mix(c, D_W, 0.55)
    if abs(f) > 0.9:
        c = mix(c, D_W, 0.5)                                           # 날
    return c


def gold(x, y, z, face):
    if face == "up":
        return G_HI
    if face == "down":
        return G_D
    v = vnoise(x * 4, y * 4, z * 4, 4)
    c = mix(G_M, G_HI, v * 0.7)
    if ((x + y + z) * 5) % 1 < 0.08:
        c = mix(c, G_D, 0.6)                                           # 비스듬한 세공 결
    return c


def shape_rapier():
    parts = []
    n = 8
    ys = [R_Y0 + (R_Y1 - R_Y0) * i / n for i in range(n + 1)]
    for i in range(n):
        y0, y1 = ys[i], ys[i + 1]
        hw = rp_hw((y0 + y1) / 2)

        def fn(x, y, z, face, hw=hw):
            return crystal(x, y, z, face, hw)
        parts.append(part(f"blade{i}", (R_CX - hw * 0.55, y0, 7.74), (R_CX + hw * 0.55, y1, 8.26), fn))
        parts.append(part(f"bladeL{i}", (R_CX - hw, y0, 7.87), (R_CX - hw * 0.55, y1, 8.13), fn))
        parts.append(part(f"bladeR{i}", (R_CX + hw * 0.55, y0, 7.87), (R_CX + hw, y1, 8.13), fn))
    for i in range(4):
        y0 = R_Y1 + (R_TIP - R_Y1) * i / 4
        y1 = R_Y1 + (R_TIP - R_Y1) * (i + 1) / 4
        hw = rp_hw(R_Y1) * (1 - (i + 0.5) / 4) + 0.04

        def tfn(x, y, z, face, hw=hw):
            return crystal(x, y, z, face, hw)
        parts.append(part(f"tip{i}", (R_CX - hw, y0, 8 - 0.22 + 0.04 * i), (R_CX + hw, y1, 8 + 0.22 - 0.04 * i), tfn))

    def gpart(name, frm, to, ew=0.06):
        parts.append(bevel(name, frm, to, gold, G_DD, G_HI, ew))

    # 날 밑동 (금 리카소) 과 고리 가드 (위에서 보면 네모 고리)
    gpart("ricasso", (7.8, 3.5, 7.7), (8.7, R_Y0, 8.3))
    for name, frm, to in (("ring_f", (6.75, 3.5, 6.25), (9.75, 3.85, 6.6)), ("ring_b", (6.75, 3.5, 9.4), (9.75, 3.85, 9.75)),
                          ("ring_l", (6.75, 3.5, 6.6), (7.1, 3.85, 9.4)), ("ring_r", (9.4, 3.5, 6.6), (9.75, 3.85, 9.4))):
        gpart(name, frm, to, 0.05)
    # 가로 가드: 가운데 마디, 왼쪽 끝은 위로 말리고 오른쪽 끝은 내려와 손등을 감싼다 (너클 보우)
    gpart("cross_c", (7.25, 2.75, 7.4), (9.25, 3.5, 8.6))
    gpart("cross", (5.75, 3.0, 7.75), (10.75, 3.4, 8.25), 0.05)
    gpart("curl_l", (5.75, 3.4, 7.75), (6.15, 4.4, 8.25), 0.05)
    gpart("curl_l2", (6.15, 4.0, 7.75), (6.55, 4.4, 8.25), 0.05)
    parts.append(part("ball_l", (5.6, 4.4, 7.7), (6.3, 4.85, 8.3), lambda x, y, z, f: G_HI if f == "up" else G_M))
    gpart("bow", (10.35, -1.25, 7.8), (10.75, 3.0, 8.2), 0.05)
    gpart("bow_knot", (10.25, 0.6, 7.7), (10.85, 1.2, 8.3), 0.05)
    gpart("bow_b", (8.75, -1.75, 7.8), (10.75, -1.25, 8.2), 0.05)

    # 가운데 마디 앞뒤에 박은 작은 다이아몬드
    def jewel(x, y, z, face):
        if face in ("south", "north"):
            return D_W if (x < R_CX and y > 3.12) else (D_HI if x < R_CX else D_M)
        return D_D
    parts.append(part("jewel_f", (8.0, 2.88, 7.3), (8.5, 3.38, 7.4), jewel))
    parts.append(part("jewel_b", (8.0, 2.88, 8.6), (8.5, 3.38, 8.7), jewel))

    # 손잡이: 꼬아 감은 청록 철사 + 위아래 금 고리
    parts.append(part("grip", (7.75, -1.0, 7.65), (8.75, 2.75, 8.35), wrap(WIRE_D, WIRE, WIRE_HI, 0.16, 0.9, 0.25)))
    gpart("ferrule_t", (7.65, 2.5, 7.55), (8.85, 2.75, 8.45), 0.04)
    gpart("ferrule_b", (7.65, -1.25, 7.55), (8.85, -1.0, 8.45), 0.04)
    # 폼멜: 둥근 금 구슬 + 꼭대기의 깎은 다이아몬드
    gpart("pommel", (7.5, -2.0, 7.5), (9.0, -1.25, 8.5))
    gpart("pommel2", (7.7, -2.3, 7.7), (8.8, -2.0, 8.3), 0.04)

    def gem(x, y, z, face):
        if face == "down":
            return D_HI
        if face in ("south", "west"):
            return D_W if y < -2.6 else D_HI
        return D_M if y < -2.6 else D_D
    parts.append(part("pommel_gem", (7.85, -2.95, 7.65), (8.65, -2.3, 8.35), gem))
    parts.append(part("pommel_gem2", (8.05, -3.15, 7.85), (8.45, -2.95, 8.15), lambda x, y, z, f: D_W))
    return parts


# ---------------------------------------------------------------- 4. 폭군 쌍검
B_DD, B_D, B_M, B_HI, B_T = (128, 108, 74), (168, 150, 112), (222, 208, 174), (240, 232, 206), (255, 252, 240)
BL_D, BL, BL_L = (96, 20, 18), (150, 46, 38), (190, 110, 88)
SOCKET = (120, 96, 68)
HIDE_D, HIDE, HIDE_HI = (30, 44, 24), (56, 78, 44), (84, 108, 64)
CORD_D, CORD, CORD_HI = (60, 44, 30), (92, 70, 48), (128, 100, 70)
T_Y0, T_Y1 = 4.75, 14.75


def tw_back(y):
    t = (y - T_Y0) / (T_Y1 - T_Y0)
    return 7.0 + 2.95 * t ** 1.8


def tw_edge(y):
    t = (y - T_Y0) / (T_Y1 - T_Y0)
    return 9.75 + 1.2 * t ** 1.3


EYE_D, EYE, EYE_HI = (150, 62, 14), (226, 140, 36), (255, 214, 120)


def bone(x, y, z, face, f=0.4):
    """매끈한 뼈: 등 쪽은 누렇고 어둡게, 날 쪽은 희게. 넓게 번지는 은은한 얼룩만 있고 점은 없다."""
    c = mix(B_D, B_HI, min(1.0, 0.25 + f))
    return mix(c, B_M, 0.25 * vnoise(x * 0.7, y * 0.5, z * 0.7, 8))


def blade_deco(x, y, f, x0, w, y0, seg):
    """칼날 몸통 장식 (앞뒤 면). 픽셀이 빠지지 않게 모델 단위로 굵기를 잡는다.
    등 쪽: 한 마디 건너 붉은 V자 문양 / 가운데: 칼 곡선을 따라 파인 홈 / 날 쪽: 물결 진 붉은 띠."""
    u, v = x - x0, y - y0
    if seg % 2 == 1 and seg < 9 and f < 0.38:
        k = v - 0.2 - abs(u - w * 0.19) * 0.75
        if 0 <= k < 0.24:
            return BL_D if k < 0.17 else BL                            # 위를 향한 V자
    g = abs(u - w * 0.56)
    if g < 0.1:
        return B_DD                                                    # 파인 홈
    if g < 0.22 and u > w * 0.56:
        return B_T                                                     # 홈 아래 빛
    edge = 0.8 + 0.05 * math.sin(y * 1.7)
    if f > edge:
        return mix(BL, BL_D, min(1.0, (f - edge) / 0.12))              # 날 쪽 붉은 띠
    return None


def shape_twin():
    parts = []
    n = 10
    ys = [T_Y0 + (T_Y1 - T_Y0) * i / n for i in range(n + 1)]
    for i in range(n):
        y0, y1 = ys[i], ys[i + 1]
        ym = (y0 + y1) / 2
        x0, x1 = tw_back(ym), tw_edge(ym)
        w = x1 - x0
        xa, xb = x0 + w * 0.4, x0 + w * 0.72

        def fn(x, y, z, face, x0=x0, w=w, y0=y0, i=i):
            f = min(0.999, max(0.0, (x - x0) / w))
            if face == "west":
                return mix(B_DD, B_D, 0.6)
            if face == "east" or f > 0.94:
                return B_T                                             # 날
            if face == "up":
                return B_HI
            if face == "down":
                return B_D
            if abs(f - 0.4) < 0.025 or abs(f - 0.72) < 0.025:
                return B_D                                             # 깎인 단 경계
            return blade_deco(x, y, f, x0, w, y0, i) or bone(x, y, z, face, f)
        parts.append(part(f"spine{i}", (x0, y0, 7.3), (xa, y1, 8.7), fn))
        parts.append(part(f"body{i}", (xa, y0, 7.5), (xb, y1, 8.5), fn))
        parts.append(part(f"edge{i}", (xb, y0, 7.75), (x1, y1, 8.25), fn))
    # 칼끝: 날 쪽으로 휘어 올라가 송곳니처럼 뾰족하다
    tipc = lambda x, y, z, f: B_T if y > 16.2 else mix(B_HI, B_T, (y - 14.75) / 1.5)  # noqa: E731
    parts += [part("tip1", (10.0, T_Y1, 7.55), (11.0, 15.75, 8.45), tipc),
              part("tip2", (10.5, 15.75, 7.7), (11.25, 16.5, 8.3), tipc),
              part("tip3", (10.85, 16.5, 7.82), (11.35, 17.0, 8.18), tipc)]

    def bonep(x, y, z, face):
        if face == "up":
            return B_HI
        if face == "down":
            return B_D
        return bone(x, y, z, face, 0.35)

    def bright(x, y, z, face):
        return B_T if face == "up" else bone(x, y, z, face, 0.7)
    # 등 쪽 톱니 세 개 (세 단, 칼끝 쪽으로 기운다)
    for i, y in enumerate((8.0, 10.5, 12.25)):
        x0 = tw_back(y + 0.45)
        parts += [part(f"tooth{i}a", (x0 - 0.5, y, 7.55), (x0, y + 0.9, 8.45), bonep),
                  part(f"tooth{i}b", (x0 - 0.85, y + 0.35, 7.7), (x0 - 0.5, y + 0.9, 8.3), bright),
                  part(f"tooth{i}c", (x0 - 1.1, y + 0.6, 7.82), (x0 - 0.85, y + 0.9, 8.18), lambda x, y, z, f: B_T)]
    # 양면의 뼈 마디
    for i, y in enumerate((6.0, 8.75, 11.25)):
        x0 = tw_back(y + 0.4) + 0.1
        parts += [part(f"node{i}f", (x0, y, 7.1), (x0 + 0.8, y + 0.8, 7.3), bright),
                  part(f"node{i}b", (x0, y, 8.7), (x0 + 0.8, y + 0.8, 8.9), bright)]

    def eye(x, y, z, face):
        """가드 앞뒤 돌기에 박은 폭군의 눈 (호박색, 세로로 찢어진 눈동자). 빛나지는 않는다."""
        if face not in ("north", "south"):
            return bright(x, y, z, face)
        dx, dy = (x - 8.375) / 0.4, (y - 4.375) / 0.25
        r = math.hypot(dx, dy)
        if r > 1.0:
            return bright(x, y, z, face)
        if r > 0.8:
            return B_DD                                                # 눈 테두리
        if abs(x - 8.375) < 0.055 and abs(dy) < 0.85:
            return (24, 12, 8)                                         # 세로 눈동자
        if dx < -0.25 and dy > 0.2:
            return EYE_HI
        return mix(EYE, EYE_D, r / 0.8)

    # 가드: 등뼈 마디 (가로 줄 무늬) + 앞뒤 돌기 + 날 쪽 갈고리 + 등 쪽 가시
    def vert(x, y, z, face):
        if face == "up":
            return B_HI
        if face == "down":
            return B_D
        k = (y * 4) % 1
        return B_D if k < 0.2 else bone(x, y, z, face, 0.4)
    parts.append(part("guard", (6.5, 4, 7.25), (10.25, 4.75, 8.75), vert))
    parts += [part("knob_f", (7.5, 3.85, 6.8), (9.25, 4.9, 7.25), bonep),
              part("knob_b", (7.5, 3.85, 8.75), (9.25, 4.9, 9.2), bonep),
              part("knob_f2", (7.9, 4.05, 6.5), (8.85, 4.7, 6.8), eye),
              part("knob_b2", (7.9, 4.05, 9.2), (8.85, 4.7, 9.5), eye),
              part("hook1", (9.9, 2.6, 7.45), (10.7, 4.0, 8.55), bonep),
              part("hook2", (9.6, 1.6, 7.6), (10.4, 2.6, 8.4), bright),
              part("hook3", (9.3, 1.1, 7.75), (9.9, 1.6, 8.25), lambda x, y, z, f: B_T),
              part("spur1", (6.0, 4.2, 7.55), (6.5, 5.3, 8.45), bonep),
              part("spur2", (5.75, 5.0, 7.7), (6.2, 5.9, 8.3), lambda x, y, z, f: B_T)]

    # 손잡이: 비스듬히 감은 짙은 녹색 가죽 + 도톰하게 감은 끈 세 줄
    hide = wrap(HIDE_D, HIDE, HIDE_HI, 0.7, 0.25, 0.18)
    parts.append(part("grip", (7.6, -1, 7.6), (8.9, 4, 8.4), hide))
    cord = wrap(CORD_D, CORD, CORD_HI, 0.17, 0.6, 0.2)
    for j, y in enumerate((-0.5, 1.25, 3.0)):
        parts.append(part(f"wrap{j}", (7.45, y, 7.45), (9.05, y + 0.5, 8.55), cord))
    # 날 밑동: 끈을 감은 띠와 붉은 매듭
    parts.append(part("collar", (6.85, 4.75, 7.2), (9.9, 5.3, 8.8), wrap(CORD_D, CORD, CORD_HI, 0.275, 0.0, 0.25)))
    parts.append(part("knot", (6.5, 4.78, 7.7), (6.85, 5.28, 8.3), lambda x, y, z, f: BL if f != "down" else BL_D))
    parts.append(part("knot_tail", (6.55, 4.1, 7.85), (6.75, 4.78, 8.15), lambda x, y, z, f: BL_D))
    # 자루 끝에 매단 작은 송곳니 장식 (붉은 구슬 + 끈 + 이빨)
    parts += [part("bead", (7.47, -2.0, 7.82), (7.78, -1.75, 8.13), lambda x, y, z, f: BL),
              part("string", (7.56, -2.55, 7.91), (7.69, -2.0, 8.04), lambda x, y, z, f: CORD_D),
              part("fang1", (7.42, -2.95, 7.83), (7.83, -2.55, 8.12), lambda x, y, z, f: B_HI if y > -2.65 else B_T),
              part("fang2", (7.5, -3.3, 7.88), (7.72, -2.95, 8.07), lambda x, y, z, f: B_T)]
    # 자루 끝: 뼈 마개 + 아래로 휜 발톱
    parts += [part("cap", (7.35, -1.75, 7.35), (9.15, -1.0, 8.65), bonep),
              part("claw1", (8.5, -2.6, 7.55), (9.4, -1.75, 8.45), bonep),
              part("claw2", (9.1, -3.2, 7.65), (9.8, -2.6, 8.35), bright),
              part("claw3", (9.5, -3.6, 7.75), (10.0, -3.2, 8.25), lambda x, y, z, f: B_T)]
    return parts


SHAPES = {"bokken": shape_bokken, "longsword": shape_longsword, "rapier": shape_rapier, "twin": shape_twin}

# 은은하게 빛나는 부품 (이름 앞부분, 밝기)
GLOW = {"rapier": (("blade", "tip"), 5)}
