"""스폰 성 만들기 (큰 성 안에 마을이 있는 모양): python3 spawn-castle/make_castle.py

결과
  spawn-castle/spawn_castle.schem   월드에딧 설계도 (Sponge 3 형식)  ->  plugins/WorldEdit/schematics/
  spawn-castle/spawn_castle_1~4.schem  같은 성을 남북 네 조각으로 나눈 것 (서버가 오래 멈추지 않게)
  spawn-castle/map.png              위에서 본 지도

195 x 116 x 245. 두 겹 성: 남쪽은 마을이 있는 아랫성, 북쪽은 여섯 칸 높은 윗성(본성, 훈련장, 정원).
가게와 집은 spawn-village/make_village.py 의 것을 같이 쓴다.
벽 질감, 휜 지붕, 뼈대 집, 나무, 길은 detail.py. 게임처럼 보이는 그림(preview*.jpg)은 render/render.py 가 그린다.
본성과 성문은 작은 좌표(가운데 x=59)로 지은 뒤 paste 로 제자리에 옮겨 놓는다.
땅 아래 5칸(해자 바닥)과 위의 공기까지 들어 있어서 붙여 넣으면 그 자리의 언덕과 나무를 걷어 낸다.
"""

import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "spawn-village"))
import make_village as V  # noqa: E402
import detail as D  # noqa: E402
from make_village import (AIR, GRASS, DIRT, STONE, LANTERN, HANG, WATER, HEDGE, HEDGE_F, Build, bed, cherry_tree,  # noqa: E402
                          connect, fence, log, mc, pane, shop, sign_nbt, slab, stair)

SX, SY, SZ = 195, 116, 245
C = 97                 # 남북으로 난 큰길 가운데 (x). 좌우 대칭: x <-> 194 - x
PZ = 160               # 분수 광장 가운데 (z)
G = 5                  # 땅 높이
UP = 6                 # 윗성 땅은 이만큼 높다
F = G + 3              # 본성 바닥 높이 (본성의 작은 좌표에서)
WT = G + 16            # 성벽 위 길 높이
IN = 22                # 바깥 성벽 안쪽이 시작하는 칸
IZ = 104               # 안쪽 성벽(윗성과 아랫성 사이) 가운데 z
V.G = G
PAVE = D.Paver(SX, SZ)

SB, DB, SS = mc("stone_bricks"), mc("deepslate_bricks"), mc("smooth_stone")
PA, CSB, PD = mc("polished_andesite"), mc("chiseled_stone_bricks"), mc("polished_deepslate")
KW = mc("calcite")                                      # 본성 벽 (밝은 돌)
ROOF = mc("dark_prismarine")
GOLD, OAK = mc("gold_block"), mc("dark_oak_planks")
ROD = mc("lightning_rod", facing="up", powered=False, waterlogged=False)
SWALL = mc("stone_brick_wall", up=True, east="none", west="none", north="none", south="none", waterlogged=False)
CHAIN = mc("iron_chain", axis="y", waterlogged=False)
LAD = {f: mc("ladder", facing=f, waterlogged=False) for f in ("north", "south", "east", "west")}

# 집 모양 두 가지 더 (지붕과 벽 색만 다르다)
V.THEMES["house_b"] = dict(V.THEMES["house"], wall=mc("smooth_sandstone"), roof="mud_brick", frame="stripped_oak_log", door="oak")
V.THEMES["house_t"] = dict(V.THEMES["house"], stories=2, roof="deepslate_tile", frame="stripped_dark_oak_log", door="dark_oak")
V.THEMES["house_u"] = dict(V.THEMES["house"], stories=2, wall=mc("smooth_sandstone"), roof="brick", frame="stripped_oak_log", door="oak")
V.THEMES["barn"] = dict(V.THEMES["house"], wall=mc("spruce_planks"), roof="mud_brick", frame="stripped_oak_log", door="spruce")
V.THEMES["barracks"] = dict(V.THEMES["house"], stories=2, wall=SB, roof="deepslate_tile", frame="stripped_dark_oak_log", door="dark_oak")
V.THEMES["stable"] = dict(V.THEMES["house"], wall=mc("spruce_planks"), roof="mud_brick", frame="stripped_oak_log", door="spruce")
V.THEMES["armor"] = dict(V.THEMES["armor"], wall=mc("mushroom_stem"), base=mc("stone_bricks"))
V.THEMES["house_c"] = dict(V.THEMES["house"], wall=mc("mushroom_stem"), roof="deepslate_tile", frame="stripped_dark_oak_log", door="dark_oak")


def paste_rot(dst, src, k, ox, oy, oz):
    """돌려 붙이기. 장식(D.put)은 이미 다른 것이 있는 칸을 덮지 않는다."""
    deco = src.__dict__.get("deco", ())
    if deco:
        sx, _, sz = src.size
        for q in list(deco):
            x, y, z = q
            nx, nz, w, d = x, z, sx, sz
            for _ in range(k % 4):
                nx, nz, w, d = d - 1 - nz, nx, d, w
            if dst.get(ox + nx, oy + y, oz + nz) is not None:
                src.b.pop(q, None)
    V.paste_rot(dst, src, k, ox, oy, oz)


def lamp(t, x, z, y=G + 1):
    """가로등: 돌 받침, 나무 기둥, 갓을 쓴 등불"""
    t.set(x, y, z, SWALL)
    t.fill(x, y + 1, z, x, y + 2, z, fence("dark_oak"))
    t.set(x, y + 3, z, HANG)
    t.set(x, y + 4, z, slab("dark_oak"))


V.lamp = lamp


def cherry_tree(t, x, z, y, h=5, seed=0):
    D.big_tree(t, x, z, y, 2 if h >= 5 else 1, seed, "cherry")


# ---------------------------------------------------------------- 탑
def flag(t, x, y, z, col="red"):
    """깃대와 제비꼬리 깃발"""
    t.fill(x, y, z, x, y + 6, z, fence("dark_oak"))
    for i, (a, b) in enumerate(((3, 5), (3, 5), (2, 5), (2, 4), (2, 2)), 1):
        t.fill(x + i, y + a, z, x + i, y + b, z, mc(col + "_wool"))
    t.set(x + 4, y + 3, z, AIR)
    t.set(x + 1, y + 4, z, mc("yellow_wool"))
    t.set(x + 2, y + 4, z, mc("yellow_wool"))
    t.set(x, y + 7, z, ROD)


def inward(dx, dz):
    """가운데를 바라보는 방향"""
    return ("west" if dx > 0 else "east") if abs(dx) > abs(dz) else ("north" if dz > 0 else "south")


def cone(t, cx, cz, y, rb, h, tip="rod", col="red", power=1.28):
    """아래는 벌어지고 위는 뾰족한 원뿔 지붕"""
    R = int(rb + 2)
    for i in range(h):
        u = i / h
        rr = rb * (1 - u) ** power + 0.35
        for x in range(cx - R, cx + R + 1):
            for z in range(cz - R, cz + R + 1):
                d = math.hypot(x - cx, z - cz)
                if d <= rr:
                    wave = 0.05 * math.sin(3 * math.atan2(z - cz, x - cx) + cx) + 0.03 * math.sin(7 * math.atan2(z - cz, x - cx))
                    t.set(x, y + i, z, mc(D.full(D.teal(u + wave))) if d > rr - 1.6 else AIR)
    if tip == "flag":
        flag(t, cx, y + h, cz, col)
    else:
        t.set(cx, y + h, cz, SWALL)
        t.set(cx, y + h + 1, cz, ROD)


def crown(t, cx, cz, r, top, out=2.1, merlon=True):
    """둥근 탑 머리: 받침돌 위로 내민 총안 (머시쿨레이션)"""
    R = int(r + out + 2)
    nc = max(6, round(2 * math.pi * r / 3.2))
    for x in range(cx - R, cx + R + 1):
        for z in range(cz - R, cz + R + 1):
            dx, dz = x - cx, z - cz
            d = math.hypot(dx, dz)
            if not r < d <= r + out:
                continue
            ph = (math.atan2(dz, dx) / (2 * math.pi) * nc) % 1
            corbel, f, inner = ph < 0.5, inward(dx, dz), d <= r + 1.05
            if inner:
                if corbel:
                    t.set(x, top - 4, z, stair("stone_brick", f, "top"))
                    t.set(x, top - 3, z, SB)
                t.set(x, top - 2, z, SB)
            elif corbel:
                t.set(x, top - 3, z, stair("stone_brick", f, "top"))
                t.set(x, top - 2, z, SB)
            t.set(x, top - 1, z, SB)
            t.set(x, top, z, SB if not inner else PA)
            if d > r + out - 1.05:
                t.set(x, top + 1, z, SB)
                if merlon and ph < 0.6:
                    t.set(x, top + 2, z, SB)
                    t.set(x, top + 3, z, slab("stone_brick"))


def round_tower(t, cx, cz, r, h, roof_h, floors, doors=(), lad=-1):
    """둥근 탑. h: 꼭대기 바닥 높이(땅에서). floors: 층 바닥 높이들(땅에서).
    doors: (dx, dz, 높이) 문 방향과 문턱 바닥 높이. lad: 사다리가 달린 벽 (-1 북쪽, 1 남쪽)."""
    R = int(r + 4)
    top = G + h
    for x in range(cx - R, cx + R + 1):
        for z in range(cz - R, cz + R + 1):
            d = math.hypot(x - cx, z - cz)
            if d <= r + 2.3:
                t.fill(x, 0, z, x, G, z, SB)
            for k in range(1, 8):                           # 아래로 갈수록 퍼지는 밑동
                if r < d <= r + 2.3 * (1 - k / 8) ** 1.4:
                    t.set(x, G + k, z, SB)
            if d <= r:
                for y in range(G + 1, top + 1):
                    k = y - G
                    t.set(x, y, z, SB if d > r - 1.7 else OAK if k in floors else AIR)
                t.set(x, top, z, SB)
            elif d <= r + 1.0:                              # 층마다 얇은 돌 턱
                for f in list(floors) + [h - 7]:
                    if f > 7:
                        D.put(t, x, G + f, z, slab("stone_brick", "top"))
    crown(t, cx, cz, r, top)
    for k in range(8):                                      # 깊이 파인 화살 구멍
        a = math.radians(45 * k + 22.5)
        for y0 in [f + 3 for f in floors] + [4]:
            if y0 + 1 >= h - 4:
                continue
            x, z = round(cx + math.cos(a) * (r - 0.4)), round(cz + math.sin(a) * (r - 0.4))
            t.fill(x, G + y0, z, x, G + y0 + 2, z, AIR)
            x, z = round(cx + math.cos(a) * (r - 1.2)), round(cz + math.sin(a) * (r - 1.2))
            t.fill(x, G + y0, z, x, G + y0 + 2, z, pane("iron_bars"))
    rh = round(roof_h * 1.4)
    cone(t, cx, cz, top + 1, r + 0.9, rh, "flag")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):       # 지붕창 넷
        y = top + 1 + round(rh * 0.2)
        q = round((r + 0.9) * (1 - 0.2) ** 1.28)
        f = inward(dx, dz)
        for k in range(-1, 3):
            for w in (-1, 0, 1):
                x, z = cx + dx * (q - k) + abs(dz) * w, cz + dz * (q - k) + abs(dx) * w
                for v in range(3):
                    if k >= 0 and v < 2:
                        t.set(x, y + v, z, OAK if w or k else pane())
                side = (("west" if w > 0 else "east") if dz else ("north" if w > 0 else "south"))
                if w:
                    t.set(x, y + 2, z, stair("dark_oak" if k < 0 else "warped", side))
                else:
                    t.set(x, y + 2, z, OAK)
                    t.set(x, y + 3, z, slab("dark_oak" if k < 0 else "warped"))
    # 사다리: 땅 -> 맨 위 층. 성벽 길로 나가는 문이 북쪽인 남쪽 탑은 남쪽 벽에 단다
    s = lad
    lz = cz + s * int(r - 1.7)
    for y in range(G + 1, G + max(floors) + 1):
        t.set(cx, y, lz, LAD["north" if s > 0 else "south"])
        t.set(cx, y, lz + s, SB)
    for f in [0] + list(floors):
        ceil = min([g for g in list(floors) + [h] if g > f])
        t.set(cx + 2, G + ceil - 1, cz + 1, HANG)
    for dx, dz, lev in doors:
        for k in range(int(r - 2), int(r + 4)):
            for w in (-1, 0, 1):
                if dx and dz:
                    q = round(k * 0.72)
                    cells = [(cx + dx * (q + a), cz + dz * (q + b)) for a, b in ((0, 0), (1, 0), (0, 1))]
                else:
                    cells = [(cx + dx * k + dz * w, cz + dz * k + dx * w)]
                for x, z in cells:
                    if math.hypot(x - cx, z - cz) > r - 2.2:
                        t.fill(x, G + lev + 1, z, x, G + lev + 3, z, AIR)
                        t.set(x, G + lev, z, PA)


