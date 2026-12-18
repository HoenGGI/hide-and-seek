"""공허의 군주 모델 생성: python3 mythicmobs-tools/voidsovereign.py
결과: mythicmobs-voidsovereign/voidsovereign.bbmodel, voidsovereign.png
엔드 가장 깊은 곳에서 깨어나는 최종 보스. 키 약 4.3블록 (왕관 포함), 땅에서 조금 떠 있다.
- 다리 대신 길게 늘어진 검보라 겉옷 자락. 아래 끝은 해져 들쭉날쭉하고, 자락마다 보라색 세로 줄.
- 흑요석 갑옷: 가슴에 엔드 돌 색 판과 그 위의 보라색 V자 줄 세 겹, 허리에 보라 띠.
- 각진 큰 어깨 갑옷 (위로 솟은 가시 두 개씩), 팔뚝을 덮는 건틀릿과 세 갈래 발톱.
- 투구: 얼굴 자리는 텅 빈 공허, 가운데로 보라색 세로 줄 하나 (눈은 없음, 빛나지 않음). 이마에서 뒤로 휜 뿔 한 쌍.
- 왕관: 머리 위에 떠서 도는 결정 조각 여섯 개.
- 등 뒤의 부서진 고리: 흑요석 판 열두 장이 원을 이루며 돈다 (한 군데 빈 틈).
- 망토: 어깨에서 땅 가까이까지, 끝이 해져 있다.
- 오른손에 공허의 언월도: 긴 자루, 끝에 초승달 날 (날에 보라색 물결 줄), 자루 끝에 결정 추.
무늬는 점 대신 줄과 판 모양만 쓴다.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-voidsovereign")

M = Model("voidsovereign", (512, 256), {
    "obs_hi":   (82, 64, 106),
    "obs":      (54, 42, 72),
    "obs_d":    (38, 28, 52),
    "obs_dd":   (24, 17, 34),
    "pur_hi":   (196, 150, 226),
    "pur":      (156, 104, 196),
    "pur_d":    (112, 68, 152),
    "end_hi":   (234, 230, 178),
    "end":      (208, 202, 150),
    "end_d":    (168, 160, 114),
    "robe_hi":  (52, 34, 70),
    "robe":     (36, 22, 50),
    "robe_d":   (24, 14, 34),
    "void":     (10, 6, 16),
    "void_m":   (22, 14, 32),
    "cry_hi":   (222, 190, 246),
    "cry":      (176, 128, 222),
    "cry_d":    (128, 82, 176),
    "blade_hi": (238, 232, 250),
    "blade":    (196, 186, 220),
    "blade_d":  (146, 134, 178),
    "shaft":    (44, 30, 40),
    "shaft_d":  (28, 18, 26),
}, seed=917)

CLEAR = (0, 0, 0, 0)


def solid(c):
    return lambda *a: c


def shade(top, mid, bot):
    def fn(x, y, w, h):
        if y == 0:
            return top
        if y == h - 1:
            return bot
        return mid
    return fn


def plane_front(cx0, cy1, shape):
    """앞뒤로 선 판: 텍스처 칸 -> 모델 좌표 (x, y). shape(x, y, front)."""
    def north(x, y, w, h):
        return shape(cx0 + (w - 1 - x) + 0.5, cy1 - y - 0.5, True)

    def south(x, y, w, h):
        return shape(cx0 + x + 0.5, cy1 - y - 0.5, False)
    return {"*": solid(CLEAR), "north": north, "south": south}


def plane_side(cz0, cy1, shape):
    """옆으로 선 판: 텍스처 칸 -> 모델 좌표 (z, y). shape(z, y, west)."""
    def west(x, y, w, h):
        return shape(cz0 + x + 0.5, cy1 - y - 0.5, True)

    def east(x, y, w, h):
        return shape(cz0 + (w - 1 - x) + 0.5, cy1 - y - 0.5, False)
    return {"*": solid(CLEAR), "west": west, "east": east}


OBS = {"*": shade("obs_hi", "obs", "obs_d"), "up": solid("obs_hi"), "down": solid("obs_dd")}
OBS_D = {"*": shade("obs", "obs_d", "obs_dd"), "up": solid("obs"), "down": solid("obs_dd")}
PUR = {"*": shade("pur_hi", "pur", "pur_d"), "up": solid("pur_hi"), "down": solid("pur_d")}
CRY = {"*": lambda x, y, w, h: "cry_hi" if x == 0 else ("cry_d" if x == w - 1 else "cry"),
       "up": solid("cry_hi"), "down": solid("cry_d")}


def tatter(base, x, k=3.0, amp=2.5):
    """해진 아래 끝: 칸마다 길이가 다른 톱니."""
    i = math.floor(x / k)
    return base + amp * ((i * 5) % 3) / 2 + abs(((x / k) % 1) - 0.5) * 1.8


# ---------------------------------------------------------------- 뼈대
M.bone("root", (0, 0, 0))
M.bone("body", (0, 30, 0), parent="root")


# ---------------------------------------------------------------- 겉옷 자락 (다리 대신)
def robe_side(x, y, w, h):
    """세로 주름 줄과 보라 줄, 위 가장자리 밝게."""
    if y == 0:
        return "robe_hi"
    if x % 5 == 2:
        return "pur_d"
    return "robe_d" if x % 5 == 4 else "robe"


ROBE = {"*": robe_side, "up": solid("robe_hi"), "down": solid("robe_d")}
M.cube("body", "skirt1", (-9, 22, -6), (18, 8, 12), ROBE)
M.bone("skirt", (0, 22, 0), parent="body")
M.cube("skirt", "skirt2", (-8, 15, -5.5), (16, 7, 11), ROBE)
M.cube("skirt", "skirt3", (-7, 10, -5), (14, 5, 10), ROBE)


def robe_tail(sd):
    def fn(u, y, outer):
        if y < tatter(4.0, u + 20):
            return CLEAR
        if not outer:
            return "robe_d"
        if y < tatter(4.0, u + 20) + 1:
            return "robe_d"
        return "pur_d" if int(u + 20) % 5 == 2 else "robe"
    return fn


# 아래 끝 해진 자락 네 장 (앞, 뒤, 양옆)
M.bone("tail", (0, 10, 0), parent="skirt")
M.cube("tail", "tail_n", (-7, 3, -5), (14, 7, 0), plane_front(-7, 10, lambda x, y, f: robe_tail(1)(x, y, f)))
M.cube("tail", "tail_s", (-7, 3, 5), (14, 7, 0), plane_front(-7, 10, lambda x, y, f: robe_tail(1)(x + 3, y, not f)))
M.cube("tail", "tail_w", (-7, 3, -5), (0, 7, 10), plane_side(-5, 10, lambda z, y, w: robe_tail(1)(z + 6, y, w)))
M.cube("tail", "tail_e", (7, 3, -5), (0, 7, 10), plane_side(-5, 10, lambda z, y, w: robe_tail(1)(z + 9, y, not w)))


# ---------------------------------------------------------------- 몸통 갑옷
def chest_front(x, y, w, h):
    """가슴: 엔드 돌 색 판 위에 보라색 V자 줄 세 겹. 판 바깥은 흑요석."""
    c = (w - 1) / 2
    ax = abs(x - c)
    if 2 <= x <= w - 3 and 1 <= y <= h - 4:
        for k in range(3):
            v = 2 + k * 4 + ax * 0.55
            if abs(y - v) < 0.6:
                return "pur"
        return "end_hi" if y == 1 else ("end_d" if y == h - 4 else "end")
    if y >= h - 3:
        return "obs_d"
    return "obs_hi" if x in (0, w - 1) else "obs"


def chest_back(x, y, w, h):
    return "pur_d" if x == (w - 1) // 2 or x == w // 2 else ("obs_d" if y == h - 1 else "obs")


M.cube("body", "torso", (-9, 30, -5), (18, 20, 10), {**OBS, "north": chest_front, "south": chest_back})


def belt(x, y, w, h):
    if y == 1:
        return "pur_hi"
    return "pur_d" if y == h - 1 else "pur"


M.cube("body", "belt", (-9.5, 28.5, -5.5), (19, 3, 11), {"*": belt, "up": solid("pur_hi"), "down": solid("pur_d")})
M.cube("body", "buckle", (-2.5, 27.5, -6.5), (5, 5, 1), {"*": solid("end_d"), "north": lambda x, y, w, h: "pur" if x in (1, w - 2) else "end"})
M.cube("body", "collar", (-6, 49, -5.5), (12, 3, 11), OBS_D)

# ---------------------------------------------------------------- 망토 (어깨에서 땅 가까이)


def cape(x, y, front):
    if abs(x) > 10 + (50 - y) * 0.05:
        return CLEAR
    if y < tatter(6.0, x + 20, 3.0, 3.0):
        return CLEAR
    if front:
        return "robe_d"
    if y < tatter(6.0, x + 20, 3.0, 3.0) + 1:
        return "robe_d"
    if abs(abs(x) - 6) < 0.5 or abs(x) < 0.5:
        return "pur_d"                                   # 세로 줄 세 가닥
    return "robe_hi" if y > 47 else "robe"


M.bone("cape", (0, 50, 5.5), parent="body")
M.cube("cape", "cape_top", (-10, 34, 5.5), (20, 16, 0), plane_front(-10, 50, cape))
M.bone("cape2", (0, 34, 5.5), parent="cape")
M.cube("cape2", "cape_bot", (-11, 4, 5.5), (22, 30, 0), plane_front(-11, 34, cape))

# ---------------------------------------------------------------- 어깨 갑옷 + 팔
for s, sd in (("l", -1), ("r", 1)):
    ax = 12.5 * sd
    M.bone(f"pauldron_{s}", (ax, 47, 0), parent="body")
    x0 = ax - 5.5
    M.cube(f"pauldron_{s}", f"pauldron_{s}", (x0, 44, -6.5), (11, 7, 13),
           {"*": lambda x, y, w, h: "pur" if y == h - 2 else ("obs_hi" if y == 0 else "obs"),
            "up": lambda x, y, w, h: "pur_d" if x in (2, w - 3) else "obs_hi", "down": solid("obs_dd")})
    M.cube(f"pauldron_{s}", f"pauldron_{s}_rim", (x0 - 0.5, 42.5, -7), (12, 2, 14), OBS_D)
    # 위로 솟은 가시 두 개 (바깥쪽으로 기운 뼈)
    for k, zz in enumerate((-3.5, 1.5)):
        M.bone(f"spike_{s}{k}", (ax + 2 * sd, 51, zz + 1), (0, 0, -18 * sd), parent=f"pauldron_{s}")
        M.cube(f"spike_{s}{k}", f"spike_{s}{k}", (ax + 2 * sd - 1, 51, zz), (2, 7, 2), CRY)
        M.cube(f"spike_{s}{k}", f"spike_{s}{k}t", (ax + 2 * sd - 0.5, 58, zz + 0.5), (1, 3, 1), {"*": solid("cry_hi")})

    M.bone(f"arm_{s}", (ax, 46, 0), parent="body")
    M.cube(f"arm_{s}", f"upper_{s}", (ax - 3, 36, -3), (6, 10, 6), OBS_D)
    M.bone(f"arm_{s}2", (ax, 36.5, 0), parent=f"arm_{s}")

    def gauntlet(x, y, w, h):
        if y in (2, 6):
            return "pur"                                   # 팔뚝을 감는 보라 줄 두 개
        return "obs_hi" if y == 0 else ("obs_d" if y == h - 1 else "obs")
    M.cube(f"arm_{s}2", f"gauntlet_{s}", (ax - 3.5, 26, -3.5), (7, 11, 7),
           {"*": gauntlet, "up": solid("obs_hi"), "down": solid("obs_dd")})
    M.cube(f"arm_{s}2", f"hand_{s}", (ax - 3, 22.5, -3), (6, 3.5, 6), OBS_D)
    for k, (cx, cz) in enumerate(((-2, -2.5), (0.5, -2.5), (-0.75, 1.5))):
        M.cube(f"arm_{s}2", f"claw_{s}{k}", (ax + cx, 19, cz), (1.25, 3.5, 1.25),
               {"*": solid("cry"), "down": solid("cry_hi")})

# ---------------------------------------------------------------- 언월도 (오른손, 앞 -Z 로 뻗음)
HX, HY = 12.5, 24.25
M.bone("glaive", (HX, HY, 0), parent="arm_r2")


def shaft(x, y, w, h):
    return "shaft_d" if (x + y) % 4 == 0 else "shaft"          # 비스듬히 감은 줄


M.cube("glaive", "shaft", (HX - 0.75, HY - 0.75, -26), (1.5, 1.5, 38), {"*": shaft, "up": solid("shaft"), "down": solid("shaft_d")})
M.cube("glaive", "ring1", (HX - 1.25, HY - 1.25, -27), (2.5, 2.5, 1.5), PUR)
M.cube("glaive", "ring2", (HX - 1.25, HY - 1.25, -4), (2.5, 2.5, 1), PUR)
M.cube("glaive", "pommel", (HX - 1.5, HY - 1.5, 12), (3, 3, 3), CRY)


def crescent(z, y, west):
    """초승달 날: 자루 끝(z=-27)에서 위로 솟아 앞으로 휜다. 날 가장자리는 밝고, 안쪽에 보라 물결 줄."""
    cz, cy = -30.0, HY + 4.0                    # 바깥 원 중심
    r_out, r_in = 11.0, 8.0
    ic_z, ic_y = -27.0, HY + 6.5                # 안쪽 원 (도려낸 곳)
    d = math.hypot(z - cz, y - cy)
    if d > r_out or y < HY - 3 or z > -26:
        return CLEAR
    if math.hypot(z - ic_z, y - ic_y) < r_in:
        return CLEAR
    if d > r_out - 1.2:
        return "blade_hi"
    if abs(d - (r_out - 3.2) - 0.8 * math.sin((y - cy) * 0.9)) < 0.55:
        return "pur"
    return "blade" if west else "blade_d"


M.cube("glaive", "blade", (HX, HY - 3, -41), (0, 18, 15), plane_side(-41, HY + 15, crescent))
M.cube("glaive", "spike", (HX - 0.5, HY - 0.5, -32), (1, 1, 5), {"*": solid("blade"), "north": solid("blade_hi")})

# ---------------------------------------------------------------- 머리: 공허 얼굴 투구 + 뿔
M.bone("hi_head", (0, 51, 0), parent="body")


def helm_front(x, y, w, h):
    """얼굴 자리는 텅 빈 공허. 가운데 세로 보라 줄 하나 (눈 없음)."""
    c = (w - 1) / 2
    if 2 <= x <= w - 3 and 3 <= y <= h - 2:
        if abs(x - c) < 0.6:
            return "pur_d"
        return "void" if y > 4 else "void_m"
    if y <= 2 and abs(x - c) < 0.6:
        return "pur"
    return "obs_hi" if y == 0 else "obs"


M.cube("hi_head", "helm", (-5, 52, -5), (10, 11, 10), {**OBS, "north": helm_front})
M.cube("hi_head", "helm_crest", (-0.75, 63, -4.5), (1.5, 2, 9), PUR)
M.cube("hi_head", "jaw", (-4, 51, -5.75), (8, 2.5, 1), OBS_D)
for s, sd in (("l", -1), ("r", 1)):
    M.bone(f"horn_{s}", (4.5 * sd, 60, -2), (-35, 0, -20 * sd), parent="hi_head")
    M.cube(f"horn_{s}", f"horn_{s}1", (4.5 * sd - 1, 60, -3), (2, 6, 2), {"*": solid("end"), "up": solid("end_hi")})
    M.bone(f"horn_{s}2", (4.5 * sd, 66, -2), (-30, 0, 0), parent=f"horn_{s}")
    M.cube(f"horn_{s}2", f"horn_{s}2", (4.5 * sd - 0.75, 66, -2.75), (1.5, 5, 1.5), {"*": solid("end_d"), "up": solid("end_hi")})

# 왕관: 머리 위에 떠서 도는 결정 조각 여섯 개
M.bone("crown", (0, 67, 0), parent="hi_head")
for k in range(6):
    a = 2 * math.pi * k / 6
    cx, cz = 6.5 * math.cos(a), 6.5 * math.sin(a)
    h = 6 if k % 2 == 0 else 4.5
    M.cube("crown", f"crown{k}", (round(cx * 2) / 2 - 1, 67, round(cz * 2) / 2 - 1), (2, h, 2), CRY)
    M.cube("crown", f"crown{k}t", (round(cx * 2) / 2 - 0.5, 67 + h, round(cz * 2) / 2 - 0.5), (1, 1.5, 1), {"*": solid("cry_hi")})

# ---------------------------------------------------------------- 등 뒤의 부서진 고리
RING_Y, RING_Z, RING_R = 46, 9.5, 21
M.bone("ring", (0, RING_Y, RING_Z), parent="body")
for k in range(12):
    if k == 4:
        continue                                          # 한 군데 빈 틈 (부서진 고리)
    a = 2 * math.pi * k / 12 + math.pi / 12
    cx, cy = RING_R * math.cos(a), RING_Y + RING_R * math.sin(a)
    big = k % 3 == 0
    w = 7 if big else 5.5

    def plate(x, y, ww, hh, big=big):
        if x in (0, ww - 1) or y in (0, hh - 1):
            return "pur" if big else "obs_hi"
        return "obs" if big else "obs_d"
    M.cube("ring", f"ring{k}", (round((cx - w / 2) * 2) / 2, round((cy - w / 2) * 2) / 2, RING_Z), (w, w, 1.5),
           {"*": solid("obs_dd"), "north": plate, "south": plate})

M.hitbox("b_body", "body", (-12, 4, -12), (24, 62, 24))


# ---------------------------------------------------------------- 애니메이션
def drift(L, amp, steps=12, k=1):
    """망토와 자락이 공허의 바람에 흩날린다."""
    return {
        ("cape", "rotation"): wave(L, lambda p: rx(-6 - amp * S(p, 0, k)), steps),
        ("cape2", "rotation"): wave(L, lambda p: rx(-4 - amp * 1.2 * S(p, 0.2, k)), steps),
        ("skirt", "rotation"): wave(L, lambda p: rx(amp * 0.25 * S(p, 0.1, k)), steps),
        ("tail", "rotation"): wave(L, lambda p: rx(amp * 0.4 * S(p, 0.25, k)), steps),
    }


def spins(L, crown=1, ring=-1, steps=12):
    """왕관은 가로로, 고리는 등 뒤에서 세로로 돈다 (L 동안 crown, ring 바퀴)."""
    return {
        ("crown", "rotation"): [(L * i / steps, ry(360 * crown * i / steps)) for i in range(steps + 1)],
        ("ring", "rotation"): [(L * i / steps, rz(360 * ring * i / steps)) for i in range(steps + 1)],
    }


GUARD_ARM = (28, 0, 6)                 # 언월도를 앞으로 낮게 겨눈 자세
GUARD_GLV = rx(-18)

# idle: 둥실 떠서 숨 쉬듯, 왕관과 고리가 천천히 돈다
L = 6.0
M.anim("idle", L, "loop", {
    **drift(L, 5, 16, 2),
    **spins(L, 1, -0.5, 16),
    ("root", "position"): wave(L, lambda p: py(1.5 * S(p, 0.25, 2)), 16),
    ("body", "rotation"): wave(L, lambda p: (2 * S(p, 0, 2), 0, 0), 16),
    ("hi_head", "rotation"): wave(L, lambda p: (-2 + 2 * S(p, 0.2, 2), 0, 0), 16),
    ("arm_r", "rotation"): wave(L, lambda p: (GUARD_ARM[0] + 2 * S(p, 0, 2), 0, GUARD_ARM[2]), 16),
    ("arm_r2", "rotation"): wave(L, lambda p: rx(10), 4),
    ("glaive", "rotation"): wave(L, lambda p: GUARD_GLV, 4),
    ("arm_l", "rotation"): wave(L, lambda p: (-4 + 3 * S(p, 0.1, 2), 0, -8), 16),
    ("arm_l2", "rotation"): wave(L, lambda p: rx(14), 4),
}, "catmullrom")

# walk: 몸을 앞으로 기울이고 미끄러지듯 다가온다
L = 2.0
M.anim("walk", L, "loop", {
    **drift(L, 14, 8, 1),
    **spins(L, 1, -0.5, 8),
    ("root", "position"): wave(L, lambda p: py(1 + 1 * S(p, 0.25, 2)), 8),
    ("body", "rotation"): wave(L, lambda p: (-10, 4 * S(p), 0), 8),
    ("skirt", "rotation"): wave(L, lambda p: rx(18 + 3 * S(p)), 8),
    ("tail", "rotation"): wave(L, lambda p: rx(14 + 5 * S(p, 0.2)), 8),
    ("arm_r", "rotation"): wave(L, lambda p: (GUARD_ARM[0] + 6 * S(p), 0, GUARD_ARM[2]), 8),
    ("arm_r2", "rotation"): wave(L, lambda p: rx(10), 4),
    ("glaive", "rotation"): wave(L, lambda p: GUARD_GLV, 4),
    ("arm_l", "rotation"): wave(L, lambda p: (-10 * S(p), 0, -10), 8),
}, "catmullrom")

# attack: 언월도를 오른쪽 뒤로 당겼다가 0.4초에 왼쪽으로 크게 휘두른다
T = [0, 0.25, 0.4, 0.55, 0.8]
M.anim("attack", 0.8, "once", {
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (70, 0, 60), (60, -60, -10), (55, -50, -5), GUARD_ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(10), rx(20), rx(0), rx(5), rx(10)]),
    ("glaive", "rotation"): keys(T, [GUARD_GLV, (0, 50, 0), (-10, -40, 0), (-10, -30, 0), GUARD_GLV]),
    ("body", "rotation"): keys(T, [Z, (0, -35, 0), (5, 35, 0), (4, 25, 0), Z]),
    ("arm_l", "rotation"): keys(T, [Z, (20, 0, -25), (-10, 0, -20), (-5, 0, -15), Z]),
    ("cape", "rotation"): keys(T, [rx(-6), rx(-12), rx(-30), rx(-22), rx(-6)]),
}, "catmullrom")

# slam: 언월도를 머리 위로 치켜들었다가(0.7초) 0.9초에 땅을 내리찍는다
T = [0, 0.7, 0.9, 1.2, 1.6]
M.anim("slam", 1.6, "once", {
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (175, 0, -10), (40, 0, 0), (45, 0, 0), GUARD_ARM]),
    ("arm_r2", "rotation"): keys(T, [rx(10), rx(0), rx(0), rx(0), rx(10)]),
    ("glaive", "rotation"): keys(T, [GUARD_GLV, rx(-60), rx(-75), rx(-75), GUARD_GLV]),
    ("arm_l", "rotation"): keys(T, [Z, (170, 0, 10), (45, 0, 10), (50, 0, 10), Z]),
    ("body", "rotation"): keys(T, [Z, rx(14), rx(-28), rx(-24), Z]),
    ("root", "position"): keys(T, [Z, py(5), py(-3), py(-2), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(-15), rx(-10), Z]),
    ("cape", "rotation"): keys(T, [rx(-6), rx(-4), rx(-45), rx(-35), rx(-6)]),
}, "catmullrom")

# rift: 왼손을 하늘로 들어 공허를 찢는다 (0.8초에 하늘이 갈라짐, 2초)
T = [0, 0.6, 0.8, 1.5, 2.0]
M.anim("rift", 2.0, "once", {
    ("arm_l", "rotation"): keys(T, [Z, (170, 0, 15), (178, 0, 20), (175, 0, 18), Z]),
    ("arm_l2", "rotation"): keys(T, [rx(14), rx(0), rx(-10), rx(0), rx(14)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(25), rx(30), rx(25), Z]),
    ("body", "rotation"): keys(T, [Z, rx(10), rx(12), rx(10), Z]),
    ("root", "position"): keys(T, [Z, py(6), py(8), py(7), Z]),
    **spins(2.0, 3, -2, 12),
    **drift(2.0, 18, 8, 2),
}, "catmullrom")

# vortex: 두 손을 앞으로 뻗어 공허의 소용돌이를 연다 (2.5초 동안 끌어당김)
T = [0, 0.5, 1.0, 2.0, 2.5]
M.anim("vortex", 2.5, "once", {
    ("arm_l", "rotation"): keys(T, [Z, (85, 0, 25), (90, 0, 30), (90, 0, 30), Z]),
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (85, 0, -25), (90, 0, -30), (90, 0, -30), GUARD_ARM]),
    ("arm_l2", "rotation"): keys(T, [rx(14), rx(10), rx(5), rx(5), rx(14)]),
    ("glaive", "rotation"): keys(T, [GUARD_GLV, (0, 60, 0), (0, 70, 0), (0, 70, 0), GUARD_GLV]),
    ("body", "rotation"): keys(T, [Z, rx(-12), rx(-15), rx(-15), Z]),
    ("root", "position"): keys(T, [Z, py(10), py(12), py(12), Z]),
    **spins(2.5, 4, -4, 16),
    **drift(2.5, 22, 10, 3),
}, "catmullrom")

# blink: 한 바퀴 돌며 공허로 가라앉았다가 (0.4초에 사라짐) 다른 곳에서 솟는다
T = [0, 0.4, 0.45, 0.8]
M.anim("blink", 0.8, "once", {
    ("root", "rotation"): keys(T, [Z, ry(-180), ry(-180), ry(-360)]),
    ("root", "position"): keys(T, [Z, py(-40), py(-40), Z]),
    ("cape", "rotation"): keys(T, [rx(-6), rx(-50), rx(-50), rx(-6)]),
}, "catmullrom")

# awaken: 체력 절반 - 두 팔을 벌리고 고개를 젖혀 고리가 크게 열리며 빠르게 돈다 (3초)
T = [0, 0.8, 1.6, 2.4, 3.0]
M.anim("awaken", 3.0, "once", {
    ("arm_l", "rotation"): keys(T, [Z, (20, 0, -80), (30, 0, -95), (25, 0, -85), Z]),
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (20, 0, 80), (30, 0, 95), (25, 0, 85), GUARD_ARM]),
    ("hi_head", "rotation"): keys(T, [Z, rx(30), rx(35), rx(30), Z]),
    ("body", "rotation"): keys(T, [Z, rx(14), rx(16), rx(14), Z]),
    ("root", "position"): keys(T, [Z, py(10), py(14), py(12), Z]),
    ("ring", "position"): keys(T, [Z, (0, 2, 6), (0, 3, 8), (0, 2, 6), Z]),
    ("crown", "position"): keys(T, [Z, py(3), py(5), py(3), Z]),
    **spins(3.0, 4, -5, 16),
    **drift(3.0, 24, 12, 3),
}, "catmullrom")

# hurt: 움찔
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rx(10), rx(-3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(12), rx(-4), Z]),
    ("cape", "rotation"): keys(T, [rx(-6), rx(-18), rx(-4), rx(-6)]),
})

# appear: 공허 아래에서 천천히 솟아올라 두 팔을 벌린다 (3초)
T = [0, 1.2, 2.0, 2.6, 3.0]
M.anim("appear", 3.0, "once", {
    ("root", "position"): keys(T, [py(-72), py(-24), py(4), py(2), Z]),
    ("body", "rotation"): keys(T, [rx(30), rx(20), rx(-6), Z, Z]),
    ("arm_l", "rotation"): keys(T, [Z, (10, 0, -20), (20, 0, -70), (15, 0, -50), Z]),
    ("arm_r", "rotation"): keys(T, [Z, (10, 0, 20), (20, 0, 70), (15, 0, 50), GUARD_ARM]),
    ("hi_head", "rotation"): keys(T, [rx(40), rx(25), rx(-15), rx(-5), Z]),
    **spins(3.0, 2, -2, 12),
}, "catmullrom")

# death: 고리가 멈추고 무릎 꿇듯 앞으로 꺾이며 공허 속으로 가라앉는다 (마지막 자세 유지)
T = [0, 0.6, 1.4, 2.2, 3.5]
M.anim("death", 3.5, "hold", {
    ("root", "position"): keys(T, [Z, py(-2), py(-8), py(-10), py(-70)]),
    ("body", "rotation"): keys(T, [Z, rx(10), rx(30), rx(35), rx(35)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(40), rx(45), rx(45)]),
    ("arm_r", "rotation"): keys(T, [GUARD_ARM, (40, 0, 10), (20, 0, 20), (15, 0, 20), (15, 0, 20)]),
    ("glaive", "rotation"): keys(T, [GUARD_GLV, rx(-40), rx(-80), rx(-85), rx(-85)]),
    ("arm_l", "rotation"): keys(T, [Z, (20, 0, -10), (10, 0, -20), (10, 0, -20), (10, 0, -20)]),
    ("ring", "rotation"): keys(T, [Z, rz(-30), rz(-40), rz(-40), rz(-40)]),
    ("ring", "position"): keys(T, [Z, py(-4), py(-12), py(-16), py(-16)]),
    ("crown", "position"): keys(T, [Z, py(2), py(-6), py(-10), py(-10)]),
    ("skirt", "rotation"): keys(T, [Z, rx(10), rx(25), rx(30), rx(30)]),
})

M.save(OUT, visible_box=(3, 4.5, 1))
