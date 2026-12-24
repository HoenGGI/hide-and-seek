"""스폰 성의 디테일 모음: 돌 그라데이션, 휘어진 지붕, 뼈대 집, 큰 나무, 자연스러운 길.

유저 건축에서 널리 쓰는 기법을 코드로 옮긴 것이다 (특정 건축물을 베낀 것은 없다).
  - 벽: 아래는 어두운 돌, 위로 갈수록 밝은 돌. 얼룩은 점이 아니라 덩어리로 (부드러운 노이즈)
  - 깊이: 버팀 기둥, 내민 총안(머시쿨레이션), 창틀, 처마 밑 받침
  - 지붕: 처마는 완만하고 위로 갈수록 가파르게, 가장자리는 다른 재료로 테두리, 지붕창과 굴뚝
  - 집: 위층을 내밀고, 층수·벽·지붕을 집마다 다르게
  - 길과 나무: 반듯하지 않게
"""

import math
import random

import numpy as np

from make_village import AIR, GRASS, HANG, LANTERN, fence, log, mc, pane, slab, stair

OPP = {"north": "south", "south": "north", "west": "east", "east": "west"}
VEC = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
ORDER = ["north", "east", "south", "west"]


def name(st):
    return st[0].split(":")[1] if st else None


def full(base):
    """계단 이름의 앞부분 -> 꽉 찬 블록 이름"""
    if base.endswith(("copper", "quartz", "stone", "diorite", "andesite", "deepslate", "prismarine", "tuff", "sandstone")) and base not in ("prismarine_brick",):
        return base
    if base.endswith(("brick", "tile")):
        return base + "s"
    return base + "_planks"


def put(t, x, y, z, st):
    """아직 아무것도 없는 칸에만 놓는다 (장식용). 다른 건물에 붙일 때 남의 블록을 덮지 않게 표시해 둔다."""
    if t.inside(x, y, z) and t.get(x, y, z) is None:
        t.set(x, y, z, st)
        t.__dict__.setdefault("deco", set()).add((x, y, z))


# ---------------------------------------------------------------- 부드러운 노이즈
class Noise:
    """크기 (nx, ny, nz) 전체를 미리 계산한 0~1 노이즈. scale: 덩어리 크기(칸)"""

    def __init__(self, size, scale, seed, squash=1.0):
        rng = np.random.default_rng(seed)
        ax = []
        for n, s in zip(size, (scale, scale * squash, scale)):
            u = np.arange(n) / s
            i = u.astype(int)
            f = u - i
            ax.append((i, f * f * (3 - 2 * f), i.max() + 2))
        L = rng.random([a[2] for a in ax])
        out = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    w = 1
                    for (i, f, _), q, sh in zip(ax, (a, b, c), ((-1, 1, 1), (1, -1, 1), (1, 1, -1))):
                        w = w * (f if q else 1 - f).reshape(sh)
                    out = out + w * L[np.ix_(ax[0][0] + a, ax[1][0] + b, ax[2][0] + c)]
        self.v = out.astype(np.float32)

    def __call__(self, x, y, z):
        return float(self.v[x, y, z])


# ---------------------------------------------------------------- 돌 그라데이션 (마지막에 한꺼번에)
def weather(t, base_y, indoor=lambda x, y, z: False):
    """stone_brick 계열과 calcite 벽을 높이에 따라 바꾼다. base_y(x, z): 그 자리의 땅 높이"""
    big, mid, moss = Noise(t.size, 7, 1), Noise(t.size, 3.6, 2, 0.8), Noise(t.size, 5, 3, 1.6)
    for p, st in list(t.b.items()):
        n = name(st)
        x, y, z = p
        k = y - base_y(x, z)
        if k < 1 or n.startswith("stone_brick") and indoor(x, y, z):
            continue
        if n in ("stone_bricks", "stone_brick_stairs", "stone_brick_slab", "stone_brick_wall"):
            v = k + (big(*p) - 0.5) * 7 + (mid(*p) - 0.5) * 3
            fam = "deepslate_brick" if v < 1.3 else "tuff_brick" if v < 4.6 else "stone_brick"
            if fam == "stone_brick" and moss(*p) > 0.7 and v < 10:
                fam = "mossy_stone_brick"
            if n == "stone_bricks":
                q = fam + "s"
                m = mid(*p)
                if fam == "stone_brick" and m > 0.73:
                    q = "cracked_stone_bricks"
                elif fam == "stone_brick" and m < 0.27:
                    q = "andesite"
                elif fam == "deepslate_brick" and m > 0.62:
                    q = "cobbled_deepslate"
                t.b[p] = mc(q)
            else:
                t.b[p] = ("minecraft:" + fam + n[len("stone_brick"):], st[1])
        elif n == "calcite":
            v = k - 2 + (big(*p) - 0.5) * 6 + (mid(*p) - 0.5) * 2
            m = mid(*p)
            t.b[p] = mc("andesite" if v < 1 else "polished_andesite" if v < 2.6 else "polished_diorite" if v < 5 else
                        "quartz_bricks" if m > 0.66 else "calcite")