def turret(t, cx, cz, y0, r, h, roof_h, solid):
    """벽에 매달린 작은 둥근 탑 (바르티잔). solid(x, z): 큰 탑 안쪽이라 건드리지 않을 칸"""
    R = int(r + 3)
    for x in range(cx - R, cx + R + 1):
        for z in range(cz - R, cz + R + 1):
            if solid(x, z):
                continue
            d = math.hypot(x - cx, z - cz)
            for i in range(5):                              # 아래로 좁아지는 받침
                if d <= r * (i + 1) / 5:
                    t.set(x, y0 - 5 + i, z, SB)
            if d <= r:
                t.fill(x, y0, z, x, y0 + h, z, KW)
            elif d <= r + 0.95:
                t.set(x, y0, z, slab("stone_brick", "top"))
                t.set(x, y0 + h - 1, z, stair("stone_brick", inward(x - cx, z - cz), "top"))
                t.set(x, y0 + h, z, SB)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, z = cx + round(r - 0.2) * dx, cz + round(r - 0.2) * dz
        if not solid(x, z):
            t.fill(x, y0 + 3, z, x, y0 + 5, z, pane())
    cone(t, cx, cz, y0 + h + 1, r + 1.2, roof_h)


def spire(t, x0, z0, x1, z1, y, tip="flag", col="red", h_scale=2):
    """네모 뾰족 지붕: 처마는 완만하게 벌어지고 위는 가파르다. 꼭대기 높이를 돌려준다."""
    n = (x1 - x0) // 2
    ys = D.profile(n, "needle")
    tot = ys[-1] + 2
    for i, dy in enumerate(ys):
        m = D.teal(dy / tot)
        a, b, c, d = x0 + i, z0 + i, x1 - i, z1 - i
        if a > c or b > d:
            break
        lo = y + (ys[i - 1] + 1 if i else 0)
        t.fill(a, lo, b, c, y + dy, d, AIR)
        for yy in range(lo, y + dy):
            t.ring(a, yy, b, c, d, mc(D.full(m)))
        if a == c or b == d:
            t.fill(a, y + dy, b, c, y + dy, d, mc(D.full(m)))
        else:
            D.stair_ring(t, a, y + dy, b, c, d, m)
    top = y + ys[-1] + 1
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    if tip == "flag":
        flag(t, mx, top, mz, col)
    else:
        t.set(mx, top, mz, SWALL)
        t.set(mx, top + 1, mz, ROD)
    return top


