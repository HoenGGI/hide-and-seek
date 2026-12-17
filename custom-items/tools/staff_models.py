"""지팡이 세트 고급 모델 모양 (staff_set.py 가 쓴다).

검 세트 고급판(sword_models.py)과 같은 방식: 텍스처 밀도 6칸/모델 1칸, 색은 모델 표면의 3차원 위치로 정한다
(나뭇결·불씨 금·은실·번개 홈·별자리 선이 면과 면 사이로 이어진다). 점 무늬는 쓰지 않고 선과 판으로만 그린다.
모두 세로로 세워 만든 뒤 cherry_sword.build 가 (8, 8, 8) 을 축으로 -45도 돌린다.
손에 쥐는 자리(y -1 ~ 4, 가운데 x 8.25)는 예전과 같고, 아래로 자루 끝이, 위로 지팡이 머리가 뻗는다.
자루는 굵기가 다른 상자 두 개를 십자로 겹쳐 팔각형처럼 둥글게 보이게 한다.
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
def shaft(prefix, segs, hw, paint, k=0.62):
    """둥근 자루: (y0, y1, x 어긋남) 마디마다 넓은 상자 + 좁은 상자를 십자로 겹친다 (팔각 단면)."""
    parts = []
    for i, (y0, y1, dx) in enumerate(segs):
        cx = CX + dx
        parts.append(part(f"{prefix}{i}a", (cx - hw, y0, CZ - hw * k), (cx + hw, y1, CZ + hw * k), paint))
        parts.append(part(f"{prefix}{i}b", (cx - hw * k, y0, CZ - hw), (cx + hw * k, y1, CZ + hw), paint))
    return parts


def ring(prefix, y0, y1, hw, paint, k=0.62, cx=CX):
    """자루를 두르는 띠 (팔각)."""
    return [part(f"{prefix}a", (cx - hw, y0, CZ - hw * k), (cx + hw, y1, CZ + hw * k), paint),
            part(f"{prefix}b", (cx - hw * k, y0, CZ - hw), (cx + hw * k, y1, CZ + hw), paint)]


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


def metal(lo, mid, hi, grain=3.0, seed=2):
    """두드려 편 금속: 세로로 가는 결 + 면 명암."""
    def fn(x, y, z, face):
        if face == "up":
            return hi
        if face == "down":
            return lo
        v = vnoise(x * grain, y * 0.6, z * grain, seed)
        return lit(mix(mid, hi, 0.15 + 0.5 * v), face, 0.12, 0.2)
    return fn


def gem(lo, mid, hi, cx, cy, cz, bands=5.0, seed=9):
    """보석·수정: 가운데에서 바깥으로 갈수록 짙어지고, 비스듬한 결정 면 경계선(굵은 선)이 지나간다.
    선 굵기는 텍스처 한 칸보다 두껍게 잡아서 점처럼 끊기지 않는다."""
    period = 6.0 / bands
    def fn(x, y, z, face):
        dx, dy, dz = x - cx, y - cy, z - cz
        r = math.sqrt(dx * dx + dy * dy * 0.6 + dz * dz)
        c = mix(hi, mid, min(1, r * 0.8))
        c = mix(c, lo, max(0, min(1, (dx + dz) * 0.45 + 0.1)))
        u = dx - dz if face in ("north", "south", "up", "down") else dz - dx
        k = ((dy * 0.9 + u * 1.2) / period) % 1
        if k < 0.2:
            c = mix(c, hi, 0.55)                                       # 결정 면 경계 (밝은 선)
        elif k > 0.55:
            c = mix(c, lo, 0.18)                                       # 면 하나 건너 조금 어둡게
        if face in ("up", "west"):
            c = mix(c, hi, 0.3)
        if face in ("down", "east"):
            c = mix(c, lo, 0.25)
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
    c = lit(c, face, 0.1, 0.18)
    return mix(c, OAK_DD, dark) if dark else c


def shape_apprentice():
    parts = []
    parts += shaft("shaft", [(-11.5, -6.5, 0.0), (-6.5, -1.0, 0.12)], 0.55, oak)
    # 자루 끝: 나이테가 보이는 둥근 마디
    parts += ring("butt", -12.4, -11.5, 0.66, lambda x, y, z, f: oak(x, y, z, f, 0.25))
    # 손잡이: 하늘빛 천을 비스듬히 감고 위아래를 삼끈으로 묶었다
    parts += ring("grip", -1.0, 4.0, 0.66, wrap(CL_D, CL, CL_HI, 0.42, 0.7))
    for j, y in enumerate((-1.25, 3.85)):
        parts += ring(f"tie{j}", y, y + 0.4, 0.74, wrap(TWINE_D, TWINE, TWINE_HI, 0.13, 0.9))
    parts.append(part("tail", (8.95, 2.0, 7.9), (9.15, 3.9, 8.1), lambda x, y, z, f: CL_D if y < 2.3 else CL))
    parts += shaft("upper", [(4.0, 9.0, -0.12), (9.0, 13.5, 0.0), (13.5, 17.8, 0.16)], 0.55, oak)
    # 갈라지는 옹이 마디
    parts += ring("knot", 17.8, 19.4, 0.8, lambda x, y, z, f: oak(x, y * 0.5, z, f, 0.2))
    # 세 갈래 가지: 바깥으로 벌어졌다가 안으로 굽어 수정을 감싼다 (마디를 나눠 휘게)
    branch = lambda x, y, z, f: oak(x, y, z, f, 0.08)
    for side in (-1, 1):
        pts = [(0.95, 19.4, 20.6), (1.25, 20.6, 21.8), (1.3, 21.8, 22.9), (1.05, 22.9, 23.9), (0.65, 23.9, 24.6)]
        for i, (off, y0, y1) in enumerate(pts):
            t = 0.34 - 0.04 * i
            x0 = CX + side * off
            parts.append(part(f"prong{'lr'[side > 0]}{i}", (x0 - t, y0, CZ - t), (x0 + t, y1, CZ + t), branch))
    for name, z0, z1 in (("prong_f", 6.85, 7.4), ("prong_b", 8.6, 9.15)):
        parts.append(part(name + "0", (CX - 0.22, 19.4, z0), (CX + 0.22, 21.0, z1), branch))
    parts.append(part("prong_f1", (CX - 0.18, 21.0, 7.0), (CX + 0.18, 21.9, 7.42), branch))
    parts.append(part("prong_b1", (CX - 0.18, 21.0, 8.58), (CX + 0.18, 21.9, 9.0), branch))

    # 잎 두 장 (가운데 잎맥 선)
    def leaf(x, y, z, face, y0=21.2, y1=21.85):
        if face in ("north", "south", "up") and abs(y - (y0 + y1) / 2) < 0.05:
            return LEAF_D
        return LEAF_HI if face == "up" else lit(LEAF, face)
    for i, (x0, y0, d) in enumerate(((9.55, 21.3, 1), (6.95, 20.0, -1))):
        def lx(a, b, x0=x0, d=d):
            return (x0 + a, x0 + b) if d > 0 else (x0 - b, x0 - a)
        xa, xb = lx(0.0, 0.35)
        parts.append(part(f"leaf{i}s", (xa, y0 + 0.2, 7.92), (xb, y0 + 0.4, 8.08), lambda x, y, z, f: LEAF_D))
        xa, xb = lx(0.35, 1.25)
        parts.append(part(f"leaf{i}a", (xa, y0, 7.84), (xb, y0 + 0.6, 8.16),
                          lambda x, y, z, f, y0=y0: leaf(x, y, z, f, y0, y0 + 0.6)))
        xa, xb = lx(1.25, 1.65)
        parts.append(part(f"leaf{i}b", (xa, y0 + 0.12, 7.88), (xb, y0 + 0.48, 8.12),
                          lambda x, y, z, f, y0=y0: leaf(x, y, z, f, y0 + 0.12, y0 + 0.48)))
    # 하늘빛 수정: 팔각 기둥 + 위아래 뾰족 (가지 사이에 떠 있다)
    cr = gem(AR_LO, AR_MID, AR_HI, CX, 22.2, CZ, 3.5)
    parts += [part("crys0a", (CX - 0.75, 20.6, CZ - 0.5), (CX + 0.75, 23.4, CZ + 0.5), cr),
              part("crys0b", (CX - 0.5, 20.6, CZ - 0.75), (CX + 0.5, 23.4, CZ + 0.75), cr),
              part("crys1", (CX - 0.45, 23.4, CZ - 0.45), (CX + 0.45, 24.4, CZ + 0.45), cr),
              part("crys2", (CX - 0.2, 24.4, CZ - 0.2), (CX + 0.2, 25.0, CZ + 0.2), flat(AR_HI)),
              part("crys3", (CX - 0.4, 19.9, CZ - 0.4), (CX + 0.4, 20.6, CZ + 0.4), cr)]
    return parts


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
    return lit(c, face, 0.08, 0.25)


def shape_fire():
    parts = []
    iron = metal(IR_D, IR, IR_HI)
    parts += shaft("shaft", [(-11.0, -6.0, 0), (-6.0, -1.0, 0)], 0.58, char)
    parts += shaft("upper", [(4.0, 10.0, 0), (10.0, 17.0, 0)], 0.58, char)
    # 쇠 송곳 자루 끝
    parts += ring("butt", -12.2, -11.0, 0.7, iron)
    parts += [part("spike0", (CX - 0.42, -13.0, CZ - 0.42), (CX + 0.42, -12.2, CZ + 0.42), iron),
              part("spike1", (CX - 0.22, -13.8, CZ - 0.22), (CX + 0.22, -13.0, CZ + 0.22), flat(IR_HI))]
    # 손잡이: 가죽을 비스듬히 감고 쇠고리 둘
    parts += ring("grip", -1.0, 4.0, 0.68, wrap(LE_D, LE, LE_HI, 0.36, 0.75))
    # 쇠 띠: 가운데 새긴 줄 하나
    band = lambda x, y, z, f: IR_DD if f not in ("up", "down") and abs((y * 4) % 1 - 0.5) < 0.12 else iron(x, y, z, f)
    for i, y in enumerate((-6.6, -1.4, 3.9, 9.6, 15.0)):
        parts += ring(f"band{i}", y, y + (0.75 if i != 2 and i != 1 else 0.5), 0.72, band)
    # 받침: 두 단 쇠 깃 + 아래로 처진 쇠 비늘 넷
    parts += ring("collar0", 17.0, 17.8, 0.82, iron)
    parts += ring("collar1", 17.8, 19.2, 1.05, band)
    for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        x0, z0 = CX + dx * 1.0, CZ + dz * 1.0
        w = (0.18 if dx else 0.42, 0.42 if dx else 0.18)
        parts.append(part(f"scale{i}", (x0 - w[0], 16.2, z0 - w[1]), (x0 + w[0], 17.8, z0 + w[1]), iron))
    # 발톱 넷: 바깥으로 벌어져 올라가다 끝이 안으로 굽는다 (네 마디)
    claw_pts = [(1.25, 19.2, 20.6, 0.36), (1.45, 20.6, 22.0, 0.32), (1.3, 22.0, 23.2, 0.27), (0.9, 23.2, 24.1, 0.22),
                (0.55, 24.1, 24.7, 0.15)]
    for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        for j, (off, y0, y1, t) in enumerate(claw_pts):
            if dz and j > 3:
                continue
            x0, z0 = CX + dx * off * (1 if dx else 0), CZ + dz * off * 0.85
            tip = j >= 3
            parts.append(part(f"claw{i}{j}", (x0 - t, y0, z0 - t), (x0 + t, y1, z0 + t), flat(IR_HI) if tip else iron))
    # 불꽃 모양 루비: 아래가 둥글고 위로 가늘게 솟으며 살짝 휜다
    gm = gem(RB_LO, RB_MID, RB_HI, CX, 22.0, CZ, 3.5)
    for i, (y0, y1, hw, dx) in enumerate(((19.4, 20.2, 0.6, 0), (20.2, 22.4, 0.98, 0), (22.4, 23.8, 0.74, 0.05),
                                          (23.8, 25.0, 0.48, 0.12), (25.0, 26.0, 0.28, 0.2))):
        parts.append(part(f"gem{i}a", (CX + dx - hw, y0, CZ - hw * 0.72), (CX + dx + hw, y1, CZ + hw * 0.72), gm))
        parts.append(part(f"gem{i}b", (CX + dx - hw * 0.72, y0, CZ - hw), (CX + dx + hw * 0.72, y1, CZ + hw), gm))
    parts.append(part("gem5", (CX + 0.2, 26.0, CZ - 0.1), (CX + 0.45, 26.7, CZ + 0.1), flat(RB_HI)))
    return parts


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
    return lit(mix(PA, PA_HI, 0.3 + 0.5 * g), face, 0.08, 0.14)


def silver(x, y, z, face):
    if face == "up":
        return SV_HI
    if face == "down":
        return SV_D
    return lit(mix(SV, SV_HI, 0.4 * vnoise(x * 4, y * 4, z * 4, 22)), face, 0.12, 0.2)


def ice_spike(prefix, base, steps, lean):
    """얼음 수정 하나: (y0, y1, 반폭) 단을 쌓고 단마다 lean 만큼 비스듬히 옮긴다."""
    bx, by, bz = base
    parts = []
    gm = gem(IC_LO, IC_MID, IC_HI, bx, by + 2, bz, 4)
    for i, (y0, y1, hw) in enumerate(steps):
        ox, oz = lean[0] * i, lean[1] * i
        p = flat(IC_HI) if i == len(steps) - 1 else gm
        parts.append(part(f"{prefix}{i}a", (bx + ox - hw, by + y0, bz + oz - hw * 0.65),
                          (bx + ox + hw, by + y1, bz + oz + hw * 0.65), p))
        if hw > 0.3:
            parts.append(part(f"{prefix}{i}b", (bx + ox - hw * 0.65, by + y0, bz + oz - hw),
                              (bx + ox + hw * 0.65, by + y1, bz + oz + hw), p))
    return parts


def shape_frost():
    parts = []
    parts += shaft("shaft", [(-11.0, -6.0, 0), (-6.0, -1.0, 0)], 0.55, silverwood)
    parts += shaft("upper", [(4.4, 11.0, 0), (11.0, 17.0, 0)], 0.55, silverwood)
    parts += ring("butt", -12.0, -11.0, 0.68, silver)
    parts += ice_spike("ice_butt", (CX, -14.0, CZ), [(0.0, 1.2, 0.36), (-0.5, 0.0, 0.2)], (0, 0))[:1]
    parts.append(part("ice_butt_t", (CX - 0.16, -14.5, CZ - 0.16), (CX + 0.16, -14.0, CZ + 0.16), flat(IC_HI)))
    parts += ring("grip", -1.0, 4.0, 0.66, wrap(WI_D, WI, WI_HI, 0.3, 0.0, 0.2))
    for j, y in enumerate((-1.45, 3.95)):
        parts += ring(f"gripcap{j}", y, y + 0.5, 0.76, silver)
    # 은 받침: 눈꽃을 새긴 잔 + 네 방향으로 뻗은 은 가지
    def cup(x, y, z, face):
        if face in ("north", "south"):
            u, v = x - CX, y - 18.0
            for k in range(3):
                ang = math.pi / 3 * k
                if abs(u * math.sin(ang) - v * math.cos(ang)) < 0.06 and math.hypot(u, v) < 0.6:
                    return SV_DD                                       # 새긴 눈꽃 (세 줄)
        return silver(x, y, z, face)
    parts += ring("cup0", 16.6, 17.2, 0.85, silver)
    parts += ring("cup1", 17.2, 18.8, 1.15, cup)
    for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        x0, z0 = CX + dx * 1.25, CZ + dz * 1.25
        w = (0.2 if dx else 0.32, 0.32 if dx else 0.2)
        parts.append(part(f"cupfin{i}", (x0 - w[0], 18.0, z0 - w[1]), (x0 + w[0], 19.6, z0 + w[1]), silver))
    # 가운데 큰 수정 (위로 가늘어진다)
    parts += ice_spike("ice", (CX, 18.8, CZ), [(0, 2.8, 0.95), (2.8, 5.4, 0.75), (5.4, 7.4, 0.5), (7.4, 8.8, 0.25)],
                       (0, 0))
    # 둘레 수정: 바깥 위로 비스듬히 솟는다
    parts += ice_spike("ice_l", (CX - 1.25, 19.0, CZ), [(0, 2.0, 0.5), (2.0, 3.6, 0.38), (3.6, 4.6, 0.2)], (-0.35, 0))
    parts += ice_spike("ice_r", (CX + 1.2, 19.0, CZ), [(0, 1.7, 0.44), (1.7, 3.0, 0.32), (3.0, 3.9, 0.17)], (0.3, 0))
    parts += ice_spike("ice_f", (CX, 19.0, CZ - 1.15), [(0, 1.6, 0.4), (1.6, 2.7, 0.28), (2.7, 3.4, 0.15)], (0, -0.28))
    parts += ice_spike("ice_b", (CX, 19.0, CZ + 1.15), [(0, 1.9, 0.42), (1.9, 3.1, 0.3), (3.1, 3.9, 0.16)], (0, 0.3))
    return parts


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
    return lit(mix(DK, DK_HI, 0.35 * vnoise(a * 12, y * 0.5, 3.3, 31)), face, 0.1, 0.22)


def goldp(x, y, z, face):
    if face == "up":
        return GD_HI
    if face == "down":
        return GD_D
    v = vnoise(x * 1.5, y * 1.5, z * 1.5, 4)
    return lit(mix(GD, GD_HI, 0.2 + v * 0.5), face, 0.1, 0.2)


def orb_paint(x, y, z, face):
    """번개 구슬: 가운데가 하얗고 바깥이 금빛. 안에서 휘어 도는 번개 선 두 줄."""
    dx, dy, dz = x - CX, y - 22.6, z - CZ
    r = math.sqrt(dx * dx + dy * dy + dz * dz)
    c = mix(OR_HI, OR_MID, min(1, r / 1.2))
    c = mix(c, OR_LO, max(0, (dx + dz) * 0.35))
    for ph in (0.0, 1.7):
        w = math.sin(math.atan2(dy, dx + dz * 0.4) * 3 + ph) * 0.35
        if abs(dy - w - (0.3 if ph else -0.3)) < 0.07:
            c = (255, 255, 236)
    return c


def shape_thunder():
    parts = []
    gold = bevel
    parts += shaft("shaft", [(-11.0, -6.0, 0), (-6.0, -1.0, 0)], 0.58, darkiron)
    parts += shaft("upper", [(4.0, 10.0, 0), (10.0, 17.0, 0)], 0.58, darkiron)
    parts += ring("butt", -12.4, -11.0, 0.72, goldp)
    parts += [part("spike0", (CX - 0.42, -13.2, CZ - 0.42), (CX + 0.42, -12.4, CZ + 0.42), goldp),
              part("spike1", (CX - 0.2, -14.0, CZ - 0.2), (CX + 0.2, -13.2, CZ + 0.2), flat(GD_HI))]
    parts += ring("grip", -1.0, 4.0, 0.68, wrap((24, 22, 28), (44, 40, 50), (74, 68, 84), 0.34, 0.8))
    for i, y in enumerate((-8.2, -3.4, -1.3, 3.9, 5.6, 12.6)):
        parts += ring(f"band{i}", y, y + 0.5, 0.72, goldp)
    parts += ring("collar0", 17.0, 17.6, 0.85, goldp)
    parts += ring("collar1", 17.6, 18.7, 1.1, goldp)
    # 날개 장식: 양옆으로 펼친 깃 네 장 (깃마다 가운데 깃대 선)
    def feather(x, y, z, face):
        c = goldp(x, y, z, face)
        if face in ("north", "south") and ((x * 2.5) % 1) < 0.12:
            return GD_D
        return c
    for side in (-1, 1):
        for j, (a, b, y0, y1) in enumerate(((1.05, 2.1, 17.5, 18.3), (1.8, 2.8, 17.9, 18.9), (2.5, 3.3, 18.5, 19.6),
                                             (3.0, 3.6, 19.3, 20.4))):
            xa, xb = (CX + a, CX + b) if side > 0 else (CX - b, CX - a)
            parts.append(part(f"wing{'lr'[side > 0]}{j}", (xa, y0, CZ - 0.22 + 0.03 * j), (xb, y1, CZ + 0.22 - 0.03 * j),
                              feather))
    # 팔각 금 고리 (가운데 x 8.25, y 22.6) + 안쪽에 새긴 홈
    def ringp(x, y, z, face):
        if face in ("north", "south"):
            if abs(abs(x - CX) - 2.7) < 0.07 or abs(abs(y - 22.6) - 3.7) < 0.07:
                return GD_DD                                           # 고리 가운데를 따라 새긴 홈
        return goldp(x, y, z, face)
    RY = 22.6
    for name, frm, to in (("ring_b", (CX - 1.6, RY - 4.0, CZ - 0.42), (CX + 1.6, RY - 3.4, CZ + 0.42)),
                          ("ring_t", (CX - 1.6, RY + 3.4, CZ - 0.42), (CX + 1.6, RY + 4.0, CZ + 0.42)),
                          ("ring_l", (CX - 3.0, RY - 2.5, CZ - 0.42), (CX - 2.4, RY + 2.5, CZ + 0.42)),
                          ("ring_r", (CX + 2.4, RY - 2.5, CZ - 0.42), (CX + 3.0, RY + 2.5, CZ + 0.42))):
        parts.append(part(name, frm, to, ringp))
    for sx in (-1, 1):                                                  # 모서리: 두 단 계단으로 둥글게 잇는다
        for sy in (-1, 1):
            tag = "lr"[sx > 0] + "bt"[sy > 0]
            for j, (a0, a1, b0, b1) in enumerate(((1.6, 2.4, 2.9, 3.55), (2.0, 2.75, 2.4, 3.05))):
                xa, xb = (CX + a0, CX + a1) if sx > 0 else (CX - a1, CX - a0)
                ya, yb = (RY + b0, RY + b1) if sy > 0 else (RY - b1, RY - b0)
                parts.append(part(f"ring_{tag}{j}", (xa, ya, CZ - 0.42), (xb, yb, CZ + 0.42), ringp))
    # 고리를 받치는 금 받침과 위아래 고정쇠
    parts.append(part("ring_stem", (CX - 0.35, 18.7, CZ - 0.35), (CX + 0.35, 19.6, CZ + 0.35), goldp))
    parts.append(part("ring_pin", (CX - 0.25, 20.5, CZ - 0.25), (CX + 0.25, 21.0, CZ + 0.25), goldp))
    parts.append(part("ring_pin2", (CX - 0.25, 24.2, CZ - 0.25), (CX + 0.25, 24.7, CZ + 0.25), goldp))
    # 번개 구슬 (상자 셋을 엇갈려 둥글게)
    parts += [part("orb0", (CX - 1.2, 21.4, CZ - 1.2), (CX + 1.2, 23.8, CZ + 1.2), orb_paint),
              part("orb1", (CX - 0.9, 21.05, CZ - 0.9), (CX + 0.9, 24.15, CZ + 0.9), orb_paint),
              part("orb2", (CX - 1.55, 21.75, CZ - 0.9), (CX + 1.55, 23.45, CZ + 0.9), orb_paint),
              part("orb3", (CX - 0.9, 21.75, CZ - 1.55), (CX + 0.9, 23.45, CZ + 1.55), orb_paint)]
    # 꼭대기 번개 장식 (지그재그)
    parts += [part("bolt0", (CX - 0.3, 26.2, CZ - 0.16), (CX + 0.35, 27.5, CZ + 0.16), goldp),
              part("bolt1", (CX + 0.05, 27.3, CZ - 0.16), (CX + 0.95, 27.9, CZ + 0.16), goldp),
              part("bolt2", (CX + 0.35, 27.9, CZ - 0.16), (CX + 0.95, 29.2, CZ + 0.16), goldp),
              part("bolt3", (CX - 0.05, 29.0, CZ - 0.12), (CX + 0.5, 29.9, CZ + 0.12), flat(VL))]
    return parts


# ---------------------------------------------------------------- 5. 성좌 지팡이 (전설)
NV_DD, NV_D, NV, NV_HI = (14, 12, 34), (26, 22, 58), (44, 36, 92), (72, 62, 138)
SL_DD, SL_D, SL, SL_HI = (120, 120, 150), (170, 172, 200), (214, 216, 236), (246, 246, 255)
ST_LO, ST_MID, ST_HI = (170, 110, 250), (255, 222, 140), (255, 255, 236)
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
    c = lit(c, face, 0.06, 0.25)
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
    return lit(mix(SL, SL_HI, 0.45 * vnoise(x * 5, y * 5, z * 5, 42)), face, 0.12, 0.22)


def moon_paint(x, y, z, face):
    """초승달: 은빛 판, 안쪽 테두리를 따라 밝은 선 한 줄, 바깥 테는 살짝 어둡게."""
    if face not in ("north", "south"):
        return MOON_LO if face in ("down", "east") else MOON
    r = math.hypot(x - CX, y - 22.8)
    if abs(r - 2.55) < 0.07:
        return MOON_HI
    if r > 3.35:
        return MOON_LO
    return mix(MOON, MOON_HI, max(0, 0.5 - abs(r - 2.9)))


def shape_celestial():
    parts = []
    parts += shaft("shaft", [(-11.5, -6.0, 0), (-6.0, -1.0, 0)], 0.58, nightwood)
    parts += shaft("upper", [(4.0, 10.5, 0), (10.5, 16.8, 0)], 0.58, nightwood)
    # 자루 끝: 은 마개 + 아래로 뾰족한 작은 별 수정
    parts += ring("butt", -12.4, -11.5, 0.74, silverp)
    st = gem(ST_LO, ST_MID, ST_HI, CX, -13.2, CZ, 4)
    parts += [part("star_b0", (CX - 0.4, -13.4, CZ - 0.4), (CX + 0.4, -12.4, CZ + 0.4), st),
              part("star_b1", (CX - 0.18, -14.2, CZ - 0.18), (CX + 0.18, -13.4, CZ + 0.18), flat(ST_HI))]
    # 손잡이: 남보라 비단을 비스듬히 감고 은고리 둘, 가운데 금 고리
    parts += ring("grip", -1.0, 4.0, 0.68, wrap((40, 26, 80), (78, 52, 150), (130, 100, 210), 0.34, 0.75))
    for j, y in enumerate((-1.45, 3.95)):
        parts += ring(f"gripcap{j}", y, y + 0.5, 0.78, silverp)
    parts += ring("gripmid", 1.3, 1.6, 0.72, goldp)
    # 자루 마디 고리 (은, 금)
    for i, (y, p) in enumerate(((-6.4, silverp), (-6.0, goldp), (10.3, silverp), (10.7, goldp))):
        parts += ring(f"band{i}", y, y + 0.35, 0.7, p)
    # 받침: 금 왕관 (아래 고리 + 위로 솟은 뾰족 장식 넷, 사이에 자수정)
    parts += ring("crown0", 16.8, 17.5, 0.9, goldp)
    parts += ring("crown1", 17.5, 18.4, 1.15, goldp)
    am = gem(AM_LO, AM, AM_HI, CX, 18.0, CZ, 3)
    for i, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        x0, z0 = CX + dx * 1.2, CZ + dz * 1.2
        w = (0.16 if dx else 0.3, 0.3 if dx else 0.16)
        parts.append(part(f"crownspike{i}", (x0 - w[0], 18.4, z0 - w[1]), (x0 + w[0], 19.6, z0 + w[1]), goldp))
        parts.append(part(f"crowntip{i}", (x0 - w[0] * 0.6, 19.6, z0 - w[1] * 0.5), (x0 + w[0] * 0.6, 20.1, z0 + w[1] * 0.5),
                          flat(GD_HI)))
        a, b = CX + (dx - dz) * 0.82, CZ + (dz + dx) * 0.82
        parts.append(part(f"amethyst{i}", (a - 0.22, 17.7, b - 0.22), (a + 0.22, 18.2, b + 0.22), am))
    # 초승달: 받침에서 솟아 아래쪽으로 둥글게 감싸고 양 끝이 위로 뾰족하게 (앞을 보는 판)
    MCY, R0, R1 = 22.8, 2.55, 3.45
    N = 19
    for k in range(N):
        am_ = math.radians(-205 + (k + 0.5) * 230 / N)                 # 왼쪽 위에서 아래를 돌아 오른쪽 위로
        thick = (R1 - R0) * (0.3 + 0.7 * math.sin(math.pi * (k + 0.5) / N))   # 가운데 두껍고 끝이 가늘다
        rr = R0 + thick / 2
        cxm, cym = CX + rr * math.cos(am_), MCY + rr * math.sin(am_)
        half = rr * math.radians(230 / N) / 2 + 0.16                     # 이웃 조각과 조금 겹친다
        c_, s_ = abs(math.cos(am_)), abs(math.sin(am_))
        hw = thick / 2 * c_ + half * s_
        hh = thick / 2 * s_ + half * c_
        parts.append(part(f"moon{k}", (cxm - hw, cym - hh, CZ - 0.32 + 0.005 * (k % 2)),
                          (cxm + hw, cym + hh, CZ + 0.32 - 0.005 * (k % 2)), moon_paint))
    parts.append(part("moon_stem", (CX - 0.35, 18.4, CZ - 0.3), (CX + 0.35, MCY - R0 + 0.3, CZ + 0.3), silverp))
    # 별 수정: 달 안에 떠 있는 여덟 갈래 별 (가운데 팔각 + 위아래·양옆 긴 살 + 대각선 짧은 살)
    SY = 23.3
    st = gem(ST_LO, ST_MID, ST_HI, CX, SY, CZ, 3)
    parts += [part("star0a", (CX - 0.95, SY - 0.7, CZ - 0.6), (CX + 0.95, SY + 0.7, CZ + 0.6), st),
              part("star0b", (CX - 0.7, SY - 0.95, CZ - 0.6), (CX + 0.7, SY + 0.95, CZ + 0.6), st),
              part("star0c", (CX - 0.55, SY - 0.55, CZ - 0.85), (CX + 0.55, SY + 0.55, CZ + 0.85), st),
              part("star_up", (CX - 0.26, SY + 0.95, CZ - 0.26), (CX + 0.26, SY + 2.3, CZ + 0.26), st),
              part("star_up2", (CX - 0.12, SY + 2.3, CZ - 0.12), (CX + 0.12, SY + 3.0, CZ + 0.12), flat(ST_HI)),
              part("star_dn", (CX - 0.26, SY - 2.1, CZ - 0.26), (CX + 0.26, SY - 0.95, CZ + 0.26), st),
              part("star_l", (CX - 2.1, SY - 0.26, CZ - 0.26), (CX - 0.95, SY + 0.26, CZ + 0.26), st),
              part("star_r", (CX + 0.95, SY - 0.26, CZ - 0.26), (CX + 2.1, SY + 0.26, CZ + 0.26), st)]
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        cxs, cys = CX + sx * 1.0, SY + sy * 1.0
        parts.append(part(f"star_d{i}", (cxs - 0.17, cys - 0.17, CZ - 0.17), (cxs + 0.17, cys + 0.17, CZ + 0.17),
                          flat(ST_MID)))
    # 달 끝에 매달린 작은 별 둘 (금줄 + 작은 십자 별)
    for side, (mx, my) in ((-1, (CX - 3.05, MCY + 1.25)), (1, (CX + 3.05, MCY + 1.25))):
        tag = "lr"[side > 0]
        parts.append(part(f"chain{tag}", (mx - 0.06, my - 1.7, CZ - 0.06), (mx + 0.06, my, CZ + 0.06), flat(GD)))
        sy_ = my - 2.15
        parts += [part(f"starlet{tag}0", (mx - 0.42, sy_ - 0.12, CZ - 0.12), (mx + 0.42, sy_ + 0.12, CZ + 0.12), flat(ST_HI)),
                  part(f"starlet{tag}1", (mx - 0.12, sy_ - 0.42, CZ - 0.12), (mx + 0.12, sy_ + 0.42, CZ + 0.12), flat(ST_HI)),
                  part(f"starlet{tag}2", (mx - 0.2, sy_ - 0.2, CZ - 0.2), (mx + 0.2, sy_ + 0.2, CZ + 0.2), st)]
    return parts


SHAPES = {"apprentice": shape_apprentice, "fire": shape_fire, "frost": shape_frost, "thunder": shape_thunder,
          "celestial": shape_celestial}

# 빛나는 부품 (이름 앞부분, 밝기)
GLOW = {
    "apprentice": (("crys",), 12),
    "fire": (("gem",), 12),
    "frost": (("ice",), 11),
    "thunder": (("orb", "bolt3"), 12),
    "celestial": (("star", "moon"), 13),
}
