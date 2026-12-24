"""차원의 조각이 나오는 유적 네 곳의 모양과 보물.

  거목 성소      relic:elder_tree     오버월드 (초원·숲)       35 x 37 x 35
  업화의 용광로   hell:furnace         네더                    31 x 35 x 31
  별의 천문대    heaven:observatory   천국 섬                 27 x 36 x 27
  공허의 고리    relic:void_ring      엔드 (바깥 섬)           37 x 37 x 25

거목 성소, 공허의 고리는 make_ruins.py 가 유적 데이터팩으로 묶는다.
업화의 용광로는 지옥 신전 데이터팩, 별의 천문대는 천국 데이터팩에 들어간다. 그 신전들과 같은
structure_set 에 넣어서 (한 자리에 둘 중 하나) 신전과 겹쳐 생기지 않게 하려는 것이다.

앞(정문)은 모두 북쪽(z 작은 쪽). 게임에서는 무작위로 돌아가 놓인다.
"""

import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
for p in (os.path.join(ROOT, "dimension-heaven"), os.path.join(ROOT, "custom-items", "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)
import fragments as FR  # noqa: E402
import heaven_structures as HS  # noqa: E402
from heaven_structures import AIR, Build, hb, item, mc, pool  # noqa: E402


def stair(block, facing, half="bottom"):
    return mc(block + "_stairs", facing=facing, half=half, shape="straight", waterlogged=False)


def slab(block, typ="bottom"):
    return mc(block + "_slab", type=typ, waterlogged=False)


def wall(block):
    return mc(block + "_wall", up=True, east="none", west="none", north="none", south="none", waterlogged=False)


def axis(block, a="y"):
    return mc(block, axis=a)


def chain(a="y"):
    return mc("iron_chain", axis=a, waterlogged=False)


def chest(t, x, y, z, facing, table):
    t.set(x, y, z, mc("chest", facing=facing, type="single", waterlogged=False),
          {"id": "minecraft:chest", "LootTable": table})


def disc(t, cx, cz, y0, y1, r, st, hollow=None):
    """원판 / 원통. hollow: 이 반지름 안쪽은 비워 둔다 (건드리지 않는다). st 는 블록이거나 함수(x, y, z, 거리)"""
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            d = math.hypot(x - cx, z - cz)
            if d > r or (hollow is not None and d <= hollow):
                continue
            for y in range(y0, y1 + 1):
                s = st(x, y, z, d) if callable(st) else st
                if s is not None:
                    t.set(x, y, z, s)


def edge(fn, x, z, lim):
    """fn(x, z) <= lim 인 넓이의 테두리 한 줄인가 (모서리로만 닿아 끊겨 보이지 않는 이어진 줄)"""
    return fn(x, z) <= lim and any(fn(x + i, z + j) > lim for i in (-1, 0, 1) for j in (-1, 0, 1))


def line3(t, a, b, r, st):
    """굵기 r 인 통나무 (a 에서 b 까지)"""
    n = int(max(abs(b[i] - a[i]) for i in range(3)) * 2) + 1
    for i in range(n + 1):
        p = [a[k] + (b[k] - a[k]) * i / n for k in range(3)]
        rr = r[0] + (r[1] - r[0]) * i / n if isinstance(r, tuple) else r
        R = int(rr + 1)
        for dx in range(-R, R + 1):
            for dy in range(-R, R + 1):
                for dz in range(-R, R + 1):
                    q = (round(p[0]) + dx, round(p[1]) + dy, round(p[2]) + dz)
                    if math.dist(q, p) <= rr:
                        t.set(*q, st)


# ================================================================ 1. 거목 성소 (오버월드)
def elder_tree():
    S, G, c = 35, 2, 17
    t = Build(S, 37, S)
    BARK, MOSS = axis("dark_oak_wood"), mc("moss_block")
    BR, MBR, CBR = mc("stone_bricks"), mc("mossy_stone_bricks"), mc("chiseled_stone_bricks")
    LEAF = mc("oak_leaves", distance=1, persistent=True, waterlogged=False)
    LEAF2 = mc("azalea_leaves", distance=1, persistent=True, waterlogged=False)
    COP = mc("oxidized_cut_copper")
    # ---- 바닥: 돌 고리 셋 + 네 방향 길 + 구리 줄. 고리 사이는 이끼
    disc(t, c, c, 0, 0, 16.6, mc("dirt"))
    disc(t, c, c, 1, 1, 16.6, mc("rooted_dirt"))

    rad = lambda x, z: math.hypot(x - c, z - c)

    def floor(x, y, z, d):
        dx, dz = abs(x - c), abs(z - c)
        if min(dx, dz) <= 1:
            return COP if min(dx, dz) == 0 and d < 15 else BR
        if min(dx, dz) == 2:
            return mc("polished_andesite")
        if d > 15.5:
            return mc("mossy_cobblestone")
        if edge(rad, x, z, 13.4):
            return COP
        if d > 13.4:
            return BR
        return MOSS
    disc(t, c, c, G, G, 16.6, floor)

    # ---- 둘레 선돌: 여덟 방향에 두 개씩 짝 기둥 + 가로돌 (한 쌍은 부러져 있다)
    def trilith(ang, h, broken=False):
        ux, uz = math.sin(ang), -math.cos(ang)
        vx, vz = -uz, ux
        tops = []
        for k, side in enumerate((-2.6, 2.6)):
            px, pz = round(c + ux * 14.4 + vx * side), round(c + uz * 14.4 + vz * side)
            hh = h if not (broken and k) else 3
            for y in range(G + 1, G + 1 + hh):
                for ax, az in ((0, 0), (-1 if ux > 0.3 else (1 if ux < -0.3 else 0), 0),
                               (0, -1 if uz > 0.3 else (1 if uz < -0.3 else 0))):
                    t.set(px + ax, y, pz + az, MBR if y <= G + 2 else (CBR if y == G + hh - 1 else BR))
            tops.append((px, pz))
        if not broken:
            (x0, z0), (x1, z1) = tops
            n = max(abs(x1 - x0), abs(z1 - z0))
            for i in range(-1, n + 2):
                x, z = round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n)
                for y, st in ((G + 1 + h, BR), (G + 2 + h, slab("mossy_stone_brick"))):
                    t.set(x, y, z, st)
                    t.set(x + (-1 if ux > 0.3 else (1 if ux < -0.3 else 0)), y, z + (-1 if uz > 0.3 else (1 if uz < -0.3 else 0)), st)
    for i in range(8):
        trilith(i * math.pi / 4, 8 if i % 2 == 0 else 6, broken=(i == 3))
    for x, z, st in ((25, 26, MBR), (26, 26, BR), (26, 27, BR), (24, 27, MBR)):   # 쓰러진 돌
        t.set(x, G + 1, z, st)

    # ---- 뿌리: 여덟 갈래가 바깥으로 휘며 돌 고리를 타 넘는다
    for i in range(8):
        a = (i + 0.5) * math.pi / 4
        bend = 0.32 if i % 2 else -0.28
        pts = []
        for k, (r, y, th) in enumerate(((3.5, 7.5, 1.35), (6.2, 4.6, 1.15), (9.2, 3.2, 0.95), (12, 3.8, 0.85), (15.2, 2.2, 0.62))):
            aa = a + bend * k / 4
            pts.append(((c + math.sin(aa) * r, G - 1 + y, c - math.cos(aa) * r), th))
        for (p, w0), (q, w1) in zip(pts, pts[1:]):
            line3(t, p, q, (w0, w1), BARK)

    # ---- 몸통: 아래가 벌어진 굵은 줄기, 살짝 비틀린 골
    top = 25
    for y in range(G + 1, top + 1):
        h = y - G
        r = 3.6 + 1.9 * math.exp(-h / 3.2) + 0.35 * math.sin(h * 0.5)
        for x in range(c - 8, c + 9):
            for z in range(c - 8, c + 9):
                d, th = math.hypot(x - c, z - c), math.atan2(z - c, x - c)
                rr = r + 0.45 * math.cos(5 * th + h * 0.22)
                if d <= rr:
                    t.set(x, y, z, BARK)
    # ---- 가지와 잎: 한가운데 큰 덩이 + 다섯 가지 끝의 덩이 (층진 우산 모양)
    tips = []
    for i, (deg, ln, yy) in enumerate(((20, 10.5, 27), (95, 10, 24), (165, 10.5, 28), (235, 10, 25), (305, 10.5, 26))):
        a = math.radians(deg)
        tip = (c + math.sin(a) * ln, yy, c - math.cos(a) * ln)
        line3(t, (c, top - 7 + i % 3, c), tip, (1.7, 0.8), BARK)
        tips.append(tip)

    def blob(cx, cy, cz, rx, ry, seed):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            for y in range(int(cy - 2), int(cy + ry + 2)):
                for z in range(int(cz - rx - 1), int(cz + rx + 2)):
                    dx, dy, dz = x - cx, y - cy, z - cz
                    th = math.atan2(dz, dx)
                    edge = 1 + 0.09 * math.sin(3 * th + seed) + 0.06 * math.sin(5 * th - seed)
                    if (math.hypot(dx, dz) / (rx * edge)) ** 2 + (dy / (ry if dy > 0 else 2.2)) ** 2 <= 1 and (x, y, z) not in t.b:
                        t.set(x, y, z, LEAF2 if dy > ry * 0.55 else LEAF)
    blob(c, 28.5, c, 9.2, 6.8, 0.4)
    for i, (x, y, z) in enumerate(tips):
        blob(x, y + 0.6, z, 5.6, 3.8, i * 1.3)
    # 가지 아래로 늘어진 사슬 등불
    for (x, y, z), n in zip(tips, (4, 3, 5, 3, 4)):
        x, z = round(x), round(z)
        yy = next(v for v in range(int(y) + 1, 5, -1) if (x, v - 1, z) not in t.b)
        for k in range(1, n):
            t.set(x, yy - k, z, chain())
        t.set(x, yy - n, z, HS.LANTERN_HANG)

    # ---- 나무 속 방: 사방 아치문, 가운데 제단과 상자
    y0 = G + 1
    disc(t, c, c, G, G, 3.2, mc("polished_andesite"))
    t.fill(c, G, c - 9, c, G, c + 9, COP)
    t.fill(c - 9, G, c, c + 9, G, c, COP)
    disc(t, c, c, y0, y0 + 4, 2.9, AIR)
    disc(t, c, c, y0 + 5, y0 + 5, 1.6, AIR)
    for k in range(-9, 10):
        for w in (-1, 0, 1):
            for y in range(y0, y0 + (4 if w == 0 else 3)):
                if abs(k) >= 2:
                    t.set(c + w, y, c + k, AIR)
                    t.set(c + k, y, c + w, AIR)
    for s in (-1, 1):                                        # 문틀 (다듬은 껍질 벗긴 통나무)
        for w in (-2, 2):
            t.fill(c + w, y0, c + s * 5, c + w, y0 + 3, c + s * 5, axis("stripped_dark_oak_log"))
            t.fill(c + s * 5, y0, c + w, c + s * 5, y0 + 3, c + w, axis("stripped_dark_oak_log"))
        t.fill(c - 2, y0 + 4, c + s * 5, c + 2, y0 + 4, c + s * 5, axis("stripped_dark_oak_log", "x"))
        t.fill(c + s * 5, y0 + 4, c - 2, c + s * 5, y0 + 4, c + 2, axis("stripped_dark_oak_log", "z"))
    t.fill(c - 1, y0 + 6, c, c + 1, y0 + 6, c, axis("verdant_froglight", "x"))
    t.fill(c, y0 + 6, c - 1, c, y0 + 6, c + 1, axis("verdant_froglight", "z"))
    t.set(c, y0, c, CBR)
    chest(t, c, y0 + 1, c, "north", "relic:chests/elder_tree")
    for dx, dz, f in ((0, -1, "south"), (0, 1, "north"), (-1, 0, "east"), (1, 0, "west")):
        t.set(c + dx, y0, c + dz, stair("mossy_stone_brick", f))
    # ---- 길가 작은 상자 하나 (남서쪽 뿌리 밑)
    chest(t, 11, G + 1, 27, "north", "relic:chests/elder_tree_small")
    t.keep = lambda x, y, z: math.hypot(x - c, z - c) > (16.6 if y <= G + 9 else 0)
    return t


# ================================================================ 2. 업화의 용광로 (네더)
def furnace():
    S, F, c = 31, 3, 15
    t = Build(S, 35, S)
    BB, PB, CH = mc("polished_blackstone_bricks"), mc("polished_blackstone"), mc("chiseled_polished_blackstone")
    NB, RB, BAS = mc("nether_bricks"), mc("red_nether_bricks"), axis("polished_basalt")
    LAVA, MAG, GL = mc("lava", level=0), mc("magma_block"), mc("orange_stained_glass")
    COP = mc("waxed_cut_copper")
    octo = lambda x, z: max(abs(x - c), abs(z - c), (abs(x - c) + abs(z - c)) / 1.4142)
    for x in range(S):                                        # 팔각 기단 (바닥 y=3)
        for z in range(S):
            d = octo(x, z)
            if d > 15.3:
                continue
            for y in range(0, F + 1):
                t.set(x, y, z, BAS if d > 14.2 else (BB if y < F else PB))
            if 12.6 < d <= 13.6:
                t.set(x, F, z, RB)
            elif d <= 12.6:
                t.set(x, F, z, BB)
            if d > 14.2:                                      # 둘레 난간 (네 방향 입구는 비움)
                if min(abs(x - c), abs(z - c)) > 3:
                    t.set(x, F + 1, z, wall("polished_blackstone_brick"))
    # ---- 용광로 몸통: 아래가 넓은 팔각 탑 -> 굴뚝
    prof = {}
    for y in range(F + 1, 31):
        h = y - F
        prof[y] = (8.4 if h <= 2 else 7.6 if h <= 5 else 7.0 if h <= 8 else 6.2 if h <= 11 else 5.3 if h <= 13
                   else 4.4 if h <= 15 else 3.5 if h <= 24 else 4.4 if h <= 25 else 5.2)
    for y, r in prof.items():
        h = y - F
        for x in range(S):
            for z in range(S):
                d = octo(x, z)
                if d > r:
                    continue
                if d <= r - 2.2 and h > 1:
                    t.set(x, y, z, AIR)
                    continue
                dx, dz = abs(x - c), abs(z - c)
                rib = abs(dx - dz) <= 0 or min(dx, dz) == 0
                band = h in (5, 8, 11, 15, 20)
                st = RB if band else NB
                if h <= 2:
                    st = BB
                if h >= 25:
                    st = PB if h == 25 else BB
                if rib and 2 < h < 25 and d > r - 1.2:
                    st = BAS
                t.set(x, y, z, st)
    for y in (17 + F, 22 + F):                                # 굴뚝을 조인 구리 띠
        for x in range(S):
            for z in range(S):
                if 3.4 < octo(x, z) <= 4.4:
                    t.set(x, y, z, COP)
    # 굴뚝 왕관: 뿔처럼 솟은 흑암 이빨
    for x, z in ((0, -5), (0, 5), (-5, 0), (5, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)):
        t.set(c + x, 31, c + z, BB)
        t.set(c + x, 32, c + z, wall("polished_blackstone_brick"))
    # 속: 녹은 쇳물 (바닥 두 칸 + 화구), 굴뚝 꼭대기 모닥불 연기
    for x in range(S):
        for z in range(S):
            d = octo(x, z)
            if d <= 5.4:
                t.set(x, F + 1, z, MAG if d > 4.4 else LAVA)
                t.set(x, F, z, BB)
    disc(t, c, c, 27, 27, 2.3, mc("hay_block", axis="y"))
    for x in range(c - 1, c + 2):
        for z in range(c - 1, c + 2):
            t.set(x, 28, z, mc("campfire", facing="north", lit=True, signal_fire=True, waterlogged=False))
    # ---- 세로 불빛 창: 비스듬한 네 면과 옆 면에 긴 유리 줄, 뒤에 셔룸라이트
    def slot(x, z, y0, y1, bx, bz):
        for y in range(y0, y1 + 1):
            t.set(x, y, z, GL)
            t.set(x + bx, y, z + bz, mc("shroomlight"))
    for s in (-1, 1):
        for k in (-3, 3):
            slot(c + s * 7, c + k, F + 3, F + 5, -s, 0)
            slot(c + k, c + 7, F + 3, F + 5, 0, -1)
            slot(c + s * 6, c + (2 if k > 0 else -2), F + 9, F + 11, -s, 0)
            slot(c + (2 if k > 0 else -2), c + s * 6, F + 9, F + 11, 0, -s)
    # ---- 화구 (북쪽): 이빨 난 아치 입 + 앞으로 나온 쇠 받침, 쇳물이 흘러나온다
    for x in range(-3, 4):
        for y in range(F + 1, F + 8):
            inside_arch = abs(x) <= 2 and y <= F + 5 - (1 if abs(x) == 2 else 0)
            for z in range(c - 9, c - 4):
                if inside_arch:
                    t.set(c + x, y, z, AIR)
            if not inside_arch and y <= F + 7 - max(0, abs(x) - 1):
                for z in (c - 9, c - 8):
                    t.set(c + x, y, z, CH if (x, y) == (0, F + 6) else BB)
    for x in (-2, 0, 2):                                      # 윗니 (매달린 벽돌)
        t.set(c + x, F + 5 - (1 if x else 0), c - 8, wall("polished_blackstone_brick"))
    t.fill(c - 2, F + 1, c - 7, c + 2, F + 1, c - 5, LAVA)
    t.fill(c - 2, F + 1, c - 8, c + 2, F + 1, c - 8, mc("iron_bars", north=False, south=False, east=True, west=True, waterlogged=False))
    t.fill(c - 2, F, c - 8, c + 2, F, c - 5, MAG)
    # ---- 바닥 쇳물 길: 화구에서 팔각으로 둘러 네 귀퉁이 거푸집으로
    for x in range(S):
        for z in range(S):
            d = octo(x, z)
            if 10.0 < d <= 11.0:
                bridge = min(abs(x - c), abs(z - c)) <= 1
                t.set(x, F, z, CH if bridge else LAVA)
                t.set(x, F - 1, z, BB)
    # ---- 네 귀퉁이 흑암 기둥 + 몸통으로 이어진 무지개 다리 + 사슬에 매달린 도가니
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = c + sx * 9, c + sz * 9
            t.fill(px - 1, F + 1, pz - 1, px + 1, F + 12, pz + 1, BB)
            for y in (F + 1, F + 12):
                t.fill(px - 1, y, pz - 1, px + 1, y, pz + 1, PB)
            t.fill(px, F + 2, pz, px, F + 11, pz, BAS)
            for y in range(F + 3, F + 11):                    # 기둥 네 면의 세로 붉은 줄
                for ax, az in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    t.set(px + ax, y, pz + az, RB)
            t.set(px, F + 13, pz, mc("magma_block"))
            for ax, az in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                t.set(px + ax, F + 13, pz + az, wall("polished_blackstone_brick"))
            for k in range(1, 6):                             # 다리: 귀퉁이 -> 몸통, 가운데가 높다
                x, z = px - sx * k, pz - sz * k
                y = F + 12 + (0, 1, 2, 2, 1, 1)[k]
                for ax, az in ((0, 0), (sx, 0), (0, sz)):
                    if octo(x + ax, z + az) > prof.get(y, 0) - 1:
                        t.set(x + ax, y, z + az, NB)
                        t.set(x + ax, y - 1, z + az, RB)
        for sz in (-1, 1):                                    # 도가니: 옆 기둥에서 뻗은 쇠 팔 끝
            px, pz = c + sx * 11, c + sz * 9
            t.set(px, F + 11, pz, axis("polished_basalt", "x"))
            t.set(px + sx, F + 11, pz, axis("polished_basalt", "x"))
            for y in range(F + 7, F + 11):
                t.set(px + sx, y, pz, chain())
            t.set(px + sx, F + 6, pz, mc("lava_cauldron"))
    # ---- 대장간 자리 (화구 앞 양옆): 모루, 용광로, 대장장이 작업대
    for x, st in ((c - 5, mc("anvil", facing="east")), (c + 5, mc("anvil", facing="west")),
                  (c - 6, mc("smithing_table")), (c + 6, mc("grindstone", face="floor", facing="north"))):
        t.set(x, F + 1, c - 9 if abs(x - c) == 5 else c - 8, st)
    for x in (c - 7, c + 7):
        for y in (F + 1, F + 2):
            t.set(x, y, c - 6, mc("blast_furnace", facing="north", lit=True))
    # ---- 뒤(남쪽) 금고 굴: 상자
    t.fill(c - 1, F + 1, c + 6, c + 1, F + 3, c + 9, AIR)
    for x in (c - 2, c + 2):
        t.fill(x, F + 1, c + 6, x, F + 4, c + 9, BB)
    t.fill(c - 1, F + 4, c + 6, c + 1, F + 4, c + 9, BB)
    t.fill(c - 1, F + 1, c + 5, c + 1, F + 3, c + 5, BB)
    t.set(c, F + 4, c + 9, CH)
    t.set(c, F + 4, c + 7, mc("shroomlight"))
    t.set(c, F + 1, c + 6, mc("gilded_blackstone"))
    chest(t, c, F + 2, c + 6, "south", "hell:chests/furnace")
    chest(t, c - 9, F + 1, c + 2, "west", "hell:chests/furnace_small")
    t.keep = lambda x, y, z: octo(x, z) > 15.3
    return t


# ================================================================ 3. 별의 천문대 (천국)
def observatory():
    S, c = 27, 13
    t = Build(S, 36, S)
    M, MB, MT, MC, MP = hb("marble"), hb("marble_bricks"), hb("marble_tiles"), hb("marble_chiseled"), hb("marble_pillar")
    GM, CB, CL, SB, ST, SL = hb("gilded_marble"), hb("cloud_bricks"), hb("cloud"), hb("sky_bricks"), hb("sky_tiles"), hb("starlight")
    GOLD = mc("gold_block")
    # ---- 두 단 둥근 기단
    disc(t, c, c, 0, 0, 13.3, lambda x, y, z, d: GM if d > 12.3 else MB)
    disc(t, c, c, 1, 1, 10.4, lambda x, y, z, d: GM if d > 9.4 else (ST if 7.4 < d < 8.6 else MT))
    for k in (-1, 0, 1):
        t.set(c + k, 1, c - 11, stair("quartz", "south"))
        t.set(c + k, 1, c + 11, stair("quartz", "north"))
        t.set(c - 11, 1, c + k, stair("quartz", "east"))
        t.set(c + 11, 1, c + k, stair("quartz", "west"))
    # ---- 탑 몸통 (반지름 6): 1층 높이 9, 금테, 2층 높이 7
    R = 6.4
    ang8 = [i * math.pi / 4 + math.pi / 8 for i in range(8)]
    posts = {(round(c + math.cos(a) * 6.6), round(c + math.sin(a) * 6.6)) for a in ang8}
    disc(t, c, c, 2, 19, R, lambda x, y, z, d: SB if y in (3, 13) else M, hollow=5.3)
    disc(t, c, c, 2, 19, 5.3, AIR)
    for x, z in posts:
        t.fill(x, 2, z, x, 18, z, MP)
        t.set(x, 2, z, GM)
        t.set(x, 18, z, MC)
    # 층 바닥과 바깥 발코니
    disc(t, c, c, 10, 10, 8.4, lambda x, y, z, d: GM if d > 7.4 else MB)
    disc(t, c, c, 10, 10, 5.3, lambda x, y, z, d: ST if d > 3.6 else MT)
    disc(t, c, c, 9, 9, 7.4, lambda x, y, z, d: CB, hollow=5.3)
    disc(t, c, c, 11, 11, 8.4, slab("quartz"), hollow=7.4)
    disc(t, c, c, 19, 19, 7.4, lambda x, y, z, d: GM if d > 6.4 else MB, hollow=5.3)
    # 창문: 1층 옆 두 면 + 2층 네 면, 끝이 둥근 세 칸 창
    LG = mc("light_blue_stained_glass")
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for w in (-1, 0, 1):
            x, z = c + sx * 6 + (w if sz else 0), c + sz * 6 + (w if sx else 0)
            if sz != -1:
                for y in range(4, 8 if w == 0 else 7):
                    t.set(x, y, z, LG)
            for y in range(12, 17 if w == 0 else 16):
                t.set(x, y, z, LG if sz != -1 else AIR)       # 2층 북쪽은 발코니 문
        if sz == -1:
            t.fill(c - 1, 11, c - 6, c + 1, 11, c - 6, AIR)
    # 1층 정문 (북쪽) 아치
    for w in (-1, 0, 1):
        for y in range(2, 7 if w == 0 else 6):
            t.set(c + w, y, c - 6, AIR)
    for w in (-2, 2):
        t.fill(c + w, 2, c - 7, c + w, 6, c - 7, MP)
    for w in range(-2, 3):
        t.set(c + w, 7, c - 7, GM)
    t.set(c, 8, c - 7, MC)
    # ---- 둥근 지붕: 구름 벽돌 반구, 북쪽으로 갈라진 틈으로 망원경이 나온다
    for x in range(S):
        for z in range(S):
            for y in range(20, 28):
                d = math.dist((x, y, z), (c, 19.4, c))
                if d <= 6.9:
                    t.set(x, y, z, AIR if d <= 5.7 else (GM if abs(x - c) == 2 and z <= c + 1 else (CB if y < 23 else CL)))
    for y in range(20, 28):                                   # 틈 (너비 3)
        for z in range(0, c + 2):
            for w in (-1, 0, 1):
                if math.dist((c + w, y, z), (c, 19.4, c)) <= 6.9:
                    t.set(c + w, y, z, AIR)
    # 망원경: 금빛 통이 비스듬히 하늘을 본다 (굵은 통 -> 가는 통)
    COP = mc("waxed_cut_copper")
    for i in range(0, 35):
        u = i / 2
        y, z = 15.0 + u * 0.75, c + 3.2 - u * 0.82
        r = 1.45 if i > 17 else 1.1
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) <= (1 if r < 1.2 else 2):
                    ring_ = i in (0, 1, 17, 18, 32, 33, 34)
                    t.set(c + dx, round(y) + dy, round(z), COP if ring_ else GOLD)
    y, z = 15.0 + 17.5 * 0.75, c + 3.2 - 17.5 * 0.82
    for dx in (-1, 0, 1):                                     # 앞 렌즈
        for dy in (-1, 0, 1):
            t.set(c + dx, round(y) + dy, round(z), LG)
    for y in range(11, 16):                                   # 받침대
        t.set(c, y, c + 1, MP)
    t.fill(c - 1, 11, c, c + 1, 11, c + 2, GM)
    t.set(c, 11, c + 1, MC)
    # ---- 탑을 감싼 기울어진 금 고리 둘과 행성 (공중에 떠 있다)
    def orbit(r, tilt, turn, st, planets):
        n = int(r * 14)
        prev = None
        for i in range(n):
            a = 2 * math.pi * i / n
            px, pz, py = r * math.cos(a), r * math.sin(a) * math.cos(tilt), r * math.sin(a) * math.sin(tilt)
            q = (round(c + px * math.cos(turn) - pz * math.sin(turn)), round(19 + py), round(c + px * math.sin(turn) + pz * math.cos(turn)))
            if q != prev and (q not in t.b or t.b[q] == AIR):
                t.set(*q, st)
            prev = q
        for a, pr, core, skin in planets:
            a = math.radians(a)
            px, pz, py = r * math.cos(a), r * math.sin(a) * math.cos(tilt), r * math.sin(a) * math.sin(tilt)
            q = (round(c + px * math.cos(turn) - pz * math.sin(turn)), round(19 + py), round(c + px * math.sin(turn) + pz * math.cos(turn)))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        m = abs(dx) + abs(dy) + abs(dz)
                        if m <= pr:
                            t.set(q[0] + dx, q[1] + dy, q[2] + dz, core if m == 0 else skin)
    orbit(11.6, 0.42, 0.5, GOLD, ((25, 2, SL, mc("lapis_block")), (200, 1, SL, mc("light_blue_concrete"))))
    orbit(9.6, -0.62, -0.5, mc("quartz_block"), ((150, 2, SL, GOLD),))
    # ---- 안: 사다리(남쪽 벽), 별자리 제단, 상자
    lad = mc("ladder", facing="north", waterlogged=False)
    for y in range(2, 11):
        t.set(c + 3, y, c + 4, lad)
        t.set(c + 3, y, c + 5, M)
    t.set(c, 2, c, MC)
    t.set(c, 3, c, SL)
    for dx, dz, f in ((0, -1, "south"), (0, 1, "north"), (-1, 0, "east"), (1, 0, "west")):
        t.set(c + dx, 2, c + dz, stair("quartz", f))
    for x, z in ((c - 4, c - 2), (c - 4, c + 2)):
        t.fill(x, 2, z, x, 3, z, mc("bookshelf"))
    t.set(c - 4, 2, c, mc("cartography_table"))
    chest(t, c - 3, 2, c + 3, "north", "heaven:chests/observatory_small")
    chest(t, c - 3, 11, c - 1, "east", "heaven:chests/observatory")
    t.set(c - 4, 11, c - 1, MC)
    t.fill(c + 3, 11, c - 2, c + 3, 11, c - 2, mc("lectern", facing="west", has_book=False, powered=False))
    for x, z in ((c - 4, c + 2), (c + 4, c - 2)):
        t.set(x, 18, z, HS.LANTERN_HANG)
        t.set(x, 19, z, MB)
    t.set(c, 9, c, HS.LANTERN_HANG)
    t.keep = lambda x, y, z: math.hypot(x - c, z - c) > 13.3 and y < 12
    return t


