"""공허 추적자 모델 생성: python3 mythicmobs-tools/voidstalker.py
결과: mythicmobs-voidstalker/voidstalker.bbmodel, voidstalker.png
엔드 섬을 무리 없이 홀로 떠도는 날씬한 사냥개 모양 몹.

- 몸: 깊은 가슴, 잘록한 허리, 단단한 엉덩이. 검보라 가죽에 옆구리를 따라 흐르는 보라색 옆줄과
  갈비뼈처럼 세로로 그은 짙은 줄. 점 무늬는 쓰지 않는다.
- 등: 뒤로 눕힌 연보라 결정 가시 여섯 장. 어깨에도 작은 결정이 솟는다.
- 머리: 길쭉한 주둥이, 따로 움직이는 아래턱, 뒤로 뻗은 계단식 결정 뿔 두 개.
  눈은 빛나지 않는 짙은 보라색 가는 틈.
- 다리: 무릎이 접히는 두 마디 다리, 엔드 돌 색 발톱.
- 꼬리: 세 마디 채찍 꼬리 끝에 결정 칼날.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-voidstalker")

M = Model("voidstalker", (128, 128), {
    "hide_dd": (18, 12, 26),
    "hide_d":  (28, 19, 40),
    "hide":    (39, 27, 54),
    "hide_m":  (48, 34, 66),
    "hide_hi": (62, 45, 84),
    "vein":    (112, 66, 162),
    "vein_hi": (148, 100, 196),
    "belly":   (74, 64, 88),
    "belly_d": (58, 50, 70),
    "crys_hi": (236, 216, 250),
    "crys":    (198, 164, 230),
    "crys_m":  (164, 126, 204),
    "crys_d":  (122, 86, 166),
    "claw":    (222, 216, 172),
    "claw_d":  (178, 170, 124),
    "mouth":   (92, 40, 74),
    "tooth":   (238, 234, 214),
    "eye":     (70, 30, 96),
    "eye_d":   (12, 7, 18),
}, seed=211)


# ---------------------------------------------------------------- 칠하기 규칙
def solid(c):
    return lambda *a: c


def hide_side(lateral=True, ribs=True):
    """옆면: 위는 밝게, 아래는 배 색. 가운데 높이에 보라색 옆줄, 4칸마다 세로 갈비 줄."""
    def fn(x, y, w, h):
        if y == 0:
            return "hide_hi"
        if y >= h - 2:
            return "belly" if y == h - 2 else "belly_d"
        if lateral and y == h // 2:
            return "vein"
        if lateral and y == h // 2 - 1:
            return "hide_m"
        if ribs and x % 4 == 1 and 1 < y < h - 2:
            return "hide_d"
        return "hide"
    return fn


def hide_top(x, y, w, h):
    """등: 가운데 짙은 등줄기, 양 가장자리는 밝은 테."""
    if x in (w // 2 - 1, w // 2) and w >= 4:
        return "hide_dd"
    if x in (0, w - 1):
        return "hide_m"
    return "hide"


def hide_front(x, y, w, h):
    if y == 0:
        return "hide_hi"
    if x in (0, w - 1):
        return "hide_d"
    return "hide"


def belly(x, y, w, h):
    return "belly_d" if x in (0, w - 1) else "belly"


def leg(x, y, w, h):
    if x == 0:
        return "hide_m"
    if x == w - 1:
        return "hide_d"
    return "hide"


def crystal(x, y, w, h):
    """결정 판: 왼쪽 가장자리와 윗줄은 밝게, 오른쪽은 짙게, 가운데 세로 결."""
    if y == 0:
        return "crys_hi"
    if x == 0:
        return "crys_hi" if y < h // 2 else "crys"
    if x == w - 1:
        return "crys_d"
    if y == h - 1:
        return "crys_m"
    return "crys"


def crystal_edge(x, y, w, h):
    return "crys_m" if y >= h - 1 else "crys"


CRYS = {"*": crystal, "up": solid("crys_hi"), "down": solid("crys_d")}


def head_front(x, y, w, h):
    """얼굴 (6x6). 아래 3줄 가운데는 주둥이가 가린다.
    1줄: 짙은 눈썹뼈 선. 2줄: 양쪽 가는 눈 틈 (빛나지 않는 짙은 보라)."""
    m = min(x, w - 1 - x)
    if y == 0:
        return "hide_hi"
    if y == 1:
        return "hide_dd"
    if y == 2:
        return ("eye", "eye_d", "hide")[m]
    return "hide_m" if m == 0 else "hide"


def snout_front(x, y, w, h):
    m = min(x, w - 1 - x)
    if y == 0:
        return "hide_m"
    if y == 1 and m == 1:
        return "hide_dd"           # 콧구멍 (가로 선)
    if y == h - 1:
        return "tooth" if m == 0 else "mouth"
    return "hide"


def snout_side(x, y, w, h):
    if y == h - 1:
        return "tooth" if x % 2 == 0 else "mouth"   # 윗니 줄
    if y == 0:
        return "hide_hi"
    if y == 1 and x < w - 1:
        return "vein"                                  # 주둥이를 따라 이어지는 보라 줄
    return "hide"


def jaw_side(x, y, w, h):
    if y == 0:
        return "tooth" if x % 2 == 1 else "mouth"
    return "belly"


def jaw_front(x, y, w, h):
    return "tooth" if y == 0 else "belly"


def claw(x, y, w, h):
    return "claw" if x % 2 == 0 else "claw_d"


def paw(x, y, w, h):
    return "hide_d" if y == h - 1 else "hide"


# ---------------------------------------------------------------- 모델
M.bone("root", (-4, 0, 0))                        # 쓰러질 때 회전축

M.bone("body", (0, 13, -1), parent="root")
M.cube("body", "chest", (-4, 9, -9), (8, 9, 9), {"*": hide_side(), "up": hide_top, "down": belly,
                                                 "north": hide_front})
M.cube("body", "waist", (-3, 10, 0), (6, 7, 7), {"*": hide_side(ribs=False), "up": hide_top, "down": belly})
M.cube("body", "haunch", (-3.5, 9.5, 5), (7, 7, 5), {"*": hide_side(lateral=False), "up": hide_top,
                                                    "down": belly})
M.cube("body", "neck", (-2.5, 13, -12), (5, 6, 4), {"*": hide_side(ribs=False), "up": hide_top, "down": belly})
# 어깨 결정 (양쪽에 하나씩, 뒤쪽으로 기울어진 두 단)
for sx in (-1, 1):
    x0 = -4.5 if sx < 0 else 3.5
    M.cube("body", f"shoulder_crys{'lr'[sx > 0]}", (x0, 15, -7), (1, 3, 2), CRYS)
    M.cube("body", f"shoulder_crys{'lr'[sx > 0]}2", (x0, 17, -6), (1, 2, 2), CRYS)

# 등 가시: 뒤로 누운 결정 판 여섯 장 (뼈마다 따로 움직인다)
SPINES = []
for i, (z, y, hgt) in enumerate(((-8, 18, 3), (-5.5, 18, 4), (-3, 18, 5), (-0.5, 17, 4), (2, 17, 4), (5, 16.5, 3))):
    n = f"spine{i}"
    SPINES.append(n)
    M.bone(n, (0, y, z + 1), rx(-28), parent="body")
    M.cube(n, n, (-0.5, y - 1, z), (1, hgt + 1, 2), CRYS)
    M.cube(n, n + "_tip", (-0.5, y + hgt, z + 1), (1, 1, 1), {"*": solid("crys_hi")})

# 머리
M.bone("hi_head", (0, 16, -11), parent="body")
M.cube("hi_head", "skull", (-3, 14, -17), (6, 6, 6), {"*": hide_side(lateral=False, ribs=False), "up": hide_top,
                                                     "north": head_front, "down": belly})
M.cube("hi_head", "snout", (-2, 14, -22), (4, 3, 5), {"*": snout_side, "north": snout_front, "up": solid("hide_m"),
                                                     "down": solid("mouth")})
M.bone("jaw", (0, 14, -16), parent="hi_head")
M.cube("jaw", "jaw", (-1.5, 12, -21), (3, 2, 5), {"*": jaw_side, "north": jaw_front, "up": solid("mouth"),
                                                 "down": solid("belly_d")})
# 결정 뿔: 정수리에서 뒤쪽 위로 계단처럼 뻗는다
for sx in (-1, 1):
    x0 = -2.5 if sx < 0 else 1.5
    s = "lr"[sx > 0]
    M.cube("hi_head", f"horn_{s}1", (x0, 20, -16), (1, 2, 3), CRYS)
    M.cube("hi_head", f"horn_{s}2", (x0, 21, -13), (1, 2, 3), CRYS)
    M.cube("hi_head", f"horn_{s}3", (x0, 22, -10), (1, 1, 3), CRYS)
# 볼 결정 (턱 옆으로 비스듬히)
M.cube("hi_head", "cheek_l", (-3.5, 15, -15), (1, 2, 3), CRYS)
M.cube("hi_head", "cheek_r", (2.5, 15, -15), (1, 2, 3), CRYS)

# 다리: 위다리 + 무릎 아래(따로 접힘) + 발 + 발톱 (왼쪽 = -X)
LEGS = []
for name, cx, cz, back in (("leg_fl", -2.5, -5, False), ("leg_fr", 2.5, -5, False),
                           ("leg_bl", -2.5, 7, True), ("leg_br", 2.5, 7, True)):
    LEGS.append(name)
    x0 = cx - 1
    if back:
        M.bone(name, (cx, 13, cz), parent="body")
        M.cube(name, name, (x0 - 0.5, 7, cz - 2.5), (3, 7, 5), {"*": leg, "up": hide_top})
        M.bone(name + "2", (cx, 8, cz + 1), parent=name)
        M.cube(name + "2", name + "2", (x0, 1, cz + 0.5), (2, 8, 2), {"*": leg})
        M.cube(name + "2", name + "_paw", (x0 - 0.5, 0, cz - 1), (3, 1, 3), {"*": paw})
        M.cube(name + "2", name + "_claw", (x0 - 0.5, 0, cz - 2), (3, 1, 1), {"*": claw})
    else:
        M.bone(name, (cx, 12, cz), parent="body")
        M.cube(name, name, (x0, 6, cz - 1.5), (2, 7, 3), {"*": leg})
        M.bone(name + "2", (cx, 6.5, cz), parent=name)
        M.cube(name + "2", name + "2", (x0, 1, cz - 1), (2, 6, 2), {"*": leg})
        M.cube(name + "2", name + "_paw", (x0 - 0.5, 0, cz - 2), (3, 1, 3), {"*": paw})
        M.cube(name + "2", name + "_claw", (x0 - 0.5, 0, cz - 3), (3, 1, 1), {"*": claw})

# 꼬리: 세 마디 채찍 + 끝에 결정 칼날
M.bone("tail1", (0, 15, 9), rx(25), parent="body")
M.cube("tail1", "tail1", (-1, 14, 9), (2, 2, 7), {"*": hide_side(lateral=False, ribs=False), "up": hide_top})
M.bone("tail2", (0, 15, 16), rx(-15), parent="tail1")
M.cube("tail2", "tail2", (-1, 14, 16), (2, 2, 6), {"*": hide_side(lateral=False, ribs=False), "up": hide_top})
M.bone("tail3", (0, 15, 22), rx(-20), parent="tail2")
M.cube("tail3", "tail3", (-0.5, 14.5, 22), (1, 1, 5), {"*": solid("hide_d"), "up": solid("hide_m")})
M.cube("tail3", "blade1", (-0.5, 13.5, 26), (1, 3, 3), CRYS)
M.cube("tail3", "blade2", (-0.5, 14, 29), (1, 2, 2), CRYS)
M.cube("tail3", "blade3", (-0.5, 14.5, 31), (1, 1, 2), {"*": solid("crys_hi")})

# 히트박스: 몸통(다리 포함) + 머리
M.hitbox("b_body", "body", (-7, 0, -8), (14, 18, 14))
M.hitbox("b_head", "hi_head", (-4, 11, -22), (8, 10, 8))


# ---------------------------------------------------------------- 애니메이션
TAIL = ("tail1", "tail2", "tail3")
KNEE = {n: n + "2" for n in LEGS}


def gait(L, amp, knee, bob, extra, bound=False):
    if bound:
        ph = {"leg_fl": 0, "leg_fr": 0.08, "leg_bl": 0.5, "leg_br": 0.58}
    else:
        ph = {"leg_fl": 0, "leg_fr": 0.5, "leg_bl": 0.5, "leg_br": 0}
    tr = {}
    for n, s in ph.items():
        back = n.startswith("leg_b")
        tr[(n, "rotation")] = wave(L, lambda p, s=s: rx(amp * S(p, s)), 12)
        # 무릎: 다리를 앞으로 내밀 때 접었다가 땅을 밀 때 편다 (앞다리는 뒤로, 뒷다리는 앞으로 접힘)
        k = -knee if not back else knee
        tr[(KNEE[n], "rotation")] = wave(L, lambda p, s=s, k=k: rx(k * max(0.0, S(p, s + 0.25))), 12)
    tr[("body", "position")] = wave(L, lambda p: py(bob * S(p, 0.25, 1 if bound else 2)), 12)
    tr.update(extra)
    return tr


def tail_sway(L, amp, k=1, lift=0):
    return {(t, "rotation"): wave(L, lambda p, i=i: (lift if i == 0 else 0, amp * (1 + 0.5 * i) * S(p, 0.18 * i, k), 0))
            for i, t in enumerate(TAIL)}


def spines_flare(T, vals):
    """vals: 시간마다 가시를 세우는 각도 (+ 는 앞으로 세움)."""
    return {(n, "rotation"): keys(T, [rx(v * (0.7 + 0.1 * i)) for v in vals]) for i, n in enumerate(SPINES)}


# idle: 숨쉬기, 꼬리를 천천히 휘두르고 고개를 갸웃, 가시가 숨결 따라 살짝 들썩
L = 3.2
M.anim("idle", L, "loop", {
    ("body", "position"): wave(L, lambda p: py(0.25 * S(p))),
    **tail_sway(L, 10),
    **{(n, "rotation"): wave(L, lambda p, i=i: rx(4 * S(p, 0.1 * i))) for i, n in enumerate(SPINES)},
    ("hi_head", "rotation"): keys([0, 1.0, 1.3, 2.0, 2.3, 3.2], [Z, Z, (-5, 18, 0), (-5, 18, 0), Z, Z]),
    ("jaw", "rotation"): keys([0, 2.4, 2.6, 2.9, 3.2], [Z, Z, rx(-12), Z, Z]),
}, "catmullrom")

# walk: 고개를 낮추고 성큼성큼
L = 0.9
M.anim("walk", L, "loop", gait(L, 28, 30, 0.35, {
    **tail_sway(L, 12),
    ("hi_head", "rotation"): wave(L, lambda p: rx(6 + 3 * S(p, 0.1, 2)), 12),
    ("body", "rotation"): wave(L, lambda p: ry(2.5 * S(p)), 12),
}), "catmullrom")

# run: 등을 접었다 폈다 하며 낮게 질주, 가시는 뒤로 눕힌다
L = 0.45
M.anim("run", L, "loop", gait(L, 50, 40, 1.4, {
    ("body", "rotation"): wave(L, lambda p: rx(7 * S(p, 0.25)), 12),
    ("hi_head", "rotation"): wave(L, lambda p: rx(8 - 6 * S(p, 0.25)), 12),
    **{(n, "rotation"): wave(L, lambda p: rx(-12), 2) for n in SPINES},
    ("tail1", "rotation"): wave(L, lambda p: rx(-20 + 8 * S(p, 0.4)), 12),
    ("tail2", "rotation"): wave(L, lambda p: rx(10 * S(p, 0.55)), 12),
    ("tail3", "rotation"): wave(L, lambda p: rx(12 * S(p, 0.7)), 12),
}, bound=True), "catmullrom")

# attack: 몸을 쭉 내밀어 0.3초에 덥석 물기
T = [0, 0.15, 0.3, 0.45, 0.7]
M.anim("attack", 0.7, "once", {
    ("body", "position"): keys(T, [Z, (0, -1, 1), (0, 0, -3), (0, 0, -1), Z]),
    ("body", "rotation"): keys(T, [Z, rx(6), rx(-6), rx(-2), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-15), rx(12), rx(4), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-45), Z, rx(-10), Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(20), rx(-25), rx(-10), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(20), rx(-25), rx(-10), Z]),
    **spines_flare(T, [0, 20, 10, 5, 0]),
})

# phase: 웅크렸다가 0.5초에 땅속(공허)으로 스르르 가라앉고, 1.0초부터 다시 솟아오름
# (스킬이 0.5초 = 10틱에 순간이동)
T = [0, 0.3, 0.5, 0.9, 1.25, 1.5]
M.anim("phase", 1.5, "once", {
    ("body", "position"): keys(T, [Z, py(-3), py(-20), py(-20), py(-2), Z]),
    ("body", "rotation"): keys(T, [Z, rx(-8), rx(10), rx(-15), rx(-6), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(15), rx(25), rx(-25), rx(-10), Z]),
    **spines_flare(T, [0, 35, 40, 40, 20, 0]),
    **{(n, "rotation"): keys(T, [Z, rx(a), rx(a), rx(a), Z, Z])
       for n, a in (("leg_fl", 35), ("leg_fr", 35), ("leg_bl", -35), ("leg_br", -35))},
    **{(n + "2", "rotation"): keys(T, [Z, rx(a), rx(a), rx(a), Z, Z])
       for n, a in (("leg_fl", -50), ("leg_fr", -50), ("leg_bl", 55), ("leg_br", 55))},
    ("tail1", "rotation"): keys(T, [Z, (-10, 30, 0), (-10, 30, 0), (-10, -20, 0), Z, Z]),
})

# rend: 연달아 두 번 물고 흔들어 찢기 (0.25초, 0.6초에 물기)
T = [0, 0.12, 0.25, 0.4, 0.5, 0.6, 0.75, 1.0]
M.anim("rend", 1.0, "once", {
    ("body", "position"): keys(T, [Z, (0, -1, 1), (0, 0, -2), (0, 0, -1), (0, -1, 0), (0, 0, -3), (0, 0, -1), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(-15), (10, 15, 10), (6, -15, -10), rx(-20), (12, -15, -10),
                                      (6, 15, 10), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-40), Z, Z, rx(-45), Z, Z, Z]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(15), rx(-20), Z, rx(15), rx(-20), Z, Z]),
    **spines_flare(T, [0, 15, 25, 15, 20, 30, 15, 0]),
    ("tail1", "rotation"): keys(T, [Z, ry(15), ry(-15), ry(15), ry(-15), ry(15), ry(-10), Z]),
})

# howl: 엉덩이를 내리고 앉아 고개를 쳐들어 울부짖음 (0.6초부터), 가시를 활짝 세운다
T = [0, 0.4, 0.6, 1.2, 1.6]
M.anim("howl", 1.6, "once", {
    ("body", "rotation"): keys(T, [Z, rx(20), rx(22), rx(22), Z]),
    ("body", "position"): keys(T, [Z, py(-1.5), py(-1.5), py(-1.5), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(25), rx(38), rx(38), Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-10), rx(-50), rx(-45), Z]),
    **spines_flare(T, [0, 30, 45, 45, 0]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(-20), rx(-22), rx(-22), Z]),
    ("leg_fr", "rotation"): keys(T, [Z, rx(-20), rx(-22), rx(-22), Z]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(45), rx(50), rx(50), Z]),
    ("leg_br", "rotation"): keys(T, [Z, rx(45), rx(50), rx(50), Z]),
    ("leg_bl2", "rotation"): keys(T, [Z, rx(-70), rx(-75), rx(-75), Z]),
    ("leg_br2", "rotation"): keys(T, [Z, rx(-70), rx(-75), rx(-75), Z]),
    ("tail1", "rotation"): keys(T, [Z, rx(-30), rx(-35), rx(-35), Z]),
})

# hurt: 움찔하며 가시가 곤두섬
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("body", "rotation"): keys(T, [Z, rz(-8), rz(3), Z]),
    ("hi_head", "rotation"): keys(T, [Z, rx(12), Z, Z]),
    ("jaw", "rotation"): keys(T, [Z, rx(-30), Z, Z]),
    **spines_flare(T, [0, 30, 10, 0]),
})

# appear: 땅속(공허)에서 머리부터 솟아올라 몸을 털고 가시를 세움
T = [0, 0.6, 1.0, 1.3, 1.5, 1.8]
M.anim("appear", 1.8, "once", {
    ("body", "position"): keys(T, [py(-20), py(-6), Z, Z, Z, Z]),
    ("body", "rotation"): keys(T, [rx(-30), rx(-20), Z, rz(6), rz(-6), Z]),
    ("hi_head", "rotation"): keys(T, [rx(-30), rx(-20), rx(-5), rz(-8), rz(8), Z]),
    **spines_flare(T, [-10, -10, 35, 35, 20, 0]),
    ("tail1", "rotation"): keys(T, [Z, Z, ry(20), ry(-20), ry(15), Z]),
})

# death: 옆으로 쓰러지며 가시가 늘어짐 (마지막 자세 유지)
T = [0, 0.3, 0.9, 1.1, 1.3, 1.6]
M.anim("death", 1.6, "hold", {
    ("root", "rotation"): keys(T, [Z, rz(-5), rz(90), rz(84), rz(88), rz(88)]),
    ("hi_head", "rotation"): keys(T, [Z, rx(10), rx(-5), rx(-12), rx(-14), rx(-14)]),
    ("jaw", "rotation"): keys(T, [Z, rx(-20), rx(-25), rx(-25), rx(-25), rx(-25)]),
    ("leg_fl", "rotation"): keys(T, [Z, rx(8), rx(-10), rx(-20), rx(-20), rx(-20)]),
    ("leg_bl", "rotation"): keys(T, [Z, rx(-6), rx(10), rx(15), rx(15), rx(15)]),
    **spines_flare(T, [0, 10, -15, -20, -20, -20]),
    ("tail1", "rotation"): keys(T, [Z, ry(10), ry(-10), ry(-5), ry(-5), ry(-5)]),
})

M.save(OUT, visible_box=(1.5, 2, 1))