def shape_stairs(t):
    """계단 모서리 모양(안쪽/바깥쪽 꺾임)을 게임과 같은 규칙으로 정한다. 설계도는 붙일 때 다시 계산하지 않는다."""
    S = {p: st[1] for p, st in t.b.items() if st[0].endswith("_stairs")}

    def nb(p, f):
        d = VEC[f]
        return S.get((p[0] + d[0], p[1], p[2] + d[1]))

    def free(p, f, me):
        o = nb(p, f)
        return not (o and o["facing"] == me["facing"] and o["half"] == me["half"])
    for p, me in S.items():
        f = me["facing"]
        ccw = ORDER[(ORDER.index(f) - 1) % 4]
        shape = "straight"
        a, b = nb(p, f), nb(p, OPP[f])
        side = lambda o: o and o["half"] == me["half"] and o["facing"] not in (f, OPP[f])
        if side(a) and free(p, OPP[a["facing"]], me):
            shape = "outer_left" if a["facing"] == ccw else "outer_right"
        elif side(b) and free(p, b["facing"], me):
            shape = "inner_left" if b["facing"] == ccw else "inner_right"
        t.b[p] = (t.b[p][0], dict(me, shape=shape))


def stair_ring(t, x0, y, z0, x1, z1, block, half="bottom", inward=True, only_free=False):
    f = (lambda d: d) if inward else (lambda d: OPP[d])
    s = (lambda *a: put(t, *a)) if only_free else t.set
    for x in range(x0, x1 + 1):
        s(x, y, z0, stair(block, f("south"), half))
        s(x, y, z1, stair(block, f("north"), half))
    for z in range(z0 + 1, z1):
        s(x0, y, z, stair(block, f("east"), half))
        s(x1, y, z, stair(block, f("west"), half))


# ---------------------------------------------------------------- 지붕
def teal(u):
    """청록 지붕 그라데이션: 처마는 짙고 꼭대기로 갈수록 밝다. u: 0~1 -> 계단 이름의 앞부분"""
    return "dark_prismarine" if u < 0.55 else "warped" if u < 0.88 else "waxed_oxidized_cut_copper"


def profile(n, kind):
    ys, y = [0], 0
    for i in range(1, n + 1):
        if kind == "needle":                                 # 탑 지붕: 처마만 완만하고 바늘처럼 솟는다
            y += 1 if i == 1 else 2 if n > 5 and i <= 4 else 3
            ys.append(y)
            continue
        y += 1 if i <= 2 or kind == "low" else 2 if kind == "steep" else 1 + (i % 2)
        ys.append(y)
    return ys


