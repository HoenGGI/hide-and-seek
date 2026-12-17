"""몹 전리품 아이콘 (16x16, 바닐라 아이템 느낌). mob_loot.py 가 쓴다.

바닐라 아이템처럼 그린다.
  - 16x16. 모양 바깥 한 칸은 검정이 아니라 그 재료의 가장 어두운 색 (테두리)
  - 빛은 왼쪽 위에서: 테두리 안쪽 왼쪽·위 칸은 밝게, 오른쪽·아래 칸은 어둡게
  - 두 칸 이하로 가는 부분(뿔 끝, 깃대)은 테두리 없이 밝은 면/어두운 면 두 색으로 (막대기처럼)
  - 무늬는 점 대신 짧은 선과 판으로
"""

import math

from PIL import Image

N = 16
SHADES = ("o", "d", "m", "b", "l", "h")


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ramp(base):
    """한 재료 색에서 뽑은 6단계 (몹 갑옷 아이콘과 같은 규칙)."""
    r, g, b = base
    warm = (min(255, r + 40), min(255, g + 36), min(255, b + 24))
    cool = (max(0, r - 30), max(0, g - 22), max(0, b - 6))
    return {
        "o": mix(cool, (0, 0, 0), 0.62),
        "d": mix(cool, (0, 0, 0), 0.32),
        "m": mix(base, cool, 0.55),
        "b": base,
        "l": mix(base, warm, 0.6),
        "h": mix(warm, (255, 255, 255), 0.35),
    }


# ---------------------------------------------------------------- 그리기 바탕
class Icon:
    def __init__(self):
        self.reg = {}          # 칸 -> ramp (모양)
        self.mark = {}         # 칸 -> (ramp, 단계)  자동 명암보다 우선
        self.split = {}        # ramp id -> split(x, y): 참이면 그늘 면 (m)

    # 모양 -----------------------------------------------------------------
    def fill(self, pix, R, split=None):
        for p in pix:
            if 0 <= p[0] < N and 0 <= p[1] < N:
                self.reg[p] = R
        if split:
            self.split[id(R)] = split
        return set(pix)

    def recolor(self, pix, R):
        for p in pix:
            if p in self.reg:
                self.reg[p] = R

    def erase(self, pix):
        for p in pix:
            self.reg.pop(p, None)
            self.mark.pop(p, None)

    def template(self, rows, rmap):
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in rmap:
                    self.reg[(x, y)] = rmap[ch]

    # 무늬 -----------------------------------------------------------------
    def put(self, pix, R, shade, inside=True):
        for p in pix:
            if 0 <= p[0] < N and 0 <= p[1] < N and (not inside or p in self.reg):
                self.mark[p] = (R, shade)

    def line(self, pts, R, shade, inside=True):
        self.put(raster_line(pts), R, shade, inside)

    def interior(self):
        """테두리가 아닌 안쪽 칸 (무늬를 넣을 자리)."""
        f = set(self.reg)
        return {p for p in f if all((p[0] + dx, p[1] + dy) in f for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}

    # 칠하기 ---------------------------------------------------------------
    def render(self):
        f = set(self.reg)
        inner = self.interior()
        img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        px = img.load()
        for (x, y), R in self.reg.items():
            if (x, y) in inner:
                up, lf = (x, y - 1) in inner, (x - 1, y) in inner
                dn, rt = (x, y + 1) in inner, (x + 1, y) in inner
                if not up and not lf:
                    s = "h"
                elif not up or not lf:
                    s = "l"
                elif not dn or not rt:
                    s = "d"
                else:
                    sp = self.split.get(id(R))
                    s = "m" if sp and sp(x, y) else "b"
            else:
                thick = any((x + dx, y + dy) in inner for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                if thick:
                    s = "o"
                else:                                 # 가는 부분: 테두리 없이 두 색
                    ul = ((x, y - 1) not in f) + ((x - 1, y) not in f)
                    dr = ((x, y + 1) not in f) + ((x + 1, y) not in f)
                    s = "l" if ul > dr else ("d" if dr > ul else "m")
            px[x, y] = R[s] + (255,)
        for (x, y), (R, s) in self.mark.items():
            px[x, y] = R[s] + (255,)
        return img


def raster_line(pts):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(math.ceil(n)) + 1):
            t = i / math.ceil(n)
            out.append((int(math.floor(x0 + (x1 - x0) * t + 0.5)), int(math.floor(y0 + (y1 - y0) * t + 0.5))))
    return out


def bez(p0, p1, p2, p3, n=120):
    out = []
    for i in range(n):
        t = i / (n - 1)
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1], t))
    return out