# ================================================================ 4. 공허의 고리 (엔드)
def void_ring():
    SX, SY, SZ, G = 37, 37, 25, 2
    t = Build(SX, SY, SZ)
    c, cz, cy = 18, 12, 20
    ES, PU, PP, OB, CR = mc("end_stone_bricks"), mc("purpur_block"), axis("purpur_pillar"), mc("obsidian"), mc("crying_obsidian")
    # ---- 타원 기단: 두 단, 자수정 보라 줄
    ell = lambda x, z: math.hypot((x - c) / 18.2, (z - cz) / 12.2)
    for x in range(SX):
        for z in range(SZ):
            e = ell(x, z)
            if e <= 1:
                t.fill(x, 0, z, x, 1, z, mc("end_stone"))
                t.set(x, G, z, PU if e > 0.93 else (OB if edge(ell, x, z, 0.76) else ES))
            if abs(x - c) <= 12 and abs(z - cz) <= 5 and not (abs(x - c) == 12 and abs(z - cz) == 5):
                rim = abs(x - c) == 12 or abs(z - cz) == 5
                t.set(x, G + 1, z, PU if rim else ES)
            if abs(x - c) <= 9 and abs(z - cz) <= 3:
                t.set(x, G + 2, z, PU if abs(x - c) == 9 or abs(z - cz) == 3 else ES)
    for k in range(-2, 3):                                    # 앞뒤 계단
        for s in (-1, 1):
            t.set(c + k, G + 1, cz + s * 6, stair("purpur", "south" if s < 0 else "north"))
            t.set(c + k, G + 2, cz + s * 4, stair("purpur", "south" if s < 0 else "north"))
    # ---- 큰 고리: 안 흑요석 / 가운데 엔드 벽돌 + 우는 흑요석 줄 / 바깥 퍼퍼. 오른쪽 위가 끊겼다
    def ring_block(r, ang, dz):
        if r < 11.7:
            return OB
        if r > 14.6:
            return PU
        return CR if 12.7 <= r < 13.7 and abs(dz) == 2 else ES
    gap = (28, 66)                                            # 끊긴 자리 (도)
    for x in range(SX):
        for y in range(G + 3, SY):
            dx, dy = x - c, y - cy
            r, ang = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx)) % 360
            if not 10.7 <= r <= 15.6:
                continue
            jag = 3.5 * math.sin(r * 2.1)
            if gap[0] + jag < ang < gap[1] - jag:
                continue
            for dz in range(-2, 3):
                if abs(dz) == 2 and (r < 11.7 or r > 14.6):
                    continue
                t.set(x, y, cz + dz, ring_block(r, ang, dz))
    # 마디: 45도마다 바깥으로 튀어나온 퍼퍼 기둥 판과 흑요석 쐐기
    for deg in (90, 135, 180, 0, 225, 315):
        a = math.radians(deg)
        for rr in range(105, 172, 5):
            rr /= 10
            for off in (-1.2, -0.4, 0.4, 1.2):
                x = round(c + math.cos(a) * rr - math.sin(a) * off)
                y = round(cy + math.sin(a) * rr + math.cos(a) * off)
                if y < G + 3:
                    continue
                for dz in ((-3, 3) if rr < 16 else (-1, 0, 1)):
                    t.set(x, y, cz + dz, (OB if abs(off) < 1 and 12 < rr < 14.5 else PU) if rr < 16 else OB)
    # ---- 떨어져 나와 떠 있는 고리 조각 셋 (끊긴 자리 바깥)
    for (a0, a1), (ox, oy), oz in (((31, 39), (1.6, 2.0), -2), ((44, 51), (0.8, 3.6), 2), ((56, 62), (-0.4, 1.4), -1)):
        for x in range(SX):
            for y in range(SY):
                dx, dy = x - ox - c, y - oy - cy
                r, ang = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))
                if a0 < ang < a1 and 11.4 <= r <= 15.2:
                    for dz in (-1, 0, 1):
                        t.set(x, y, cz + dz + oz, OB if r < 12.3 else (PU if r > 14.4 else ES))
    # ---- 한가운데 떠 있는 팔면체 핵: 보라 유리 껍질, 자수정, 우는 흑요석
    for x in range(-4, 5):
        for y in range(-5, 6):
            for z in range(-4, 5):
                m = abs(x) + abs(z) + abs(y) * 0.8
                if m <= 4:
                    t.set(c + x, cy + y, cz + z, CR if m <= 1 else (mc("amethyst_block") if m <= 2.6 else mc("purple_stained_glass")))
    # 핵을 붙든 사슬 넷 (고리 안쪽까지)
    for s in (-1, 1):
        for k in range(5, 11):
            if t.b.get((c + s * k, cy, cz)) is None:
                t.set(c + s * k, cy, cz, chain("x"))
        for k in range(5, 12):
            if t.b.get((c, cy + s * k, cz)) is None:
                t.set(c, cy + s * k, cz, chain("y"))
    # ---- 앞 제단과 상자, 양옆 첨탑 넷 (엔드 막대 불빛)
    y0 = G + 3
    t.fill(c - 1, y0 - 1, cz - 3, c + 1, y0 - 1, cz - 3, OB)
    t.set(c, y0, cz - 2, PP)
    chest(t, c, y0, cz - 3, "north", "relic:chests/void_ring")
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z, h = c + sx * 14, cz + sz * 6, 8 if sx * sz > 0 else 6
            t.fill(x - 1, G + 1, z - 1, x + 1, G + 1, z + 1, PU)
            for ax, az, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
                t.set(x + ax, G + 2, z + az, stair("purpur", f))
            t.fill(x, G + 2, z, x, G + 1 + h, z, OB)
            t.fill(x, G + 4, z, x, G + 5, z, CR)
            t.fill(x, G + 2 + h, z, x, G + 3 + h, z, mc("end_rod", facing="up"))
    chest(t, c + 15, G + 1, cz, "west", "relic:chests/void_ring_small")
    t.keep = lambda x, y, z: ell(x, z) > 1 and y < G + 8
    return t