def fine_roof(t, a0, a1, b0, b1, y, axis="x", mat="deepslate_tile", trim="dark_oak", gable=None, kind="mixed",
              attic=None, fill_from=None, over=1, post=None, window=True):
    """맞배지붕. (a0~a1) 용마루 방향 벽 범위, (b0~b1) 폭 방향 벽 범위(홀수 폭). 처마는 폭 방향으로 한 칸,
    박공은 over 칸 나온다. mat: 문자열 또는 u(0~1) -> 이름 함수. attic: 지붕 속을 채울 블록. 용마루 높이를 돌려준다."""
    P = (lambda a, b: (a, b)) if axis == "x" else (lambda a, b: (b, a))
    lo, hi = ("south", "north") if axis == "x" else ("east", "west")
    end0, end1 = ("east", "west") if axis == "x" else ("south", "north")
    n = (b1 - b0) // 2
    ys = profile(n, kind)
    M = mat if callable(mat) else (lambda u: mat)
    top = ys[n] + 1
    fy = y if fill_from is None else fill_from
    S = lambda a, yy, b, st: t.set(P(a, b)[0], yy, P(a, b)[1], st)
    mid = b0 + n
    for a in range(a0 - over, a1 + over + 1):
        edge = a in (a0 - over, a1 + over) and over
        for i in range(n + 1):
            for b, f in ((b0 - 1 + i, lo), (b1 + 1 - i, hi)):
                m = trim if edge else M(ys[i] / top)
                yy = y + ys[i]
                S(a, yy, b, stair(m, f))
                steep = i > 0 and ys[i] - ys[i - 1] == 2
                if steep:
                    S(a, yy - 1, b, mc(full(m)))
                if edge:                                     # 박공 처마 밑: 거꾸로 된 계단으로 두께를 준다
                    if i:
                        p = P(a, b)
                        put(t, p[0], yy - 1 - steep, p[1], stair(trim, OPP[f], "top"))
                elif a0 <= a <= a1 and i >= 1:
                    inner = a not in (a0, a1)
                    for q in range(fy, yy - steep):
                        S(a, q, b, (attic or AIR) if inner else gable or mc(full(M(0))))
        m = trim if edge else M(1)
        S(a, y + top - (0 if edge else 0), mid, mc(full(m)))
        S(a, y + top + 1, mid, slab(trim if edge or not callable(mat) else m))
        if a0 <= a <= a1:
            inner = a not in (a0, a1)
            for q in range(fy, y + top):
                S(a, q, mid, (attic or AIR) if inner else gable or mc(full(M(0))))
    if post:                                                 # 박공벽의 뼈대: 가운데 기둥, 가로대, 창
        for a in (a0, a1):
            for q in range(fy, y + top):
                S(a, q, mid, log(post))
            h = y + max(2, ys[min(2, n)])
            for b in range(b0 - 1 + 1, b1 + 1):
                i = min(b - b0 + 1, b1 + 1 - b)
                if i >= 1 and y + ys[min(i, n)] - 1 > h:
                    S(a, h, b, log(post, "z" if axis == "x" else "x"))
            if window and n >= 3:
                for b in (mid - 1, mid + 1):
                    if y + ys[n] - 1 > h + 1:
                        S(a, h + 1, b, pane())
    return y + top


def dormer(t, a, bf, y, axis="x", side=1, mat="deepslate_tile", trim="dark_oak", wall=None, depth=4, attic=None):
    """지붕창: 폭 3. a: 용마루 방향 가운데, bf: 앞면의 폭 방향 자리, side: 바깥이 +쪽이면 1"""
    P = (lambda u, v: (u, v)) if axis == "x" else (lambda u, v: (v, u))
    S = lambda u, yy, v, st: t.set(P(u, v)[0], yy, P(u, v)[1], st)
    wall = wall or mc("white_terracotta")
    l, r = ("east", "west") if axis == "x" else ("south", "north")
    for k in range(depth + 1):
        v = bf - side * k
        for u in (-1, 0, 1):
            for q in range(3):
                S(a + u, y + q, v, wall if k == 0 or not attic else attic)
        if k == 0:
            S(a, y + 1, v, pane())
            S(a, y + 2, v, mc(full(trim)))
    for k in range(-1, depth + 1):
        v = bf - side * k
        m = trim if k == -1 else mat
        S(a - 2, y + 2, v, stair(m, l))
        S(a + 2, y + 2, v, stair(m, r))
        S(a - 1, y + 3, v, stair(m, l))
        S(a + 1, y + 3, v, stair(m, r))
        if k >= 0:
            S(a, y + 3, v, mc(full(m)))
        S(a, y + 4, v, slab(m))


