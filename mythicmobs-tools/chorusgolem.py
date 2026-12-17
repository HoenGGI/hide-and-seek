"""코러스 골렘 모델 생성: python3 mythicmobs-tools/chorusgolem.py
결과: mythicmobs-chorusgolem/chorusgolem.bbmodel, chorusgolem.png
엔드 고지대의 코러스 숲을 지키는 키 2.8블록의 거인. 몸은 퍼퍼 블록을 쌓은 듯한 판,
발과 주먹은 엔드 돌, 어깨와 등에는 코러스 줄기가 자라 꽃을 피운다.

- 퍼퍼 판: 가장자리 테두리와 4칸 간격의 홈(선)으로 블록을 쌓은 느낌. 점 무늬는 쓰지 않는다.
- 머리: 납작한 투구 모양. 가로로 길게 판 눈구멍은 빛나지 않는 짙은 보라색.
- 머리 위 코러스 꽃: 꽃잎 네 장이 따로 움직여 피었다 오므렸다 한다.
- 어깨 줄기 두 개, 등에서 자란 가지 셋짜리 코러스 나무.
- 팔: 어깨 갑판 + 윗팔 + 팔꿈치 아래(따로 접힘) + 엔드 돌 주먹.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-chorusgolem")

M = Model("chorusgolem", (256, 128), {
    "pp_hi":   (212, 174, 212),
    "pp":      (174, 126, 174),
    "pp_m":    (156, 110, 156),
    "pp_d":    (128, 88, 130),
    "pp_dd":   (94, 62, 98),
    "st_hi":   (138, 104, 138),
    "st":      (110, 80, 112),
    "st_d":    (82, 56, 86),
    "fl_hi":   (246, 236, 250),
    "fl":      (226, 206, 238),
    "fl_m":    (200, 176, 218),
    "fl_d":    (170, 140, 194),
    "fl_in":   (126, 88, 150),
    "es_hi":   (236, 234, 186),
    "es":      (220, 217, 158),
    "es_m":    (200, 196, 136),
    "es_d":    (168, 162, 108),
    "visor":   (52, 26, 70),
    "visor_d": (22, 12, 30),
}, seed=307)


# ---------------------------------------------------------------- 칠하기 규칙
def solid(c):
    return lambda *a: c


def purpur(grid=4, top=False):
    """퍼퍼 판: 바깥 테두리 + grid 칸마다 홈 선. 윗면은 더 밝다."""
    def fn(x, y, w, h):
        if top:
            if x in (0, w - 1) or y in (0, h - 1):
                return "pp_m"
            if x % grid == 0 or y % grid == 0:
                return "pp"
            return "pp_hi"
        if y == 0:
            return "pp_hi"
        if y == h - 1 or x == w - 1:
            return "pp_dd"
        if x == 0:
            return "pp_m"
        if y % grid == 0:
            return "pp_d"
        if x % grid == 0:
            return "pp_m"
        return "pp"
    return fn


PP = {"*": purpur(), "up": purpur(top=True), "down": solid("pp_dd")}


def pillar(x, y, w, h):
    """퍼퍼 기둥: 위아래 테 + 세로 홈 (팔다리)."""
    if y == 0:
        return "pp_hi"
    if y == h - 1:
        return "pp_dd"
    if y == 1 or y == h - 2:
        return "pp_d"
    if x % 3 == 0:
        return "pp_m"
    return "pp"


def pillar_top(x, y, w, h):
    m = min(x, y, w - 1 - x, h - 1 - y)
    return ("pp_m", "pp_hi", "pp")[min(m, 2)] if m < 2 else ("pp_d" if m % 2 == 0 else "pp")


PIL = {"*": pillar, "up": pillar_top, "down": solid("pp_dd")}


def vine_face(x, y, w, h):
    """몸통 앞뒤: 퍼퍼 판 위를 비스듬히 가로지르는 코러스 덩굴 한 줄기와 곁가지."""
    t = (h - 1) - x * (h - 1) / (w - 1)
    if abs(y - t) < 0.6:
        return "st"
    if abs(y - (t + 1)) < 0.6:
        return "st_d"
    if x == 6 and t + 1 < y < t + 4:
        return "st"                 # 곁가지
    if x == 13 and t - 4 < y < t:
        return "st"
    return purpur()(x, y, w, h)


def endstone(x, y, w, h):
    if y == 0:
        return "es_hi"
    if y == h - 1 or x == w - 1:
        return "es_d"
    # 비스듬한 금 (한 줄짜리 선)
    if (x + 2 * y) % 9 == 0 and 0 < y < h - 1:
        return "es_m"
    return "es"


ES = {"*": endstone, "up": solid("es_hi"), "down": solid("es_d")}


def stalk(x, y, w, h):
    if y % 3 == 2:
        return "st_d"               # 마디 선
    return "st_hi" if x == 0 else "st"


ST = {"*": stalk, "up": solid("st_hi"), "down": solid("st_d")}


def bud(x, y, w, h):
    """꽃봉오리: 세로 꽃잎 줄 (가운데 선은 짙게)."""
    if y == 0:
        return "fl_hi"
    if x == w // 2:
        return "fl_m"
    if y == h - 1:
        return "fl_d"
    return "fl"


def bud_top(x, y, w, h):
    m = min(x, y, w - 1 - x, h - 1 - y)
    return "fl_in" if m >= 1 else "fl_m"


BUD = {"*": bud, "up": bud_top, "down": solid("fl_d")}


def petal(x, y, w, h):
    if y == 0:
        return "fl_hi"
    if x in (0, w - 1):
        return "fl_m"
    if x == w // 2 and y > 0:
        return "fl_d"               # 꽃잎 가운데 잎맥 선
    return "fl"


PET = {"*": petal, "up": solid("fl_hi"), "down": solid("fl_d"), "south": solid("fl_m")}


def head_front(x, y, w, h):
    """얼굴 (10x9). 위: 밝은 이마판, 3줄: 짙은 눈썹 선, 4줄: 가로로 긴 눈구멍 (빛나지 않음),
    아래: 세로 홈이 난 턱판."""
    if y == 0:
        return "pp_hi"
    if y == 3:
        return "pp_dd"
    if y == 4:
        if 1 <= x <= w - 2:
            return "visor" if x in (2, 3, w - 3, w - 4) else "visor_d"
        return "pp_dd"
    if y == 5:
        return "pp_d"
    if y >= 6:
        if x in (0, w - 1):
            return "pp_m"
        return "pp_d" if x % 2 == 1 else "pp"
    return "pp" if 0 < x < w - 1 else "pp_m"


# ---------------------------------------------------------------- 모델
M.bone("root", (0, 0, -6))                       # 앞으로 쓰러질 때 회전축 (앞쪽 바닥)

for s, sx in (("l", -1), ("r", 1)):
    x0 = -7.5 if sx < 0 else 1.5
    M.bone(f"leg_{s}", (sx * 4.5, 14, 0), parent="root")
    M.cube(f"leg_{s}", f"thigh_{s}", (x0, 4, -3.5), (6, 11, 7), PIL)
    M.cube(f"leg_{s}", f"foot_{s}", (x0 - 0.5, 0, -5), (7, 4, 9), ES)

M.bone("body", (0, 14, 0), parent="root")
M.cube("body", "pelvis", (-7, 13, -4), (14, 6, 8), PP)
M.cube("body", "torso", (-10, 19, -6), (20, 13, 12), {**PP, "north": vine_face, "south": vine_face})
# 허리띠: 몸통 아래 앞에 덧댄 엔드 돌 띠
M.cube("body", "belt", (-8, 18, -7), (16, 3, 1), ES)

# 팔: 어깨 갑판 + 윗팔 + 팔꿈치 아래 + 주먹
for s, sx in (("l", -1), ("r", 1)):
    xa = -15 if sx < 0 else 9                    # 어깨 갑판 x 시작
    xu = -14.5 if sx < 0 else 9.5
    xf = -15.5 if sx < 0 else 8.5
    M.bone(f"arm_{s}", (sx * 12, 29, 0), parent="body")
    M.cube(f"arm_{s}", f"shoulder_{s}", (xa, 25, -6), (6, 8, 12), PP)
    M.cube(f"arm_{s}", f"upper_{s}", (xu, 15, -3.5), (5, 10, 7), PIL)
    M.bone(f"fore_{s}", (sx * 12, 16, 0), parent=f"arm_{s}")
    M.cube(f"fore_{s}", f"fore_{s}", (xf, 6, -4.5), (7, 10, 9), PIL)
    M.cube(f"fore_{s}", f"fist_{s}", (xf - 0.5, 0, -5), (8, 6, 10), ES)
    # 어깨 코러스 줄기: 위로 → 바깥으로 꺾임 → 위로 → 꽃봉오리
    M.bone(f"sprout_{s}", (sx * 12, 33, 0), parent=f"arm_{s}")
    b = f"sprout_{s}"
    x1 = -13 if sx < 0 else 11
    x2 = -16 if sx < 0 else 13
    M.cube(b, b + "1", (x1, 33, -1), (2, 6, 2), ST)
    M.cube(b, b + "2", (x2 + (1 if sx < 0 else 0), 37, -1), (3, 2, 2), ST)
    M.cube(b, b + "3", (x2, 39, -1), (2, 4, 2), ST)
    M.cube(b, b + "_bud", (x2 - 1, 43, -2), (4, 4, 4), BUD)
    # 작은 곁가지 (앞쪽)
    M.cube(b, b + "4", (x1 + sx * -2 + (0 if sx < 0 else 0), 33, -5), (2, 3, 2), ST)
    M.cube(b, b + "_bud2", (x1 + sx * -2 - 0.5, 36, -5.5), (3, 2, 3), BUD)

# 머리
M.bone("hi_head", (0, 32, -1), parent="body")
M.cube("hi_head", "head", (-5, 32, -7), (10, 9, 10), {"*": purpur(3), "north": head_front, "up": purpur(top=True),
                                                      "down": solid("pp_dd")})
# 머리 위 코러스 꽃: 줄기 + 봉오리 + 꽃잎 네 장 (따로 움직임)
M.bone("crown", (0, 41, -2), parent="hi_head")
M.cube("crown", "crown_stalk", (-1, 41, -3), (2, 3, 2), ST)
M.cube("crown", "crown_bud", (-2, 44, -4), (4, 4, 4), BUD)
PETALS = {}
for n, piv, frm, size, axis, sign in (
        ("petal_n", (0, 44, -4.5), (-2, 44, -5), (4, 5, 1), "x", -1),
        ("petal_s", (0, 44, 0.5), (-2, 44, 0), (4, 5, 1), "x", 1),
        ("petal_w", (-2.5, 44, -2), (-3, 44, -4), (1, 5, 4), "z", 1),
        ("petal_e", (2.5, 44, -2), (2, 44, -4), (1, 5, 4), "z", -1)):
    M.bone(n, piv, parent="crown")
    M.cube(n, n, frm, size, PET)
    PETALS[n] = (axis, sign)

# 등의 코러스 나무: 줄기 하나에 가지 둘, 꽃봉오리 셋
M.bone("tree", (0, 30, 7.5), parent="body")
M.cube("tree", "trunk", (-1.5, 28, 6), (3, 12, 3), ST)
M.cube("tree", "trunk_bud", (-2, 40, 5.5), (4, 4, 4), BUD)
M.bone("branch_l", (-1.5, 36, 7.5), parent="tree")
M.cube("branch_l", "branch_l1", (-5.5, 36, 6.5), (4, 2, 2), ST)
M.cube("branch_l", "branch_l2", (-5.5, 38, 6.5), (2, 6, 2), ST)
M.cube("branch_l", "branch_l_bud", (-6.5, 44, 5.5), (4, 4, 4), BUD)
M.bone("branch_r", (1.5, 33, 7.5), parent="tree")
M.cube("branch_r", "branch_r1", (1.5, 33, 6.5), (4, 2, 2), ST)
M.cube("branch_r", "branch_r2", (3.5, 35, 6.5), (2, 5, 2), ST)
M.cube("branch_r", "branch_r_bud", (2.5, 40, 5.5), (4, 4, 4), BUD)

# 히트박스: 다리 + 몸통 + 머리
M.hitbox("b_body", "body", (-11, 0, -11), (22, 33, 22))
M.hitbox("b_head", "hi_head", (-6, 32, -7), (12, 10, 12))


# ---------------------------------------------------------------- 애니메이션
def petals(T, vals):
    """vals: 시간마다 꽃잎을 벌리는 각도 (+ 는 바깥으로)."""
    out = {}
    for n, (axis, sign) in PETALS.items():
        out[(n, "rotation")] = keys(T, [rx(sign * v) if axis == "x" else rz(sign * v) for v in vals])
    return out


def petals_wave(L, base, amp, k=1):
    out = {}
    for i, (n, (axis, sign)) in enumerate(PETALS.items()):
        f = (lambda p, i=i, sign=sign: rx(sign * (base + amp * S(p, 0.1 * i, k)))) if axis == "x" else \
            (lambda p, i=i, sign=sign: rz(sign * (base + amp * S(p, 0.1 * i, k))))
        out[(n, "rotation")] = wave(L, f)
    return out


def flora_sway(L, amp):
    return {
        ("tree", "rotation"): wave(L, lambda p: rz(amp * S(p))),
        ("branch_l", "rotation"): wave(L, lambda p: rz(amp * 1.5 * S(p, 0.2))),
        ("branch_r", "rotation"): wave(L, lambda p: rz(-amp * 1.5 * S(p, 0.3))),
        ("sprout_l", "rotation"): wave(L, lambda p: rz(amp * S(p, 0.15))),
        ("sprout_r", "rotation"): wave(L, lambda p: rz(amp * S(p, 0.35))),
        ("crown", "rotation"): wave(L, lambda p: rz(amp * 0.8 * S(p, 0.25))),
    }


# idle: 묵직하게 숨쉬기, 꽃과 줄기가 바람에 흔들림
L = 4.0
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.4 * S(p))),
    ("arm_l", "rotation"): wave(L, lambda p: rz(-2 - 2 * S(p))),
    ("arm_r", "rotation"): wave(L, lambda p: rz(2 + 2 * S(p))),
    ("hi_head", "rotation"): keys([0, 1.4, 1.8, 2.8, 3.2, 4.0], [Z, Z, ry(15), ry(15), Z, Z]),
    **flora_sway(L, 5),
    **petals_wave(L, 15, 5),
}, "catmullrom")

# walk: 쿵쿵 걷기. 팔을 반대로 흔들고 몸을 좌우로 기우뚱
L = 1.6
M.anim("walk", L, "loop", {
    ("leg_l", "rotation"): wave(L, lambda p: rx(22 * S(p)), 12),
    ("leg_r", "rotation"): wave(L, lambda p: rx(-22 * S(p)), 12),
    ("arm_l", "rotation"): wave(L, lambda p: rx(-18 * S(p)), 12),
    ("arm_r", "rotation"): wave(L, lambda p: rx(18 * S(p)), 12),
    ("fore_l", "rotation"): wave(L, lambda p: rx(10 + 8 * S(p)), 12),
    ("fore_r", "rotation"): wave(L, lambda p: rx(10 - 8 * S(p)), 12),
    ("body", "rotation"): wave(L, lambda p: rz(3 * S(p)), 12),
    ("body", "position"): wave(L, lambda p: py(-0.8 * abs(S(p))), 12),
    **flora_sway(L, 7),
    **petals_wave(L, 15, 6, 2),
}, "catmullrom")

# attack: 오른 주먹을 뒤로 당겼다가 0.45초에 크게 휘둘러 치기
T = [0, 0.3, 0.45, 0.65, 1.0]
M.anim("attack", 1.0, "once", {
    ("arm_r", "rotation"): keys(T, [Z, (-40, 0, 10), (75, 0, -10), (60, 0, -5), Z]),
    ("fore_r", "rotation"): keys(T, [Z, rx(40), rx(10), rx(10), Z]),
    ("body", "rotation"): keys(T, [Z, ry(-20), (-8, 20, 0), (-6, 12, 0), Z]),
    ("arm_l", "rotation"): keys(T, [Z, rx(20), rx(-20), rx(-10), Z]),
    ("hi_head", "rotation"): keys(T, [Z, ry(15), ry(-12), ry(-6), Z]),
})

# slam: 두 팔을 머리 위로 들어 0.8초에 땅을 내리찍기 (충격파)
T = [0, 0.5, 0.65, 0.8, 1.1, 1.6]
SLAM_ARM = [Z, rx(165), rx(165), rx(60), rx(55), Z]
M.anim("slam", 1.6, "once", {
    ("arm_l", "rotation"): keys(T, SLAM_ARM),
    ("arm_r", "rotation"): keys(T, SLAM_ARM),
    ("fore_l", "rotation"): keys(T, [Z, rx(30), rx(40), rx(20), rx(20), Z]),
    ("fore_r", "rotation"): keys(T, [Z, rx(30), rx(40), rx(20), rx(20), Z]),
    ("body", "rotation"): keys(T, [Z, rx(12), rx(14), rx(-22), rx(-20), Z]),
    ("body", "position"): keys(T, [Z, py(1), py(1), py(-3), py(-3), Z]),
    ("leg_l", "rotation"): keys(T, [Z, Z, Z, rx(15), rx(15), Z]),
    ("leg_r", "rotation"): keys(T, [Z, Z, Z, rx(15), rx(15), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(15), rx(-10), rx(-10), Z]),
    ("tree", "rotation"): keys(T, [Z, rx(-10), rx(-10), rx(20), rx(-8), Z]),
    **petals(T, [15, 10, 10, 60, 40, 15]),
})

# throw: 등의 꽃봉오리를 뜯어 0.7초에 오른손으로 던지기
T = [0, 0.35, 0.55, 0.7, 0.9, 1.4]
M.anim("throw", 1.4, "once", {
    ("arm_r", "rotation"): keys(T, [Z, (150, 0, -10), (160, 0, -10), (60, 0, 0), (30, 0, 0), Z]),
    ("fore_r", "rotation"): keys(T, [Z, rx(60), rx(70), rx(5), rx(5), Z]),
    ("body", "rotation"): keys(T, [Z, (8, -15, 0), (10, -20, 0), (-10, 15, 0), (-5, 8, 0), Z]),
    ("arm_l", "rotation"): keys(T, [Z, rx(-20), rx(-25), rx(30), rx(15), Z]),
    ("hi_head", "rotation"): keys(T, [Z, ry(10), ry(15), ry(-10), Z, Z]),
    ("branch_r", "rotation"): keys(T, [Z, rz(-20), rz(-25), rz(10), Z, Z]),
})

# bloom: 가만히 서서 꽃을 활짝 피우며 상처를 아물림 (회복)
T = [0, 0.6, 1.2, 1.8, 2.4, 3.0]
M.anim("bloom", 3.0, "once", {
    ("arm_l", "rotation"): keys(T, [Z, rz(-25), rz(-30), rz(-30), rz(-25), Z]),
    ("arm_r", "rotation"): keys(T, [Z, rz(25), rz(30), rz(30), rz(25), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(20), rx(20), rx(15), Z]),
    ("body", "position"): keys(T, [Z, py(1), py(1.5), py(1.5), py(1), Z]),
    ("tree", "rotation"): keys(T, [Z, rz(6), rz(-6), rz(6), rz(-4), Z]),
    ("branch_l", "rotation"): keys(T, [Z, rz(15), rz(20), rz(20), rz(10), Z]),
    ("branch_r", "rotation"): keys(T, [Z, rz(-15), rz(-20), rz(-20), rz(-10), Z]),
    ("sprout_l", "rotation"): keys(T, [Z, rz(12), rz(15), rz(15), rz(8), Z]),
    ("sprout_r", "rotation"): keys(T, [Z, rz(-12), rz(-15), rz(-15), rz(-8), Z]),
    **petals(T, [15, 50, 80, 80, 50, 15]),
}, "catmullrom")

# hurt: 움찔
T = [0, 0.12, 0.3, 0.5]
M.anim("hurt", 0.5, "once", {
    ("body", "rotation"): keys(T, [Z, (-6, 0, -4), (2, 0, 2), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), Z, Z]),
    **petals(T, [15, 0, 20, 15]),
})

# appear: 땅속에서 천천히 솟아올라 몸을 펴고 꽃을 피움
T = [0, 1.0, 1.4, 1.8, 2.4]
M.anim("appear", 2.4, "once", {
    ("root", "position"): keys(T, [py(-36), py(-6), Z, Z, Z]),
    ("body", "rotation"): keys(T, [rx(-25), rx(-20), rx(-10), rx(5), Z]),
    ("hi_head", "rotation"): keys(T, [rx(-30), rx(-25), rx(-10), rx(15), Z]),
    ("arm_l", "rotation"): keys(T, [rx(40), rx(40), rx(20), rz(-20), Z]),
    ("arm_r", "rotation"): keys(T, [rx(40), rx(40), rx(20), rz(20), Z]),
    **petals(T, [-5, -5, 20, 70, 15]),
}, "catmullrom")

# death: 무릎을 꿇었다가 앞으로 쓰러짐, 꽃이 시들어 오므라듦 (마지막 자세 유지)
T = [0, 0.4, 0.8, 1.4, 1.7, 2.2]
M.anim("death", 2.2, "hold", {
    ("root", "position"): keys(T, [Z, py(-4), py(-6), py(-6), py(-6), py(-6)]),
    ("root", "rotation"): keys(T, [Z, rx(-5), rx(-10), rx(-80), rx(-74), rx(-78)]),
    ("leg_l", "rotation"): keys(T, [Z, rx(30), rx(40), rx(40), rx(40), rx(40)]),
    ("leg_r", "rotation"): keys(T, [Z, rx(25), rx(35), rx(35), rx(35), rx(35)]),
    ("arm_l", "rotation"): keys(T, [Z, rx(10), rx(20), rx(140), rx(150), rx(150)]),
    ("arm_r", "rotation"): keys(T, [Z, rx(10), rx(15), rx(130), rx(140), rx(140)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-15), rx(-20), rx(10), rx(5), rx(5)]),
    **petals(T, [15, 10, 0, -10, -15, -15]),
    ("tree", "rotation"): keys(T, [Z, rz(5), rz(-5), rz(10), rz(15), rz(15)]),
})

M.save(OUT, visible_box=(2.5, 3.2, 1.5))