# ================================================================ 상자 보물
def ench(name, w, lo, hi):
    return item(name, w, extra=[{"type": "minecraft:enchant_with_levels", "levels": {"type": "minecraft:uniform", "min": lo, "max": hi}}])


def table(*pools):
    return {"type": "minecraft:chest", "pools": list(pools)}


LOOT = {
    "elder_tree": table(
        FR.loot_pool("earth"),
        pool(4, 6, [item("emerald", 10, 2, 6), item("iron_ingot", 8, 2, 6), item("gold_ingot", 6, 1, 4),
                    item("diamond", 4, 1, 2), item("golden_apple", 5), item("experience_bottle", 6, 2, 6),
                    item("golden_carrot", 6, 2, 6), item("honey_bottle", 4, 1, 3), ench("bow", 3, 12, 24),
                    item("book", 4, extra=[{"type": "minecraft:enchant_randomly"}]), item("totem_of_undying", 1)])),
    "elder_tree_small": table(
        pool(3, 5, [item("apple", 8, 1, 4), item("bread", 8, 1, 4), item("oak_sapling", 6, 1, 4),
                    item("sweet_berries", 6, 2, 8), item("moss_block", 5, 4, 12), item("bone_meal", 6, 3, 9),
                    item("iron_nugget", 6, 4, 12), item("emerald", 3, 1, 2)])),
    "furnace": table(
        FR.loot_pool("nether"),
        pool(4, 6, [item("iron_ingot", 10, 4, 12), item("gold_ingot", 9, 3, 9), item("netherite_scrap", 4, 1, 2),
                    item("ancient_debris", 2), item("diamond", 4, 1, 3), item("blaze_rod", 6, 2, 5),
                    item("magma_cream", 5, 2, 5), item("coal_block", 5, 1, 4), item("golden_apple", 4),
                    ench("diamond_pickaxe", 2, 15, 28), ench("iron_sword", 4, 15, 28), item("totem_of_undying", 1)]),
        pool(1, 1, [item("netherite_upgrade_smithing_template", 2), {"type": "minecraft:empty", "weight": 7}])),
    "furnace_small": table(
        pool(3, 5, [item("coal", 10, 4, 12), item("iron_nugget", 8, 6, 18), item("gold_nugget", 8, 6, 18),
                    item("quartz", 7, 4, 12), item("fire_charge", 5, 1, 4), item("blaze_powder", 5, 2, 5),
                    item("cooked_porkchop", 5, 1, 4)])),
    "observatory": table(
        FR.loot_pool("heaven"),
        pool(4, 6, [item("gold_ingot", 10, 2, 7), item("diamond", 5, 1, 3), item("lapis_lazuli", 7, 4, 12),
                    item("amethyst_shard", 7, 3, 9), item("experience_bottle", 7, 3, 8), item("glowstone_dust", 6, 4, 12),
                    item("golden_apple", 5), item("ender_pearl", 5, 1, 4), item("spyglass", 4),
                    item("book", 4, extra=[{"type": "minecraft:enchant_randomly"}]),
                    item("enchanted_golden_apple", 1), item("totem_of_undying", 1)]),
        pool(1, 2, [HS.hb_entry("starlight", 3, 4, 8), HS.hb_entry("gilded_marble", 3, 6, 12), HS.hb_entry("sky_tiles", 3, 6, 12)])),
    "observatory_small": table(
        pool(3, 5, [item("paper", 8, 3, 9), item("book", 7, 1, 3), item("glass_pane", 5, 4, 10), item("compass", 3),
                    item("bread", 6, 1, 4), item("gold_nugget", 7, 4, 12), item("feather", 6, 2, 6)])),
    "void_ring": table(
        FR.loot_pool("end"),
        pool(4, 6, [item("diamond", 9, 2, 5), item("ender_pearl", 9, 3, 8), item("gold_ingot", 8, 3, 9),
                    item("obsidian", 7, 4, 10), item("amethyst_shard", 6, 4, 10), item("experience_bottle", 7, 4, 10),
                    item("shulker_shell", 4, 1, 2), item("dragon_breath", 4, 1, 3), item("end_crystal", 3),
                    ench("diamond_chestplate", 3, 20, 35), ench("diamond_sword", 3, 20, 35),
                    item("enchanted_golden_apple", 1), item("totem_of_undying", 1)])),
    "sun_temple": table(                                  # 태양 대신전 보물방의 큰 상자
        FR.loot_pool("earth"),
        pool(5, 7, [item("gold_ingot", 10, 4, 10), item("emerald", 9, 3, 9), item("diamond", 6, 1, 4),
                    item("golden_apple", 6, 1, 2), item("experience_bottle", 6, 4, 10), item("golden_carrot", 5, 3, 8),
                    item("glowstone_dust", 5, 6, 16), ench("golden_helmet", 3, 20, 35), ench("diamond_sword", 2, 15, 30),
                    ench("diamond_chestplate", 2, 15, 30), item("book", 4, extra=[{"type": "minecraft:enchant_randomly"}]),
                    item("enchanted_golden_apple", 1), item("totem_of_undying", 1)])),
    "sun_temple_small": table(
        pool(3, 5, [item("gold_nugget", 9, 6, 18), item("gold_ingot", 6, 1, 4), item("emerald", 5, 1, 3), item("sunflower", 5, 1, 4),
                    item("candle", 5, 2, 6), item("bread", 6, 2, 5), item("book", 4, 1, 3), item("honeycomb", 4, 2, 6),
                    item("glass_bottle", 4, 1, 4), item("lapis_lazuli", 4, 2, 8)])),
    "sun_village": table(
        pool(2, 5, [item("bread", 10, 1, 4), item("apple", 8, 1, 4), item("wheat", 7, 2, 8), item("carrot", 6, 1, 5), item("potato", 6, 1, 5),
                    item("emerald", 4, 1, 3), item("iron_ingot", 4, 1, 3), item("gold_nugget", 5, 2, 8), item("sunflower", 4, 1, 3),
                    item("oak_sapling", 3, 1, 2), item("clay_ball", 4, 2, 6)])),
    "void_ring_small": table(
        pool(3, 5, [item("chorus_fruit", 9, 3, 9), item("ender_pearl", 7, 1, 4), item("end_rod", 7, 2, 6),
                    item("purpur_block", 6, 6, 16), item("iron_ingot", 6, 2, 6), item("gold_ingot", 6, 1, 4)])),
}