def chimney(t, x, z, y0, y1, mat="bricks", smoke=True):
    fam = {"bricks": "brick", "stone_bricks": "stone_brick", "cobblestone": "cobblestone", "mud_bricks": "mud_brick"}[mat]
    t.fill(x, y0, z, x, y1, z, mc(mat))
    if smoke:
        t.set(x, y1 + 1, z, mc("campfire", facing="south", lit=True, signal_fire=False, waterlogged=False))
        for f, (dx, dz) in VEC.items():
            put(t, x + dx, y1 + 1, z + dz, mc("spruce_trapdoor", facing=f, half="bottom", open=True, powered=False, waterlogged=False))
    else:
        t.set(x, y1 + 1, z, slab(fam))


def shutter(t, x, y, z, facing, wood):
    put(t, x, y, z, mc(wood + "_trapdoor", facing=facing, half="bottom", open=True, powered=False, waterlogged=False))


# ---------------------------------------------------------------- 뼈대 집
STYLES = [  # 뼈대, 회벽, 아래층 돌, 지붕, 테두리, 문, 덧문
    dict(frame="stripped_dark_oak_log", wall="white_terracotta", base="stone_bricks", roof="deepslate_tile", trim="dark_oak", door="dark_oak", sh="dark_oak", bracket="dark_oak"),
    dict(frame="stripped_spruce_log", wall="mushroom_stem", base="cobblestone", roof="brick", trim="spruce", door="spruce", sh="spruce", bracket="spruce"),
    dict(frame="stripped_oak_log", wall="smooth_sandstone", base="stone_bricks", roof="mud_brick", trim="dark_oak", door="oak", sh="spruce", bracket="oak"),
    dict(frame="stripped_dark_oak_log", wall="smooth_sandstone", base="cobblestone", roof="dark_oak", trim="spruce", door="dark_oak", sh="warped", bracket="dark_oak"),
    dict(frame="stripped_spruce_log", wall="white_terracotta", base="bricks", roof="deepslate_tile", trim="spruce", door="spruce", sh="mangrove", bracket="spruce"),
    dict(frame="stripped_dark_oak_log", wall="mushroom_stem", base="stone_bricks", roof="spruce", trim="dark_oak", door="dark_oak", sh="dark_oak", bracket="dark_oak"),
]


