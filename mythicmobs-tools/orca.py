"""범고래 모델 생성: python3 mythicmobs-tools/orca.py
결과: mythicmobs-orca/orca.bbmodel, orca.png
검은 몸에 눈 뒤 흰 반점, 흰 턱과 배, 옆구리 흰 무늬, 등지느러미 뒤 회색 안장 무늬.
수컷처럼 높이 솟은 등지느러미, 둥근 노 모양 가슴지느러미, 가로로 누운 꼬리지느러미.
고래처럼 꼬리를 위아래로 흔들며 헤엄친다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-orca")

M = Model("orca", (256, 128), {
    "black_hi": (46, 48, 54),
    "black":    (26, 27, 31),
    "black_lo": (18, 18, 21),
    "white":    (238, 238, 234),
    "white_sh": (212, 214, 212),
    "saddle":   (140, 144, 152),
    "eye":      (8, 8, 10),
    "tooth":    (246, 244, 236),
    "mouth":    (170, 96, 104),
}, seed=113)


# ---------------------------------------------------------------- 칠하기 규칙
def black(x, y, w, h):
    if y == 0 and h > 2:
        return "black_hi"
    return "black"


def white(x, y, w, h):
    return "white_sh" if x in (0, w - 1) else "white"


def body_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        if xx < 14 and y >= h - 4:
            return "white"                                 # 턱에서 배로 이어지는 흰 부분
        if xx >= 14 and y >= h - 4 - min(5, (xx - 14) // 2):
            return "white"                                 # 뒤로 갈수록 위로 솟는 옆구리 흰 무늬
        return black(x, y, w, h)
    return fn


def body_top(x, y, w, h):
    # 윗면은 y 작은 쪽 = 앞(북쪽). 등지느러미(z -6..1) 바로 뒤에 회색 안장 무늬
    if 15 <= y <= 21 and 3 <= x <= w - 4:
        edge = (y in (15, 21)) or x in (3, w - 4)
        return "black_hi" if edge else "saddle"
    return "black"


def body_down(x, y, w, h):
    return "white" if y >= 8 else "black"                  # 아랫면은 y 작은 쪽 = 뒤. 앞쪽 배는 희다


def head_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if (y == 2 and 6 <= xx <= 9) or (y in (3, 4) and 5 <= xx <= 11) or (y == 5 and 7 <= xx <= 11):
            return "white"                                 # 눈 위·뒤로 길게 뻗은 흰 반점
        if y == 6 and xx == 3:
            return "eye"
        if y >= h - 2 and xx <= 9:
            return "white"                                 # 흰 턱
        return black(x, y, w, h)
    return fn


def head_front(x, y, w, h):
    return "white" if y == h - 1 else "black"


def jaw_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if y == 0 and xx < 10:
            return "tooth" if xx % 2 == 0 else "mouth"
        return "white"
    return fn


def jaw_front(x, y, w, h):
    if y == 0:
        return "tooth" if x % 2 == 0 else "mouth"
    return "white"


def mouth(x, y, w, h):
    if x in (0, w - 1):
        return "tooth" if y % 2 == 0 else "mouth"
    return "mouth"


def tail1_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x
        if xx < 5 and y >= h - 8 + xx:
            return "white"                                 # 옆구리 흰 무늬의 꼬리 쪽 끝
        return black(x, y, w, h)
    return fn


def solid(c):
    return lambda *a: c


BLACK = {"*": black, "down": solid("black")}

# ---------------------------------------------------------------- 모델
M.bone("root", (0, 8, 0))                           # 몸 한가운데: 뒤집기, 뛰어오르기 회전축

M.bone("body", (0, 8, 0), parent="root")
M.cube("body", "body", (-8, 0, -14), (16, 16, 26),
       {"*": black, "west": body_side(True), "east": body_side(False), "up": body_top,
        "down": body_down, "north": black, "south": black})

M.bone("hi_head", (0, 8, -14), parent="body")
M.cube("hi_head", "head", (-7, 3, -26), (14, 12, 12),
       {"*": black, "west": head_side(True), "east": head_side(False), "north": head_front,
        "down": solid("white")})
M.cube("hi_head", "rostrum", (-6, 3, -29), (12, 8, 3),
       {"*": black, "north": head_front, "down": mouth})
M.bone("jaw", (0, 3, -15), parent="hi_head")
M.cube("jaw", "jaw", (-6, 0, -28), (12, 3, 13),
       {"*": solid("white"), "west": jaw_side(True), "east": jaw_side(False), "north": jaw_front,
        "up": mouth, "down": white})

# 등지느러미: 높이 솟은 수컷 지느러미 (살짝 뒤로)
M.bone("fin_dorsal", (0, 16, -2), parent="body")
for i, (frm, size) in enumerate((((-1, 16, -6), (2, 6, 7)), ((-1, 22, -5), (2, 6, 5)),
                                 ((-1, 28, -4), (2, 5, 3)), ((-1, 33, -3), (2, 2, 2)))):
    M.cube("fin_dorsal", f"fin_dorsal{i}", frm, size, BLACK)

# 가슴지느러미: 둥근 노 모양, 아래로 비스듬히 (왼쪽 = -X)
M.bone("fin_l", (-8, 3, -8), rz(25), parent="body")
M.cube("fin_l", "fin_l", (-17, 2, -11), (9, 1, 6), {"*": solid("black")})
M.bone("fin_r", (8, 3, -8), rz(-25), parent="body")
M.cube("fin_r", "fin_r", (8, 2, -11), (9, 1, 6), {"*": solid("black")})

# 꼬리: 두 마디 + 가로로 누운 꼬리지느러미 (아랫면은 흰색)
M.bone("tail1", (0, 8, 12), parent="body")
M.cube("tail1", "tail1", (-6, 2, 12), (12, 12, 12),
       {"*": black, "west": tail1_side(True), "east": tail1_side(False), "down": solid("black")})
M.bone("tail2", (0, 8, 24), parent="tail1")
M.cube("tail2", "tail2", (-4, 4, 24), (8, 8, 10), BLACK)
M.bone("flukes", (0, 8, 34), parent="tail2")
FLUKE = {"*": solid("black"), "down": solid("white_sh")}
M.cube("flukes", "fluke_c", (-3, 7, 33), (6, 2, 5), FLUKE)
M.cube("flukes", "fluke_l", (-12, 7, 35), (9, 2, 5), FLUKE)
M.cube("flukes", "fluke_r", (3, 7, 35), (9, 2, 5), FLUKE)

# 히트박스: 몸통 + 머리 + 꼬리 앞쪽
M.hitbox("b_body", "body", (-10, 0, -12), (20, 18, 20))
M.hitbox("b_head", "hi_head", (-8, 0, -30), (16, 16, 16))
M.hitbox("b_tail", "tail1", (-6, 2, 12), (12, 12, 12))


# ---------------------------------------------------------------- 애니메이션
TAIL = ("tail1", "tail2", "flukes")


def lift(side, a):
    return rz(a * side)


def swim(L, amps, body_amp, extra=None, steps=12):
    """고래처럼 꼬리를 위아래로: 뒤로 갈수록 늦고 크게."""
    tr = {(n, "rotation"): wave(L, (lambda a, sh: lambda p: rx(a * S(p, sh)))(a, i * 0.15), steps)
          for i, (n, a) in enumerate(zip(TAIL, amps))}
    tr[("body", "rotation")] = wave(L, lambda p: rx(-body_amp * S(p, -0.1)), steps)
    tr[("hi_head", "rotation")] = wave(L, lambda p: rx(body_amp * 0.4 * S(p, -0.2)), steps)
    tr[("fin_l", "rotation")] = wave(L, lambda p: lift(-1, 5 * S(p, 0.25)), steps)
    tr[("fin_r", "rotation")] = wave(L, lambda p: lift(1, 5 * S(p, 0.25)), steps)
    tr.update(extra or {})
    return tr


L = 3.0
M.anim("idle", L, "loop", swim(L, (4, 7, 10), 1.5, {
    ("body", "position"): wave(L, lambda p: py(0.5 * S(p, 0.25)), 12),
}), "catmullrom")

L = 1.5
M.anim("walk", L, "loop", swim(L, (10, 14, 20), 3), "catmullrom")

L = 0.7
M.anim("run", L, "loop", swim(L, (16, 22, 30), 5, {
    ("fin_l", "rotation"): wave(L, lambda p: (0, 25, 0), 2),
    ("fin_r", "rotation"): wave(L, lambda p: (0, -25, 0), 2),
}), "catmullrom")

# attack: 입을 쩍 벌렸다가 0.35초에 덥석
T = [0, 0.2, 0.35, 0.5, 0.8]
M.anim("attack", 0.8, "once", {
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-4), rx(-2), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-35), Z, Z, Z]),
    ("body", "position"): keys(T, [Z, (0, 0, 1), (0, 0, -6), (0, 0, -5), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(10), rx(-12), rx(5), Z]),
})

# ram: 꼬리를 크게 차고 머리로 들이받기 (0.5초)
T = [0, 0.25, 0.5, 0.65, 1.0]
M.anim("ram", 1.0, "once", {
    ("body", "position"): keys(T, [Z, (0, 0, 3), (0, 0, -10), (0, 0, -8), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(8), rx(-8), rx(-5), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-20), rx(20), rx(5), Z]),
    ("tail2", "rotation"): keys(T, [Z, rx(-25), rx(28), rx(8), Z]),
    ("flukes", "rotation"): keys(T, [Z, rx(-30), rx(35), rx(10), Z]),
})

# tailslap: 몸을 옆으로 틀어 꼬리지느러미로 0.6초에 후려치기
T = [0, 0.3, 0.6, 0.75, 1.2]
M.anim("tailslap", 1.2, "once", {
    ("root", "rotation"): keys(T, [Z, rz(70), rz(80), rz(75), Z]),
    ("body", "rotation"): keys(T, [Z, ry(-15), ry(15), ry(10), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-30), rx(30), rx(15), Z]),
    ("tail2", "rotation"): keys(T, [Z, rx(-35), rx(40), rx(20), Z]),
    ("flukes", "rotation"): keys(T, [Z, rx(-40), rx(45), rx(20), Z]),
})

# breach: 물 밖으로 솟구쳐 반 바퀴 돌며 떨어진다
T = [0, 0.3, 0.6, 0.9, 1.2, 1.5]
M.anim("breach", 1.5, "once", {
    ("root", "rotation"): keys(T, [Z, rx(40), (50, 0, 90), (20, 0, 180), (-30, 0, 200), (0, 0, 360)]),
    ("root", "position"): keys(T, [Z, py(10), py(22), py(20), py(6), Z]),
    ("fin_l", "rotation"): keys(T, [Z, lift(-1, 30), lift(-1, 40), lift(-1, 30), Z, Z]),
    ("fin_r", "rotation"): keys(T, [Z, lift(1, 30), lift(1, 40), lift(1, 30), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(15), rx(-10), rx(-10), rx(10), Z]),
})

# spyhop: 머리를 물 위로 세우고 둘러보기
T = [0, 0.6, 1.0, 1.6, 2.2, 2.8, 3.4]
M.anim("spyhop", 3.4, "once", {
    ("root", "rotation"): keys(T, [Z, rx(70), rx(75), (75, 25, 0), (75, -25, 0), rx(70), Z]),
    ("root", "position"): keys(T, [Z, py(10), py(12), py(12), py(12), py(10), Z]),
    ("fin_l", "rotation"): keys(T, [Z, lift(-1, 20), lift(-1, 25), lift(-1, 20), lift(-1, 25), lift(-1, 20), Z]),
    ("fin_r", "rotation"): keys(T, [Z, lift(1, 20), lift(1, 25), lift(1, 20), lift(1, 25), lift(1, 20), Z]),
    ("tail2", "rotation"): keys(T, [Z, rx(10), rx(-10), rx(10), rx(-10), rx(10), Z]),
}, "catmullrom")

# hurt
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-10), rz(4), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-3), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-12), rx(5), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-15), Z, Z]),
})

# appear: 깊은 곳에서 꼬리를 차며 떠오른다
T = [0, 0.3, 0.6, 0.9, 1.2, 1.5]
M.anim("appear", 1.5, "once", {
    ("root", "position"): keys(T, [py(-12), py(-9), py(-5), py(-1), Z, Z]),
    ("root", "rotation"): keys(T, [rx(20), rx(15), rx(8), rx(3), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(15), rx(-15), rx(12), rx(-6), Z]),
    ("tail2", "rotation"): keys(T, [Z, rx(20), rx(-20), rx(15), rx(-8), Z]),
})

# death: 배를 뒤집고 둥실 (마지막 자세 유지)
T = [0, 0.4, 1.2, 1.6, 2.0]
M.anim("death", 2.0, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(20), rz(150), rz(180), rz(180)]),
    ("root", "position"): keys(T, [Z, Z, py(2), py(3), py(3)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-15), rx(-10), rx(-10), rx(-10)]),
    ("tail1", "rotation"): keys(T, [Z, rx(15), rx(-8), rx(4), rx(4)]),
})

M.save(OUT, visible_box=(2, 2, 1))