# ================================================================ 데이터팩 파일 조각
def pool_json(ns, name):
    return {"fallback": "minecraft:empty",
            "elements": [{"weight": 1, "element": {"element_type": "minecraft:single_pool_element",
                                                   "location": f"{ns}:{name}", "projection": "rigid",
                                                   "processors": "minecraft:empty"}}]}


def parts(ns, name, builder, struct):
    """구조물 하나의 nbt, 시작 묶음, 구조물 규칙, 상자 (structure_set 은 부르는 쪽에서 정한다)"""
    t = builder()
    out = {f"data/{ns}/structure/{name}.nbt": HS.nbt_bytes(t.to_nbt()),
           f"data/{ns}/worldgen/template_pool/{name}/start.json": pool_json(ns, name),
           f"data/{ns}/worldgen/structure/{name}.json": dict(
               {"type": "minecraft:jigsaw", "step": "surface_structures", "spawn_overrides": {},
                "start_pool": f"{ns}:{name}/start", "size": 1, "max_distance_from_center": 80,
                "use_expansion_hack": False}, **struct),
           f"data/{ns}/loot_table/chests/{name}.json": LOOT[name],
           f"data/{ns}/loot_table/chests/{name}_small.json": LOOT[name + "_small"]}
    return out


# ================================================================ 미리보기
HS.VAN_COLOR.update({
    "dark_oak_wood": ((74, 54, 34), (60, 44, 28)), "moss_block": ((98, 124, 50), (82, 104, 42)),
    "stripped_dark_oak_log": ((110, 84, 54), (94, 70, 44)), "verdant_froglight": ((220, 240, 210), (190, 226, 180)),
    "mossy_stone_bricks": ((116, 128, 104), (94, 106, 84)), "chiseled_stone_bricks": ((124, 124, 124), (100, 100, 100)),
    "mossy_stone_brick_slab": ((116, 128, 104), (94, 106, 84)), "mossy_stone_brick_stairs": ((116, 128, 104), (94, 106, 84)),
    "stone_bricks": ((138, 138, 138), (112, 112, 112)), "mossy_cobblestone": ((112, 122, 96), (92, 102, 78)),
    "polished_andesite": ((160, 164, 162), (134, 138, 136)), "oxidized_cut_copper": ((82, 158, 132), (66, 132, 110)),
    "oak_leaves": ((74, 134, 44), (56, 108, 34)), "azalea_leaves": ((112, 156, 56), (90, 128, 44)),
    "rooted_dirt": ((140, 100, 74), (116, 82, 60)), "dirt": ((134, 96, 66), (110, 78, 52)), "iron_chain": ((70, 74, 84), (60, 64, 74)),
    "polished_blackstone_bricks": ((62, 56, 66), (48, 42, 52)), "polished_blackstone": ((70, 64, 76), (54, 48, 60)),
    "chiseled_polished_blackstone": ((80, 72, 86), (62, 56, 68)), "nether_bricks": ((64, 34, 40), (48, 24, 30)),
    "red_nether_bricks": ((120, 22, 26), (92, 14, 18)), "polished_basalt": ((104, 104, 110), (78, 78, 84)),
    "lava": ((252, 130, 34), (226, 96, 22)), "magma_block": ((170, 76, 34), (142, 58, 28)),
    "orange_stained_glass": ((255, 176, 70), (250, 150, 50)), "shroomlight": ((250, 170, 90), (236, 140, 70)),
    "cut_copper": ((206, 118, 86), (176, 98, 70)), "waxed_cut_copper": ((206, 118, 86), (176, 98, 70)),
    "iron_block": ((224, 224, 224), (190, 190, 190)), "polished_blackstone_brick_wall": ((66, 60, 70), (52, 46, 56)),
    "campfire": ((250, 160, 60), (110, 80, 50)), "hay_block": ((214, 180, 60), (176, 140, 40)),
    "iron_bars": ((150, 154, 160), (120, 124, 130)), "lava_cauldron": ((250, 130, 40), (70, 70, 76)),
    "anvil": ((80, 80, 86), (62, 62, 68)), "smithing_table": ((60, 62, 76), (80, 60, 50)), "grindstone": ((150, 150, 150), (110, 90, 70)),
    "blast_furnace": ((110, 110, 114), (90, 80, 76)), "gilded_blackstone": ((110, 84, 50), (90, 66, 42)),
    "gold_block": ((250, 212, 70), (222, 178, 42)), "quartz_block": ((240, 236, 230), (222, 216, 208)), "lapis_block": ((44, 84, 170), (30, 62, 140)),
    "light_blue_concrete": ((60, 160, 210), (36, 134, 188)), "light_blue_stained_glass": ((150, 206, 240), (120, 184, 226)),
    "quartz_slab": ((236, 232, 226), (220, 214, 206)), "ladder": ((170, 130, 80), (150, 110, 66)),
    "bookshelf": ((170, 134, 80), (130, 90, 60)), "cartography_table": ((190, 170, 140), (100, 70, 46)),
    "lectern": ((180, 140, 84), (150, 112, 64)),
    "end_stone_bricks": ((224, 230, 172), (190, 196, 142)), "end_stone": ((220, 224, 160), (188, 192, 132)),
    "purpur_block": ((176, 130, 176), (146, 104, 146)), "purpur_pillar": ((180, 134, 180), (150, 108, 150)),
    "purpur_stairs": ((176, 130, 176), (146, 104, 146)), "obsidian": ((36, 26, 52), (22, 14, 34)),
    "crying_obsidian": ((120, 50, 220), (92, 32, 180)), "amethyst_block": ((150, 108, 206), (124, 84, 178)),
    "purple_stained_glass": ((150, 80, 210), (120, 58, 178)), "end_rod": ((255, 246, 232), (240, 226, 214)),
})
HS.SMALL = HS.SMALL + tuple(k for k in ("chain", "end_rod", "_wall", "ladder", "grindstone", "lectern") if k not in HS.SMALL)


def show(t, cut=None):
    """앞(북쪽)이 보이게 180도 돌린 그림용 사본. cut: 남길 칸을 고르는 함수(원래 좌표)"""
    sx, _, sz = t.size
    f = Build(*t.size)
    f.b = {(sx - 1 - x, y, sz - 1 - z): st for (x, y, z), st in t.b.items() if st is not None and (cut is None or cut(x, y, z))}
    return f


def recolor(path, bg, scale=2):
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    base = Image.new("RGBA", im.size, tuple(bg) + (255,))
    px, bp = im.load(), base.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y] != (150, 196, 236, 255):
                bp[x, y] = px[x, y]
    base.resize((im.width * scale, im.height * scale), Image.NEAREST).save(path)