def cottage(Build, interior, bed, door, seed, w=7, d=7):
    """앞이 +z 인 집. 자리: 폭 w+2, 깊이 d+4. 벽 몸체는 x 1~w, z 2~d+1. 씨앗마다 층수·재료·지붕 방향이 다르다."""
    rnd = random.Random(seed * 977 + 5)
    S = STYLES[seed % len(STYLES)]
    stories = 2 if seed % 5 != 3 else 1
    front_gable = seed % 3 == 1
    t = Build(w + 2, 32, d + 4)
    x0, x1, z0, z1 = 1, w, 2, d + 1
    dx = (x0 + x1) // 2
    fr, wall, base = S["frame"], mc(S["wall"]), mc(S["base"])
    floor = mc("spruce_planks")
    t.fill(x0, 0, z0, x1, 0, z1, floor)
    # ---- 1층: 두 층 집은 돌벽, 한 층 집은 뼈대 벽
    stone = stories == 2
    for y in range(1, 5):
        t.ring(x0, y, z0, x1, z1, base if stone or y == 1 else wall)
    t.fill(x0 + 1, 1, z0 + 1, x1 - 1, 4, z1 - 1, AIR)
    for x in (x0, x1):
        for z in (z0, z1):
            t.fill(x, 1, z, x, 4, z, log(fr))
    if not stone:
        for z in (z0, z1):
            t.fill(dx - 2, 1, z, dx - 2, 4, z, log(fr))
            t.fill(dx + 2, 1, z, dx + 2, 4, z, log(fr))
    for s in range(stories):                                 # 들보와 천장
        y = 5 * (s + 1)
        j = 1 if s and stories == 2 else 0
        t.fill(x0, y, z0 - j, x1, y, z1 + j, floor)
        for z in (z0 - j, z1 + j):
            t.fill(x0, y, z, x1, y, z, log(fr, "x"))
        for x in (x0, x1):
            t.fill(x, y, z0 - j, x, y, z1 + j, log(fr, "z"))
    top = 5 * stories
    za, zb = z0, z1
    if stories == 2:                                         # ---- 2층: 앞뒤로 한 칸 내민다
        za, zb = z0 - 1, z1 + 1
        t.fill(x0, 5, za, x1, 5, zb, floor)
        for z in (za, zb):
            t.fill(x0, 5, z, x1, 5, z, log(fr, "x"))
            for x in (x0, dx, x1):                           # 들보 끝과 받침
                t.set(x, 5, z, log(fr, "z"))
                put(t, x, 4, z, stair(S["bracket"], "south" if z == za else "north", "top")) if x != dx or z == za else None
        for y in range(6, 10):
            t.ring(x0, y, za, x1, zb, wall)
        t.fill(x0 + 1, 6, za + 1, x1 - 1, 9, zb - 1, AIR)
        for x in (x0, dx - 1, dx + 1, x1):
            for z in (za, zb):
                t.fill(x, 6, z, x, 9, z, log(fr))
        for z in (za, (za + zb) // 2, zb):
            for x in (x0, x1):
                t.fill(x, 6, z, x, 9, z, log(fr))
        t.fill(x0, 10, za, x1, 10, zb, floor)
        for z in (za, zb):
            t.fill(x0, 10, z, x1, 10, z, log(fr, "x"))
            t.fill(dx, 7, z, dx, 8, z, pane())
        for x in (x0, x1):
            t.fill(x, 10, za, x, 10, zb, log(fr, "z"))
            for z in ((za + zb) // 2 - 2, (za + zb) // 2 + 2):
                t.fill(x, 7, z, x, 8, z, pane())
    # ---- 문과 아래층 창, 덧문
    t.set(dx, 1, z1, door(S["door"], "north", "lower"))
    t.set(dx, 2, z1, door(S["door"], "north", "upper"))
    for x in (dx - 1, dx + 1):
        t.fill(x, 1, z1, x, 3, z1, log(fr))
    t.fill(dx - 1, 3, z1, dx + 1, 3, z1, log(fr, "x"))
    for x in (dx - 2, dx + 2):
        if stone:
            t.fill(x, 2, z1, x, 3, z1, pane())
    t.fill(dx, 2, z0, dx, 3, z0, pane())
    mz = (z0 + z1) // 2
    t.fill(x1, 2, mz, x1, 3, mz, pane())
    if stories == 1:
        t.fill(dx - 3 if w > 7 else dx - 2, 2, z1, dx - 2, 3, z1, pane())
        t.fill(dx + 2, 2, z1, dx + 2, 3, z1, pane())
    t.set(dx, 0, z1 + 1, stair("stone_brick", "north"))
    for x in (dx - 1, dx + 1):
        t.set(x, 0, z1 + 1, mc("coarse_dirt"))
    # ---- 지붕
    bk = S["roof"]
    if front_gable:                                          # 박공이 길을 본다
        ry = fine_roof(t, za, zb, x0, x1, top, "z", bk, S["trim"], wall, "steep", floor, top + 1, 1, fr)
    else:
        ry = fine_roof(t, x0, x1, za, zb, top, "x", bk, S["trim"], wall, "steep" if (zb - za) < 8 else "mixed", floor, top + 1, 1, fr)
        if stories == 2 and seed % 2 == 0 or stories == 1:
            dormer(t, dx, zb, top + 1, "x", 1, bk, S["trim"], wall, 3, floor)
    # ---- 굴뚝: 옆벽 바깥에 붙은 돌기둥
    cm = ("bricks", "cobblestone", "stone_bricks")[seed % 3]
    if not front_gable or True:
        cz = mz + (1 if seed % 2 else -1)
        t.fill(0, 0, cz, 0, ry - 1, cz, mc(cm))
        put(t, 0, 1, cz - 1, stair({"bricks": "brick", "cobblestone": "cobblestone", "stone_bricks": "stone_brick"}[cm], "south"))
        put(t, 0, 1, cz + 1, stair({"bricks": "brick", "cobblestone": "cobblestone", "stone_bricks": "stone_brick"}[cm], "north"))
        chimney(t, 0, cz, ry, ry + 1, cm, smoke=seed % 2 == 0)
    # ---- 안
    interior(t, "house", x0, x1, z0, z1)
    if stories == 2:
        for y in range(1, 6):
            t.set(x0 + 1, y, z1 - 1, mc("ladder", facing="east", waterlogged=False))
        t.set(x0, 1, z1 - 1, base)
        bed(t, x1 - 2, 6, z0 + 1, "north", rnd.choice(["green", "red", "blue", "brown"]))
        t.set(x1 - 1, 6, z0, mc("chest", facing="south", type="single", waterlogged=False))
        t.set(dx, 9, mz, HANG)
    # ---- 문 앞: 등불, 화분, 통, 장작
    side = 1 if seed % 2 else -1
    if stories == 2:
        put(t, dx + side, 4, z1 + 1, HANG)
    else:
        put(t, dx, 4, z1 + 1, slab(S["trim"], "top"))
        put(t, dx, 3, z1 + 1, HANG)
    put(t, dx - 2 * side, 1, z1 + 1, mc("barrel", facing="up", open=False))
    put(t, dx + 2 * side, 1, z1 + 1, mc(("potted_poppy", "potted_cornflower", "potted_fern")[seed % 3]))
    put(t, dx + 3 * side, 1, z1 + 1, mc("flowering_azalea_leaves" if seed % 2 else "azalea_leaves", persistent=True, distance=1, waterlogged=False))
    return t


def redo_roof(b, T, w, d, seed=0, trim=None, axis="x"):
    """make_village 의 shop() 으로 지은 건물(가게 등)의 지붕을 휜 지붕 + 지붕창으로 바꾸고 덧문을 단다."""
    top = 5 * T.get("stories", 1)
    x0, x1, z0, z1 = 1, w, 1, d
    wood = T["door"] if T["door"] in ("oak", "spruce", "dark_oak", "crimson", "cherry") else "dark_oak"
    trim = trim or ("dark_oak" if T["roof"] != "polished_blackstone_brick" else "crimson")
    for p in [p for p in b.b if p[1] > top]:
        del b.b[p]
    b.size = (b.size[0], top + 22, b.size[2])
    ry = fine_roof(b, x0, x1, z0, z1, top + 1, "x", T["roof"], trim, T["wall"], "mixed", T["floor"], top + 1, 1, T["frame"])
    dx = (x0 + x1) // 2
    if w >= 13:
        for a in (dx - 4, dx + 4):
            dormer(b, a, z1, top + 2, "x", 1, T["roof"], trim, T["wall"], 4, T["floor"])
    for z in range(z0 + 1, z1):                              # 옆 창 덧문
        for s in range(T.get("stories", 1)):
            y = 5 * s + 2
            for x, f, o in ((x0, "west", -1), (x1, "east", 1)):
                if name(b.get(x, y, z)) == "glass_pane":
                    for q in (z - 1, z + 1):
                        if name(b.get(x, y, q)) != "glass_pane":
                            for yy in (y, y + 1):
                                shutter(b, x + o, yy, q, f, wood)
    return ry


# ---------------------------------------------------------------- 나무
def big_tree(t, cx, cz, y, size=2, seed=0, kind="oak"):
    """줄기가 휘고 가지마다 잎 덩어리가 달린 나무. size 1 작은 나무 ~ 3 큰 나무"""
    r = random.Random(seed * 131 + cx * 7 + cz * 13)
    lg = {"oak": "oak", "birch": "birch", "cherry": "cherry", "dark_oak": "dark_oak", "spruce": "spruce"}[kind]
    leaf = mc(kind + "_leaves", distance=1, persistent=True, waterlogged=False)
    h = {1: 4, 2: 6, 3: 9}[size] + r.randint(0, 1)
    lean, a0 = r.uniform(0.0, 0.22), r.uniform(0, 6.28)
    logs, blobs = {}, []
    wood = mc(lg + "_wood", axis="y")

    def branch(x, yy, z, ang, rise, n):
        for _ in range(n):
            x += math.cos(ang)
            z += math.sin(ang)
            yy += rise
            logs[(round(x), round(yy), round(z))] = wood
        return x, yy, z
    tx, tz = cx, cz
    for i in range(h):
        tx, tz = cx + math.cos(a0) * lean * i, cz + math.sin(a0) * lean * i
        p = (round(tx), y + i, round(tz))
        logs[p] = log(lg + "_log")
        if size == 3 and i < h - 2:
            for ox, oz in ((1, 0), (0, 1), (1, 1)):
                logs[(p[0] + ox, p[1], p[2] + oz)] = log(lg + "_log")
    if size >= 2:
        for ox, oz in ((1, 0), (-1, 0), (0, 1), (0, -1)):    # 뿌리
            if r.random() < 0.6:
                e = 1 if size == 3 and (ox > 0 or oz > 0) else 0
                logs[(cx + ox * (1 + e), y, cz + oz * (1 + e))] = wood
    n = {1: 3, 2: 4, 3: 6}[size]
    R = {1: 2.1, 2: 2.7, 3: 3.4}[size]
    blobs.append((tx, y + h + 0.6, tz, R * 1.05))
    for i in range(n):
        ang = a0 + 6.283 * i / n + r.uniform(-0.4, 0.4)
        ln = {1: 1, 2: 2, 3: 4}[size] + r.randint(0, 1)
        q = branch(tx, y + h - 1 - r.randint(0, size - 1), tz, ang, r.uniform(0.2, 0.7), ln)
        blobs.append((q[0], q[1] + 0.7, q[2], R * r.uniform(0.75, 1.0)))
    for p, st in logs.items():
        if t.get(*p) in (None, AIR) or name(t.get(*p)) in ("short_grass",):
            t.set(*p, st)
    for bx, by, bz, rr in blobs:
        for x in range(int(bx - rr) - 1, int(bx + rr) + 2):
            for z in range(int(bz - rr) - 1, int(bz + rr) + 2):
                for yy in range(int(by - rr) - 1, int(by + rr) + 2):
                    q = ((x - bx) ** 2 + (z - bz) ** 2) / rr ** 2 + ((yy - by) * 1.2) ** 2 / rr ** 2
                    wob = 0.16 * math.sin(x * 1.3 + z * 0.7 + seed) + 0.12 * math.sin(yy * 1.9 + z * 1.1)
                    if q + wob <= 1 and t.get(x, yy, z) is None:
                        t.set(x, yy, z, leaf)
    if kind == "cherry":
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                q = math.hypot(dx, dz) + math.sin(dx * 1.7 + dz + seed)
                if 1.3 < q <= 3.6 and t.get(cx + dx, y - 1, cz + dz) == GRASS and t.get(cx + dx, y, cz + dz) is None:
                    t.set(cx + dx, y, cz + dz, mc("pink_petals", facing=ORDER[(dx + dz) % 4], flower_amount=1 + (dx * dz + dx) % 4))


# ---------------------------------------------------------------- 길
class Paver:
    """돌길: 비슷한 회색 돌을 덩어리로 섞고, 가장자리는 풀과 자갈로 흐트러뜨린다."""

    def __init__(self, sx, sz):
        self.a, self.b = Noise((sx, 1, sz), 4.5, 11), Noise((sx, 1, sz), 2.6, 12)

    def stone(self, x, z):
        v = self.a(x, 0, z) * 0.65 + self.b(x, 0, z) * 0.35
        return mc("cobblestone" if v < 0.38 else "andesite" if v < 0.49 else "stone_bricks" if v < 0.6 else "polished_andesite")

    def edge(self, x, z):
        v = self.b(x, 0, z)
        return None if v < 0.3 else mc("dirt_path") if v < 0.42 else mc("gravel") if v < 0.5 else mc("mossy_cobblestone") if v < 0.62 else self.stone(x, z)

    def street(self, t, x0, z0, x1, z1, y, rough=True):
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if t.get(x, y, z) != GRASS:
                    continue
                along = z1 - z0 > x1 - x0
                off = min(x - x0, x1 - x) if along else min(z - z0, z1 - z)
                if (z < z0 or z > z1) if along else (x < x0 or x > x1):
                    continue
                if not rough and off <= 0:
                    st = self.stone(x, z) if off == 0 else None
                elif off < 0:
                    st = mc("coarse_dirt") if self.b(x, 0, z) > 0.62 else None
                elif off == 0:
                    st = self.edge(x, z)
                else:
                    st = self.stone(x, z)
                if st:
                    t.set(x, y, z, st)
