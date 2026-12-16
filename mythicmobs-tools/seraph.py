"""천상의 수호자 모델 생성: python3 mythicmobs-tools/seraph.py
결과: mythicmobs-seraph/seraph.bbmodel, seraph.png
천국을 지키는 날개 달린 기사. 키 약 2.9블록 (후광 포함), 땅에서 살짝 떠 있다.
흰 은빛 갑옷에 금 테두리, 하늘색 테두리를 두른 흰 천 앞치마, 깃털 장식 투구.
투구 얼굴은 T자 틈만 있고 눈은 보이지 않는다 (빛나지 않음).
머리 위 금빛 후광, 등에는 세 마디로 펼쳐지는 큰 흰 날개 한 쌍, 오른손에 금빛 창.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-seraph")

M = Model("seraph", (256, 128), {
    "steel_hi":  (244, 246, 250),
    "steel":     (218, 222, 230),
    "steel_m":   (190, 196, 208),
    "steel_d":   (148, 154, 170),
    "steel_dd":  (104, 110, 128),
    "gold_hi":   (255, 234, 150),
    "gold":      (234, 192, 84),
    "gold_d":    (184, 136, 48),
    "cloth":     (248, 246, 238),
    "cloth_d":   (218, 214, 202),
    "blue":      (100, 146, 214),
    "blue_d":    (66, 104, 172),
    "visor":     (28, 30, 42),
    "feather":   (252, 252, 254),
    "feather_m": (230, 234, 242),
    "feather_d": (196, 204, 222),
    "feather_dd": (164, 174, 198),
    "plume":     (250, 250, 255),
    "shaft":     (206, 166, 76),
}, seed=419)


def solid(c):
    return lambda *a: c


# ---------------------------------------------------------------- 칠하기 규칙
def armor(x, y, w, h):
    """갑옷 판: 위 가장자리 밝고 아래 가장자리 어둡다."""
    if y == 0:
        return "steel_hi"
    if y == h - 1:
        return "steel_d"
    return "steel"


def armor_trim(x, y, w, h):
    """금 테두리를 두른 갑옷 판."""
    if y in (0, h - 1) or x in (0, w - 1):
        return "gold"
    return "steel_hi" if y == 1 else "steel"


def breast(x, y, w, h):
    """가슴판: 금 테두리, 가운데 세로 능선, 가슴에 금빛 날개 문양."""
    if y in (0, h - 1) or x in (0, w - 1):
        return "gold"
    c = (w - 1) / 2
    if abs(x - c) < 0.6:
        return "steel_hi"                                   # 가운데 능선
    d = abs(x - c)
    if 2 <= y <= 3 and 1.5 < d < 2 + (3 - y) * 1.5:
        return "gold_hi"                                    # 펼친 날개 문양
    return "steel" if y > 1 else "steel_hi"


def greave(x, y, w, h):
    if y == 0:
        return "gold"
    if y in (3, 4):
        return "steel_d" if y == 4 else "steel_hi"          # 무릎 마디
    return armor(x, y, w, h)


def cloth(x, y, w, h):
    """앞치마: 흰 천, 하늘색 테두리, 가운데 세로 금줄."""
    if y == h - 1 or x in (0, w - 1):
        return "blue"
    if y == h - 2:
        return "blue_d"
    if abs(x - (w - 1) / 2) < 0.6:
        return "gold"
    return "cloth_d" if x in (2, w - 3) else "cloth"          # 세로 주름 두 줄


def helm_front(x, y, w, h):
    """투구 앞면: T자 틈 (가로 눈틈 + 세로 숨구멍), 이마에 금 띠."""
    c = (w - 1) / 2
    if y == 1:
        return "gold"
    if y == 3 and 1 <= x <= w - 2:
        return "visor"                                      # 가로 눈틈 (빛나지 않음)
    if 4 <= y <= 6 and abs(x - c) < 0.6:
        return "visor"                                      # 세로 숨구멍
    if y == h - 1:
        return "steel_d"
    return "steel_hi" if y == 0 else "steel"


def helm_side(x, y, w, h):
    if y == 1:
        return "gold"
    if y == h - 1:
        return "steel_d"
    return "steel_hi" if y == 0 else "steel"


CLEAR = (0, 0, 0, 0)


def feather_v(x, y, w, h):
    """세로로 늘어진 깃털: 2칸마다 깃 사이 줄, 아래 끝은 깃털마다 길이가 달라 들쭉날쭉하다."""
    if y >= h - 2 and (x // 2) % 2 == 1:
        return CLEAR
    if y >= h - 3:
        return "feather_d" if x % 2 == 0 else "feather_m"
    if x % 2 == 1:
        return "feather_m"
    return "feather" if y < h // 2 else "feather_m"


def feather_tip(x, y, w, h):
    """끝 깃털: 아래로 갈수록 짙어지고 끝이 엇갈린다."""
    if y >= h - (x % 3) * 2:
        return CLEAR
    if y >= h - 2 - (x % 3) * 2:
        return "feather_dd"
    if x % 2 == 1:
        return "feather_d"
    return "feather_m" if y > h // 2 else "feather"


def wing_bar(x, y, w, h):
    """날개 위쪽 뼈대: 금빛 윗줄 아래 짧은 깃털."""
    if y == 0:
        return "gold"
    return "feather" if x % 2 == 0 else "feather_m"


FEATHER = {"*": feather_v, "up": solid("feather"), "down": solid(CLEAR)}
FEATHER_TIP = {"*": feather_tip, "up": solid("feather"), "down": solid(CLEAR)}
BAR = {"*": wing_bar, "up": solid("gold"), "down": solid("feather_m")}
ARMOR = {"*": armor, "up": solid("steel_hi"), "down": solid("steel_d")}
TRIM = {"*": armor_trim, "up": solid("gold"), "down": solid("steel_d")}
GOLD = {"*": solid("gold"), "up": solid("gold_hi"), "down": solid("gold_d")}

# ---------------------------------------------------------------- 모델 (땅에서 3칸 떠 있다)
M.bone("root", (0, 0, 0))
M.bone("body", (0, 22, 0), parent="root")
M.cube("body", "torso", (-6, 22, -3), (12, 12, 6), {**ARMOR, "north": breast, "south": armor_trim})
M.cube("body", "belt", (-6.5, 21, -3.5), (13, 2, 7), GOLD)
M.cube("body", "collar", (-4.5, 33, -3.5), (9, 2, 7), TRIM)

# 앞치마 (앞, 뒤): 걸을 때 흔들린다
M.bone("skirt_f", (0, 21, -3), parent="body")
M.cube("skirt_f", "skirt_f", (-4, 10, -4), (8, 11, 1), {"*": cloth, "up": solid("gold"), "down": solid("blue")})
M.bone("skirt_b", (0, 21, 3), parent="body")
M.cube("skirt_b", "skirt_b", (-4.5, 8, 3), (9, 13, 1), {"*": cloth, "up": solid("gold"), "down": solid("blue")})

# 다리: 허벅지 + 정강이 (금 무릎 덮개) + 뾰족한 철 장화
for s, x0 in (("l", -5), ("r", 1)):
    M.bone(f"leg_{s}", (x0 + 2, 21, 0), parent="body")
    M.cube(f"leg_{s}", f"thigh_{s}", (x0, 13, -2), (4, 9, 4), ARMOR)
    M.bone(f"leg_{s}2", (x0 + 2, 13, 0), parent=f"leg_{s}")
    M.cube(f"leg_{s}2", f"shin_{s}", (x0, 5, -2), (4, 8, 4), {**ARMOR, "*": greave})
    M.cube(f"leg_{s}2", f"knee_{s}", (x0 + 0.5, 12, -2.5), (3, 2, 1), GOLD)
    M.cube(f"leg_{s}2", f"boot_{s}", (x0, 3, -3), (4, 2, 5), {**ARMOR, "north": solid("steel_hi")})
    M.cube(f"leg_{s}2", f"toe_{s}", (x0 + 1, 3, -4), (2, 1, 1), GOLD)

# 팔: 어깨 갑옷 + 위팔 + 아래팔(금 테두리 건틀릿)
for s, sd in (("l", -1), ("r", 1)):
    ax = 8 * sd
    x0 = ax - 2
    M.bone(f"arm_{s}", (ax, 32, 0), parent="body")
    M.cube(f"arm_{s}", f"pauldron_{s}", (ax - 2.5, 30, -3.5), (5, 5, 7), TRIM)
    M.cube(f"arm_{s}", f"pauldron_{s}2", (ax - 2 + sd * 0.5, 34, -2.5), (4, 1, 5), GOLD)
    M.cube(f"arm_{s}", f"upper_{s}", (x0, 24, -2), (4, 7, 4), ARMOR)
    M.bone(f"arm_{s}2", (ax, 24, 0), parent=f"arm_{s}")
    M.cube(f"arm_{s}2", f"fore_{s}", (x0, 18, -2), (4, 6, 4), TRIM)
    M.cube(f"arm_{s}2", f"hand_{s}", (x0 + 0.5, 16, -1.5), (3, 2, 3), ARMOR)

# 창: 오른손에 세워 든 금빛 창 (날은 위쪽)
M.bone("spear", (8, 17, 0), parent="arm_r2")
M.cube("spear", "shaft", (7.5, 3, -0.5), (1, 40, 1),
       {"*": lambda x, y, w, h: "gold_d" if y % 8 == 0 else "shaft", "up": solid("shaft"), "down": solid("gold_d")})
M.cube("spear", "guard", (5.5, 42, -1), (5, 2, 2), GOLD)
M.cube("spear", "guard_gem", (7.5, 42.5, -1.5), (1, 1, 1), {"*": solid("blue")})
M.cube("spear", "blade", (6.5, 44, -0.5), (3, 6, 1),
       {"*": lambda x, y, w, h: "gold_hi" if x == 1 else "gold", "up": solid("gold_hi"), "down": solid("gold_d")})
M.cube("spear", "blade_tip", (7.5, 50, -0.5), (1, 3, 1), {"*": solid("gold_hi")})
M.cube("spear", "butt", (7, 1, -1), (2, 2, 2), GOLD)

# 머리: 투구 + 금 이마띠 + 관자놀이 날개 장식 + 깃털 장식
M.bone("hi_head", (0, 34, 0), parent="body")
M.cube("hi_head", "helm", (-4, 35, -4), (8, 9, 8),
       {"*": helm_side, "north": helm_front, "up": solid("steel_hi"), "down": solid("steel_d")})
M.cube("hi_head", "chin", (-3, 34, -4.5), (6, 2, 1), {"*": solid("steel_m")})
for s, sd in (("l", -1), ("r", 1)):
    xw = -5 if sd < 0 else 4
    M.cube("hi_head", f"helmwing_{s}", (xw, 39, -2), (1, 3, 4), GOLD)
    M.cube("hi_head", f"helmwing_{s}2", (xw + sd * 1, 41, 0), (1, 3, 3), GOLD)
M.cube("hi_head", "crest", (-1, 44, -4), (2, 2, 9), GOLD)
M.bone("plume", (0, 46, 2), parent="hi_head")
M.cube("plume", "plume", (-1, 46, -3), (2, 3, 8), {"*": solid("plume"), "down": solid("feather_d")})
M.cube("plume", "plume_tail", (-0.5, 43, 5), (1, 4, 3), {"*": solid("plume")})

# 후광: 머리 위에 떠 있는 금빛 고리 (천천히 돈다)
M.bone("halo", (0, 50, 0), parent="hi_head")
HALO = {"*": solid("gold"), "up": solid("gold_hi"), "down": solid("gold_d")}
M.cube("halo", "halo_f", (-3, 50, -5), (6, 1, 1), HALO)
M.cube("halo", "halo_b", (-3, 50, 4), (6, 1, 1), HALO)
M.cube("halo", "halo_l", (-5, 50, -3), (1, 1, 6), HALO)
M.cube("halo", "halo_r", (4, 50, -3), (1, 1, 6), HALO)
for k, (cx, cz) in enumerate(((-4, -4), (3, -4), (-4, 3), (3, 3))):
    M.cube("halo", f"halo_c{k}", (cx, 50, cz), (1, 1, 1), HALO)

# 날개: 등에서 뻗는 세 마디. 위쪽 뼈대(금빛 줄) 아래로 깃털이 길게 늘어지고, 끝으로 갈수록 길다
for s, sd in (("l", -1), ("r", 1)):
    def X(a, w, sd=sd):
        return -a - w if sd < 0 else a

    b1, b2, b3 = f"wing_{s}1", f"wing_{s}2", f"wing_{s}3"
    M.bone(b1, (3 * sd, 31, 3), (0, 30 * -sd, 12 * sd), parent="body")
    M.cube(b1, f"{b1}_bar", (X(3, 10), 29, 3), (10, 3, 2), BAR)
    M.cube(b1, f"{b1}_fe", (X(3, 10), 21, 3.5), (10, 8, 1), FEATHER)
    M.bone(b2, (13 * sd, 31, 4), (0, 0, 10 * sd), parent=b1)
    M.cube(b2, f"{b2}_bar", (X(13, 9), 29, 3), (9, 3, 2), BAR)
    M.cube(b2, f"{b2}_fe", (X(13, 9), 17, 3.5), (9, 12, 1), FEATHER)
    M.bone(b3, (22 * sd, 31, 4), (0, 0, -8 * sd), parent=b2)
    M.cube(b3, f"{b3}_bar", (X(22, 7), 29.5, 3.25), (7, 2, 1.5), BAR)
    M.cube(b3, f"{b3}_fe", (X(22, 7), 12, 3.5), (7, 17.5, 1), FEATHER_TIP)
    M.cube(b3, f"{b3}_fe2", (X(29, 3), 15, 3.5), (3, 16, 1), FEATHER_TIP)

M.hitbox("b_body", "body", (-8, 2, -8), (16, 46, 16))


# ---------------------------------------------------------------- 애니메이션
def lift(side, a):
    return rz(a * side)


WINGS = (("l", -1), ("r", 1))


def wing_beat(L, amp, base=0, steps=12, lag=0.12, k=1):
    """날갯짓: 안쪽 -> 가운데 -> 바깥쪽 순서로 조금씩 늦게. k: 한 주기 안 날갯짓 횟수."""
    tr = {}
    for s, sd in WINGS:
        tr[(f"wing_{s}1", "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, base + amp * S(p, 0, k)))(sd), steps)
        tr[(f"wing_{s}2", "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, amp * 0.6 * S(p, lag, k)))(sd), steps)
        tr[(f"wing_{s}3", "rotation")] = wave(L, (lambda sd: lambda p: lift(sd, amp * 0.5 * S(p, 2 * lag, k)))(sd), steps)
    return tr


def halo_spin(L, turns=1, steps=8):
    return {("halo", "rotation"): [(L * i / steps, ry(360 * turns * i / steps)) for i in range(steps + 1)]}


def dangle(L, amp, steps=12):
    """떠 있는 다리: 걷지 않고 살짝 흔들린다."""
    return {("leg_l", "rotation"): wave(L, lambda p: rx(amp * S(p)), steps),
            ("leg_r", "rotation"): wave(L, lambda p: rx(-amp * S(p)), steps),
            ("leg_l2", "rotation"): wave(L, lambda p: rx(amp * 0.6 + amp * 0.4 * S(p, 0.2)), steps),
            ("leg_r2", "rotation"): wave(L, lambda p: rx(amp * 0.6 - amp * 0.4 * S(p, 0.2)), steps),
            ("skirt_f", "rotation"): wave(L, lambda p: rx(amp * 0.4 * S(p, 0.1)), steps),
            ("skirt_b", "rotation"): wave(L, lambda p: rx(-amp * 0.5 - amp * 0.3 * S(p, 0.1)), steps)}


# idle: 둥실 떠서 날개를 천천히 움직이고, 후광이 돈다
L = 6.0
M.anim("idle", L, "loop", {
    **wing_beat(L, 6, 2, steps=16, k=2),
    **halo_spin(L),
    **dangle(L, 4),
    ("root", "position"): wave(L, lambda p: py(1.5 * S(p, 0.25, 2)), 16),
    ("arm_l", "rotation"): wave(L, lambda p: (3 * S(p, 0, 2), 0, -4), 16),
    ("arm_r", "rotation"): wave(L, lambda p: (-3 * S(p, 0, 2), 0, 4), 16),
    ("plume", "rotation"): wave(L, lambda p: rx(4 * S(p, 0.3, 2)), 16),
}, "catmullrom")

# walk: 몸을 앞으로 기울이고 날갯짓하며 떠서 나아간다
L = 1.6
M.anim("walk", L, "loop", {
    **wing_beat(L, 14, 4),
    **halo_spin(L, 0.5),
    **dangle(L, 10),
    ("body", "rotation"): wave(L, lambda p: rx(-8 + 1.5 * S(p)), 8),
    ("root", "position"): wave(L, lambda p: py(1.5 * S(p, 0.25)), 8),
    ("arm_l", "rotation"): wave(L, lambda p: (10 * S(p), 0, -5), 8),
}, "catmullrom")

# run: 크게 기울여 빠르게 날아간다
L = 0.8
M.anim("run", L, "loop", {
    **wing_beat(L, 24, 8, steps=8),
    **dangle(L, 6, steps=8),
    ("body", "rotation"): wave(L, lambda p: rx(-20), 4),
    ("leg_l", "rotation"): wave(L, lambda p: rx(-25 + 5 * S(p)), 8),
    ("leg_r", "rotation"): wave(L, lambda p: rx(-15 - 5 * S(p)), 8),
    ("arm_l", "rotation"): wave(L, lambda p: (-20, 0, -10), 4),
}, "catmullrom")

# attack: 창을 손 안에서 돌려 잡고 0.4초에 앞으로 찌른다
T = [0, 0.25, 0.4, 0.55, 0.8]
M.anim("attack", 0.8, "once", {
    ("arm_r", "rotation"): keys(T, [Z, (40, -10, 0), (88, 0, 0), (85, 0, 0), Z]),
    ("arm_r2", "rotation"): keys(T, [Z, rx(30), rx(2), rx(4), Z]),
    ("spear", "rotation"): keys(T, [Z, rx(-150), rx(-180), rx(-180), Z]),
    ("body", "rotation"): keys(T, [Z, ry(-15), ry(12), ry(10), Z]),
    ("root", "position"): keys(T, [Z, (0, 0, 2), (0, 0, -6), (0, 0, -5), Z]),
    **{(f"wing_{s}1", "rotation"): keys(T, [Z, lift(sd, 20), lift(sd, -8), lift(sd, -5), Z]) for s, sd in WINGS},
})

# throw: 창을 머리 위로 들어 0.7초에 빛의 창을 던진다
T = [0, 0.4, 0.7, 0.9, 1.4]
M.anim("throw", 1.4, "once", {
    ("arm_r", "rotation"): keys(T, [Z, (165, 0, -10), (60, 0, 0), (40, 0, 0), Z]),
    ("arm_r2", "rotation"): keys(T, [Z, rx(20), rx(0), rx(10), Z]),
    ("spear", "rotation"): keys(T, [Z, rx(-160), rx(-180), rx(-180), Z]),
    ("body", "rotation"): keys(T, [Z, (8, -20, 0), (-12, 15, 0), (-8, 10, 0), Z]),
    ("arm_l", "rotation"): keys(T, [Z, (60, 0, -15), (20, 0, -10), (10, 0, -5), Z]),
    **{(f"wing_{s}1", "rotation"): keys(T, [Z, lift(sd, 30), lift(sd, -10), lift(sd, 0), Z]) for s, sd in WINGS},
}, "catmullrom")

# judgment: 창을 하늘로 치켜들고 날개를 활짝 펴서 심판의 빛을 부른다 (1.2초)
T = [0, 0.5, 0.9, 1.2, 1.8, 2.4]
JUDGE = {
    ("arm_r", "rotation"): keys(T, [Z, (170, 0, -5), (175, 0, -5), (175, 0, -5), (170, 0, -5), Z]),
    ("arm_l", "rotation"): keys(T, [Z, (120, 0, 20), (130, 0, 25), (130, 0, 25), (120, 0, 20), Z]),
    ("body", "rotation"): keys(T, [Z, rx(10), rx(14), rx(14), rx(10), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(20), rx(28), rx(28), rx(20), Z]),
    ("root", "position"): keys(T, [Z, py(4), py(8), py(8), py(5), Z]),
    ("halo", "rotation"): [(t, ry(v)) for t, v in zip(T, [0, 180, 540, 900, 1260, 1440])],
}
for s, sd in WINGS:
    JUDGE[(f"wing_{s}1", "rotation")] = keys(T, [Z, lift(sd, 45), lift(sd, 55), lift(sd, 55), lift(sd, 40), Z])
    JUDGE[(f"wing_{s}2", "rotation")] = keys(T, [Z, lift(sd, 15), lift(sd, 20), lift(sd, 20), lift(sd, 15), Z])
M.anim("judgment", 2.4, "once", JUDGE, "catmullrom")

# gust: 날개를 높이 들었다가 0.6초에 앞으로 힘껏 내리쳐 돌풍
T = [0, 0.4, 0.6, 0.8, 1.2]
GUST = {("body", "rotation"): keys(T, [Z, rx(10), rx(-10), rx(-6), Z]),
        ("root", "position"): keys(T, [Z, py(3), py(-1), Z, Z])}
for s, sd in WINGS:
    GUST[(f"wing_{s}1", "rotation")] = keys(T, [Z, (0, 0, 55 * sd), (0, -45 * sd, -10 * sd), (0, -30 * sd, -5 * sd), Z])
    GUST[(f"wing_{s}2", "rotation")] = keys(T, [Z, lift(sd, 20), lift(sd, -20), lift(sd, -10), Z])
    GUST[(f"wing_{s}3", "rotation")] = keys(T, [Z, lift(sd, 10), lift(sd, -25), lift(sd, -10), Z])
M.anim("gust", 1.2, "once", GUST, "catmullrom")

# bless: 창을 세우고 왼손을 가슴에 대고 기도하듯 날개로 몸을 감싼다 (스스로 치유)
T = [0, 0.5, 1.5, 2.0]
BLESS = {("arm_l", "rotation"): keys(T, [Z, (70, 0, 40), (70, 0, 40), Z]),
         ("arm_l2", "rotation"): keys(T, [Z, rx(40), rx(40), Z]),
         ("hi_head", "rotation"): keys(T, [Z, rx(-15), rx(-15), Z]),
         **halo_spin(2.0, 2)}
for s, sd in WINGS:
    BLESS[(f"wing_{s}1", "rotation")] = keys(T, [Z, (0, -60 * sd, 5 * sd), (0, -60 * sd, 5 * sd), Z])
    BLESS[(f"wing_{s}2", "rotation")] = keys(T, [Z, (0, -30 * sd, 0), (0, -30 * sd, 0), Z])
M.anim("bless", 2.0, "once", BLESS, "catmullrom")

# hurt: 움찔
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rx(10), rx(-3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(12), rx(-4), Z]),
    **{(f"wing_{s}1", "rotation"): keys(T, [Z, lift(sd, 20), lift(sd, -5), Z]) for s, sd in WINGS},
})

# appear: 하늘에서 날개를 펴고 천천히 내려와 자리를 잡는다
T = [0, 0.6, 1.2, 1.7, 2.2]
APPEAR = {("root", "position"): keys(T, [py(60), py(30), py(8), py(1), Z]),
          ("arm_r", "rotation"): keys(T, [Z, Z, (20, 0, 0), Z, Z]),
          **halo_spin(2.2, 2)}
for s, sd in WINGS:
    APPEAR[(f"wing_{s}1", "rotation")] = keys(T, [lift(sd, 50), lift(sd, 10), lift(sd, 45), lift(sd, 5), Z])
    APPEAR[(f"wing_{s}2", "rotation")] = keys(T, [lift(sd, 20), lift(sd, -5), lift(sd, 20), Z, Z])
M.anim("appear", 2.2, "once", APPEAR, "catmullrom")

# death: 무릎을 꿇고 앞으로 쓰러지며 날개가 늘어진다. 후광이 떨어진다 (마지막 자세 유지)
T = [0, 0.4, 1.0, 1.6, 2.4]
DEATH = {("root", "position"): keys(T, [Z, Z, py(-6), py(-10), py(-10)]),
         ("leg_l", "rotation"): keys(T, [Z, rx(30), rx(80), rx(85), rx(85)]),
         ("leg_r", "rotation"): keys(T, [Z, rx(20), rx(70), rx(80), rx(80)]),
         ("leg_l2", "rotation"): keys(T, [Z, rx(-30), rx(-95), rx(-100), rx(-100)]),
         ("leg_r2", "rotation"): keys(T, [Z, rx(-20), rx(-90), rx(-95), rx(-95)]),
         ("body", "rotation"): keys(T, [Z, rx(10), rx(25), rx(60), rx(70)]),
         ("arm_r", "rotation"): keys(T, [Z, rx(20), rx(40), rx(60), rx(60)]),
         ("arm_l", "rotation"): keys(T, [Z, rx(20), rx(40), rx(70), rx(70)]),
         ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(30), rx(20), rx(20)]),
         ("halo", "position"): keys(T, [Z, py(2), py(-4), py(-14), py(-14)]),
         ("halo", "rotation"): keys(T, [Z, ry(90), (20, 180, 0), (60, 200, 0), (60, 200, 0)])}
for s, sd in WINGS:
    DEATH[(f"wing_{s}1", "rotation")] = keys(T, [Z, lift(sd, 10), lift(sd, -25), lift(sd, -40), lift(sd, -40)])
    DEATH[(f"wing_{s}2", "rotation")] = keys(T, [Z, Z, lift(sd, -10), lift(sd, -20), lift(sd, -20)])
M.anim("death", 2.4, "hold", DEATH)

M.save(OUT, visible_box=(4, 4, 1))
