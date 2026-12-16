"""방울뱀 모델 생성: python3 mythicmobs-tools/rattlesnake.py
결과: mythicmobs-rattlesnake/rattlesnake.bbmodel, rattlesnake.png
모래색 몸에 등을 따라 이어진 짙은 마름모 무늬, 꼬리 끝 흑백 줄무늬와 방울.
세모난 머리, 갈라진 혀, 입을 벌리면 보이는 독니.

몸은 마디 8개. 가운데 마디(seg4)를 기준으로 앞쪽 마디는 머리 쪽으로,
뒤쪽 마디는 꼬리 쪽으로 이어져서, 고개를 들거나 꼬리를 말 때 반대쪽이 땅에 붙어 있다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-rattlesnake")

M = Model("rattlesnake", (64, 64), {
    "sand_hi":   (216, 192, 142),
    "sand":      (196, 170, 120),
    "sand_mid":  (176, 150, 104),
    "dia":       (110, 82, 54),
    "dia_d":     (80, 60, 40),
    "dia_rim":   (234, 218, 176),
    "belly":     (232, 218, 182),
    "belly_d":   (210, 194, 156),
    "band_b":    (42, 36, 32),
    "band_w":    (228, 222, 208),
    "rattle":    (204, 186, 146),
    "rattle_d":  (150, 130, 96),
    "eye":       (24, 20, 16),
    "mouth":     (214, 132, 140),
    "fang":      (244, 240, 230),
    "tongue":    (124, 36, 52),
}, seed=67)

# ---------------------------------------------------------------- 마디 정의
N = 8
WIDTH = [4, 4, 4, 4, 4, 3, 3, 2]
HEIGHT = [3, 3, 3, 3, 3, 2, 2, 2]
Z0 = -14                                   # 첫 마디 앞쪽 z. 마디 하나 길이 4
SEG = [f"seg{i + 1}" for i in range(N)]


def zs(i):
    return Z0 + 4 * i


# ---------------------------------------------------------------- 칠하기 규칙
def diamond_up(i, banded):
    """등: 마디를 넘어 이어지는 마름모 사슬 (8칸 주기). 꼬리 쪽은 흑백 줄무늬."""
    def fn(x, y, w, h):
        g = i * 4 + y                                      # 몸 전체 기준 앞뒤 위치
        if banded:
            return "band_b" if (g // 2) % 2 == 0 else "band_w"
        c = (w - 1) / 2
        d = abs(x - c) + abs((g % 8) - 3.5)
        if d < 1.6:
            return "dia_d"
        if d < 2.6:
            return "dia"
        if d < 3.4:
            return "dia_rim"
        return "sand_hi" if (x + g) % 5 == 0 else "sand"
    return fn


def side(i, banded):
    def fn(x, y, w, h):
        g = i * 4 + x
        if y == h - 1:
            return "belly_d"
        if banded:
            return "band_b" if (g // 2) % 2 == 0 else "band_w"
        if y == 0 and (g % 8) in (2, 3, 4, 5):
            return "dia"                                   # 마름모 옆 끝
        return "sand_mid" if (g % 8) in (0, 7) else "sand"
    return fn


def belly(x, y, w, h):
    return "belly_d" if y % 2 == 0 else "belly"


def head_up(x, y, w, h):
    if y >= h - 2 and x in (1, w - 2):
        return "dia_d"                                     # 뒤통수 무늬 (윗면: y 큰 쪽 = 뒤)
    return "sand" if (x + y) % 3 else "sand_mid"


def head_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        if y == 0 and xx == 1:
            return "eye"
        if y == 1 and xx >= 2:
            return "dia_d"                                 # 눈 뒤 짙은 줄
        return "sand"
    return fn


def snout_front(x, y, w, h):
    if y == 0 and x in (0, w - 1):
        return "dia_d"                                     # 콧구멍
    return "sand_hi"


def rattle(x, y, w, h):
    return "rattle_d" if (x + y) % 2 == 0 else "rattle"


def solid(c):
    return lambda *a: c


# ---------------------------------------------------------------- 모델
M.bone("root", (0, 1.5, 0))                          # 뒤집힐 때 회전축 (몸 가운데)

# 가운데(seg4)를 기준으로 앞뒤로 이어 붙인다
ANCHOR = 3
for i in [ANCHOR] + list(range(ANCHOR - 1, -1, -1)) + list(range(ANCHOR + 1, N)):   # 부모부터
    w, h = WIDTH[i], HEIGHT[i]
    if i == ANCHOR:
        parent, pivot_z = "root", zs(i) + 2
    elif i < ANCHOR:
        parent, pivot_z = SEG[i + 1], zs(i) + 4            # 앞쪽 마디: 뒤 끝이 관절
    else:
        parent, pivot_z = SEG[i - 1], zs(i)                # 뒤쪽 마디: 앞 끝이 관절
    M.bone(SEG[i], (0, 1, pivot_z), parent=parent)
    banded = i >= 6
    M.cube(SEG[i], SEG[i], (-w / 2, 0, zs(i)), (w, h, 4),
           {"*": side(i, banded), "up": diamond_up(i, banded), "down": belly,
            "north": side(i, banded), "south": side(i, banded)})

M.bone("rattle", (0, 1, zs(N)), rx(15), parent=SEG[-1])
M.cube("rattle", "rattle", (-1, 0, zs(N)), (2, 2, 4), {"*": rattle})

# 머리: 넓적한 세모 머리 + 주둥이 + 아래턱 + 독니 + 혀
M.bone("hi_head", (0, 1, Z0), parent=SEG[0])
M.cube("hi_head", "skull", (-2.5, 1, Z0 - 5), (5, 2, 5),
       {"*": solid("sand"), "up": head_up, "west": head_side(True), "east": head_side(False),
        "down": solid("mouth")})
M.cube("hi_head", "snout", (-1.5, 1, Z0 - 7), (3, 2, 2),
       {"*": solid("sand"), "north": snout_front, "up": solid("sand_hi"), "down": solid("mouth")})
M.cube("hi_head", "fang_l", (-1.5, 0.25, Z0 - 6.5), (1, 0.75, 1), {"*": solid("fang")})
M.cube("hi_head", "fang_r", (0.5, 0.25, Z0 - 6.5), (1, 0.75, 1), {"*": solid("fang")})
M.bone("jaw", (0, 1, Z0 - 1), parent="hi_head")
M.cube("jaw", "jaw", (-2, 0, Z0 - 7), (4, 1, 6),
       {"*": solid("belly"), "up": solid("mouth"), "down": solid("belly_d")})
M.bone("tongue", (0, 0.6, Z0 - 4), parent="hi_head")
M.cube("tongue", "tongue", (-0.3, 0.45, Z0 - 6.5), (0.6, 0.3, 3), {"*": solid("tongue")})

# 히트박스: 머리, 몸 가운데, 꼬리
M.hitbox("b_head", "hi_head", (-3.5, 0, Z0 - 7), (7, 5, 7))
M.hitbox("b_body", "seg4", (-6, 0, -6), (12, 5, 12))
M.hitbox("b_tail", "seg7", (-4, 0, 8), (8, 4, 8))


# ---------------------------------------------------------------- 애니메이션
FRONT = SEG[:ANCHOR][::-1]          # seg3, seg2, seg1 (가운데에서 머리 쪽 순서)
REAR = SEG[ANCHOR + 1:]             # seg5 .. seg8
CHAIN = FRONT + REAR


def flick(times):
    """혀 날름: 주어진 시간마다 혀를 쑥 내밀었다 넣기."""
    t, v = [0], [Z]
    for s in times:
        t += [s, s + 0.08, s + 0.16, s + 0.24, s + 0.32]
        v += [Z, (0, 0, -3.5), (0, 0, -2.5), (0, 0, -3.5), Z]
    return keys(t, v)


def slither(L, amp, steps=12):
    """앞뒤로 흐르는 S자 물결. 마디마다 위상을 밀어서 몸을 따라 파도가 지나간다."""
    tr = {}
    for k, n in enumerate(FRONT):
        tr[(n, "rotation")] = wave(L, lambda p, k=k: ry(-amp * S(p, -(k + 1) / 6)), steps)
    for k, n in enumerate(REAR):
        tr[(n, "rotation")] = wave(L, lambda p, k=k: ry(amp * S(p, (k + 1) / 6)), steps)
    tr[("hi_head", "rotation")] = wave(L, lambda p: ry(amp * 0.6 * S(p, -4 / 6)), steps)
    tr[("rattle", "rotation")] = wave(L, lambda p: ry(amp * S(p, 5 / 6)), steps)
    return tr


# 똬리 자세: 꼬리 쪽은 둥글게 말고, 앞쪽은 S자로 고개를 든다
COIL = {"seg5": ry(80), "seg6": ry(80), "seg7": ry(75), "seg8": ry(70), "rattle": (60, 0, 0),
        "seg3": ry(-85), "seg2": (55, -30, 0), "seg1": (-20, 40, 0), "hi_head": (-35, -10, 0)}

# idle: 느슨한 S자로 누워 숨쉬기, 가끔 혀 날름
L = 3.0
CURVE = {"seg3": ry(-15), "seg2": ry(20), "seg1": ry(15), "seg5": ry(20), "seg6": ry(-20),
         "seg7": ry(-20), "seg8": ry(15)}
M.anim("idle", L, "loop", {
    **{(n, "rotation"): wave(L, lambda p, v=v: (0, v[1] + 3 * S(p), 0), 6) for n, v in CURVE.items()},
    ("seg4", "position"): wave(L, lambda p: py(0.15 * S(p)), 6),
    ("hi_head", "rotation"): keys([0, 1.4, 1.6, 2.6, 3.0], [Z, Z, (6, 10, 0), (6, 10, 0), Z]),
    ("tongue", "position"): flick([0.8, 2.0]),
}, "catmullrom")

# walk: 스르륵 기어가기
L = 1.2
M.anim("walk", L, "loop", {**slither(L, 28), ("tongue", "position"): flick([0.5])}, "catmullrom")

# run: 빠르게 기어가기
L = 0.6
M.anim("run", L, "loop", slither(L, 34, 8), "catmullrom")

# rattle: 똬리를 틀고 고개를 든 채 방울을 떨며 경고
T = [0, 0.3]
rattle_t = [0.3 + 0.05 * k for k in range(29)] + [1.85, 2.2]
M.anim("rattle", 2.2, "once", {
    **{(n, "rotation"): keys([0, 0.3, 1.85, 2.2], [Z, v, v, Z]) for n, v in COIL.items() if n != "rattle"},
    ("rattle", "rotation"): keys([0] + rattle_t,
                                 [Z] + [(60, 12 if k % 2 else -12, 0) for k in range(29)] + [(60, 0, 0), Z]),
    ("jaw", "rotation"): keys([0, 0.5, 0.7, 1.2, 1.4, 2.2], [Z, Z, rx(-25), rx(-25), Z, Z]),
    ("tongue", "position"): flick([0.4, 1.5]),
})

# attack: 몸을 S자로 당겼다가 0.25초에 앞으로 확 물기
T = [0, 0.15, 0.25, 0.35, 0.6]
PULL = {"seg3": ry(45), "seg2": (25, -80, 0), "seg1": (0, 70, 0), "hi_head": (-25, -30, 0)}
M.anim("attack", 0.6, "once", {
    **{(n, "rotation"): keys(T, [Z, v, Z, Z, Z]) for n, v in PULL.items()},
    ("seg4", "position"): keys(T, [Z, (0, 0, 2), (0, 0, -5), (0, 0, -4), Z]),
    ("hi_head", "position"): keys(T, [Z, Z, (0, 1, 0), (0, 0.5, 0), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-60), rx(-10), Z, Z]),
})

# hurt: 몸을 움찔 비틀기
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    **{(n, "rotation"): keys(T, [Z, ry(20 if k % 2 else -20), ry(-6 if k % 2 else 6), Z])
       for k, n in enumerate(CHAIN)},
    ("jaw", "rotation"): keys(T, [Z, rx(-40), Z, Z]),
})

# appear: 모래 속에서 고개를 내밀고 스르륵 나오기
T = [0, 0.4, 0.8, 1.2, 1.6]
M.anim("appear", 1.6, "once", {
    ("root", "position"): keys(T, [py(-3), py(-3), py(-1.5), Z, Z]),
    ("seg2", "rotation"): keys(T, [rx(50), rx(50), rx(30), ry(15), Z]),
    ("hi_head", "rotation"): keys(T, [rx(-40), rx(-40), rx(-25), ry(-10), Z]),
    ("tongue", "position"): flick([0.9]),
}, "catmullrom")

# death: 몸을 비틀다 배를 뒤집고 축 늘어짐 (마지막 자세 유지)
T = [0, 0.3, 0.6, 0.9, 1.4]
M.anim("death", 1.4, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(40), rz(150), rz(180), rz(180)]),
    **{(n, "rotation"): keys(T, [Z, ry(30 if k % 2 else -30), ry(-20 if k % 2 else 20),
                                 ry(8 if k % 2 else -8), ry(8 if k % 2 else -8)])
       for k, n in enumerate(CHAIN)},
    ("jaw", "rotation"): keys(T, [Z, rx(-40), rx(-20), rx(-15), rx(-15)]),
})

M.save(OUT, visible_box=(2, 1, 1))
