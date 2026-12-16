"""대왕고래 모델 생성: python3 mythicmobs-tools/bluewhale.py
결과: mythicmobs-bluewhale/bluewhale.bbmodel, bluewhale.png
고래답게 꼬리를 위아래(X축)로 흔들며 헤엄친다. 길이 약 13블록.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-bluewhale")

M = Model("bluewhale", (512, 256), {
    "hi":       (116, 134, 156),
    "top":      (94, 112, 134),
    "shade":    (80, 96, 116),
    "spot":     (126, 144, 164),
    "spot2":    (140, 156, 174),
    "belly":    (160, 170, 180),
    "belly_sh": (140, 150, 162),
    "pleat":    (124, 134, 146),
    "baleen":   (50, 50, 54),
    "baleen_l": (82, 80, 82),
    "tongue":   (196, 128, 136),
    "eye":      (20, 22, 26),
    "eye_hi":   (236, 238, 240),
    "white":    (216, 222, 226),
    "hitbox":   (200, 40, 40),
}, seed=47)


# ---------------------------------------------------------------- 칠하기 규칙
# 바닐라 몹처럼: 무작위 잡티 없이 단색 + 정해진 자리의 음영.
# 대왕고래 얼룩은 4x4 칸마다 많아야 하나씩, 2x1 / 2x2 크기의 밝은 반점으로 드문드문.
def spot(x, y):
    cx, cy = x // 4, y // 4
    hsh = ((cx * 73856093) ^ (cy * 19349663)) & 0xFFFF
    if hsh % 5 >= 2:
        return None
    ox, oy = (hsh >> 3) % 3, (hsh >> 5) % 3
    sh = 2 if hsh % 7 == 0 else 1
    if ox <= x % 4 < ox + 2 and oy <= y % 4 < oy + sh:
        return "spot2" if hsh % 3 == 0 else "spot"
    return None


def mottled(x, y):
    return spot(x, y) or "top"


def side(belly_rows=4):
    def fn(x, y, w, h):
        if belly_rows and y >= h - belly_rows:
            return "belly_sh" if y == h - 1 else "belly"
        if y == 0:
            return "hi"
        if y == h - belly_rows - 1:
            return "shade"
        return mottled(x, y)
    return fn


def top(x, y, w, h):
    return mottled(x, y)


def pleats(x, y, w, h):
    return "pleat" if x % 3 == 0 else "belly"              # 목주름 (배 쪽 세로 줄)


def head_side(front_left):
    def fn(x, y, w, h):
        xx = x if front_left else w - 1 - x               # xx 0 = 앞쪽
        if y in (h - 5, h - 4) and xx in (w - 6, w - 5):  # 2x2 눈 + 하이라이트
            return "eye_hi" if (y == h - 5 and xx == w - 6) else "eye"
        if xx < w - 10:
            if y == h - 1:
                return "baleen"                            # 입선
        elif xx < w - 6:
            if y == h - 2:
                return "baleen"                            # 입꼬리가 눈 쪽으로 살짝 올라감
            if y == h - 1:
                return "shade"
        if y == 0:
            return "hi"
        return mottled(x, y)
    return fn


def baleen(x, y, w, h):
    return "baleen_l" if x % 2 == 0 else "baleen"         # 수염판


def jaw_top(x, y, w, h):
    if x < 2 or x > w - 3:
        return "baleen"
    return "tongue"


def jaw_side(x, y, w, h):
    if y == 0:
        return "baleen"
    if y >= h - 3:
        return "belly_sh" if y == h - 1 else "belly"
    if y == h - 4:
        return "shade"
    return mottled(x, y)


def blowhole(x, y, w, h):
    return "baleen" if y in (2, 3) and x in (1, 4) else "top"


def flipper_top(x, y, w, h):
    return "white" if x < 3 or y in (0, h - 1) and x < 6 else mottled(x, y)


def flipper_under(x, y, w, h):
    return "white"


def fluke_top(x, y, w, h):
    return "shade" if y == h - 1 else mottled(x, y)


def fluke_under(x, y, w, h):
    return "belly"



SKIN = {"*": side(), "up": top, "down": pleats}
FLUKE = {"*": fluke_top, "down": fluke_under}

# ---------------------------------------------------------------- 모델
M.bone("root", (0, 20, 0))                          # 몸 한가운데: 점프, 뒤집기 회전축

M.bone("body", (0, 20, 0), parent="root")
M.cube("body", "body", (-18, 3, -40), (36, 34, 60), SKIN)

M.bone("hi_head", (0, 20, -40), parent="body")
M.cube("hi_head", "head", (-16, 7, -72), (32, 24, 32),
       {"*": side(0), "west": head_side(True), "east": head_side(False), "up": top,
        "down": baleen})
M.cube("hi_head", "snout", (-13, 8, -82), (26, 20, 10),
       {"*": side(0), "up": top, "down": baleen,
        "north": lambda x, y, w, h: "baleen" if y == h - 1 else mottled(x, y)})
M.cube("hi_head", "blowhole", (-3, 31, -52), (6, 2, 6), {"*": side(0), "up": blowhole})

M.bone("jaw", (0, 7, -42), parent="hi_head")         # 아래턱: 먹이 삼킬 때 크게 벌어짐
M.cube("jaw", "jaw", (-15, 0, -82), (30, 8, 42), {"*": jaw_side, "up": jaw_top, "down": pleats})

# 가슴지느러미: 길고 가는 판, 끝과 아랫면은 흰색
M.bone("fin_l", (-18, 10, -30), rz(30), parent="body")
M.cube("fin_l", "fin_l", (-42, 9, -36), (24, 2, 10), {"*": flipper_top, "down": flipper_under})
M.bone("fin_r", (18, 10, -30), rz(-30), parent="body")
M.cube("fin_r", "fin_r", (18, 9, -36), (24, 2, 10),
       {"*": lambda x, y, w, h: flipper_top(w - 1 - x, y, w, h), "down": flipper_under})

# 꼬리 세 마디 + 꼬리지느러미(가로로 넓은 판)
M.bone("tail1", (0, 20, 20), parent="body")
M.cube("tail1", "tail1", (-14, 6, 20), (28, 28, 40), SKIN)
M.cube("tail1", "fin_dorsal", (-1, 34, 48), (2, 4, 8), {"*": side(0), "up": top})
M.bone("tail2", (0, 20, 60), parent="tail1")
M.cube("tail2", "tail2", (-9, 11, 60), (18, 18, 36), {**SKIN, "*": side(3)})
M.bone("tail3", (0, 20, 96), parent="tail2")
M.cube("tail3", "tail3", (-5, 15, 96), (10, 10, 24), {**SKIN, "*": side(2)})
M.bone("fluke", (0, 20, 120), parent="tail3")
M.cube("fluke", "fluke_center", (-8, 18, 118), (16, 4, 12), FLUKE)
M.cube("fluke", "fluke_l", (-32, 19, 121), (24, 2, 10), FLUKE)
M.cube("fluke", "fluke_r", (8, 19, 121), (24, 2, 10), FLUKE)
M.cube("fluke", "fluke_l_tip", (-40, 19, 127), (8, 2, 6), FLUKE)
M.cube("fluke", "fluke_r_tip", (32, 19, 127), (8, 2, 6), FLUKE)

# 히트박스: 몸통 앞/뒤 + 머리 + 꼬리 앞쪽 (긴 몸을 네모 여러 개로 덮는다)
M.hitbox("b_body", "body", (-18, 3, -40), (36, 34, 36))
M.hitbox("b_body2", "body", (-17, 4, -4), (34, 32, 30))
M.hitbox("b_head", "hi_head", (-16, 0, -80), (32, 31, 34))
M.hitbox("b_tail", "tail1", (-14, 6, 28), (28, 28, 28))


# ---------------------------------------------------------------- 애니메이션
TAIL = ("tail1", "tail2", "tail3", "fluke")
FINS = ("fin_l", "fin_r")


def swim(L, amps, body_amp, fin_amp, extra=None):
    """꼬리를 위아래로 물결치듯: 뒤로 갈수록 늦고 크게."""
    tr = {(n, "rotation"): wave(L, (lambda a, sh: lambda p: rx(a * S(p, sh)))(a, i * 0.12))
          for i, (n, a) in enumerate(zip(TAIL, amps))}
    tr[("body", "rotation")] = wave(L, lambda p: rx(-body_amp * S(p, -0.1)))
    tr[("body", "position")] = wave(L, lambda p: py(body_amp * 0.5 * S(p, 0.15)))
    tr[("fin_l", "rotation")] = wave(L, lambda p: rz(fin_amp * S(p, 0.2)))
    tr[("fin_r", "rotation")] = wave(L, lambda p: rz(-fin_amp * S(p, 0.2)))
    tr.update(extra or {})
    return tr


def fins(times, vals):
    """양쪽 지느러미 대칭 (값: 왼쪽 기준, 음수 = 위로)."""
    return {("fin_l", "rotation"): keys(times, [rz(v) for v in vals]),
            ("fin_r", "rotation"): keys(times, [rz(-v) for v in vals])}


M.anim("idle", 4.0, "loop", swim(4.0, (3, 5, 7, 10), 1, 5), "catmullrom")
M.anim("walk", 3.0, "loop", swim(3.0, (5, 8, 11, 15), 2, 8), "catmullrom")
M.anim("run", 1.8, "loop", swim(1.8, (8, 12, 16, 22), 3, 6, {
    ("fin_l", "rotation"): wave(1.8, lambda p: (0, 20, -6 + 4 * S(p))),
    ("fin_r", "rotation"): wave(1.8, lambda p: (0, -20, 6 - 4 * S(p))),
}), "catmullrom")

# attack (꼬리 내려치기): 몸을 기울여 꼬리를 높이 들었다가 1초에 철썩
T = [0, 0.5, 0.8, 1.0, 1.3, 1.8]
M.anim("attack", 1.8, "once", {
    ("body", "rotation"): keys(T, [Z, rx(10), rx(12), rx(-6), rx(-4), Z]),
    ("root", "rotation"): keys(T, [Z, rz(15), rz(20), rz(10), rz(5), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-15), rx(-20), rx(20), rx(10), Z]),
    ("tail2", "rotation"): keys(T, [Z, rx(-20), rx(-25), rx(25), rx(10), Z]),
    ("tail3", "rotation"): keys(T, [Z, rx(-20), rx(-28), rx(28), rx(10), Z]),
    ("fluke", "rotation"): keys(T, [Z, rx(-15), rx(-25), rx(35), rx(10), Z]),
    **fins(T, [0, 15, 20, -10, 0, 0]),
})

# feed (삼키기): 입을 크게 벌리고 목을 부풀리며 돌진했다가 2초에 꿀꺽
T = [0, 0.6, 1.0, 1.6, 2.0, 2.4, 3.0]
M.anim("feed", 3.0, "once", {
    ("jaw", "rotation"): keys(T, [Z, rx(-30), rx(-38), rx(-38), rx(-5), Z, Z]),
    ("jaw", "position"): keys(T, [Z, py(-2), py(-4), py(-4), py(-1), Z, Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(6), rx(8), rx(8), rx(2), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(6), rx(-6), rx(4), rx(-3), Z, Z]),
    ("fluke", "rotation"): keys(T, [Z, rx(12), rx(-12), rx(8), rx(-5), Z, Z]),
    **fins(T, [0, -10, -15, -15, -5, 0, 0]),
})

# spout (물 뿜기): 수면으로 떠올라 1초에 숨구멍으로 물기둥
T = [0, 0.6, 1.0, 1.6, 2.0, 2.4]
M.anim("spout", 2.4, "once", {
    ("root", "position"): keys(T, [Z, py(4), py(6), py(6), py(3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(4), rx(6), rx(6), rx(2), Z]),
    ("body", "rotation"): keys(T, [Z, rx(3), rx(4), rx(4), rx(1), Z]),
    ("fluke", "rotation"): keys(T, [Z, rx(8), rx(-6), rx(6), rx(-3), Z]),
    **fins(T, [0, -5, -8, -8, -3, 0]),
})

# breach (점프): 물 밖으로 솟구쳐 몸을 비틀며 옆으로 철퍼덕 (2.4초에 착수)
T = [0, 0.6, 1.2, 1.6, 2.0, 2.4, 2.8, 3.2]
M.anim("breach", 3.2, "once", {
    ("root", "position"): keys(T, [Z, py(10), py(34), py(40), py(30), py(6), Z, Z]),
    ("root", "rotation"): keys(T, [Z, rx(25), (45, 0, 15), (40, 0, 40), (20, 0, 75), (-5, 0, 90),
                                   rz(40), Z]),
    **fins(T, [0, -20, -40, -40, -20, 0, 0, 0]),
    ("fluke", "rotation"): keys(T, [Z, rx(15), rx(-10), rx(-20), rx(-10), rx(10), Z, Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(10), rx(-5), rx(-8), rx(-4), rx(5), Z, Z]),
})

# hurt
T = [0, 0.15, 0.35, 0.6]
M.anim("hurt", 0.6, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-6), rz(2), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-8), rx(3), Z]),
    **fins(T, [0, -15, 5, 0]),
})

# appear: 깊은 바다에서 천천히 떠오른다
T = [0, 0.6, 1.4, 2.0, 2.4]
M.anim("appear", 2.4, "once", {
    ("root", "position"): keys(T, [py(-24), py(-18), py(-6), Z, Z]),
    ("root", "rotation"): keys(T, [rx(-10), rx(-8), rx(-3), Z, Z]),
    ("tail2", "rotation"): keys(T, [Z, rx(10), rx(-10), rx(5), Z]),
    ("fluke", "rotation"): keys(T, [Z, rx(15), rx(-15), rx(8), Z]),
})

# death: 천천히 배를 뒤집으며 가라앉음
T = [0, 0.5, 1.6, 2.4, 3.0]
M.anim("death", 3.0, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(10), rz(120), rz(175), rz(180)]),
    ("root", "position"): keys(T, [Z, Z, py(-2), py(-4), py(-4)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-10), rx(-15), rx(-15), rx(-15)]),
    **fins(T, [0, -10, 15, 25, 25]),
    ("tail3", "rotation"): keys(T, [Z, rx(5), rx(10), rx(12), rx(12)]),
})

M.save(OUT, visible_box=(4, 2.5, 2))