def half(*pts):
    """예전 32칸 좌표를 16칸으로."""
    return [(x / 2, y / 2) for x, y in pts]


def taper(cv, w0, w1, power=1.0):
    """곡선을 따라 굵기 w0 -> w1 (반지름, 칸). 칸 -> 그 칸에 가장 가까운 곡선 위치 t."""
    out = {}
    for x in range(N):
        for y in range(N):
            best = None
            for cx, cy, t in cv:
                w = w0 + (w1 - w0) * (t ** power)
                if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= w and (best is None or t < best):
                    best = t
            if best is not None:
                out[(x, y)] = best
    return out


def poly(points):
    """다각형 안 (칸 가운데 기준)."""
    out = set()
    n = len(points)
    for x in range(N):
        for y in range(N):
            px_, py_ = x + 0.5, y + 0.5
            inside = False
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if (y1 > py_) != (y2 > py_) and px_ < (x2 - x1) * (py_ - y1) / (y2 - y1) + x1:
                    inside = not inside
            if inside:
                out.add((x, y))
    return out


def disc(cx, cy, rx, ry=None):
    ry = ry or rx
    return {(x, y) for x in range(N) for y in range(N) if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1}


def T(*rows):
    assert len(rows) == N and all(len(r) == N for r in rows), rows
    return rows


# ---------------------------------------------------------------- 모양 틀
PELT = T(
    "................",
    ".xxx..xxxx..xxx.",
    ".xxxxxxxxxxxxxx.",
    "..xxxxxxxxxxxx..",
    "...xxxxxxxxxx...",
    "...xxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxx...",
    "...xxxxxxxxxx...",
    "...xxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    ".xxxxxxxxxxxxxx.",
    ".xxx.xxxxxx.xxx.",
    "......xxxx......",
    "................")

FUR = T(
    "................",
    "......xxxx......",
    ".xx.xxxxxxxx.xx.",
    ".xxxxxxxxxxxxxx.",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    ".xxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    ".x.xx.xxxxx.xx.x",
    "...x..x.xx..x...",
    "................",
    "................")

FUR_LONG = T(
    "................",
    "......xxxx......",
    ".xx.xxxxxxxx.xx.",
    ".xxxxxxxxxxxxxx.",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    ".xxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    ".x.xx.xxxxx.xx.x",
    ".x.x..x.xx..x..x",
    "...x..x.x...x...",
    "......x.........",
    "................")

SHIELD = T(
    "................",
    "...xxxxxxxxxx...",
    "..xxxxxxxxxxxx..",
    ".xxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "...xxxxxxxxxx...",
    "....xxxxxxxx....",
    ".....xxxxxx.....",
    ".......xx.......",
    "................")

HEART = T(
    "................",
    ".....aa...aa....",
    ".....aa..aa.....",
    "..xxxxaxxaxxx...",
    ".xxxxxxxxxxxxx..",
    ".xxxxxxxxxxxxx..",
    ".xxxxxxxxxxxxx..",
    ".xxxxxxxxxxxxx..",
    "..xxxxxxxxxxx...",
    "..xxxxxxxxxxx...",
    "...xxxxxxxxx....",
    "....xxxxxxx.....",
    ".....xxxxx......",
    "......xxx.......",
    ".......x........",
    "................")

