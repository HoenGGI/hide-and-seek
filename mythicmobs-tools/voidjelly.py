"""공허 해파리 모델 생성: python3 mythicmobs-tools/voidjelly.py
결과: mythicmobs-voidjelly/voidjelly.bbmodel, voidjelly.png
엔드 섬 사이 허공을 떠다니는 커다란 해파리. 갓 폭 1.3블록, 촉수까지 길이 약 3블록.

- 갓: 네 층으로 쌓은 둥근 지붕. 위에서 보면 가운데에서 바깥으로 뻗는 여덟 줄의 결(선)과
  테두리 고리, 옆면에는 세로 결. 꼭대기에 작은 결정 세 개.
- 갓 아래: 짙은 보라색 속살(위장)과, 사방으로 늘어진 갓 자락 네 장 (끝은 물결 모양으로 파임).
  자락이 오므렸다 벌어지며 헤엄친다.
- 입 팔 네 개 (세 마디, 주름 결), 가는 촉수 여덟 개 (세 마디).
- 눈은 없다.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bbmodel_lib import Model, Z, S, keys, wave, rx, ry, rz, py  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mythicmobs-voidjelly")

M = Model("voidjelly", (128, 128), {
    "bell_hi": (232, 202, 246),
    "bell":    (198, 158, 228),
    "bell_m":  (176, 132, 212),
    "bell_d":  (142, 100, 184),
    "rib":     (120, 76, 168),
    "gut":     (86, 44, 116),
    "gut_d":   (56, 26, 80),
    "gut_l":   (126, 74, 160),
    "frill_hi": (238, 214, 248),
    "frill":   (210, 172, 236),
    "frill_d": (164, 118, 206),
    "ten":     (182, 136, 218),
    "ten_d":   (138, 94, 186),
    "crys_hi": (246, 236, 252),
    "crys":    (206, 176, 236),
    "crys_d":  (140, 100, 190),
}, seed=419)

CLEAR = (0, 0, 0, 0)


# ---------------------------------------------------------------- 칠하기 규칙
def solid(c):
    return lambda *a: c


def bell_side(x, y, w, h):
    """갓 옆면: 윗줄 밝게, 3칸마다 세로 결."""
    if y == 0:
        return "bell_hi"
    if y == h - 1:
        return "bell_d"
    if x % 3 == 1:
        return "bell_m"
    return "bell"


def bell_top(x, y, w, h):
    """갓 윗면: 가운데에서 뻗는 여덟 줄의 결 + 바깥 테두리 고리."""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    dx, dy = x - cx, y - cy
    r = math.hypot(dx, dy)
    if min(x, y, w - 1 - x, h - 1 - y) == 0:
        return "bell_m"
    if r > 1.2:
        th = math.atan2(dy, dx)
        k = round(th / (math.pi / 4))
        if r * abs(math.sin(th - k * math.pi / 4)) < 0.55:
            return "rib"
    return "bell_hi" if r < 2 else "bell"


def gut_down(x, y, w, h):
    """속살 아랫면: 가운데 짙은 입, 네 갈래로 뻗는 선."""
    cx, cy = (w - 1) / 2, (h - 1) / 2
    if abs(x - cx) < 1.1 and abs(y - cy) < 1.1:
        return "gut_d"
    if abs(x - y) < 0.6 or abs(x - (w - 1 - y)) < 0.6:
        return "gut_l"
    return "gut"


def gut_side(x, y, w, h):
    return "gut_l" if y == 0 else ("gut_d" if x % 4 == 0 else "gut")


def skirt(x, y, w, h):
    """갓 자락: 세로 주름 선, 아래 끝은 물결 모양으로 파임 (투명)."""
    if y == h - 1 and x % 3 != 1:
        return CLEAR
    if y == 0:
        return "frill_hi"
    if x % 3 == 0:
        return "frill_d"
    return "frill"


def frill(x, y, w, h):
    """입 팔: 가로로 물결치는 주름 선."""
    if y % 3 == 0:
        return "frill_d"
    return "frill_hi" if x == 0 else "frill"


def ten(x, y, w, h):
    return "ten_d" if y % 4 == 3 else "ten"


def crystal(x, y, w, h):
    if y == 0:
        return "crys_hi"
    if x == 0:
        return "crys_hi"
    if x == w - 1:
        return "crys_d"
    return "crys"


BELL = {"*": bell_side, "up": bell_top, "down": solid("bell_d")}
CRYS = {"*": crystal, "up": solid("crys_hi"), "down": solid("crys_d")}

# ---------------------------------------------------------------- 모델
M.bone("root", (0, 0, 0))
M.bone("bell", (0, 9, 0), parent="root")
M.cube("bell", "rim", (-10, 8, -10), (20, 3, 20), BELL)
M.cube("bell", "mid", (-9, 11, -9), (18, 5, 18), BELL)
M.cube("bell", "upper", (-7, 16, -7), (14, 4, 14), BELL)
M.cube("bell", "cap", (-4, 20, -4), (8, 2, 8), BELL)
M.cube("bell", "gut", (-6, 5, -6), (12, 3, 12), {"*": gut_side, "down": gut_down, "up": solid("gut")})
# 꼭대기 결정 세 개
M.cube("bell", "crys1", (-1, 22, -1), (2, 4, 2), CRYS)
M.cube("bell", "crys2", (1, 22, 0), (1, 3, 1), CRYS)
M.cube("bell", "crys3", (-2, 22, -2), (1, 2, 1), CRYS)

# 갓 자락 네 장 (갓 테두리에 매달려 안팎으로 펄럭임)
SKIRT = {}
for n, piv, frm, size, axis, sign in (
        ("skirt_n", (0, 8, -10), (-9, 2, -10.5), (18, 6, 1), "x", 1),
        ("skirt_s", (0, 8, 10), (-9, 2, 9.5), (18, 6, 1), "x", -1),
        ("skirt_w", (-10, 8, 0), (-10.5, 2, -9), (1, 6, 18), "z", -1),
        ("skirt_e", (10, 8, 0), (9.5, 2, -9), (1, 6, 18), "z", 1)):
    M.bone(n, piv, parent="bell")
    M.cube(n, n, frm, size, {"*": skirt, "up": solid("frill_hi"), "down": solid("frill_d")})
    SKIRT[n] = (axis, sign)

# 입 팔 네 개 (세 마디, 굵고 주름짐)
ARMS = []
for i, (ax, az) in enumerate(((-2.5, -2.5), (2.5, -2.5), (-2.5, 2.5), (2.5, 2.5))):
    chain = []
    for j, (top, ln, wd) in enumerate(((5, 9, 3), (-4, 8, 2), (-12, 8, 2))):
        n = f"arm{i}_{j}"
        M.bone(n, (ax, top, az), parent=chain[-1] if chain else "bell")
        M.cube(n, n, (ax - wd / 2, top - ln, az - wd / 2), (wd, ln, wd), {"*": frill, "up": solid("frill"),
                                                                       "down": solid("frill_d")})
        chain.append(n)
    ARMS.append(((ax, az), chain))

# 가는 촉수 여덟 개 (갓 테두리 안쪽에서, 세 마디)
TENS = []
for i in range(8):
    a = i * math.pi / 4 + math.pi / 8
    tx, tz = round(8 * math.cos(a) * 2) / 2, round(8 * math.sin(a) * 2) / 2
    chain = []
    for j, (top, ln) in enumerate(((8, 8), (0, 8), (-8, 9))):
        n = f"ten{i}_{j}"
        M.bone(n, (tx, top, tz), parent=chain[-1] if chain else "bell")
        M.cube(n, n, (tx - 0.5, top - ln, tz - 0.5), (1, ln, 1), {"*": ten})
        chain.append(n)
    TENS.append(((tx, tz), chain))

# 히트박스: 갓 + 촉수 위쪽
M.hitbox("b_bell", "bell", (-10, 4, -10), (20, 19, 20))
M.hitbox("b_tent", "root", (-7, -12, -7), (14, 16, 14))


# ---------------------------------------------------------------- 애니메이션
def out_rot(pos, a):
    """늘어진 부분의 아래 끝을 (x, z) 바깥쪽으로 a 도 벌리는 회전."""
    x, z = pos
    r = math.hypot(x, z) or 1
    return (-z / r * a, 0, x / r * a)


def skirt_keys(T, vals):
    out = {}
    for n, (axis, sign) in SKIRT.items():
        out[(n, "rotation")] = keys(T, [rx(sign * v) if axis == "x" else rz(sign * v) for v in vals])
    return out


def skirt_wave(L, base, amp, k=1):
    out = {}
    for n, (axis, sign) in SKIRT.items():
        f = (lambda p, sign=sign: rx(sign * (base + amp * S(p, 0, k)))) if axis == "x" else \
            (lambda p, sign=sign: rz(sign * (base + amp * S(p, 0, k))))
        out[(n, "rotation")] = wave(L, f, 12)
    return out


def limbs_wave(L, spread, amp, trail=0.0, k=1):
    """촉수와 입 팔: 바깥으로 spread 만큼 벌리고, 마디마다 늦게 흔들림. trail: 뒤로 끌리는 각도."""
    out = {}
    for group, mul in ((TENS, 1.0), (ARMS, 0.6)):
        for idx, (pos, chain) in enumerate(group):
            for j, n in enumerate(chain):
                sh = 0.12 * j + 0.05 * idx
                base = spread * mul if j == 0 else 0
                out[(n, "rotation")] = wave(L, lambda p, pos=pos, sh=sh, base=base, j=j: tuple(
                    a + b for a, b in zip(out_rot(pos, base + amp * mul * S(p, sh, k)),
                                          rx(-trail * (1 if j == 0 else 0.5))))
                                            , 12)
    return out


def limbs_keys(T, spread_vals, trail_vals=None, arms_mul=0.7):
    out = {}
    trail_vals = trail_vals or [0] * len(T)
    for group, mul in ((TENS, 1.0), (ARMS, arms_mul)):
        for pos, chain in group:
            for j, n in enumerate(chain):
                f = 1.0 if j == 0 else 0.35
                out[(n, "rotation")] = keys(T, [tuple(a + b for a, b in zip(out_rot(pos, s * mul * f),
                                                                             rx(t * f)))
                                                for s, t in zip(spread_vals, trail_vals)])
    return out


# idle: 천천히 오므렸다 벌리며 둥실, 촉수가 물결치듯 하늘거림
L = 3.0
M.anim("idle", L, "loop", {
    ("root", "position"): wave(L, lambda p: py(1.2 * S(p, 0.3)), 12),
    ("bell", "position"): wave(L, lambda p: py(0.5 * S(p)), 12),
    **skirt_wave(L, 10, 12),
    **limbs_wave(L, 4, 6),
}, "catmullrom")

# walk: 힘차게 오므렸다 펴며 앞으로 헤엄, 촉수는 뒤로 끌림
L = 1.6
M.anim("walk", L, "loop", {
    ("root", "position"): wave(L, lambda p: py(2 * S(p, 0.3)), 12),
    ("bell", "rotation"): wave(L, lambda p: rx(-12 + 3 * S(p)), 12),
    **skirt_wave(L, 8, 20),
    **limbs_wave(L, 3, 8, trail=-22),
}, "catmullrom")

# attack: 촉수를 앞으로 확 내뻗어 0.3초에 쏘기
T = [0, 0.15, 0.3, 0.5, 0.8]
M.anim("attack", 0.8, "once", {
    ("bell", "rotation"): keys(T, [Z, rx(10), rx(-15), rx(-8), Z]),
    ("root", "position"): keys(T, [Z, (0, 1, 1), (0, -1, -2), (0, 0, -1), Z]),
    **skirt_keys(T, [10, 25, -5, 5, 10]),
    **limbs_keys(T, [0, 10, 4, 2, 0], [0, -20, 55, 30, 0]),
})

# zap: 갓을 높이 들고 촉수를 활짝 펼쳐 힘을 모았다가 0.6초에 공허 구슬을 쏨
T = [0, 0.4, 0.6, 0.8, 1.2]
M.anim("zap", 1.2, "once", {
    ("root", "position"): keys(T, [Z, py(3), py(1), py(0.5), Z]),
    ("bell", "rotation"): keys(T, [Z, rx(12), rx(-14), rx(-6), Z]),
    **skirt_keys(T, [10, 35, -10, 5, 10]),
    **limbs_keys(T, [0, 45, 10, 5, 0], [0, 0, 25, 10, 0]),
})

# pulse: 확 오므렸다가 0.4초에 한꺼번에 터지듯 펼치기 (밀쳐내기)
T = [0, 0.25, 0.4, 0.6, 1.0]
M.anim("pulse", 1.0, "once", {
    ("root", "position"): keys(T, [Z, py(-1.5), py(3), py(2), Z]),
    **skirt_keys(T, [10, -15, 55, 40, 10]),
    **limbs_keys(T, [0, -6, 70, 45, 0]),
})

# hurt: 움찔 오므림
T = [0, 0.1, 0.25, 0.4]
M.anim("hurt", 0.4, "once", {
    ("bell", "rotation"): keys(T, [Z, rz(-10), rz(4), Z]),
    **skirt_keys(T, [10, -10, 15, 10]),
    **limbs_keys(T, [0, -5, 8, 0]),
})

# appear: 위에서 천천히 내려오며 촉수를 풀어 늘어뜨림
T = [0, 1.0, 1.5, 2.0]
M.anim("appear", 2.0, "once", {
    ("root", "position"): keys(T, [py(24), py(4), py(-1), Z]),
    **skirt_keys(T, [-15, 30, 0, 10]),
    **limbs_keys(T, [80, 40, 10, 0]),
}, "catmullrom")

# death: 갓이 기울며 아래로 가라앉고 촉수가 축 늘어짐 (마지막 자세 유지)
T = [0, 0.4, 1.2, 1.6, 2.0]
M.anim("death", 2.0, "hold", {
    ("root", "position"): keys(T, [Z, py(1), py(-10), py(-12), py(-12)]),
    ("bell", "rotation"): keys(T, [Z, rz(-10), rz(45), rz(60), rz(60)]),
    **skirt_keys(T, [10, 30, -5, -10, -10]),
    **limbs_keys(T, [0, 20, 30, 25, 25]),
})

M.save(OUT, visible_box=(2, 3, 1))