def quoins(t, x0, z0, x1, z1, y0, y1, st):
    """귀퉁이 돌: 길고 짧은 돌을 번갈아 물린다"""
    for y in range(y0, y1 + 1):
        n = 2 if (y // 2) % 2 else 1
        for x, sx in ((x0, 1), (x1, -1)):
            for z, sz in ((z0, 1), (z1, -1)):
                for i in range(n):
                    t.set(x + sx * i, y, z, st)
                for i in range(3 - n):
                    t.set(x, y, z + sz * i, st)


def hood(t, x, y0, y1, z, f, w=0):
    """창틀: 바깥 턱(위 상인방, 아래 창대). f: 바깥 방향. w: 창 반폭"""
    dx, dz = D.VEC[f]
    ax, az = abs(dz), abs(dx)
    for i in range(-w, w + 1):
        px, pz = x + dx + ax * i, z + dz + az * i
        D.put(t, px, y0 - 1, pz, stair("stone_brick", D.OPP[f], "top"))
        D.put(t, px, y1 + 1 + (w > 0 and i == 0), pz, slab("stone_brick"))


def square_tower(t, x0, z0, x1, z1, y0, y1, roof=True, step=2, floors=(), windows=True, col="red", w=None):
    """네모 탑. y0: 바닥(이 위부터 벽), y1: 꼭대기 바닥. 물린 귀퉁이 돌, 층마다 돌 턱, 받침 위로 내민 총안, 휜 뾰족 지붕."""
    w = w or SB
    t.fill(x0, y0, z0, x1, y0, z1, SB)
    t.fill(x0, y0 + 1, z0, x1, y1, z1, w)
    t.fill(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y1 - 1, z1 - 1, AIR)
    if w is not SB:
        quoins(t, x0, z0, x1, z1, y0 + 1, y1, SB)
    else:
        quoins(t, x0, z0, x1, z1, y0 + 1, y1, PA)
    for f in floors:
        t.fill(x0 + 1, f, z0 + 1, x1 - 1, f, z1 - 1, OAK)
        t.ring(x0, f, z0, x1, z1, SB)
        D.stair_ring(t, x0 - 1, f, z0 - 1, x1 + 1, z1 + 1, "stone_brick", "top", True, True)
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    if windows:
        levels = [f + 3 for f in floors] + ([] if floors else [y0 + 5]) + [y1 - 8]
        for y in sorted(set(levels)):
            if any(y <= f <= y + 3 for f in floors) or y + 4 > y1 - 3:
                continue
            wide = x1 - x0 >= 12
            for q in ((-1, 0, 1) if wide else (0,)):
                hgt = 3 if q == 0 else 2
                for x in (x0, x1):
                    t.fill(x, y, mz + q, x, y + hgt, mz + q, pane())
                for z in (z0, z1):
                    t.fill(mx + q, y, z, mx + q, y + hgt, z, pane())
            for x, f in ((x0, "west"), (x1, "east")):
                hood(t, x, y, y + (2 if wide else 3), mz, f, 1 if wide else 0)
            for z, f in ((z0, "north"), (z1, "south")):
                hood(t, mx, y, y + (2 if wide else 3), z, f, 1 if wide else 0)
    a, b, c, d = x0 - 1, z0 - 1, x1 + 1, z1 + 1
    for x in range(a, c + 1):                               # 받침돌: 한 칸 걸러 하나
        for z, f in ((b, "south"), (d, "north")):
            if (x - a) % 2 == 0:
                t.set(x, y1 - 2, z, stair("stone_brick", f, "top"))
            t.set(x, y1 - 1, z, SB)
    for z in range(b + 1, d):
        for x, f in ((a, "east"), (c, "west")):
            if (z - b) % 2 == 0:
                t.set(x, y1 - 2, z, stair("stone_brick", f, "top"))
            t.set(x, y1 - 1, z, SB)
    t.ring(a, y1, b, c, d, SB)
    t.ring(a, y1 + 1, b, c, d, SB)
    for x in range(a, c + 1):
        for z in range(b, d + 1):
            if x in (a, c) or z in (b, d):
                u = min(x - a, c - x) if z in (b, d) else min(z - b, d - z)
                if u % 3 < 2 if (c - a) > 12 else u % 4 < 2:
                    t.set(x, y1 + 2, z, SB)
                    t.set(x, y1 + 3, z, slab("stone_brick"))
    if roof:
        # 지붕 밑 한 단 들어간 벽 (난간 위로 지붕이 솟아 보이게)
        t.fill(x0 + 1, y1 + 1, z0 + 1, x1 - 1, y1 + 4, z1 - 1, w)
        t.fill(x0 + 2, y1 + 1, z0 + 2, x1 - 2, y1 + 4, z1 - 2, AIR)
        for q in ((-4, 0, 4) if x1 - x0 >= 12 else (-1, 1)):
            for x in (x0 + 1, x1 - 1):
                t.fill(x, y1 + 2, mz + q, x, y1 + 3, mz + q, pane())
            for z in (z0 + 1, z1 - 1):
                t.fill(mx + q, y1 + 2, z, mx + q, y1 + 3, z, pane())
        spire(t, x0, z0, x1, z1, y1 + 5, "flag", col)


def ring(self, x0, y, z0, x1, z1, st):
    self.fill(x0, y, z0, x1, y, z0, st)
    self.fill(x0, y, z1, x1, y, z1, st)
    self.fill(x0, y, z0, x0, y, z1, st)
    self.fill(x1, y, z0, x1, y, z1, st)


Build.ring = ring


# ---------------------------------------------------------------- 땅, 해자, 성벽
def ground(t):
    t.fill(0, 0, 0, SX - 1, 1, SZ - 1, STONE)
    t.fill(0, 2, 0, SX - 1, G - 1, SZ - 1, DIRT)
    t.fill(0, G, 0, SX - 1, G, SZ - 1, GRASS)
    # 윗성: 여섯 칸 높은 터
    t.fill(IN, G, IN, SX - 1 - IN, G + UP - 1, IZ - 3, DIRT)
    t.fill(IN, G + UP, IN, SX - 1 - IN, G + UP, IZ - 3, GRASS)


FACE = {"north": "south", "south": "north", "west": "east", "east": "west"}


def wall_cell(t, x, z, d, along, side):
    """성벽 단면 한 칸. d: -1 받침돌 위로 내민 총안, 0 벽 앞 턱, 1~5 벽 몸통 (5 가 안쪽 면). side: 바깥쪽 방향."""
    b = along % 10                                          # 4, 5 버팀 기둥, 나머지 여덟 칸에 작은 아치 둘
    pier = b in (4, 5)
    q = ((b - 6) % 10) % 4
    inn = FACE[side]
    left = "west" if side in ("north", "south") else "north"    # along 이 줄어드는 쪽
    if d == -1:
        if pier:
            t.fill(x, 1, z, x, G + 5, z, SB)
            t.set(x, G + 6, z, stair("stone_brick", inn))
        if pier or q in (0, 3):
            t.set(x, WT - 2, z, stair("stone_brick", inn, "top"))
            t.set(x, WT - 1, z, SB)
        else:
            t.set(x, WT - 1, z, stair("stone_brick", left if q == 1 else D.OPP[left], "top"))
        t.set(x, WT, z, SB)
        t.set(x, WT + 1, z, SB)
        if along % 5 < 3:
            t.set(x, WT + 2, z, SB)
            t.set(x, WT + 3, z, slab("stone_brick"))
        elif along % 20 == 3:
            t.set(x, WT + 2, z, LANTERN)
        return
    if d == 0:
        t.fill(x, 1, z, x, G + 3, z, SB)
        t.set(x, G + 4, z, stair("stone_brick", inn))
        if pier:
            t.fill(x, G + 4, z, x, WT - 1, z, SB)
        elif q in (0, 3):
            t.set(x, WT - 3, z, stair("stone_brick", inn, "top"))
            t.fill(x, WT - 2, z, x, WT - 1, z, SB)
        else:
            t.set(x, WT - 1, z, SB)
        t.set(x, WT, z, PAVE.stone(x, z))
        return
    t.fill(x, 1, z, x, WT, z, SB)
    t.set(x, WT, z, PAVE.stone(x, z))
    if d == 1 and b in (0, 9):                              # 두 아치 사이 긴 화살 구멍
        t.fill(x, G + 7, z, x, G + 9, z, pane("iron_bars"))
        D.put(t, x + (side == "east") - (side == "west"), G + 6, z + (side == "south") - (side == "north"), slab("stone_brick", "top"))
    if d == 5:
        t.set(x, WT + 1, z, SWALL)
        if b == 9:
            t.set(x, WT + 2, z, LANTERN)
        if not pier:                                        # 안쪽 면의 얕은 아치 벽감
            q = (b - 6) % 10
            h = G + 11 if q in (0, 7) else G + 12 if q in (1, 6) else G + 13
            t.fill(x, G + 1, z, x, h, z, AIR)
            if q in (0, 1, 6, 7):
                t.set(x, h, z, stair("stone_brick", left if q < 2 else D.OPP[left], "top"))


def hoarding(t, a0, a1, side):
    """성벽 위에 덧댄 나무 회랑: 벽 바깥으로 매달린 판자 방과 작은 지붕"""
    for a in range(a0, a1 + 1):
        def P(o):
            return {"west": (15 - o, a), "east": (SX - 16 + o, a), "south": (a, SZ - 16 + o), "north": (a, 15 - o)}[side]
        lo = "north" if side in ("west", "east") else "west"
        post = (a - a0) % 4 == 0
        end = a in (a0, a1)
        x, z = P(1)
        t.set(x, WT, z, log("stripped_spruce_log", "x" if side in ("west", "east") else "z"))
        t.set(x, WT + 1, z, log("stripped_dark_oak_log") if post else mc("spruce_planks"))
        t.set(x, WT + 2, z, log("stripped_dark_oak_log") if post else mc("spruce_trapdoor", facing=side, half="top", open=True, powered=False, waterlogged=False))
        t.set(x, WT + 3, z, log("stripped_dark_oak_log") if post else mc("spruce_planks"))
        if post:
            t.set(x, WT - 1, z, stair("spruce", FACE[side], "top"))
        x, z = P(0)
        t.fill(x, WT + 1, z, x, WT + 3, z, mc("spruce_planks") if end else AIR)
        x, z = P(-1)
        t.set(x, WT + 1, z, log("stripped_dark_oak_log") if post else AIR)
        t.set(x, WT + 2, z, log("stripped_dark_oak_log") if post else AIR)
        t.set(x, WT + 3, z, log("stripped_dark_oak_log", "z" if side in ("west", "east") else "x"))
        for o, y, st in ((2, 3, stair("dark_oak", FACE[side])), (1, 4, stair("dark_oak", FACE[side])), (0, 5, slab("dark_oak")), (-1, 4, stair("dark_oak", side)),
                         (-2, 3, stair("dark_oak", side)), (0, 4, mc("dark_oak_planks"))):
            x, z = P(o)
            t.set(x, WT + y, z, st)


def walls(t):
    for x in range(SX):
        for z in range(SZ):
            off = min(x, SX - 1 - x, z, SZ - 1 - z)
            along = x if min(z, SZ - 1 - z) == off else z
            if 4 <= off <= 14:                              # 해자
                t.fill(x, 1, z, x, 1, z, SB)
                t.fill(x, 2, z, x, G - 1, z, WATER)
                t.set(x, G, z, AIR)
                v = PAVE.a(x, 0, z)
                if off == 14 or off == 4 or (off == 5 and v > 0.5) or (off == 6 and v > 0.68):
                    bank = off < 14 and v > 0.45                # 바깥 둑은 풀과 돌이 섞인 물가
                    t.fill(x, 1, z, x, G, z, SB if off == 14 else mc("mossy_cobblestone") if v < 0.55 else mc("cobblestone"))
                    if bank:
                        t.set(x, G, z, GRASS if v < 0.66 else mc("gravel"))
                elif PAVE.b(x, 0, z) > 0.74 and off < 12:
                    t.set(x, G, z, mc("lily_pad"))
            if 15 <= off <= 21:
                side = "north" if z == off else "south" if SZ - 1 - z == off else "west" if x == off else "east"
                wall_cell(t, x, z, off - 16, along, side)
    for x in range(IN, SX - IN):                            # 안쪽 성벽 (바깥쪽이 남쪽 마을을 본다)
        for d in range(-1, 6):
            wall_cell(t, x, IZ + 3 - d, d, x, "south")
    for x in (IN - 1, SX - IN):                             # 안쪽 성벽 위 길이 옆 성벽 길과 이어지는 자리
        for y in (WT + 1, WT + 2):
            t.fill(x, y, IZ - 1, x, y, IZ + 1, AIR)
    for side, spans in (("west", ((48, 64), (126, 142), (182, 198))), ("east", ((66, 82), (126, 142), (182, 198))), ("south", ((38, 54), (140, 156))),
                        ("north", ((56, 72), (122, 138)))):
        for a0, a1 in spans:
            hoarding(t, a0, a1, side)
    w, e, n, s_, q = 19, SX - 20, 19, SZ - 20, WT - G
    # 귀퉁이 큰 탑 넷 (북쪽 둘은 윗성 높이에 마당 문)
    round_tower(t, w, n, 9.5, 31, 18, (UP, q, 24), ((1, 0, q), (0, 1, q), (1, 1, UP)))
    round_tower(t, e, n, 9.5, 31, 18, (UP, q, 24), ((-1, 0, q), (0, 1, q), (-1, 1, UP)))
    round_tower(t, w, s_, 9.5, 31, 18, (8, q, 24), ((1, 0, q), (0, -1, q), (1, -1, 0)), lad=1)
    round_tower(t, e, s_, 9.5, 31, 18, (8, q, 24), ((-1, 0, q), (0, -1, q), (-1, -1, 0)), lad=1)
    # 안쪽 성벽 끝 탑 둘, 가로 길 끝 탑 둘
    for cx, a in ((w, 1), (e, -1)):
        round_tower(t, cx, IZ, 8, 27, 15, (8, q), ((0, 1, q), (0, -1, q), (a, 0, q)))
        round_tower(t, cx, PZ, 7.4, 25, 14, (8, q), ((0, 1, q), (0, -1, q), (a, 0, 0)))
        # 사다리 벽(북쪽)이 문과 겹치므로 사다리는 문 반대 벽으로 옮긴다
        for cz in (IZ, PZ):
            r = 8 if cz == IZ else 7.4
            lz = cz - int(r - 1.7)
            for y in range(G + 1, G + q + 1):
                t.set(cx, y, lz, OAK if y - G in (8, q) else AIR)
                lx = cx - a * int(r - 1.7)
                t.set(lx, y, cz, LAD["east" if a > 0 else "west"])
                t.set(lx - a, y, cz, SB)


def gatehouse(wt, outer=True):
    """성문 (작은 좌표: 가운데 x=59, 벽 몸통 z 132~136, 남쪽이 바깥). wt: 성벽 위 길 높이. outer: 도개교와 벽 계단까지"""
    SX, SZ, C = 119, 154, 59
    WT = wt
    t = Build(SX, SY, SZ)
    z0, z1 = 129, 138
    for x in range(47, 72):                                 # 해자 둑과 겹치는 바닥
        t.fill(x, 0, z0, x, G, z1, SB)
    for x0 in (47, 63):
        square_tower(t, x0, z0, x0 + 8, z1, G, WT + 11, floors=(G + 8, WT) if outer else (WT,), step=2)
        t.set(x0 + 5, G + (7 if outer else 9), 133, HANG)
        t.set(x0 + 5, WT - 1, 133, HANG)
        t.set(x0 + 5, WT + 10, 133, HANG)
        for y in range(G + 1, WT + 1):
            t.set(x0 + 4, y, z0 + 1, LAD["south"])
    # 가운데: 아치 통로 위 방
    t.fill(56, G + 1, z0 + 1, 62, WT + 4, z1 - 1, SB)
    t.fill(56, G + 1, z0 + 1, 62, G + 7, z1 - 1, AIR)
    t.fill(56, WT + 1, z0 + 2, 62, WT + 3, z1 - 2, AIR)
    t.fill(56, WT, z0 + 2, 62, WT, z1 - 2, PA)
    for z in range(z0 + 1, z1):
        for x, y, f in ((56, G + 6, "west"), (57, G + 7, "west"), (62, G + 6, "east"), (61, G + 7, "east")):
            t.set(x, y, z, stair("stone_brick", f, "top"))
        t.set(56, G + 7, z, SB)
        t.set(62, G + 7, z, SB)
    for z in (z0 + 1, z1 - 1):
        D.stair_ring(t, 56, WT - 1, z0, 62, z1, "stone_brick", "top", True, True) if z == z0 + 1 else None
        t.fill(56, WT + 4, z, 62, WT + 4, z, SB)
        for x in range(56, 63):
            t.set(x, WT + 5, z, SB)
            if x % 3 != 1:
                t.set(x, WT + 6, z, SB)
                t.set(x, WT + 7, z, slab("stone_brick"))
    for x in range(57, 62):                                 # 올려 둔 쇠창살 문
        t.fill(x, G + 6, z1 - 2, x, G + 7, z1 - 2, pane("iron_bars"))
    # 통로 바닥과 등불, 성벽 위 길 연결
    t.fill(56, G, z0, 62, G, z1, PA)
    t.fill(59, G, z0, 59, G, z1, SB)
    t.set(59, G + 7, 131, HANG)
    t.set(59, G + 7, 135, HANG)
    t.set(59, WT + 3, 133, HANG)
    t.set(59, WT + 4, 133, SB)
    for x in (47, 55, 63, 71):
        t.fill(x, WT + 1, 133, x, WT + 3, 135, AIR)
    for x0 in (47, 63):                                     # 통로 옆 경비실 문
        ox = 55 if x0 == 47 else 63
        t.fill(ox, G + 1, 133, ox, G + 2, 133, AIR)
        t.set(x0 + (1 if x0 == 47 else 7), G + 1, 136, mc("barrel", facing="up", open=False))
        t.set(x0 + (1 if x0 == 47 else 7), G + 1, 135, mc("smithing_table"))
    # 깃발과 간판
    for x in (51, 67):
        for z, f in ((z1 + 1, "south"), (z0 - 1, "north")):
            for y in ((G + 11, G + 15) if outer else (G + 5, G + 13)):
                t.set(x, y, z, mc("red_wall_banner", facing=f))
    for z, f, l in ((z1, "south", ["", "스폰 성" if outer else "본성", "어서 오세요", ""]), (z0, "north", ["", "스폰 성", "안녕히 가세요", ""])):
        for x in (58, 59, 60):
            t.set(x, G + 8, z, mc("dark_oak_wall_sign", facing=f, waterlogged=False), sign_nbt(l if x == 59 else ["", "- - - - -", "", ""], "yellow"))
    if not outer:
        return t
    # 도개교: 해자 위 나무 다리 + 사슬
    for z in range(z1 + 1, SZ):
        for x in range(55, 64):
            if z <= SZ - 5:
                t.set(x, G, z, log("stripped_dark_oak_log", "x") if x in (55, 63) or (z - z1) % 4 == 0 else mc("spruce_planks"))
                if x in (55, 63):
                    t.set(x, G + 1, z, fence("dark_oak"))
            else:
                t.set(x, G, z, PA if x in (55, 63) else mc("dirt_path"))
    for x in (55, 63):
        for i in range(8):
            t.set(x, G + 9 - i, z1 + 1 + i, CHAIN)          # 계단처럼 이어진 사슬
            if i < 7:
                t.set(x, G + 9 - i, z1 + 2 + i, mc("iron_chain", axis="z", waterlogged=False))
        for z in (z1 + 1, SZ - 5):
            t.fill(x, G + 1, z, x, G + 2, z, SB)
            t.set(x, G + 3, z, LANTERN)
    # 성벽 위로 오르는 돌계단 (성문 양옆)
    for m in (0, 1):
        X = lambda v: SX - 1 - v if m else v
        for i in range(WT - G):
            for z in (130, 131):
                t.fill(X(46 - WT + G + i), G + 1, z, X(46 - WT + G + i), G + i, z, SB) if i else None
                t.set(X(46 - WT + G + i), G + 1 + i, z, stair("stone_brick", "west" if m else "east"))
                t.fill(X(46 - WT + G + i), G + 2 + i, z, X(46 - WT + G + i), G + 5 + i, z, AIR)
        for z in (130, 131):
            t.fill(X(46), G + 1, z, X(46), WT, z, SB)
        t.set(X(45), WT + 1, 132, AIR)
        t.set(X(46), WT + 1, 132, AIR)
        t.set(X(46), WT + 1, 130, SWALL)
    return t


# ---------------------------------------------------------------- 본성
def arch_window(t, cells, y0, y1, st):
    """cells: 가로로 늘어선 칸 목록(가운데가 가장 높다)"""
    n = len(cells)
    for i, (x, z) in enumerate(cells):
        t.fill(x, y0, z, x, y1 - (1 if n > 1 and i in (0, n - 1) else 0), z, st)


def keep():
    """본성 가운데 몸체 (작은 좌표: 가운데 x=59)"""
    C = 59
    t = Build(119, SY - UP, 70)
    # ---- 기단
    t.fill(36, 1, 21, 82, F, 55, SB)
    t.ring(36, F, 21, 82, 55, PA)
    for i in range(3):                                      # 앞 큰 계단 (양옆 난간 받침)
        t.fill(52, G + 1, 56 + i, 66, G + 3 - i, 56 + i, SB)
        t.fill(52, G + 3 - i, 56 + i, 66, G + 3 - i, 56 + i, stair("stone_brick", "north"))
    for x in (51, 67):
        t.fill(x, G + 1, 56, x, F, 58, SB)
        t.set(x, F + 1, 58, CSB)
        t.set(x, F + 2, 58, LANTERN)
        t.set(x, F + 1, 57, slab("stone_brick"))
        t.set(x, F + 1, 56, slab("stone_brick"))
    # ---- 몸체 (벽 두 겹, 지붕까지 21칸)
    X0, X1, Z0, Z1, T = 41, 77, 26, 52, F + 21
    t.fill(X0, F + 1, Z0, X1, T, Z1, KW)
    t.fill(X0 + 2, F + 1, Z0 + 2, X1 - 2, F + 14, Z1 - 2, AIR)
    t.fill(X0 + 2, F + 16, Z0 + 2, X1 - 2, F + 20, Z1 - 2, AIR)
    t.fill(X0 + 2, F + 15, Z0 + 2, X1 - 2, F + 15, Z1 - 2, OAK)
    t.ring(X0, F + 15, Z0, X1, Z1, SB)
    a, b, c, d = X0 - 1, Z0 - 1, X1 + 1, Z1 + 1             # 처마 총안
    for x in range(a, c + 1):
        for z, f in ((b, "south"), (d, "north")):
            if x % 2:
                t.set(x, T - 2, z, stair("stone_brick", f, "top"))
            t.set(x, T - 1, z, SB)
            t.fill(x, T, z, x, T + 1, z, SB)
            if x % 4 < 2:
                t.set(x, T + 2, z, SB)
                t.set(x, T + 3, z, slab("stone_brick"))
    for z in range(b, d + 1):
        for x, f in ((a, "east"), (c, "west")):
            t.set(x, T - 1, z, stair("stone_brick", f, "top"))
            t.fill(x, T, z, x, T + 1, z, SB)
            if z % 4 < 2:
                t.set(x, T + 2, z, SB)
                t.set(x, T + 3, z, slab("stone_brick"))
    t.fill(X0, T, Z0, X1, T, Z1, PA)
    t.ring(X0, T, Z0, X1, Z1, SB)
    # 옆벽: 버팀 기둥과 색유리 창
    for z in (31, 36, 41, 46):
        for x in (X0 - 1, X1 + 1):
            t.fill(x, F + 1, z, x, F + 13, z, SB)
            t.set(x, F + 14, z, stair("stone_brick", "east" if x < C else "west"))
    cols = ("blue", "red", "blue")
    for z, col in zip((33, 38, 43), cols):
        for x in (X0, X1):
            inner = x + 1 if x == X0 else x - 1
            arch_window(t, [(x, z), (x, z + 1)], F + 5, F + 12, mc(col + "_stained_glass"))
            t.fill(inner, F + 5, z, inner, F + 12, z + 1, AIR)
            arch_window(t, [(x, z), (x, z + 1)], F + 17, F + 19, pane())
            t.fill(inner, F + 17, z, inner, F + 19, z + 1, AIR)
    for x in (48, 53, 65, 70):                              # 뒷벽 (북쪽) 창
        t.fill(x, F + 6, Z0, x, F + 12, Z0, mc("light_blue_stained_glass"))
        t.fill(x, F + 6, Z0 + 1, x, F + 12, Z0 + 1, AIR)
    # ---- 앞면: 큰 문, 둥근 창, 세로 기둥
    for x in (47, 53, 65, 71):                              # 두 단으로 물러나는 버팀벽 + 꼭대기 작은 첨탑
        t.fill(x, F + 1, Z1 + 1, x, T - 1, Z1 + 1, SB)
        t.fill(x, F + 1, Z1 + 2, x, F + 11, Z1 + 2, SB)
        t.set(x, F + 12, Z1 + 2, stair("stone_brick", "north"))
        t.fill(x, T, Z1 + 1, x, T + 3, Z1 + 1, SB)
        t.set(x, T + 4, Z1 + 1, CSB)
        t.fill(x, T + 5, Z1 + 1, x, T + 6, Z1 + 1, SWALL)
        t.set(x, T + 7, Z1 + 1, ROD)
    for x in range(-4, 5):                                  # 겹겹이 물러나는 뾰족 아치 문
        ax = abs(x)
        hole = 7 - ax if ax <= 2 else 0
        for y in range(1, 13):
            p = C + x
            if y <= hole:
                t.fill(p, F + y, Z1 - 1, p, F + y, Z1 + 2, AIR)
                continue
            if ax <= 3 and y <= 10 - ax:
                t.set(p, F + y, Z1 + 1, PA)
            if (ax >= 3 and y <= 6) or (ax <= 4 and 9 - ax < y <= 11 - ax):
                t.set(p, F + y, Z1 + 2, SB)
        if ax:
            t.set(C + x, F + 12 - ax, Z1 + 2, stair("stone_brick", "east" if x < 0 else "west"))
        if ax in (1, 2):
            t.set(C + x, F + hole, Z1 + 1, stair("stone_brick", "west" if x < 0 else "east", "top"))
    t.set(C, F + 12, Z1 + 2, CSB)
    t.set(C, F + 13, Z1 + 2, SWALL)
    t.set(C, F + 14, Z1 + 2, ROD)
    for x in (C - 4, C + 4):                                # 문 양옆 등불
        t.set(x, F + 4, Z1 + 3, HANG)
        t.set(x, F + 5, Z1 + 3, stair("stone_brick", "north", "top"))
    # 지붕 앞 박공: 장미창
    for i in range(-6, 7):
        h = 12 - abs(i) * 3 // 2
        t.fill(C + i, T, Z1 - 1, C + i, T + h, Z1, KW)
        for z in (Z1 - 2, Z1 - 1, Z1, Z1 + 1):
            if i:
                t.set(C + i, T + h + 1, z, stair("stone_brick", "east" if i < 0 else "west"))
                if h < 12 - (abs(i) - 1) * 3 // 2 - 1:
                    t.set(C + i, T + h + 1, z, SB)
                    t.set(C + i, T + h + 2, z, stair("stone_brick", "east" if i < 0 else "west"))
            else:
                t.set(C, T + h + 1, z, SB)
    t.set(C, T + 14, Z1, CSB)
    t.set(C, T + 15, Z1, SWALL)
    t.set(C, T + 16, Z1, ROD)
    for x in range(-4, 5):
        for y in range(-4, 5):
            q = math.hypot(x, y)
            if q <= 3.4:
                col = "yellow" if q < 1.2 else "red" if q < 2.3 else "blue"
                t.set(C + x, T + 5 + y, Z1, mc(col + "_stained_glass"))
                t.set(C + x, T + 5 + y, Z1 - 1, mc("sea_lantern") if q < 1.2 else SB)
            elif q <= 4.3:
                D.put(t, C + x, T + 5 + y, Z1 + 1, SB)
    for x in (50, 59, 68):                                  # 2층 앞 창
        arch_window(t, [(x - 1, Z1), (x, Z1), (x + 1, Z1)], F + 17, F + 19, pane())
        t.fill(x - 1, F + 17, Z1 - 1, x + 1, F + 19, Z1 - 1, AIR)
    for x in (50, 68):                                      # 문 양옆 긴 깃발 (양털 띠)
        t.fill(x - 1, F + 5, Z1 + 1, x + 1, F + 13, Z1 + 1, mc("red_wool"))
        t.fill(x, F + 6, Z1 + 1, x, F + 12, Z1 + 1, mc("yellow_wool"))
        t.set(x - 1, F + 5, Z1 + 1, AIR)
        t.set(x + 1, F + 5, Z1 + 1, AIR)
        t.set(x, F + 4, Z1 + 1, mc("red_wool"))
    # ---- 네 귀퉁이 탑
    for x0, z0, h in ((37, 46, 31), (73, 46, 31), (37, 22, 40), (73, 22, 28)):
        square_tower(t, x0, z0, x0 + 8, z0 + 8, F, F + h, floors=(F + 8, F + 15, F + 21), step=2, col="blue", w=KW)
        lx, lz = x0 + 4, z0 + 7 if z0 > 40 else z0 + 1
        for y in range(F + 1, F + h - 3):
            t.set(lx, y, lz, LAD["north" if z0 > 40 else "south"])
        for f in (F + 7, F + 14, F + 20, F + h - 1):
            t.set(x0 + 2, f, z0 + 4, HANG)
        # 큰 홀 / 2층 / 지붕 마당 쪽 문
        ix = x0 + 8 if x0 < C else x0
        for y in (F, F + 15, F + 21):
            t.fill(ix, y + 1, z0 + 4, ix, y + 2, z0 + 4, AIR)
        t.fill(ix + (1 if x0 < C else -1), F + 22, z0 + 4, ix, F + 23, z0 + 4, AIR)      # 문 앞에 내려온 창대를 치운다
    # ---- 가운데 큰 탑 (지붕 위)
    square_tower(t, 51, 27, 67, 43, T, T + 35, floors=(T + 10, T + 19), step=2, w=KW)
    t.fill(52, T + 1, 28, 66, T + 9, 42, AIR)
    t.fill(58, T + 1, 43, 60, T + 3, 43, AIR)               # 지붕 마당으로 나가는 문
    for x in (57, 61):
        t.fill(x, T + 1, 44, x, T + 3, 44, SB)
    t.fill(57, T + 4, 44, 61, T + 4, 44, SB)
    for y in range(F + 16, T + 20):                         # 2층 -> 탑 꼭대기 방 사다리
        t.set(C, y, 28, LAD["south"])
        t.set(C, y, 27, KW)
    for x, z in ((55, 31), (63, 31), (55, 39), (63, 39)):
        t.set(x, T + 9, z, HANG)
        t.set(x, T + 18, z, HANG)
        t.set(x, T + 34, z, HANG)
    for y in list(range(T + 13, T + 17)) + list(range(T + 22, T + 26)):
        for x in (51, 67):
            for z in (32, 38):
                t.set(x, y, z, pane())
        for z in (27, 43):
            for x in (56, 62):
                t.set(x, y, z, pane())
    core = lambda x, z: 51 <= x <= 67 and 27 <= z <= 43      # 큰 탑 네 귀퉁이에 매달린 작은 탑
    for x, z in ((50, 26), (68, 26), (50, 44), (68, 44)):
        turret(t, x, z, T + 26, 2.6, 13, 13, core)
    hall(t)
    # 양쪽 날개 건물로 가는 문 (홀 옆벽, 2층 계단 밑)
    for x in (41, 42, 76, 77):
        t.fill(x, F + 1, 38, x, F + 4, 39, AIR)
        t.fill(x, F + 5, 38, x, F + 5, 39, SB)
    return t


def hall(t):
    """큰 홀 (x 43~75, z 28~50, 높이 14) 와 2층"""
    C, SX = 59, 119
    # 바닥: 짙은 판 바탕에 밝은 테두리, 붉은 융단 길
    t.fill(43, F, 28, 75, F, 50, PA)
    for x0, z0, x1, z1 in ((46, 31, 72, 50),):
        t.ring(x0, F, z0, x1, z1, PD)
    for x in (55, 63):
        t.fill(x, F, 34, x, F, 54, PD)
    t.fill(57, F + 1, 34, 61, F + 1, 52, mc("red_carpet"))
    for x in (57, 61):
        t.fill(x, F + 1, 34, x, F + 1, 52, mc("yellow_carpet"))
    # 기둥 두 줄 + 들보 아치
    for x in (50, 68):
        for z in (33, 38, 43, 48):
            t.ring(x - 1, F + 1, z - 1, x + 1, z + 1, stair("stone_brick", "north"))
            for dx, dz, f in ((-1, 0, "east"), (1, 0, "west"), (0, -1, "south"), (0, 1, "north")):
                t.set(x + dx, F + 1, z + dz, stair("stone_brick", f))
                t.set(x + dx, F + 13, z + dz, stair("stone_brick", f, "top"))
            for dx in (-1, 1):
                for dz in (-1, 1):
                    t.set(x + dx, F + 1, z + dz, slab("stone_brick"))
            t.fill(x, F + 1, z, x, F + 14, z, mc("polished_deepslate"))
            t.set(x, F + 1, z, CSB)
            t.set(x, F + 13, z, CSB)
        t.fill(x, F + 14, 28, x, F + 14, 50, SB)
    for z in (33, 38, 43, 48):
        t.fill(43, F + 14, z, 75, F + 14, z, log("stripped_dark_oak_log", "x"))
    # 샹들리에 넷
    for z in (35, 40, 45):
        t.fill(C, F + 11, z, C, F + 14, z, CHAIN)
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if abs(dx) + abs(dz) <= 2:
                    t.set(C + dx, F + 10, z + dz, slab("dark_oak", "top"))
                if abs(dx) + abs(dz) == 2 and 0 in (dx, dz):
                    t.set(C + dx, F + 9, z + dz, HANG)
    # 옥좌: 세 단 받침, 붉은 등받이
    t.fill(54, F + 1, 28, 64, F + 1, 32, SS)
    t.fill(54, F + 1, 33, 64, F + 1, 33, stair("smooth_quartz", "north"))
    t.fill(56, F + 2, 28, 62, F + 2, 30, SS)
    t.fill(56, F + 2, 31, 62, F + 2, 31, stair("smooth_quartz", "north"))
    t.fill(58, F + 2, 30, 60, F + 2, 30, mc("red_wool"))
    for x in (58, 60):
        t.fill(x, F + 3, 29, x, F + 5, 29, GOLD)
        t.set(x, F + 3, 30, stair("dark_oak", "west" if x == 58 else "east"))
        t.set(x, F + 6, 29, LANTERN)
    t.fill(C, F + 3, 29, C, F + 7, 29, mc("red_wool"))
    t.set(C, F + 3, 30, stair("dark_oak", "north"))
    t.set(C, F + 8, 29, GOLD)
    t.fill(56, F + 4, 28, 62, F + 12, 28, mc("red_wool"))   # 옥좌 뒤 긴 휘장
    t.fill(57, F + 5, 28, 61, F + 11, 28, mc("blue_wool"))
    t.fill(C, F + 6, 28, C, F + 10, 28, mc("yellow_wool"))
    t.fill(58, F + 8, 28, 60, F + 8, 28, mc("yellow_wool"))
    # 2층으로 오르는 계단 (양옆 벽을 따라)
    for m in (0, 1):
        X = lambda v: SX - 1 - v if m else v
        for i in range(15):
            z, y = 45 - i, F + 1 + i
            for x in (43, 44):
                t.set(X(x), y, z, stair("stone_brick", "north"))
                if i:
                    t.set(X(x), y - 1, z, stair("stone_brick", "south", "top"))
                t.fill(X(x), y + 1, z, X(x), min(y + 3, F + 20), z, AIR)
        t.set(X(43), F + 15, 30, OAK)
        for z in range(31, 36):                              # 뚫린 자리 난간
            t.set(X(45), F + 16, z, fence("dark_oak") if z > 31 else AIR)
        for x in (43, 44):
            t.set(X(x), F + 16, 36, fence("dark_oak"))
    # ---- 2층: 회의 탁자, 책장
    y = F + 16
    t.fill(54, y, 37, 64, y, 41, slab("dark_oak", "top"))
    t.fill(56, y + 1, 39, 62, y + 1, 39, mc("red_carpet"))
    for x in (55, 63):
        t.set(x, y + 1, 39, mc("white_candle", candles=3, lit=True, waterlogged=False))
    for x in range(55, 64, 2):
        t.set(x, y, 36, stair("spruce", "north"))
        t.set(x, y, 42, stair("spruce", "south"))
    for x0 in (48, 66):
        t.fill(x0, y, 29, x0 + 4, y + 2, 29, mc("bookshelf"))
    t.set(49, y, 47, mc("lectern", facing="north", has_book=False, powered=False))
    t.set(69, y, 47, mc("cartography_table"))
    for x in (50, 59, 68):
        for z in (33, 40, 47):
            t.set(x, F + 20, z, HANG)
    # 홀 옆 복도 등불, 손님 의자
    for x in (46, 72):
        for z in (36, 41, 46):
            t.fill(x, F + 12, z, x, F + 14, z, CHAIN)
            t.set(x, F + 11, z, HANG)
    for x, f in ((53, "west"), (65, "east")):
        for z in range(36, 47, 2):
            t.set(x, F + 1, z, stair("dark_oak", f))


# ---------------------------------------------------------------- 마을 거리
def street(t, x0, z0, x1, z1, y=G, rough=True):
    PAVE.street(t, x0, z0, x1, z1, y, rough)


def plaza(t):
    for x in range(C - 14, C + 15):
        for z in range(PZ - 14, PZ + 15):
            r = math.hypot(x - C, z - PZ)
            if r > 13.6:
                continue
            dx, dz = abs(x - C), abs(z - PZ)
            t.set(x, G, z, mc("polished_deepslate") if 12.5 < r or 6.4 < r <= 7.4 else mc("polished_andesite") if (dx == dz or dx == 0 or dz == 0) else PAVE.stone(x, z))
    # 세 단 분수
    for x in range(C - 6, C + 7):
        for z in range(PZ - 6, PZ + 7):
            r = math.hypot(x - C, z - PZ)
            if r <= 4.5:
                t.set(x, G - 1, z, SB)
                t.set(x, G, z, WATER)
            elif r <= 5.6:
                t.set(x, G, z, SB)
                t.set(x, G + 1, z, slab("smooth_stone"))
    Q, QS = mc("polished_diorite"), "polished_diorite"             # 가운데: 잘록한 기둥 위에 물그릇 둘
    for x in range(C - 4, C + 5):
        for z in range(PZ - 4, PZ + 5):
            dx, dz = x - C, z - PZ
            r = math.hypot(dx, dz)
            f = inward(dx, dz)
            if r < 1.5:
                t.fill(x, G - 1, z, x, G + 1, z, Q)
            elif r < 2.3:
                t.set(x, G, z, Q)
                t.set(x, G + 1, z, stair(QS, f))
            if r < 1.1:
                t.fill(x, G + 2, z, x, G + 3, z, mc("quartz_pillar", axis="y") if r == 0 else mc("diorite_wall", up=True, east="none", west="none", north="none", south="none", waterlogged=False))
            if r < 1.5:
                t.set(x, G + 4, z, Q)
            elif r < 2.5:
                t.set(x, G + 4, z, stair(QS, f, "top"))
            if r < 1.5:
                t.set(x, G + 5, z, WATER)
            elif r < 2.5:
                t.set(x, G + 5, z, Q)
            if 0 < r < 1.1:
                t.set(x, G + 7, z, stair(QS, f, "top"))
                t.set(x, G + 8, z, slab(QS))
    t.fill(C, G + 5, PZ, C, G + 7, PZ, mc("quartz_pillar", axis="y"))
    t.set(C, G + 8, PZ, mc("chiseled_quartz_block"))
    t.set(C, G + 9, PZ, LANTERN)
    # 의자와 등불
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        x, z = round(C + 9 * math.cos(a)), round(PZ + 9 * math.sin(a))
        ox, oz = math.cos(a), math.sin(a)
        f = ("east" if ox > 0 else "west") if abs(ox) > abs(oz) else ("south" if oz > 0 else "north")
        t.set(x, G + 1, z, stair("spruce", f))
        t.set(round(x - oz), G + 1, round(z + ox), mc("potted_red_tulip" if i % 2 else "potted_cornflower"))
    for dx in (-8, 8):
        for dz in (-8, 8):
            V.lamp(t, C + dx, PZ + dz, G + 1)


def wing(t, west):
    """본성 옆 날개 건물. 서쪽은 연회장, 동쪽은 대도서관. 뾰족한 긴 지붕, 바깥쪽 끝에 탑 둘."""
    X = lambda v: v if west else SX - 1 - v
    g, f = G + UP, G + UP + 3
    x0, x1, z0, z1 = 46, 78, 44, 64
    fl = lambda a, y0, za, b, y1, zb, st: t.fill(X(a), y0, za, X(b), y1, zb, st)
    fl(43, G, 40, 78, f, 68, SB)                             # 기단
    for z in (40, 68):
        fl(43, f, z, 78, f, z, PA)
    fl(43, f, 40, 43, f, 68, PA)
    fl(x0, f + 1, z0, x1, f + 14, z1, KW)
    fl(x0 + 1, f + 1, z0 + 1, x1 - 1, f + 14, z1 - 1, AIR)
    fl(x1, f + 1, z0 + 1, x1, f + 13, z1 - 1, AIR)
    fl(x0 + 1, f, z0 + 1, x1, f, z1 - 1, PA)
    for z in (z0, z1):
        s = -1 if z == z0 else 1
        out, fin = ("north", "south") if s < 0 else ("south", "north")
        for x in range(53, 78, 5):                           # 두 단 버팀벽 + 작은 첨탑, 사이마다 뾰족한 색유리 창
            fl(x, f + 1, z + s, x, f + 14, z + s, SB)
            fl(x, f + 1, z + 2 * s, x, f + 7, z + 2 * s, SB)
            t.set(X(x), f + 8, z + 2 * s, stair("stone_brick", fin))
            t.set(X(x), f + 15, z + s, CSB)
            t.set(X(x), f + 16, z + s, SWALL)
            t.set(X(x), f + 17, z + s, SWALL)
            if x + 3 < 78:
                a, b = sorted((X(x + 1), X(x + 4)))
                col = ("red" if (x // 5) % 2 else "orange") if west else ("blue" if (x // 5) % 2 else "light_blue")
                fl(x + 2, f + 4, z, x + 3, f + 10, z, mc(col + "_stained_glass"))
                fl(x + 2, f + 8, z, x + 3, f + 8, z, mc("yellow_stained_glass" if west else "white_stained_glass"))
                t.set(a, f + 11, z + s, stair("stone_brick", "east"))
                t.set(b, f + 11, z + s, stair("stone_brick", "west"))
                t.fill(a + 1, f + 11, z + s, b - 1, f + 11, z + s, SB)
                t.fill(a + 1, f + 12, z + s, b - 1, f + 12, z + s, slab("stone_brick"))
                t.fill(a, f + 3, z + s, b, f + 3, z + s, stair("stone_brick", fin, "top"))
        fl(x0, f + 14, z, x1, f + 14, z, SB)
    lo, hi = sorted((X(x0), X(x1)))
    D.fine_roof(t, lo, hi, z0, z1, f + 14, "x", D.teal, "stone_brick", KW, "low", None, f + 15, 0)
    fl(x1, f + 15, z0 + 1, x1, f + 24, z1 - 1, KW)
    for x in range(55, 76, 5):                               # 지붕창
        dormer_wall = mc("quartz_bricks")
        for z, s in ((z0 + 2, -1), (z1 - 2, 1)):
            D.dormer(t, X(x), z, f + 17, "x", s, "warped", "stone_brick", dormer_wall, 3)
    for x in range(x0 + 2, x1 - 1, 3):                       # 용마루 장식
        t.set(X(x), f + 26, 54, SWALL)
    fl(x0, f + 17, 52, x0, f + 20, 56, mc("light_blue_stained_glass"))
    for x in range(53, 78, 5):                               # 지붕 들보와 매단 등불
        fl(x, f + 14, z0 + 1, x, f + 14, z1 - 1, log("stripped_dark_oak_log", "z"))
        fl(x, f + 15, 54, x, f + 23, 54, log("stripped_dark_oak_log"))
        fl(x, f + 19, 50, x, f + 19, 58, log("stripped_dark_oak_log", "z"))
        for z, d in ((z0 + 1, "north"), (z1 - 1, "south")):  # 벽 기둥과 들보 받침
            q = 1 if d == "north" else -1
            fl(x, f + 1, z, x, f + 13, z, log("stripped_dark_oak_log"))
            t.set(X(x), f + 13, z + q, stair("dark_oak", d, "top"))
            t.set(X(x), f + 13, z + 2 * q, stair("dark_oak", d, "top"))
            t.set(X(x), f + 12, z + q, stair("dark_oak", d, "top"))
            t.set(X(x), f + 13, z + q, mc("dark_oak_planks"))
        for z in (49, 54, 59):
            fl(x, f + 12, z, x, f + 13, z, CHAIN)
            t.set(X(x), f + 11, z, HANG)
    for tz in (40, 60):                                      # 바깥 끝 탑 둘
        a, b = sorted((X(42), X(50)))
        square_tower(t, a, tz, b, tz + 8, f, f + 24, floors=(f + 8, f + 16), step=2, col="blue", w=KW)
        lx = X(46)
        north = tz == 40
        for y in range(f + 1, f + 17):
            t.set(lx, y, tz + (1 if north else 7), LAD["south" if north else "north"])
        for y in (f + 7, f + 15, f + 23):
            t.set(X(44), y, tz + 4, HANG)
        t.fill(X(49), f + 1, tz + (8 if north else 0), X(48), f + 3, tz + (8 if north else 0), AIR)
    if west:                                                 # 연회장: 긴 식탁 셋
        for z in (49, 54, 59):
            fl(55, f + 1, z, 73, f + 1, z, slab("dark_oak", "top"))
            fl(55, f + 2, z, 73, f + 2, z, mc("red_carpet"))
            for x in range(56, 73, 4):
                t.set(X(x), f + 2, z, mc("cake", bites=0) if x % 8 else mc("white_candle", candles=3, lit=True, waterlogged=False))
            for x in range(55, 74):
                if x % 2:
                    t.set(X(x), f + 1, z - 1, stair("spruce", "north"))
                    t.set(X(x), f + 1, z + 1, stair("spruce", "south"))
        for z in range(50, 59):                              # 벽난로
            fl(47, f + 1, z, 47, f + 5, z, mc("bricks"))
        fl(47, f + 1, 52, 47, f + 3, 56, AIR)
        for z in (53, 55):
            t.set(X(47), f + 1, z, mc("campfire", facing="east", lit=True, signal_fire=False, waterlogged=False))
        fl(47, f + 6, 50, 47, f + 6, 58, SS)
    else:                                                    # 대도서관: 책장 골목
        for x in range(53, 74, 5):
            for a, b in ((46, 51), (57, 62)):
                fl(x, f + 1, a, x, f + 5, b, mc("bookshelf"))
                fl(x, f + 6, a, x, f + 6, b, slab("dark_oak"))
        fl(52, f + 1, 54, 74, f + 1, 54, mc("blue_carpet"))
        for x in range(55, 74, 5):
            t.set(X(x), f + 1, 47, mc("lectern", facing="south", has_book=False, powered=False))
            t.set(X(x), f + 1, 61, mc("lectern", facing="north", has_book=False, powered=False))
        t.set(X(49), f + 1, 54, mc("enchanting_table"))
        for z in (51, 57):
            fl(47, f + 1, z - 1, 47, f + 3, z + 1, mc("bookshelf"))
    fl(74, f, 53, 80, f, 54, PA)
    fl(75, f + 1, 53, 80, f + 4, 54, AIR)


def courtyard(t):
    """본성 앞마당: 가운데 길, 양쪽 산울타리 정원과 둥근 못"""
    g = G + UP
    street(t, C - 5, 74, C + 5, IZ - 6, g)
    for m in (0, 1):
        X = lambda v: SX - 1 - v if m else v
        a, b = sorted((X(28), X(92)))
        street(t, a, 71, b, 75, g)                           # 가로 길
        for x in range(56, 89):
            for z in range(77, 97):
                r = math.hypot(x - 72, z - 86.5)
                if r <= 4.4:
                    t.set(X(x), g - 1, z, SB)
                    t.set(X(x), g, z, WATER)
                elif r <= 5.6:
                    t.set(X(x), g, z, SB)
                    t.set(X(x), g + 1, z, slab("smooth_stone"))
                elif x in (56, 88) or z in (77, 96):
                    if not (68 <= x <= 76):
                        t.set(X(x), g + 1, z, HEDGE_F if (x + z) % 6 == 0 else HEDGE)
                elif r <= 8:
                    t.set(X(x), g, z, mc("dirt_path"))
        t.fill(X(72), g - 1, 86, X(72), g + 3, 87, CSB)
        t.fill(X(72), g + 4, 86, X(72), g + 4, 87, slab("smooth_stone"))
        for x in range(69, 76):                              # 울타리 사이로 들어가는 길
            t.fill(X(x), g, 76, X(x), g, 80, mc("dirt_path"))
        for x, z in ((60, 81), (84, 81), (60, 92), (84, 92)):
            cherry_tree(t, X(x), z, g + 1, 5, seed=x)
        for z in (78, 87, 96):
            V.lamp(t, X(90), z, g + 1)
        for x in (32, 50, 68):
            V.lamp(t, X(x), 71 if x == 32 else 76, g + 1)


def tree(t, cx, cz, y, seed=0, kind="oak"):
    D.big_tree(t, cx, cz, y, 1 + seed % 2, seed, kind)


def barracks():
    """기사 숙소: 돌벽 이층, 1층 무기 걸이와 식탁, 2층 침대 줄"""
    w, d = 17, 9
    b = shop("barracks", w, d)
    D.redo_roof(b, V.THEMES["barracks"], w, d)
    for x in (3, 7, 11, 15):                                 # 2층 침대 줄과 궤짝
        bed(b, x, 6, 3, "north", "blue")
        b.set(x + 1, 6, 2, mc("chest", facing="south", type="single", waterlogged=False))
    for y in range(1, 6):
        b.set(2, y, 6, LAD["east"])
    for x in (5, 12):
        b.set(x, 4, 5, HANG)
        b.set(x, 9, 5, HANG)
    b.fill(6, 1, 4, 11, 1, 4, slab("spruce", "top"))
    b.fill(6, 1, 3, 11, 1, 3, stair("spruce", "north"))
    b.fill(6, 1, 5, 11, 1, 5, stair("spruce", "south"))
    b.set(16, 1, 2, mc("smithing_table"))
    b.set(16, 1, 3, mc("grindstone", face="floor", facing="west"))
    b.set(16, 1, 7, mc("fletching_table"))
    b.set(16, 1, 6, mc("target", power=0))
    return b


def stable():
    """마구간: 앞이 트인 칸 다섯"""
    w, d = 17, 7
    b = shop("stable", w, d)
    D.redo_roof(b, V.THEMES["stable"], w, d)
    b.fill(2, 1, d, w - 1, 3, d, AIR)
    b.fill(2, 0, 2, w - 1, 0, d - 1, mc("coarse_dirt"))
    for x in range(1, w + 1, 4):
        b.fill(x, 1, 2, x, 1, d, fence("spruce") if 1 < x < w else log("stripped_oak_log"))
        b.fill(x, 1, d, x, 4, d, log("stripped_oak_log"))
    for x in range(2, w, 4):
        b.set(x, 1, d, fence("spruce"))
        b.set(x + 2, 1, d, fence("spruce"))
        b.set(x + 1, 1, d, mc("spruce_fence_gate", facing="south", in_wall=False, open=False, powered=False))
        b.set(x, 1, 2, mc("hay_block", axis="y"))
        b.set(x + 2, 1, 2, mc("water_cauldron", level=3))
        b.set(x + 1, 4, 4, HANG)
    return b


def upper_ward(t):
    """윗성 빈터: 서쪽 기사 숙소와 마구간, 동쪽 온실과 과수원, 본성 뒤 산책길"""
    g = G + UP
    paste_rot(t, barracks(), 3, 27, g, 77)
    paste_rot(t, stable(), 1, 45, g, 77)
    t.fill(39, g, 76, 44, g, 96, mc("coarse_dirt"))
    for z in (80, 92):
        V.lamp(t, 41, z, g + 1)
    # 온실: 유리벽과 유리 지붕
    x0, x1, z0, z1 = 141, 152, 78, 95
    t.fill(x0, g, z0, x1, g + 1, z1, SB)
    t.fill(x0 + 1, g, z0 + 1, x1 - 1, g, z1 - 1, PA)
    t.fill(x0 + 1, g + 1, z0 + 1, x1 - 1, g + 1, z1 - 1, AIR)
    for i in range(6):
        t.fill(x0 + i, g + 5 + i, z0, x1 - i, g + 5 + i, z1, AIR)
        for x in (x0 + i, x1 - i):
            t.fill(x, g + 5 + i, z0, x, g + 5 + i, z1, mc("glass"))
        for z in (z0, z1):
            t.fill(x0 + i, g + 5 + i, z, x1 - i, g + 5 + i, z, mc("glass"))
    t.ring(x0, g + 2, z0, x1, z1, mc("glass"))
    t.ring(x0, g + 3, z0, x1, z1, mc("glass"))
    t.ring(x0, g + 4, z0, x1, z1, log("stripped_oak_log", "x"))
    for z in (z0, 84, 89, z1):
        for x in (x0, x1):
            t.fill(x, g + 1, z, x, g + 4, z, log("stripped_oak_log"))
        for i in range(6):
            for x in (x0 + i, x1 - i):
                t.set(x, g + 5 + i, z, log("stripped_oak_log", "x"))
    t.fill(146, g + 1, z0, 147, g + 3, z0, AIR)
    for z in range(z0 + 2, z1 - 1):                          # 꽃 모판 두 줄
        for x in (142, 143, 144, 149, 150, 151):
            t.set(x, g + 1, z, mc("moss_block"))
            t.set(x, g + 2, z, mc(["flowering_azalea", "fern", "red_tulip", "allium", "azalea", "pink_tulip", "orange_tulip"][(x * 3 + z) % 7]))
    for z in (84, 89):
        t.set(146, g + 9, z, log("stripped_oak_log", "x"))
        t.set(147, g + 9, z, log("stripped_oak_log", "x"))
        for x in (145, 148):
            t.set(x, g + 9, z, log("stripped_oak_log", "x"))
        t.fill(146, g + 6, z, 146, g + 8, z, CHAIN)
        t.set(146, g + 5, z, HANG)
    # 과수원
    n = 0
    for x in (157, 163):
        for z in (80, 87, 94):
            tree(t, x, z, g + 1, seed=n, kind="oak" if n % 2 else "birch")
            n += 1
    for z in (83, 91):
        V.lamp(t, 160, z, g + 1)
    # 본성 뒤 산책길: 가로수와 긴 의자
    street(t, 23, 32, 25, 74, g)
    street(t, SX - 26, 32, SX - 24, 74, g)
    street(t, 24, 28, SX - 25, 31, g)
    for i, x in enumerate(range(36, 160, 10)):
        cherry_tree(t, x, 25, g + 1, 5, seed=i) if i % 2 else tree(t, x, 25, g + 1, seed=i)
    for i, x in enumerate((44, 54, 64, 130, 140, 150)):
        tree(t, x, 35, g + 1, seed=i + 1, kind="birch" if i % 2 else "oak")
    for x in range(41, 156, 10):
        V.lamp(t, x, 27, g + 1)
        t.fill(x + 1, g + 1, 27, x + 3, g + 1, 27, stair("spruce", "north"))


def cathedral(t):
    """대성당 (동쪽 마을, 정문은 남쪽 가로 길을 본다)"""
    x0, x1, z0, z1, cx = 143, 159, 113, 146, 151
    f = G + 1
    t.fill(x0 - 1, G, z0 - 1, x1 + 1, f, z1 + 1, SB)
    t.fill(x0, f + 1, z0, x1, f + 13, z1, KW)
    t.fill(x0 + 1, f + 1, z0 + 1, x1 - 1, f + 13, z1 - 1, AIR)
    quoins(t, x0, z0, x1, z1, f + 1, f + 12, SB)
    t.ring(x0, f + 13, z0, x1, z1, SB)
    D.fine_roof(t, z0, z1, x0, x1, f + 13, "z", "deepslate_tile", "stone_brick", KW, "steep", None, f + 14, 1)
    for z in range(z0 + 3, z1 - 7, 5):                       # 버팀벽, 공중 부벽, 색유리 긴 창
        for x, s, fc in ((x0, -1, "east"), (x1, 1, "west")):
            t.fill(x + s, f + 1, z, x + s, f + 11, z, SB)
            t.fill(x + 2 * s, G + 1, z, x + 2 * s, f + 7, z, SB)
            t.set(x + 2 * s, f + 8, z, stair("stone_brick", fc))
            t.set(x + s, f + 12, z, CSB)
            t.set(x + s, f + 13, z, SWALL)
            t.set(x + s, f + 14, z, SWALL)
            for k in (1, 4):
                t.set(x + s, f + 11, z + k, stair("stone_brick", "south" if k == 1 else "north"))
                t.set(x + s, f + 3, z + k, stair("stone_brick", fc, "top"))
            for k in (2, 3):
                t.set(x + s, f + 11, z + k, SB)
                t.set(x + s, f + 12, z + k, slab("stone_brick"))
                t.set(x + s, f + 3, z + k, stair("stone_brick", fc, "top"))
        for x in (x0, x1):
            for k, col in ((2, "red"), (3, "orange")):
                t.fill(x, f + 4, z + k, x, f + 10, z + k, mc(col + "_stained_glass"))
                t.set(x, f + 8, z + k, mc("yellow_stained_glass"))
        for x in (x0 + 4, x1 - 4):                           # 안 기둥
            t.fill(x, f + 1, z, x, f + 13, z, PD)
            t.set(x, f + 1, z, CSB)
        t.fill(x0 + 1, f + 13, z, x1 - 1, f + 13, z, log("stripped_dark_oak_log", "x"))
        t.fill(cx, f + 10, z, cx, f + 12, z, CHAIN)
        t.set(cx, f + 9, z, HANG)
    for x in range(-3, 4):                                   # 뒷벽 둥근 창
        for y in range(-3, 4):
            r = math.hypot(x, y)
            if r <= 3.3:
                t.set(cx + x, f + 9 + y, z0, mc(("yellow" if r < 1.2 else "red" if r < 2.3 else "blue") + "_stained_glass"))
    t.fill(x0 + 1, f, z0 + 1, x1 - 1, f, z1 - 1, PA)
    t.fill(cx - 1, f + 1, z0 + 6, cx + 1, f + 1, z1 + 5, mc("red_carpet"))
    t.fill(x0 + 5, f + 1, z0 + 1, x1 - 5, f + 1, z0 + 4, SS)  # 제단
    t.fill(x0 + 5, f + 1, z0 + 5, x1 - 5, f + 1, z0 + 5, stair("smooth_quartz", "north"))
    t.fill(cx - 1, f + 2, z0 + 2, cx + 1, f + 2, z0 + 2, mc("quartz_block"))
    t.set(cx, f + 3, z0 + 2, GOLD)
    for x in (cx - 1, cx + 1):
        t.set(x, f + 3, z0 + 2, mc("white_candle", candles=4, lit=True, waterlogged=False))
    for z in range(z0 + 9, z1 - 7, 2):                       # 긴 의자
        for a, b in ((x0 + 5, cx - 2), (cx + 2, x1 - 5)):
            t.fill(a, f + 1, z, b, f + 1, z, stair("dark_oak", "south"))
    # 앞 종탑
    square_tower(t, cx - 5, z1 - 5, cx + 5, z1 + 5, f, f + 31, floors=(f + 13, f + 22), step=3, w=KW)
    t.fill(cx - 1, f + 1, z1 - 5, cx + 1, f + 6, z1 - 5, AIR)
    t.fill(cx - 1, f + 1, z1 + 5, cx + 1, f + 6, z1 + 5, AIR)
    for x in (cx - 2, cx + 2):
        t.fill(x, f + 1, z1 + 6, x, f + 6, z1 + 6, SB)
    t.fill(cx - 2, f + 7, z1 + 6, cx + 2, f + 7, z1 + 6, SB)
    for i in (-2, -1, 1, 2):
        t.set(cx + i, f + 10 - abs(i), z1 + 6, stair("stone_brick", "east" if i < 0 else "west"))
    t.fill(cx - 1, f + 8, z1 + 6, cx + 1, f + 8, z1 + 6, SB)
    t.set(cx, f + 9, z1 + 6, CSB)
    t.set(cx, f + 10, z1 + 6, SWALL)
    keepout = lambda x, z: cx - 5 <= x <= cx + 5 and z1 - 5 <= z <= z1 + 5
    for x, z in ((cx - 6, z1 - 6), (cx + 6, z1 - 6), (cx - 6, z1 + 6), (cx + 6, z1 + 6)):
        turret(t, x, z, f + 23, 1.6, 10, 9, keepout)
    for y in range(f + 1, f + 23):
        t.set(cx + 4, y, z1, LAD["west"])
    for y in (f + 12, f + 21):
        t.set(cx - 2, y, z1, HANG)
    for w in (-2, -1, 0, 1, 2):                              # 종루는 네 면이 트여 있다
        for z in (z1 - 5, z1 + 5):
            t.fill(cx + w, f + 24, z, cx + w, f + 28, z, AIR)
        for x in (cx - 5, cx + 5):
            t.fill(x, f + 24, z1 + w, x, f + 28, z1 + w, AIR)
    t.fill(cx, f + 28, z1, cx, f + 30, z1, CHAIN)
    t.set(cx, f + 27, z1, mc("bell", attachment="ceiling", facing="north", powered=False))
    t.fill(cx - 3, G + 1, z1 + 6, cx + 3, G + 1, z1 + 6, AIR)
    t.fill(cx - 2, G + 1, z1 + 6, cx - 2, G + 7, z1 + 6, SB)
    t.fill(cx + 2, G + 1, z1 + 6, cx + 2, G + 7, z1 + 6, SB)
    t.fill(cx - 1, G + 1, z1 + 6, cx + 1, G + 1, z1 + 6, stair("stone_brick", "north"))
    street(t, cx - 3, z1 + 6, cx + 3, PZ - 4)


def windmill(t, cx, cz):
    """풍차: 둥근 돌탑 + 남쪽 날개 네 장"""
    top = 17
    for y in range(G + 1, G + top + 1):
        r = 5.6 - (y - G) * 0.11
        for x in range(cx - 6, cx + 7):
            for z in range(cz - 6, cz + 7):
                d = math.hypot(x - cx, z - cz)
                if d <= r:
                    k = y - G
                    t.set(x, y, z, (mc("cobblestone") if k <= 3 else log("stripped_spruce_log") if k in (8, 14) else mc("white_terracotta"))
                          if d > r - 1.3 else (mc("spruce_planks") if k in (8, 14) else AIR))
    for i in range(8):
        rr = 5.2 * (1 - i / 8) + 0.4
        disc = [(x, z, math.hypot(x - cx, z - cz)) for x in range(cx - 6, cx + 7) for z in range(cz - 6, cz + 7)]
        for x, z, d in disc:
            if d <= rr:
                t.set(x, G + top + 1 + i, z, mc("spruce_planks") if d > rr - 1.5 else AIR)
    hy, hz = G + 14, cz + 7
    for z in range(cz + 4, hz + 1):
        t.set(cx, hy, z, log("stripped_dark_oak_log", "z"))
    for dx, dy, sx, sy in ((1, 0, 0, 1), (-1, 0, 0, -1), (0, 1, -1, 0), (0, -1, 1, 0)):
        for k in range(1, 11):
            t.set(cx + dx * k, hy + dy * k, hz, OAK)
            if k >= 3:
                for w in (1, 2):
                    t.set(cx + dx * k + sx * w, hy + dy * k + sy * w, hz, mc("white_wool"))
    for w in (0,):
        t.fill(cx + 4, G + 1, cz + w, cx + 6, G + 2, cz + w, AIR)
    t.set(cx + 5, G + 3, cz, OAK)
    for y in range(G + 1, G + 15):
        t.set(cx - 2, y, cz, LAD["east"])
        t.fill(cx - 4, y, cz, cx - 3, y, cz, mc("spruce_planks") if y > G + 3 else mc("cobblestone"))
    for y in (G + 7, G + 13):
        t.set(cx, y, cz - 1, HANG)
    for x, z in ((cx, cz - 3), (cx + 1, cz - 3), (cx, cz + 3)):
        t.set(x, G + 1, z, mc("hay_block", axis="y"))


def field(t, x0, z0, x1, z1, crop):
    """울타리 친 밭. 가운데 물길"""
    t.ring(x0, G + 1, z0, x1, z1, fence("spruce"))
    mx = (x0 + x1) // 2
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            if x == mx:
                t.set(x, G, z, WATER)
            else:
                t.set(x, G, z, mc("farmland", moisture=7))
                t.set(x, G + 1, z, mc(crop, age=3 if crop == "beetroots" else 7))
    t.set(x1, G + 1, z0 + 2, mc("spruce_fence_gate", facing="east", in_wall=False, open=False, powered=False))


def put_house(t, n, k, x, z):
    paste_rot(t, D.cottage(Build, V.interior, bed, V.door, n), k, x, G, z)


SHOPS = [  # (가게, 폭, 깊이, 회전, x, z)   회전: 0 남쪽을 봄, 1 서쪽, 2 북쪽, 3 동쪽
    ("weapon", 13, 11, 1, 101, 174), ("armor", 13, 11, 1, 101, 189),        # 큰길 동쪽
    ("inn", 13, 11, 3, 80, 174), ("general", 13, 11, 3, 80, 189),           # 큰길 서쪽
    ("magic", 13, 11, 0, 114, 143), ("smith", 13, 11, 2, 116, 164),         # 동쪽 길
    ("flower", 13, 11, 0, 66, 143), ("food", 13, 11, 2, 64, 164),           # 서쪽 길
]


def stall(t, x0, z0, col, goods):
    """장터 노점: 앞으로 처진 줄무늬 차양, 상자와 통"""
    for x in (0, 2):
        t.fill(x, G + 1, 0, x, G + 3, 0, fence("spruce"))
        t.fill(x, G + 1, 2, x, G + 2, 2, fence("spruce"))
    for x in range(3):
        c = "white" if x == 1 else col
        t.set(x, G + 4, 0, mc(c + "_wool"))
        t.set(x, G + 4, 1, mc(c + "_wool"))
        t.set(x, G + 3, 2, mc(c + "_wool"))
        t.set(x, G + 4, 2, mc(c + "_carpet"))
        t.set(x, G + 1, 1, mc(goods[x], axis="y") if goods[x] == "hay_block" else mc(goods[x], bites=0) if goods[x] == "cake" else mc(goods[x]))
    t.set(1, G + 3, 1, HANG)
    t.set(1, G + 1, 0, mc("barrel", facing="up", open=False))
    t.set(1, G + 2, 0, mc("decorated_pot", facing="north", cracked=False, waterlogged=False))


def town(t):
    street(t, C - 3, 114, C + 3, SZ - 25, rough=False)                    # 큰길 (윗성 계단 -> 성문)
    street(t, 26, PZ - 3, SX - 27, PZ + 3, rough=False)                   # 가로 길 (동서 탑 사이)
    for m in (0, 1):
        X = lambda a, b: (SX - 1 - b, SX - 1 - a) if m else (a, b)
        for x0, x1, za, zb in ((26, 29, 114, PZ - 4), (26, 29, PZ + 4, 215), (58, 61, 114, PZ - 4), (58, 61, PZ + 4, 209)):
            a, b = X(x0, x1)
            street(t, a, za, b, zb)
        for x0, x1, za, zb in ((62, 93, 114, 117), (30, 93, 206, 209), (30, 93, 139, 141)):
            if x0 == 30 and za == 139:
                x0 = 62
            a, b = X(x0, x1)
            street(t, a, za, b, zb)
    plaza(t)
    for th, w, d, k, x, z in SHOPS:
        b = shop(th, w, d)
        ry = D.redo_roof(b, V.THEMES[th], w, d)
        if th == "smith":                                    # 화덕 굴뚝을 새 지붕 위까지 올린다
            hx, hz = [(q[0], q[2]) for q, st in shop(th, w, d).b.items() if q[1] > 12 and st[0].endswith(":campfire")][0]
            D.chimney(b, hx, hz, 5, ry + 1, "bricks")
        elif th in ("food", "inn", "general"):
            D.chimney(b, 3, 3, 5 * V.THEMES[th].get("stories", 1) + 1, ry + 1, "bricks" if th == "food" else "cobblestone", th != "general")
        paste_rot(t, b, k, x, G, z)
    n = 0
    M = lambda x, wd: SX - x - wd                            # 동쪽 거울 자리
    for m in (0, 1):                                         # 가게 뒤 골목의 집 (62..71)
        for z in (179, 188, 197):
            put_house(t, n, 3 if m else 1, M(62, 11) if m else 62, z)
            n += 1
    for z in (111, 121, 131, 141):                           # 북서 집 마을
        put_house(t, n, 1, 30, z)
        put_house(t, n + 1, 3, 47, z)
        n += 2
    for z in (165, 175, 185, 195):                           # 남동 집 마을
        put_house(t, n, 3, M(30, 11), z)
        put_house(t, n + 1, 1, M(47, 11), z)
        n += 2
    for x in (63, 73, 83):                                   # 윗성 앞 집 두 줄
        put_house(t, n, 0, x, 128)
        put_house(t, n + 1, 2, x, 117)
        n += 2
    # 집 사이 마당: 나무와 텃밭
    for i, z in enumerate((116, 136, 151)):
        cherry_tree(t, 43, z, G + 1, 5, seed=i)
    for z in (124, 143):
        field(t, 41, z, 46, z + 6, "carrots")
    for i, z in enumerate((170, 190)):
        cherry_tree(t, SX - 1 - 43, z, G + 1, 5, seed=i + 3)
    for z in (178, 197):
        field(t, SX - 1 - 46, z, SX - 1 - 41, z + 6, "potatoes")
    for m in (0, 1):
        for z in (181, 190, 199):
            a = 73
            for x in range(a, a + 5):
                t.set(SX - 1 - x if m else x, G + 1, z + 4, HEDGE_F if x % 2 else HEDGE)
    # 남서: 풍차와 밭, 헛간
    windmill(t, 38, 173)
    field(t, 47, 166, 56, 183, "wheat")
    field(t, 31, 185, 42, 203, "wheat")
    field(t, 45, 186, 56, 195, "beetroots")
    b = shop("barn", 9, 7)
    D.redo_roof(b, V.THEMES["barn"], 9, 7)
    paste_rot(t, b, 3, 47, G, 196)
    for x, z in ((44, 200), (44, 201), (45, 184), (46, 184)):
        t.set(x, G + 1, z, mc("hay_block", axis="y"))
    cathedral(t)
    # 동쪽 장터: 돌바닥에 노점 여섯
    street(t, 104, 119, 132, 137)
    goods = [["melon", "hay_block", "pumpkin"], ["melon", "iron_block", "pumpkin"], ["cake", "hay_block", "melon"],
             ["flowering_azalea", "moss_block", "azalea"], ["pumpkin", "gold_block", "melon"], ["hay_block", "cake", "hay_block"]]
    spots = [(107, 121, 0), (117, 121, 0), (127, 121, 0), (107, 133, 2), (117, 133, 2), (127, 133, 2)]
    spots += [(104, 145, 0), (88, 145, 0), (104, 169, 2), (88, 169, 2)]
    cols = ["red", "orange", "yellow", "lime", "blue", "purple"]
    for i, (x, z, k) in enumerate(spots):
        s = Build(3, G + 6, 3)
        stall(s, 0, 0, cols[i % 6], goods[i % 6])
        paste_rot(t, s, k, x, 0, z)
    for i, (x, z) in enumerate(((109, 147), (85, 147), (112, 169), (82, 169), (118, 128))):
        if i < 4:
            cherry_tree(t, x, z, G + 1, 5, seed=i)
        else:                                                # 장터 우물
            t.fill(x - 1, G, z - 1, x + 1, G + 1, z + 1, SB)
            t.fill(x, G - 1, z, x, G + 1, z, WATER)
            t.set(x, G - 2, z, SB)
            for a in (-1, 1):
                t.fill(x + a, G + 2, z, x + a, G + 3, z, fence("spruce"))
            t.fill(x - 1, G + 4, z - 1, x + 1, G + 4, z + 1, slab("dark_oak"))
    # 윗성으로 오르는 큰 계단
    for i in range(UP):
        z = 114 - i
        t.fill(C - 6, G + 1, z, C + 6, G + i, z, SB) if i else None
        t.fill(C - 6, G + 1 + i, z, C + 6, G + 1 + i, z, stair("stone_brick", "north"))
        for x in (C - 7, C + 7):
            t.fill(x, G + 1, z, x, G + 2 + i, z, SB)
            t.set(x, G + 3 + i, z, slab("stone_brick"))
    for x in (C - 7, C + 7):
        t.fill(x, G + 1, 115, x, G + 3, 115, CSB)
        t.set(x, G + 4, 115, LANTERN)
    # 길가 등불
    free = lambda x, z: t.get(x, G + 1, z) is None and t.get(x, G, z)[0].split(":")[1] in ("grass_block", "stone_bricks", "coarse_dirt", "gravel", "dirt_path", "mossy_cobblestone", "cobblestone", "andesite")
    for z in list(range(118, 146, 9)) + list(range(174, SZ - 26, 10)):
        for x in (C - 4, C + 4):
            if free(x, z):
                V.lamp(t, x, z, G + 1)
    for m in (0, 1):
        for x in range(32, 80, 12):
            for z in (PZ - 4, PZ + 4, 205, 210):
                q = SX - 1 - x if m else x
                if free(q, z):
                    V.lamp(t, q, z, G + 1)
        for x in (25, 57, 62):
            for z in list(range(119, 155, 10)) + list(range(168, 214, 10)):
                q = SX - 1 - x if m else x
                if free(q, z):
                    V.lamp(t, q, z, G + 1)
    # 성문 안쪽 빈터: 산울타리 화단과 나무
    for m in (0, 1):
        X = lambda v: SX - 1 - v if m else v
        for x in range(38, 78):
            for z in (212, 218):
                if x % 13:
                    t.set(X(x), G + 1, z, HEDGE_F if x % 6 == 0 else HEDGE)
        for i, x in enumerate((44, 57, 70)):
            cherry_tree(t, X(x), 215, G + 1, 5, seed=i)


def yards():
    """훈련장과 정원 (작은 좌표)"""
    t = Build(119, 30, 70)
    # ---- 서쪽: 기사 훈련장
    t.fill(20, G, 26, 34, G, 53, mc("coarse_dirt"))
    t.ring(20, G, 26, 34, 53, SB)
    t.ring(20, G + 1, 26, 34, 53, fence("dark_oak"))
    t.fill(26, G + 1, 53, 28, G + 1, 53, AIR)
    t.ring(23, G, 36, 31, 44, SS)                            # 대련장 선
    for x in (23, 27, 31):                                   # 과녁
        t.fill(x, G + 1, 28, x, G + 2, 28, mc("hay_block", axis="y"))
        t.set(x, G + 3, 28, mc("target", power=0))
    for x in (22, 32):                                       # 허수아비
        for z in (33, 47):
            t.set(x, G + 1, z, fence("spruce"))
            t.set(x, G + 2, z, mc("hay_block", axis="x"))
            t.set(x, G + 3, z, mc("carved_pumpkin", facing="east" if x < 27 else "west"))
    for x, z in ((21, 27), (33, 27), (21, 52), (33, 52), (21, 40), (33, 40)):
        t.fill(x, G + 1, z, x, G + 2, z, SB)
        t.set(x, G + 3, z, LANTERN)
    # ---- 동쪽: 왕의 정원
    for x in range(84, 99):
        for z in range(26, 54):
            if x in (84, 98) or z in (26, 53):
                t.set(x, G + 1, z, HEDGE_F if (x + z) % 6 == 0 else HEDGE)
    t.fill(90, G + 1, 53, 92, G + 1, 53, AIR)
    for x in range(85, 98):
        for z in range(27, 53):
            r = math.hypot(x - 91, z - 40)
            if r <= 3.4:
                t.set(x, G - 1, z, SB)
                t.set(x, G, z, WATER)
            elif r <= 4.5:
                t.set(x, G, z, SS)
            elif r <= 6 or abs(x - 91) <= 1:
                t.set(x, G, z, mc("dirt_path"))
    for x, z in ((87, 31), (95, 31), (87, 48), (95, 48)):
        cherry_tree(t, x, z, G + 1, 5, seed=x)
    for x, z, f in ((90, 39, "lily_pad"), (92, 41, "lily_pad")):
        t.set(x, G + 1, z, mc(f))
    for x, z in ((86, 40), (96, 40), (89, 34), (93, 46), (89, 50), (93, 29)):
        V.lamp(t, x, z, G + 1)
    for z in (36, 44):
        for x in range(86, 97):
            if t.get(x, G + 1, z) is None and t.get(x, G, z) is None:
                t.set(x, G + 1, z, mc(["red_tulip", "allium", "white_tulip", "cornflower"][(x // 2) % 4]))
    return t


def flowers(t):
    """풀밭: 이끼·거친 흙·풀숲·꽃을 덩어리로 심는다"""
    a, b = D.Noise((SX, 1, SZ), 6, 21), D.Noise((SX, 1, SZ), 3.2, 22)
    kinds = ["poppy", "oxeye_daisy", "cornflower", "dandelion", "azure_bluet", "allium"]
    for x in range(SX):
        for z in range(SZ):
            inside = IN <= x < SX - IN and IN <= z < SZ - IN
            g = G + UP if inside and z < IZ - 2 else G
            if t.get(x, g, z) != GRASS or t.get(x, g + 1, z) is not None:
                continue
            u, v = a(x, 0, z), b(x, 0, z)
            if v < 0.2:
                t.set(x, g, z, mc("coarse_dirt"))
            elif v > 0.8:
                t.set(x, g, z, mc("moss_block"))
            elif u > 0.66 and (x * 7 + z * 13) % 3:
                t.set(x, g + 1, z, mc(kinds[(x // 9 + z // 9 * 5) % 6]))
            elif u < 0.36 or v > 0.62:
                t.set(x, g + 1, z, mc("short_grass" if v > 0.35 else "fern" if u < 0.25 else "bush"))


# ---------------------------------------------------------------- 어두운 자리 밝히기 (몹이 생기지 않게)
GLOW = {"lantern": 15, "soul_lantern": 10, "campfire": 15, "lava_cauldron": 15, "blast_furnace": 13, "furnace": 13,
        "smoker": 13, "light": 12}
CLEAR = ("air", "light", "stairs", "slab", "glass", "pane", "bars", "fence", "_wall", "leaves", "water", "potted", "chain",
         "carpet", "sign", "banner", "ladder", "door", "lantern", "petals", "tulip", "poppy", "dandelion", "cornflower",
         "daisy", "bluet", "allium", "short_grass", "candle", "plate", "wheat", "carrots", "potatoes", "anvil", "chest",
         "lectern", "campfire", "cauldron", "bed", "cluster", "brewing", "enchant", "lily")
CLEAR += ("fern", "bush", "rod", "iron_bars")
NO_SPAWN = CLEAR + ("farmland", "dirt_path")


def light_up(t):
    """등불 빛이 전혀 닿지 않는 발 디딜 자리마다 보이지 않는 빛 블록(minecraft:light)을 놓는다."""
    name = {p: st[0].split(":")[1] for p, st in t.b.items()}
    nm = lambda p: name.get(p, "air")
    has = lambda n, ks: any(k in n for k in ks)
    lv = {}

    def spread(todo):
        while todo:
            nxt = []
            for p in todo:
                v = lv[p] - 1
                if v < 1:
                    continue
                for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                    q = (p[0] + a, p[1] + b, p[2] + c)
                    if t.inside(*q) and q[1] >= G - 1 and lv.get(q, 0) < v and has(nm(q), CLEAR):
                        lv[q] = v
                        nxt.append(q)
            todo = nxt
    src = [p for p, n in name.items() if n in GLOW]
    for p in src:
        lv[p] = GLOW[name[p]]
    spread(src)
    n = 0
    for x in range(SX):
        for z in range(SZ):
            for y in range(G + 1, SY - 1):
                p = (x, y, z)
                if lv.get(p, 0) == 0 and nm(p) in ("air", "short_grass", "fern", "bush") and nm((x, y + 1, z)) == "air" and not has(nm((x, y - 1, z)), NO_SPAWN):
                    t.set(x, y, z, mc("light", level=12, waterlogged=False))
                    name[p] = "light"
                    lv[p] = 12
                    spread([p])
                    n += 1
    print("빛 블록", n)


def castle():
    t = Build(SX, SY, SZ)
    ground(t)
    walls(t)
    town(t)
    y = yards()
    for (x, yy, z), st in y.b.items():                       # 훈련장은 서쪽 끝, 정원은 동쪽 끝으로
        t.set(x + (6 if x < 59 else 70), yy + UP, z + 16, st)
    courtyard(t)
    upper_ward(t)
    wing(t, True)
    wing(t, False)
    paste_rot(t, keep(), 0, 38, UP, 15)
    paste_rot(t, gatehouse(WT), 0, 38, 0, 91)
    t.fill(C - 12, G - 1, IZ - 5, C + 12, G + UP, IZ + 4, SB)
    paste_rot(t, gatehouse(WT - UP, outer=False), 0, 38, UP, IZ - 134)
    flowers(t)
    halls = ((81, 43, 113, 65), (47, 45, 78, 63), (116, 45, 147, 63), (144, 114, 158, 140))      # 실내에는 이끼와 금이 없다
    D.weather(t, lambda x, z: G + UP if IN <= x < SX - IN and IN <= z < IZ - 3 else G,
              lambda x, y, z: y < G + UP + 23 and any(a <= x <= c and b <= z <= d for a, b, c, d in halls))
    connect(t)
    D.shape_stairs(t)
    light_up(t)
    return t



# ---------------------------------------------------------------- 미리보기
V.COL.update({k: c for ks, c in (("tuff_bricks tuff_brick cobbled_deepslate", (92, 98, 92)), ("mossy_stone_bricks mossy_stone_brick mossy_cobblestone", (112, 122, 100)),
                                 ("cracked_stone_bricks andesite", (130, 130, 130)), ("gravel", (134, 128, 126)), ("coarse_dirt", (122, 88, 60)),
                                 ("polished_diorite quartz_bricks smooth_quartz quartz_pillar", (226, 224, 218)), ("dark_prismarine", (46, 98, 80)), ("warped warped_planks", (44, 118, 112)),
                                 ("waxed_oxidized_cut_copper", (80, 154, 128)), ("mushroom_stem", (204, 196, 186)), ("azalea_leaves bush fern short_grass", (100, 150, 66)),
                                 ("lily_pad", (40, 110, 50))) for k in ks.split()})
V.COL.update({
    "deepslate_bricks": (76, 76, 82), "deepslate_brick": (76, 76, 82), "polished_deepslate": (84, 84, 90),
    "dark_prismarine": (46, 104, 100), "red_carpet": (170, 40, 36), "yellow_carpet": (248, 198, 40),
    "coarse_dirt": (122, 88, 60), "target": (226, 180, 170), "carved_pumpkin": (210, 130, 30), "mushroom_stem": (206, 198, 186),
    "smooth_quartz": (236, 232, 226), "blue_stained_glass": (60, 90, 190), "red_stained_glass": (190, 50, 50),
    "yellow_stained_glass": (240, 210, 80), "light_blue_stained_glass": (130, 190, 230), "iron_chain": (70, 76, 90),
    "oak_leaves": (78, 128, 48), "birch_leaves": (120, 150, 72), "glass": (206, 232, 238), "cake": (236, 220, 210), "blue_carpet": (54, 60, 160), "quartz_block": (236, 232, 226), "bell": (240, 200, 60),
    "enchanting_table": (90, 40, 60), "calcite": (222, 222, 216), "ladder": (150, 116, 70), "red_wall_banner": (180, 40, 36), "lily_pad": (50, 120, 40), "target": (226, 180, 170),
})
V.SMALL = V.SMALL + ("iron_chain", "ladder", "lily_pad")


def map_preview(t, path, s=6):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (SX * s, SZ * s + 40), (40, 44, 52))
    d = ImageDraw.Draw(img)
    top = {}
    for (x, y, z), st in t.b.items():
        if st != AIR and y > top.get((x, z), (-1, None))[0]:
            top[(x, z)] = (y, st)
    for (x, z), (y, st) in top.items():
        f = 0.62 + 0.38 * min(1, y / 45)
        d.rectangle([x * s, z * s, x * s + s - 1, z * s + s - 1], fill=tuple(min(255, int(v * f)) for v in V.color_of(st)))
    font = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 32)
    small = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 16)

    def label(x, z, text, ft=font, h=17):
        tw = d.textlength(text, font=ft)
        cx, cz = x * s, z * s
        d.rectangle([cx - tw / 2 - 5, cz - h - 2, cx + tw / 2 + 5, cz + h], fill=(20, 20, 24))
        d.text((cx - tw / 2, cz - h), text, font=ft, fill=(255, 236, 150))
    tiny = ("기사 숙소", "마구간", "온실", "과수원")
    for th, w, dp, k, x, z in SHOPS:
        fw, fd = (w + 2, dp + 3) if k % 2 == 0 else (dp + 3, w + 2)
        label(x + fw / 2, z + fd / 2, V.THEMES[th]["name"], small, 9)
    for x, z, n in ((97.5, 55, "본성"), (61, 55, "연회장"), (134, 55, "도서관"), (97.5, 160.5, "분수 광장"), (97.5, 226, "성문"),
                    (97.5, 104, "윗성 문"), (33.5, 56, "훈련장"), (161.5, 56, "정원"), (33, 86, "기사 숙소"), (50, 91, "마구간"), (147, 86, "온실"), (161, 91, "과수원"), (151.5, 131, "대성당"), (118.5, 128, "장터"),
                    (38.5, 173, "풍차"), (43.5, 132, "집 마을"), (151, 186, "집 마을")):
        label(x, z, n, small, 9) if n in tiny else label(x, z, n)
    d.text((10, SZ * s + 10), "북쪽 ↑   (붙여 넣을 때 서 있는 자리 = 분수 한가운데)", font=small, fill=(220, 220, 220))
    img.save(path)


def split(t, n=4):
    """남북으로 n 조각. 사다리·침대·문·벽 간판이 걸치지 않는 줄에서 자른다. 붙이는 자리는 모두 같다(분수 한가운데)."""
    held = set()
    for (x, y, z), (b, pr) in t.b.items():
        if any(k in b for k in ("ladder", "_bed", "wall_sign", "_door", "wall_banner", "wall_torch", "bell")):
            held |= {z - 1, z, z + 1}
    cuts = [0]
    for i in range(1, n):
        c = SZ * i // n
        cuts.append(min((z for z in range(c - 25, c + 26) if z not in held and z - 1 not in held), key=lambda z: abs(z - c)))
    cuts.append(SZ)
    for i, (a, b) in enumerate(zip(cuts, cuts[1:]), 1):
        s = Build(SX, SY, b - a)
        s.b = {(x, y, z - a): st for (x, y, z), st in t.b.items() if a <= z < b}
        s.nbt = {(x, y, z - a): v for (x, y, z), v in t.nbt.items() if a <= z < b}
        data, _ = V.schem_bytes(s, (C, G + 1, PZ - a), f"spawn_castle_{i}")
        with open(os.path.join(HERE, f"spawn_castle_{i}.schem"), "wb") as f:
            f.write(data)
    print("조각", cuts)


def main():
    t = castle()
    split(t)
    vis = Build(SX, SY, SZ)
    vis.b = {p: st for p, st in t.b.items() if st[0] != "minecraft:light"}
    data, npal = V.schem_bytes(t, (C, G + 1, PZ), "spawn_castle")
    with open(os.path.join(HERE, "spawn_castle.schem"), "wb") as f:
        f.write(data)
    map_preview(vis, os.path.join(HERE, "map.png"))
    n = sum(1 for st in t.b.values() if st != AIR)
    print(f"spawn_castle.schem {len(data)} bytes, palette {npal}, blocks {n}, signs {len(t.nbt)}, top {max(y for (_, y, _), s in t.b.items() if s != AIR)}")



if __name__ == "__main__":
    main()