VIAL = T(
    "................",
    "......cccc......",
    "......cccc......",
    ".......gg.......",
    ".......gg.......",
    ".....gggggg.....",
    "....gggggggg....",
    "...gggggggggg...",
    "...gxxxxxxxxg...",
    "...gxxxxxxxxg...",
    "...gxxxxxxxxg...",
    "...gxxxxxxxxg...",
    "....gxxxxxxg....",
    ".....gggggg.....",
    "................",
    "................")

FIN = T(
    "................",
    "...........xx...",
    "..........xxx...",
    ".........xxxx...",
    "........xxxxx...",
    ".......xxxxxx...",
    "......xxxxxxx...",
    ".....xxxxxxxx...",
    "....xxxxxxxxxx..",
    "...xxxxxxxxxxx..",
    "..xxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    ".aaaaaaaaaaaaaa.",
    "................",
    "................",
    "................")

TOOTH = T(
    "................",
    ".......x........",
    ".......xx.......",
    "......xxx.......",
    "......xxxx......",
    ".....xxxxx......",
    ".....xxxxxx.....",
    "....xxxxxxx.....",
    "....xxxxxxxx....",
    "...xxxxxxxxx....",
    "...xxxxxxxxxx...",
    "..xxxxxxxxxxx...",
    "..aaaaaaaaaaaa..",
    "...aaaaaaaaaa...",
    "................",
    "................")

OSTEO = T(
    "................",
    ".......xx.......",
    ".....xxxxxx.....",
    "...xxxxxxxxxx...",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    ".xxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxx.",
    "..xxxxxxxxxxxx..",
    "..xxxxxxxxxxxx..",
    "...xxxxxxxxxx...",
    ".....xxxxxx.....",
    ".......xx.......",
    "................")


# ---------------------------------------------------------------- 그림 종류
def hide(base, marks=None, accent=None):
    ic, R = Icon(), ramp(base)
    A = ramp(accent) if accent else R
    ic.template(PELT, {"x": R})
    if marks == "stripes":                      # 등줄기 양옆 두 줄
        ic.put([(6, y) for y in range(3, 12)] + [(9, y) for y in range(3, 12)], A, "b")
        ic.put([(6, 2), (9, 2)], A, "l")
    elif marks == "slick":                      # 젖은 광택 줄
        ic.put([(4, 4), (4, 5), (5, 6), (5, 7)], R, "h")
        ic.put([(11, 9), (11, 10)], R, "l")
    elif marks == "legs":                       # 다리 자락만 옅은 색 + 가운데 결
        ic.recolor({(x, y) for x in range(16) for y in (1, 2, 12, 13) if x < 4 or x > 11}, A)
        ic.put([(7, y) for y in range(3, 12)], R, "m")
    elif marks == "wrinkle":                    # 굽은 주름 줄
        for y0 in (4, 7, 10):
            ic.put([(x, y0 + (1 if x % 4 in (1, 2) else 0)) for x in range(4, 12)], R, "m")
    elif marks == "orca":                       # 흰 무늬
        ic.recolor({(x, y) for x in range(8, 14) for y in range(8, 12)} | {(9, 3), (10, 3), (11, 3), (10, 4), (11, 4)}, A)
    elif marks == "rosette":                    # 눈표범: 짧은 꺾인 선
        for x, y in ((4, 3), (9, 4), (5, 7), (9, 9), (4, 11)):
            ic.put([(x, y), (x + 1, y + 1), (x + 2, y)], A, "d")
    return ic


def fur(base, tip, style=None):
    ic, R, TP = Icon(), ramp(base), ramp(tip)
    ic.template(FUR_LONG if style == "long" else FUR, {"x": R})
    if style == "hump":                          # 앞쪽(위) 덥수룩한 짙은 털
        ic.recolor({(x, y) for x in range(16) for y in range(0, 6)}, TP)
    for x0 in (4, 8, 11):                        # 아래로 흐르는 긴 털결 (물결 선)
        for y in range(3, 11):
            x = x0 + (1 if (y // 3) % 2 else 0)
            if style == "silver" and y < 6:
                ic.put([(x, y)], TP, "l")
            else:
                ic.put([(x, y)], R, "m")
    return ic


def strip_shed(base, accent):
    """뱀 허물: 비스듬한 긴 띠에 마름모 고리 (선)."""
    ic, R, A = Icon(), ramp(base), ramp(accent)
    cv = bez((2, 14), (1, 7), (13, 10), (14, 2))
    ic.fill(taper(cv, 2.7, 2.0), R, split=lambda x, y: x + y > 16)
    for k in (0.2, 0.42, 0.64, 0.86):
        cx, cy, _ = cv[int(k * (len(cv) - 1))]
        ic.line([(cx - 1, cy), (cx, cy - 1), (cx + 1, cy), (cx, cy + 1), (cx - 1, cy)], A, "m")
    return ic


def scales(base, accent, kind):
    ic, R, A = Icon(), ramp(base), ramp(accent)
    ic.template(SHIELD, {"x": R})
    inner = ic.interior()
    if kind == "shark":                          # 비스듬한 결 + 밝은 배
        ic.recolor({p for p in ic.reg if p[1] >= 10}, A)
        ic.put([p for p in inner if (p[0] - p[1]) % 4 == 0 and p[1] < 10], R, "m")
    elif kind == "grid":                         # 악어: 네모 비늘 격자
        ic.put([p for p in inner if p[0] % 4 == 3 or p[1] % 4 == 2], R, "d")
        ic.put([p for p in inner if p[1] % 4 == 3 and p[0] % 4 != 3], A, "l")
    elif kind == "ridge":                        # 티렉스: 가운데 돌기 줄 + 가로 띠
        ic.put([p for p in inner if p[1] % 3 == 0], R, "m")
        ic.put([(7, y) for y in range(2, 14)], A, "l")
        ic.put([(8, y) for y in range(2, 14)], A, "m")
    elif kind == "void":                         # 벽돌처럼 엇갈린 판 사이로 빛나는 이음매
        ic.put([p for p in inner if p[1] in (4, 8, 12)], A, "l")
        ic.put([p for p in inner if p[1] not in (4, 8, 12) and p[0] == (5 if (p[1] // 4) % 2 else 9)], A, "m")
    elif kind == "plate":                        # 퍼퍼: 네모 판 격자, 판마다 밝은 윗줄
        ic.put([p for p in inner if p[0] in (5, 10) or p[1] in (5, 10)], R, "m")
        ic.put([p for p in inner if p[1] in (2, 6, 11) and p[0] not in (5, 10)], A, "l")
    return ic


def feather(vane, tip, quill, bands=None):
    ic = Icon()
    V, TP, Q = ramp(vane), ramp(tip), ramp(quill)
    B = ramp(bands) if bands else None
    p0, p1 = (1.5, 14.5), (13.5, 1.5)
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    for x in range(N):
        for y in range(N):
            vx, vy = x + 0.5 - p0[0], y + 0.5 - p0[1]
            t = (vx * ux + vy * uy) / L
            d = abs(vx * uy - vy * ux)
            if 0.2 <= t <= 1.0:
                w = 3.4 * math.sin(math.pi * min(1.0, (t - 0.2) / 0.84)) ** 0.6 + 0.4
                if d <= w:
                    R = TP if t > 0.78 else (B if B and (0.42 < t < 0.5 or 0.6 < t < 0.68) else V)
                    ic.fill([(x, y)], R)
    # 깃 사이 틈 (한 칸 파임)
    ic.erase([(10, 7), (5, 9)])
    ic.split[id(V)] = lambda x, y: x + y > 15
    # 깃대
    ic.put([(x, 15 - x) for x in range(1, 13)], Q, "l", inside=False)
    ic.put([(1, 14)], Q, "m", inside=False)
    return ic


def horn(cv, w0, w1, col, root, rings=0, ring_col=None, power=1.0, tipcol=None):
    """뿔, 이빨, 발톱, 엄니. cv 는 16칸 곡선."""
    ic = Icon()
    R, RT = ramp(col), ramp(root)
    tp = taper(cv, w0, w1, power)
    ic.fill(tp, R, split=lambda x, y: x + y > 16)
    ic.recolor({p for p, t in tp.items() if t < 0.1}, RT)
    if tipcol:
        ic.recolor({p for p, t in tp.items() if t > 0.78}, ramp(tipcol))
    if rings:
        RC = ramp(ring_col) if ring_col else R
        for i in range(1, rings + 1):
            k = int(i / (rings + 1) * 0.75 * (len(cv) - 1))
            cx, cy, _ = cv[k]
            nx, ny = cv[min(k + 3, len(cv) - 1)][0] - cx, cv[min(k + 3, len(cv) - 1)][1] - cy
            ln = math.hypot(nx, ny) or 1
            px_, py_ = -ny / ln * 3, nx / ln * 3
            ic.line([(cx - px_, cy - py_), (cx + px_, cy + py_)], RC, "m" if ring_col is None else "d")
    return ic


def hc(*pts32):
    return bez(*half(*pts32))


def antler(palm=False):
    ic = Icon()
    R, RT = ramp((196, 168, 124)), ramp((120, 92, 62))
    if palm:
        ic.fill(taper(bez((3, 14.5), (3.5, 11), (5, 9), (7, 7.5)), 1.3, 1.0), R)
        ic.fill(poly(half((12, 18), (12, 13), (10, 8), (14, 10), (15, 5), (18, 9), (20, 3), (22, 8), (25, 3),
                          (26, 9), (30, 7), (28, 12), (31, 14), (27, 16), (28, 20), (23, 20), (18, 21), (14, 21))), R,
                split=lambda x, y: x + y > 17)
        ic.line([(7, 10), (9, 7), (12, 5)], R, "m")
        ic.line([(7, 10), (13, 8)], R, "m")
        ic.recolor({(x, y) for x in range(0, 4) for y in range(13, 16)}, RT)
        return ic
    ic.fill(taper(bez((3.5, 15), (3, 10), (7, 5), (12.5, 1.5)), 1.7, 0.9), R, split=lambda x, y: x + y > 15)
    for a, b in (((5, 9), (1.5, 4.5)), ((7, 6), (5.5, 1.5)), ((9, 4), (14, 4.5)), ((6, 7.5), (11.5, 8.5))):
        ic.fill(taper(bez(a, (a[0] + (b[0] - a[0]) * 0.3, a[1]), (b[0], b[1] + 1.5), b, 40), 1.1, 0.6), R)
    ic.recolor({(x, y) for x in range(16) for y in range(13, 16)}, RT)
    return ic


def orb(base, ring, glow, inner=None):
    ic = Icon()
    R, RG, GL = ramp(base), ramp(ring), ramp(glow)
    ic.fill(disc(8, 8, 6.2), R, split=lambda x, y: (x - 8) ** 2 + (y - 8) ** 2 > 12 and x + y > 16)
    if inner == "flame":                         # 속에서 타오르는 불꽃
        fl = poly([(8, 3.5), (10, 6.5), (11, 9), (10, 11.5), (6, 11.5), (5, 9), (6, 6.5)])
        ic.put(fl, RG, "b")
        ic.put(poly([(8, 6.5), (9.3, 9), (8.6, 11.2), (7.4, 11.2), (6.7, 9)]), GL, "l")
    elif inner == "void":                        # 가운데 검은 구멍과 빛 고리
        ring_px = disc(8, 8, 4.2) - disc(8, 8, 3.0)
        ic.put(ring_px, RG, "l")
        ic.put(disc(8, 8, 3.0), R, "o")
        ic.put([(8, 2), (8, 3), (8, 13), (8, 12), (2, 8), (3, 8), (13, 8), (12, 8)], RG, "m")
    else:                                        # 진주: 둥근 광택 띠
        ic.put([p for p in disc(8, 8, 4.6) - disc(8, 8, 3.6) if p[0] + p[1] < 14], GL, "h")
        ic.put([p for p in disc(8.5, 8.5, 4.6) - disc(8.5, 8.5, 3.6) if p[0] + p[1] > 18], RG, "b")
    ic.put([(4, 5), (5, 4)], GL, "h")
    return ic


def heart(base, vessel, glow):
    ic, R, V, G = Icon(), ramp(base), ramp(vessel), ramp(glow)
    ic.template(HEART, {"x": R, "a": V})
    ic.split[id(R)] = lambda x, y: x > 7 and y > 6
    ic.line([(8, 5), (7, 8), (8, 11)], R, "d")
    ic.line([(4, 6), (6, 8)], R, "m")
    ic.put([(3, 5), (4, 4)], G, "l")
    return ic


def vial(liquid):
    ic = Icon()
    G, L, C = ramp((200, 224, 228)), ramp(liquid), ramp((150, 106, 64))
    ic.template(VIAL, {"g": G, "x": L, "c": C})
    ic.put([(4, 8), (4, 9), (4, 10)], G, "h")
    ic.put([(x, 8) for x in range(5, 12)], L, "l")
    return ic


def membrane(base, vein):
    ic, R, V = Icon(), ramp(base), ramp(vein)
    ic.fill(poly(half((3, 27), (9, 11), (20, 4), (30, 3), (27, 10), (29, 17), (22, 20), (25, 26), (14, 26))), R,
            split=lambda x, y: x + y > 17)
    ic.line([(2, 13), (14, 2)], V, "b")
    ic.line([(2, 13), (12, 7)], V, "m")
    ic.line([(2, 13), (10, 11)], V, "m")
    ic.put([(7, 4), (8, 4), (9, 3)], R, "h")
    return ic


def crystal(base, glow):
    ic = Icon()
    R, G2 = ramp(base), ramp(mix(base, glow, 0.35))
    main = poly([(8, 0.5), (12.5, 4.5), (11.5, 13), (8, 15.5), (4.5, 13), (3.5, 4.5)])
    ic.fill(poly([(2, 8.5), (5, 7), (5.5, 13), (2.5, 12.5)]) - main, G2)
    ic.fill(main, R, split=lambda x, y: x >= 8)
    ic.line([(8, 2), (8, 14)], R, "l")
    ic.line([(5, 5), (8, 7), (11, 5)], R, "m")
    ic.put([(6, 3), (7, 2)], ramp(glow), "h")
    return ic


def mane(gold, band):
    """갈기 한 다발: 위를 띠로 묶고 아래로 굵은 털 갈래가 물결치며 흘러내림."""
    ic, R, B = Icon(), ramp(gold), ramp(band)
    for i in range(4):
        x0 = 5 + i * 2.0
        ic.fill(taper(bez((x0, 4), (x0 - 2.5 + i * 0.6, 7.5), (x0 + 2 - i * 0.5, 11), (x0 - 1 + i * 0.4, 14.8), 60),
                      1.5, 0.7), R, split=lambda x, y: x > 8)
    ic.fill(poly([(4, 1), (12, 1), (13, 5), (3, 5)]), R)
    ic.fill(poly([(3.5, 3.6), (12.5, 3.6), (12.5, 5.8), (3.5, 5.8)]), B)
    for i in range(3):                            # 털 갈래 사이 짙은 선
        x0 = 6.3 + i * 2.0
        ic.line([(x0, 7), (x0 + 0.6, 10), (x0, 12.5)], R, "d")
    return ic


def whiskers():
    ic = Icon()
    W, K = ramp((232, 226, 210)), ramp((80, 70, 66))
    for i in range(4):
        a = 0.25 + i * 0.32
        pts = [(3.5 + 11 * math.cos(a) * j / 6, 12.5 - 11 * math.sin(a) * j / 6 + j * j * 0.05) for j in range(7)]
        ic.line(pts, W, "l", inside=False)
    ic.fill(disc(3, 12.5, 2.2), K)
    ic.put([(2, 12), (3, 12)], K, "l")
    return ic


def fin():
    ic = Icon()
    R, W = ramp((40, 42, 50)), ramp((226, 230, 236))
    ic.template(FIN, {"x": R, "a": W})
    ic.split[id(R)] = lambda x, y: x > 9
    ic.line([(4, 10), (10, 4)], R, "l")
    ic.line([(8, 11), (12, 4)], R, "m")
    return ic


def baleen():
    ic = Icon()
    R, G = ramp((70, 66, 60)), ramp((150, 140, 120))
    ic.fill({(x, y) for x in range(2, 14) for y in range(2, 5)}, G)
    for i, x in enumerate(range(2, 14, 3)):       # 판 네 장: 왼쪽 밝게, 오른쪽 어둡게, 끝은 술
        ln = 13 - abs(i - 1.5) * 1.5
        for y in range(5, int(ln)):
            ic.put([(x, y)], R, "l", inside=False)
            ic.put([(x + 1, y)], R, "m", inside=False)
        ic.put([(x, int(ln)), (x + 1, int(ln) + 1)], G, "l", inside=False)
    return ic


def halo():
    ic = Icon()
    R, GL = ramp((240, 198, 80)), ramp((255, 248, 200))
    ring = disc(8, 8, 7.2, 5.2) - disc(8, 8, 4.4, 2.6)
    ring = {p for p in ring if not (p[0] >= 12 and p[1] >= 9)}          # 깨진 끝
    ic.fill(ring, R)
    ic.put([p for p in ic.interior() if p[1] <= 7], GL, "l")
    ic.put([(11, 4), (10, 5)], R, "o")                                    # 갈라진 금
    return ic


def osteoderm():
    ic = Icon()
    R, K = ramp((184, 170, 128)), ramp((98, 104, 66))
    ic.template(OSTEO, {"x": R})
    ic.split[id(R)] = lambda x, y: x > 8
    ic.put([(7, y) for y in range(2, 14)], R, "h")
    ic.put([(8, y) for y in range(2, 14)], R, "m")
    for a, b in (((3, 5), (5, 7)), ((12, 5), (10, 7)), ((3, 10), (5, 11)), ((12, 10), (10, 11))):
        ic.line([a, b], K, "b")
    return ic


def shark_tooth():
    ic = Icon()
    R, RT = ramp((238, 236, 226)), ramp((150, 132, 112))
    ic.template(TOOTH, {"x": R, "a": RT})
    ic.split[id(R)] = lambda x, y: x >= 8
    ic.line([(6, 4), (5, 10)], R, "h")
    return ic


# ---------------------------------------------------------------- 재료마다
ART = {
    "hide_deer": lambda: hide((168, 112, 66), "stripes", (226, 206, 170)),
    "hide_sealion": lambda: hide((92, 70, 50), "slick"),
    "hide_moose": lambda: hide((76, 52, 36), "legs", (150, 120, 90)),
    "hide_elephant": lambda: hide((128, 126, 124), "wrinkle"),
    "hide_orca": lambda: hide((38, 40, 48), "orca", (230, 234, 240)),
    "hide_stalker": lambda: hide((46, 32, 64), "stripes", (140, 86, 196)),
    "fur_snowleopard": lambda: hide((214, 210, 200), "rosette", (70, 70, 76)),
    "fur_bison": lambda: fur((140, 98, 60), (64, 44, 30), "hump"),
    "fur_grizzly": lambda: fur((98, 72, 50), (200, 190, 168), "silver"),
    "fur_mammoth": lambda: fur((134, 76, 42), (176, 112, 66), "long"),
    "snake_shed": lambda: strip_shed((204, 186, 140), (132, 104, 66)),
    "shark_skin": lambda: scales((110, 128, 146), (190, 204, 216), "shark"),
    "croc_scale": lambda: scales((82, 110, 58), (140, 162, 96), "grid"),
    "trex_scale": lambda: scales((66, 88, 52), (150, 120, 70), "ridge"),
    "leviathan_scale": lambda: scales((52, 30, 72), (210, 120, 255), "void"),
    "volcano_shell": lambda: scales((64, 62, 68), (255, 130, 30), "void"),
    "purpur_plate": lambda: scales((172, 124, 172), (214, 178, 214), "plate"),
    "feather_troodon": lambda: feather((150, 108, 70), (90, 60, 40), (220, 204, 170), bands=(96, 66, 42)),
    "feather_eagle": lambda: feather((96, 66, 44), (236, 232, 220), (210, 196, 160)),
    "feather_seraph": lambda: feather((240, 240, 236), (244, 200, 90), (250, 226, 140)),
    "antler": lambda: antler(),
    "palm_antler": lambda: antler(palm=True),
    "venom_fang": lambda: horn(hc((10, 28), (8, 18), (14, 9), (23, 3)), 3.0, 0.5, (236, 232, 214), (160, 140, 110),
                               tipcol=(120, 210, 80), power=1.4),
    "fang_white": lambda: horn(hc((9, 29), (8, 18), (13, 9), (22, 2)), 3.2, 0.5, (240, 236, 222), (176, 150, 120),
                               power=1.4),
    "fang_phase": lambda: horn(hc((9, 29), (8, 18), (13, 9), (22, 2)), 3.2, 0.5, (232, 226, 210), (110, 70, 150),
                               power=1.4, tipcol=(190, 150, 236)),
    "sickle_claw": lambda: horn(hc((8, 29), (5, 17), (12, 5), (28, 4)), 2.9, 0.5, (70, 60, 52), (150, 120, 90),
                                power=1.2),
    "talon": lambda: horn(hc((5, 27), (8, 11), (21, 3), (28, 15)), 2.8, 0.5, (46, 44, 42), (230, 196, 60),
                          power=1.3),
    "bear_claw": lambda: horn(hc((6, 29), (9, 18), (16, 10), (27, 4)), 2.9, 0.5, (62, 54, 48), (160, 130, 100),
                              rings=2, power=1.3),
    "bison_horn": lambda: horn(hc((4, 28), (14, 28), (25, 20), (25, 4)), 3.4, 0.6, (52, 48, 46), (150, 136, 116),
                               rings=3, ring_col=(90, 84, 80), power=1.3),
    "tusk": lambda: horn(hc((4, 29), (10, 20), (16, 8), (28, 3)), 3.0, 0.7, (238, 230, 206), (176, 150, 112),
                         power=1.5),
    "mammoth_tusk": lambda: horn(hc((3, 30), (27, 31), (31, 9), (14, 5)), 3.2, 1.0, (226, 212, 176), (150, 120, 84),
                                 rings=3, power=1.6),
    "shark_tooth": shark_tooth,
    "vial": lambda: vial((240, 120, 40)),
    "fire_gland": lambda: orb((190, 70, 30), (255, 150, 50), (255, 236, 150), inner="flame"),
    "membrane": lambda: membrane((150, 200, 236), (100, 150, 200)),
    "membrane_void": lambda: membrane((190, 148, 226), (130, 86, 176)),
    "cloud_crystal": lambda: crystal((200, 226, 248), (255, 255, 255)),
    "jelly_crystal": lambda: crystal((176, 128, 228), (246, 232, 255)),
    "mane": lambda: mane((236, 186, 70), (120, 160, 220)),
    "heart_gold": lambda: heart((220, 160, 60), (190, 120, 50), (255, 240, 170)),
    "heart_red": lambda: heart((150, 34, 30), (110, 30, 30), (240, 120, 80)),
    "chorus_heart": lambda: heart((156, 108, 168), (104, 72, 108), (236, 214, 246)),
    "whiskers": whiskers,
    "fin": fin,
    "osteoderm": osteoderm,
    "halo": halo,
    "baleen": baleen,
    "void_core": lambda: orb((60, 20, 90), (200, 110, 255), (230, 190, 255), inner="void"),
    "pearl": lambda: orb((196, 212, 226), (150, 176, 206), (255, 255, 255)),
    "magma_core": lambda: orb((64, 30, 26), (255, 140, 30), (255, 220, 120), inner="flame"),
}


def render(art):
    return ART[art]().render()
