"""태양 신전 마을의 조각들: 길, 해시계 광장, 집, 별장, 사당, 밭, 꽃밭.

조각은 모두 앞(길 쪽)이 +z. 높이 F 가 땅 블록 층이고 그 아래 F 칸은 기초다.
길 조각은 게임이 땅 높이에 맞춰 한 칸씩 내려 깔고(terrain_matching), 건물은 통째로 놓인다(rigid).
"""

import math
import random

import sun_temple as S
from sun_temple import (AIR, CHQ, CHS, CS, CU, CUB, CUS, D, GOLD, GRASS, HANG, LANTERN, LEAF, OPP, QP, QS, QZ, SS, SST, SUN,  # noqa: F401
                        SWALL, V, VEC, WATER, Build, dome, fence, log, mc, pane, put, slab, stair)

F = 3
LOOT = "relic:chests/sun_village"
D_STYLES = [  # 뼈대, 벽, 아래층 돌, 지붕, 테두리, 문, 덧문
    dict(frame="stripped_oak_log", wall="white_terracotta", base="cut_sandstone", roof="waxed_cut_copper", trim="smooth_quartz", door="oak", sh="oak", bracket="oak"),
    dict(frame="stripped_birch_log", wall="smooth_sandstone", base="mud_bricks", roof="brick", trim="smooth_sandstone", door="birch", sh="spruce", bracket="birch"),
    dict(frame="stripped_spruce_log", wall="calcite", base="cut_sandstone", roof="waxed_exposed_cut_copper", trim="spruce", door="spruce", sh="spruce", bracket="spruce"),
    dict(frame="stripped_oak_log", wall="smooth_sandstone", base="cut_sandstone", roof="smooth_red_sandstone", trim="smooth_sandstone", door="acacia", sh="acacia", bracket="oak"),
    dict(frame="stripped_spruce_log", wall="white_terracotta", base="mud_bricks", roof="waxed_cut_copper", trim="spruce", door="spruce", sh="oak", bracket="spruce"),
    dict(frame="stripped_birch_log", wall="calcite", base="cut_sandstone", roof="mud_brick", trim="smooth_quartz", door="birch", sh="spruce", bracket="birch"),
]
STONE = {"cobblestone": "mud_bricks", "cobblestone_stairs": "mud_brick_stairs", "stone_bricks": "cut_sandstone", "stone_brick_stairs": "sandstone_stairs"}
JOBS = [mc("composter", level=3), mc("cartography_table"), mc("loom", facing="south"), mc("fletching_table"), mc("stonecutter", facing="south"),
        mc("lectern", facing="south", has_book=False, powered=False), mc("barrel", facing="up", open=False), mc("smithing_table"),
        mc("brewing_stand", has_bottle_0=True, has_bottle_1=False, has_bottle_2=True), mc("smoker", facing="south", lit=False)]


# ---------------------------------------------------------------- 연결 블록
def jig(t, x, y, z, side, name, target, pool, joint="aligned", sel=0, plc=0, final=None):
    """side: 바깥을 보는 방향. final: 연결 뒤에 남을 블록 (없으면 지금 그 자리의 블록)"""
    st = final or t.get(x, y, z)
    s = "minecraft:structure_void" if st is None else st[0] + ("[" + ",".join(f"{k}={v}" for k, v in sorted(st[1].items())) + "]" if st[1] else "")
    ori = {"up": "up_north", "down": "down_south"}.get(side, side + "_up")
    t.__dict__.setdefault("jigs", []).append(dict(pos=(x, y, z), side=side, name=name, target=target, pool=pool, joint=joint, sel=sel, plc=plc))
    t.set(x, y, z, mc("jigsaw", orientation=ori),
          {"id": "minecraft:jigsaw", "name": name, "target": target, "pool": pool, "final_state": s, "joint": joint, "selection_priority": ("int", sel), "placement_priority": ("int", plc)})


def person(t, x, z, pool="relic:sun_village/villagers", y=F):
    jig(t, x, y, z, "up", "minecraft:bottom", "minecraft:bottom", pool, "rollable")


def entrance(t, x, z, side="south"):
    jig(t, x, F + 1, z, side, "relic:door", "relic:door", "minecraft:empty", final=AIR)


def lot(src, w, d, floor_fill=True):
    """땅 기준으로 지은 건물(src, y=0 이 땅)을 기초가 있는 조각으로 옮긴다"""
    top = max(p[1] for p in src.b) + 1
    t = Build(w, F + top, d)
    for (x, y, z), st in src.b.items():
        t.set(x, y + F, z, st, src.nbt.get((x, y, z)))
    for x in range(w):
        for z in range(d):
            if (x, F, z) in t.b and t.b[(x, F, z)] != GRASS:                 # 바닥이 있는 곳 밑은 돌 기초
                for y in range(F):
                    t.set(x, y, z, CS if y else mc("sandstone"))
            for y in range(F + 1, F + top):
                if (x, y, z) not in t.b:
                    t.b[(x, y, z)] = AIR
    return t


def loot_chests(t):
    for p, st in t.b.items():
        if st[0] == "minecraft:chest":
            t.nbt[p] = {"id": "minecraft:chest", "LootTable": LOOT}


def path(x, z):
    v = PATH_A(x, 0, z) * 0.6 + PATH_B(x, 0, z) * 0.4
    return mc("packed_mud") if v < 0.27 else mc("sandstone") if v < 0.42 else CS if v < 0.6 else SS


PATH_A, PATH_B = D.Noise((64, 1, 64), 3.5, 51), D.Noise((64, 1, 64), 2.2, 52)


# ---------------------------------------------------------------- 집
def cottage(seed, w=7, d=7):
    old, D.STYLES = D.STYLES, D_STYLES
    try:
        h = D.cottage(Build, V.interior, V.bed, V.door, seed, w, d)
    finally:
        D.STYLES = old
    dx = (1 + w) // 2
    for p, st in list(h.b.items()):
        n = st[0].split(":")[1]
        if n == "barrel" and p[1] == 1 and p[2] == d + 2:
            h.b[p] = JOBS[seed % len(JOBS)]
        elif n in ("coarse_dirt", "stone_brick_stairs") and p[1] == 0:
            h.b[p] = path(p[0], p[2])
        elif n == "barrel":
            h.b[p] = mc("decorated_pot", facing="north", cracked=False, waterlogged=False) if seed % 2 else mc("hay_block", axis="y")
        elif n in STONE:
            h.b[p] = ("minecraft:" + STONE[n], st[1])
    for z in (d + 2, d + 3):
        for x in range(1, w + 1):
            if (x, 0, z) not in h.b:
                h.b[(x, 0, z)] = path(x, z) if abs(x - dx) <= 1 else GRASS
    t = lot(h, w + 2, d + 4)
    loot_chests(t)
    person(t, dx, d // 2 + 2)
    entrance(t, dx, d + 3)
    return t


def villa(seed, w=9, d=8):
    """납작 지붕 집: 한쪽은 이층 탑방(작은 구리 돔), 한쪽은 옥상 테라스와 덩굴 시렁"""
    r = random.Random(seed * 31 + 7)
    t = Build(w + 2, 20, d + 4)
    wall = [SS, mc("white_terracotta"), mc("calcite")][seed % 3]
    beam, trim = [("stripped_birch_log", "birch"), ("stripped_oak_log", "oak"), ("stripped_spruce_log", "spruce")][seed % 3]
    x0, x1, z0, z1 = 1, w, 2, d + 1
    flip = seed % 2
    t.fill(x0, 0, z0, x1, 0, z1, mc("terracotta") if seed % 3 else CS)
    for y in range(1, 5):
        t.ring(x0, y, z0, x1, z1, CS if y == 1 else wall)
    t.fill(x0 + 1, 1, z0 + 1, x1 - 1, 4, z1 - 1, AIR)
    t.fill(x0, 5, z0, x1, 5, z1, SS)
    for x in (x0, x1):
        for z in (z0, z1):
            t.fill(x, 1, z, x, 4, z, CS)
    for x in range(x0 + 1, x1, 2):                                           # 벽 밖으로 나온 들보
        for z in (z0 - 1, z1 + 1):
            t.set(x, 4, z, log(beam, "z"))
    # 난간
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            t.set(x, 6, z, SWALL if x % 2 else CS)
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            t.set(x, 6, z, SWALL if z % 2 else CS)
    # 탑방 5x5
    a0 = x0 if not flip else x1 - 4
    a1, b0, b1 = a0 + 4, z0, z0 + 4
    for y in range(6, 10):
        t.ring(a0, y, b0, a1, b1, wall)
    for x in (a0, a1):
        for z in (b0, b1):
            t.fill(x, 6, z, x, 9, z, log(beam))
    t.fill(a0 + 1, 6, b0 + 1, a1 - 1, 9, b1 - 1, AIR)
    t.fill(a0, 10, b0, a1, 10, b1, SS)
    D.stair_ring(t, a0 - 1, 10, b0 - 1, a1 + 1, b1 + 1, SST, "top")
    am, bm = a0 + 2, b0 + 2
    if seed % 3 != 2:
        dome(t, am, bm, 11, 2, 3, lambda u, x, z: (CU, CUS), th=9)
        t.set(am, 14, bm, mc("lightning_rod", facing="up", powered=False, waterlogged=False))
    else:
        for x in range(a0, a1 + 1):
            for z in (b0, b1):
                t.set(x, 11, z, CS if (x - a0) % 2 == 0 else slab(SST))
        for z in range(b0, b1 + 1):
            for x in (a0, a1):
                t.set(x, 11, z, CS if (z - b0) % 2 == 0 else slab(SST))
    t.set(am, 9, bm, HANG)
    for q in ((am, b0), (a0 if flip == 0 else a1, bm)):
        t.fill(q[0], 7, q[1], q[0], 8, q[1], pane())
    t.set(am, 6, b1, V.door(trim, "north", "lower"))                         # 테라스로 나가는 문
    t.set(am, 7, b1, V.door(trim, "north", "upper"))
    # 문과 창
    dx = (x0 + x1) // 2
    t.set(dx, 1, z1, V.door(trim, "north", "lower"))
    t.set(dx, 2, z1, V.door(trim, "north", "upper"))
    for x in (dx - 1, dx + 1):
        t.fill(x, 1, z1, x, 3, z1, log(beam))
    t.set(dx, 3, z1, log(beam, "x"))
    for x in (dx - 3, dx + 3):
        t.fill(x, 2, z1, x, 3, z1, pane())
        t.set(x, 1, z1 + 1, stair(SST, "north", "top"))
        t.set(x, 2, z1 + 1, mc(r.choice(["potted_poppy", "potted_dandelion", "potted_cactus", "potted_azure_bluet"])))
    for x in (x0, x1):
        t.fill(x, 2, z0 + 3, x, 3, z0 + 4, pane())
    c = ["orange", "yellow", "red", "light_blue"][seed % 4]                  # 문 위 차양
    for x in range(dx - 2, dx + 3):
        t.set(x, 4, z1 + 1, mc((c if x % 2 else "white") + "_wool"))
    # 사다리: 1층에서 탑방으로
    lx = a0 + 1 if not flip else a1 - 1
    for y in range(1, 6):
        t.set(lx, y, z0 + 1, mc("ladder", facing="south", waterlogged=False))
    # 테라스: 덩굴 시렁과 화분
    p0, p1 = (a1 + 1, x1 - 1) if not flip else (x0 + 1, a0 - 1)
    if p1 - p0 >= 1:
        for x in (p0, p1):
            for z in (z0 + 1, z0 + 4):
                t.fill(x, 6, z, x, 7, z, fence(trim))
        for x in range(p0, p1 + 1):
            for z in range(z0 + 1, z0 + 5):
                t.set(x, 8, z, LEAF[(x + z // 2) % 2] if (x + z) % 3 else slab(trim))
        t.set(p0, 6, z1 - 1, mc("hay_block", axis="y"))
    t.set(p1 if not flip else p0, 6, z1 - 1, mc("decorated_pot", facing="north", cracked=False, waterlogged=False))
    # 안 (사다리 자리는 비운다)
    ix = x1 - 1 if not flip else x0 + 1
    s = -1 if not flip else 1
    V.bed(t, ix, 1, z0 + 2, "north", r.choice(["orange", "yellow", "red", "cyan"]))
    t.set(ix + s, 1, z0 + 1, mc("chest", facing="south", type="single", waterlogged=False))
    t.set(ix, 1, z1 - 1, JOBS[(seed * 3 + 1) % len(JOBS)])
    t.set(ix, 1, z1 - 2, mc("crafting_table"))
    o = x0 + 1 if not flip else x1 - 1
    t.set(o, 1, z1 - 1, mc("furnace", facing="east" if not flip else "west", lit=False))
    t.set(o, 1, z1 - 2, mc("bookshelf"))
    t.set(dx, 4, (z0 + z1) // 2, HANG)
    for x in range(dx - 1, dx + 2):
        t.set(x, 1, (z0 + z1) // 2, mc(c + "_carpet"))
    V.bed(t, am, 6, b0 + 2, "north", "white") if seed % 2 else t.set(am, 6, b0 + 1, mc("lectern", facing="south", has_book=False, powered=False))
    for z in (z1 + 1, z1 + 2):
        for x in range(x0, x1 + 1):
            t.set(x, 0, z, path(x, z) if abs(x - dx) <= 1 or z == z1 + 1 and abs(x - dx) <= 2 else GRASS)
    t.set(x0, 1, z1 + 1, LEAF[seed % 2])
    t.set(x1, 1, z1 + 1, LEAF[(seed + 1) % 2])
    q = lot(t, w + 2, d + 4)
    loot_chests(q)
    person(q, dx, z1 - 2)
    entrance(q, dx, d + 3)
    return q


def shop(theme, w=9, d=9):
    """광장 가게: 스폰 마을 가게를 신전 마을 재료로"""
    old = V.THEMES[theme]
    T = V.THEMES[theme] = dict(old, wall=SS if theme != "inn" else mc("white_terracotta"), frame="stripped_oak_log", base=CS,
                               roof="waxed_cut_copper" if theme != "food" else "brick", door="oak", floor=mc("oak_planks"))
    try:
        b = V.shop(theme, w, d)
        D.redo_roof(b, T, w, d, trim="smooth_quartz")
    finally:
        V.THEMES[theme] = old
    for p, st in list(b.b.items()):
        n = st[0].split(":")[1]
        if n == "stone_brick_stairs":
            b.b[p] = ("minecraft:sandstone_stairs", st[1])
        elif n in ("stone_bricks", "polished_andesite") and p[1] == 0:
            b.b[p] = path(p[0], p[2])
        elif n == "spruce_fence":
            b.b[p] = ("minecraft:acacia_fence", st[1])
    t = lot(b, w + 2, d + 3)
    loot_chests(t)
    dx = (1 + w) // 2
    person(t, dx, d - 2)
    entrance(t, dx, d + 2)
    return t


# ---------------------------------------------------------------- 사당, 밭, 꽃밭, 작은 빈터
def shrine():
    t = Build(11, 20, 12)
    c = 5
    S.disc(t, c, c, 0, 5, lambda x, z, d: CS if d > 4 else CU if d > 3 else SS)
    S.disc(t, c, c, 1, 4, lambda x, z, d: QZ if d > 3 else SS)
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4
        x, z = c + round(3.6 * math.cos(a)), c + round(3.6 * math.sin(a))
        t.fill(x, 2, z, x, 5, z, QP)
        t.set(x, 6, z, CHQ)
    S.disc(t, c, c, 7, 4, lambda x, z, d: None if d < 2.6 else QZ)
    S.disc(t, c, c, 7, 5, lambda x, z, d: None if d < 4.4 else slab(QS))
    dome(t, c, c, 8, 4, 5, lambda u, x, z: (CU, CUS), th=1.4)
    t.set(c, 13, c, CUB)
    t.set(c, 14, c, SUN)
    t.set(c, 15, c, mc("lightning_rod", facing="up", powered=False, waterlogged=False))
    for x in range(c - 1, c + 2):
        t.set(x, 1, c + 5, stair(QS, "north"))
        t.set(x, 0, c + 5, SS)
        t.set(x, 0, c + 6, path(x, 6))
        t.set(x, 1, c + 4, QZ)
    t.set(c, 2, c, CHQ)
    t.set(c, 3, c, SUN)
    for x, z in ((c - 1, c), (c + 1, c), (c, c - 1)):
        t.set(x, 2, z, stair(CUS, "east" if x < c else "west" if x > c else "south"))
    t.set(c - 2, 2, c - 2, mc("brewing_stand", has_bottle_0=True, has_bottle_1=True, has_bottle_2=False))
    t.set(c + 2, 2, c - 2, mc("chest", facing="south", type="single", waterlogged=False))
    t.set(c - 2, 2, c + 1, mc("yellow_candle", candles=3, lit=True, waterlogged=False))
    t.set(c + 2, 2, c + 1, mc("yellow_candle", candles=3, lit=True, waterlogged=False))
    q = lot(t, 11, 12)
    loot_chests(q)
    person(q, c, c + 2, y=F + 1)
    entrance(q, c, 11)
    return q


def farm(kind, w=11, d=10):
    t = Build(w, 6, d + 1)
    crop = {"wheat": ("wheat", 7), "carrots": ("carrots", 7), "beetroots": ("beetroots", 3), "potatoes": ("potatoes", 7)}
    a, b = kind
    for x in range(w):
        for z in range(d):
            rim = x in (0, w - 1) or z in (0, d - 1)
            if rim:
                t.set(x, 0, z, log("stripped_acacia_log", "x" if z in (0, d - 1) else "z"))
                t.set(x, 1, z, fence("acacia"))
            elif x == w // 2:
                t.set(x, 0, z, mc("sandstone_slab", type="bottom", waterlogged=True) if z % 4 == 2 else WATER)
            else:
                n, age = crop[a if x < w // 2 else b]
                t.set(x, 0, z, mc("farmland", moisture=7))
                t.set(x, 1, z, mc(n, age=age - (x * z % 3 if age > 3 else x * z % 2)))
    g = 3
    t.set(g, 1, d - 1, mc("acacia_fence_gate", facing="south", in_wall=False, open=False, powered=False))
    for x in (0, w - 1):
        for z in (0, d - 1):
            t.set(x, 1, z, CS)
            t.set(x, 2, z, SWALL)
            t.set(x, 3, z, LANTERN)
    t.set(w - 2, 0, 1, mc("dirt"))
    t.set(w - 2, 1, 1, mc("composter", level=5))
    t.set(1, 0, 1, mc("dirt"))
    t.set(1, 1, 1, mc("hay_block", axis="y"))
    t.set(1, 2, 1, mc("hay_block", axis="x"))
    t.set(2, 0, 1, mc("dirt"))
    t.set(2, 1, 1, mc("hay_block", axis="z"))
    s = (w - 3, d // 2)                                                      # 허수아비
    t.set(s[0], 0, s[1], mc("dirt"))
    t.fill(s[0], 1, s[1], s[0], 2, s[1], fence("acacia"))
    t.set(s[0], 3, s[1], mc("carved_pumpkin", facing="south"))
    t.set(s[0] - 1, 2, s[1], fence("acacia"))
    t.set(s[0] + 1, 2, s[1], fence("acacia"))
    for x in range(w):
        t.set(x, 0, d, path(x, d) if abs(x - g) <= 1 else GRASS)
    q = Build(w, F + 6, d + 1)
    for (x, y, z), st in t.b.items():
        q.set(x, y + F, z, st)
    for x in range(w):
        for z in range(d + 1):
            for y in range(1, F):
                q.set(x, y, z, mc("dirt"))
            for y in range(F + 1, F + 6):
                if (x, y, z) not in q.b:
                    q.b[(x, y, z)] = AIR
    entrance(q, g, d)
    return q


def flat_lot(t, w, d):
    """흙 바닥 조각: 땅 층은 이미 놓여 있다"""
    top = max(p[1] for p in t.b) + 1
    q = Build(w, F + top, d)
    for (x, y, z), st in t.b.items():
        q.set(x, y + F, z, st, t.nbt.get((x, y, z)))
    for x in range(w):
        for z in range(d):
            for y in range(1, F):
                q.set(x, y, z, mc("dirt"))
            for y in range(F + 1, F + top):
                if (x, y, z) not in q.b:
                    q.b[(x, y, z)] = AIR
    return q


def sunflowers(w=9, d=9):
    """해바라기 밭: 가운데 앉을 자리"""
    t = Build(w, 6, d)
    c = w // 2
    for x in range(w):
        for z in range(d):
            walk = x == c and z >= 2 or z == 4 and 2 <= x <= w - 3
            t.set(x, 0, z, path(x, z) if walk else GRASS)
            rim = x in (0, w - 1) or z in (0, d - 1)
            if rim and not walk:
                t.set(x, 1, z, LEAF[(x + z) // 3 % 2])
            elif not walk and (x + 2 * z) % 5 != 0:
                t.set(x, 1, z, mc("sunflower", half="lower"))
                t.set(x, 2, z, mc("sunflower", half="upper"))
    for x in (c - 1, c, c + 1):
        t.set(x, 0, 1, CS)
        t.set(x, 0, 2, CS)
        t.b.pop((x, 2, 2), None)
        t.b.pop((x, 2, 1), None)
        t.set(x, 1, 1, mc("acacia_planks"))
        t.set(x, 1, 2, stair("acacia", "north"))
    q = flat_lot(t, w, d)
    entrance(q, c, d - 1)
    return q


def grove(seed=0, w=7, d=7):
    """작은 쉼터: 나무 한 그루, 화단, 등불"""
    t = Build(w, 12, d)
    c = w // 2
    for x in range(w):
        for z in range(d):
            t.set(x, 0, z, path(x + 9, z + seed) if x == c and z > 3 or z == d - 1 and x else GRASS)
    S.tree(t, c, 1, 2 + seed % 2)
    fl = ["dandelion", "orange_tulip", "oxeye_daisy", "poppy"]
    for x in range(w):
        for z in range(d - 1):
            if (x, 1, z) not in t.b and t.get(x, 0, z) == GRASS:
                v = PATH_B(x + 20, 0, z + seed * 5)
                if v > 0.55:
                    t.set(x, 1, z, mc(fl[(x // 3 + seed) % 4]))
                elif v < 0.35:
                    t.set(x, 1, z, mc("short_grass"))
    t.set(0, 1, d - 1, SWALL)
    t.set(0, 0, d - 1, CS)
    t.set(0, 2, d - 1, LANTERN)
    q = flat_lot(t, w, d)
    entrance(q, c, d - 1)
    return q


def well():
    t = Build(5, 7, 6)
    t.fill(0, 0, 0, 4, 0, 4, CS)
    t.fill(1, 1, 1, 3, 1, 3, SS)
    t.set(2, 1, 2, WATER)
    t.set(2, 0, 2, WATER)
    D.stair_ring(t, 1, 1, 1, 3, 3, SST, "top", True)
    for x in (1, 3):
        for z in (1, 3):
            t.set(x, 1, z, CS)
            t.fill(x, 2, z, x, 3, z, fence("acacia"))
    D.stair_ring(t, 0, 4, 0, 4, 4, CUS)
    t.fill(1, 4, 1, 3, 4, 3, CU)
    D.stair_ring(t, 1, 5, 1, 3, 3, CUS)
    t.set(2, 5, 2, CU)
    t.set(2, 6, 2, slab(CUS))
    t.set(2, 3, 2, HANG)
    for x in range(1, 4):
        t.set(x, 0, 5, path(x, 5))
    q = lot(t, 5, 6)
    q.set(2, F, 2, WATER)
    q.set(2, F - 1, 2, WATER)
    entrance(q, 2, 5)
    return q


# ---------------------------------------------------------------- 해시계 광장 (27 x 27)
def plaza():
    n = 27
    t = Build(n, 16, n)
    c = 13
    hx = lambda x, z: math.hypot(x - c, z - c)
    for x in range(n):
        for z in range(n):
            r = hx(x, z)
            road = abs(x - c) <= 2 or abs(z - c) <= 2
            if r > 15.5 and not road:
                t.set(x, 0, z, GRASS)
            else:
                t.set(x, 0, z, QZ if 5.6 < r < 6.6 else CU if 11.6 < r < 12.5 else CS if r < 5.7 else path(x, z))
    S.disc(t, c, c, 1, 5, lambda x, z, d: slab(QS) if d > 4.3 else QZ if d > 3.4 else SS)   # 해시계 판
    for i in range(12):                                                      # 열두 시각 돌
        a = i * math.pi / 6
        x, z = c + round(4 * math.cos(a)), c + round(4 * math.sin(a))
        t.set(x, 1, z, CUB if i % 3 else GOLD)
    for i in range(6):                                                       # 비스듬히 선 바늘
        if i:
            t.fill(c, 2, c - 3 + i, c, 2 + i, c - 3 + i, QZ)
        t.set(c, 2 + i, c - 3 + i, stair(CUS, "south"))
    t.fill(c, 2, c + 3, c, 7, c + 3, QP)
    t.set(c, 8, c + 3, SUN)
    t.set(c, 9, c + 3, slab(CUS))
    # 종탑: 북서쪽
    bx, bz = 6, 6
    for x in (bx - 1, bx + 1):
        for z in (bz - 1, bz + 1):
            t.fill(x, 1, z, x, 4, z, QP)
            t.set(x, 1, z, CHQ)
    t.fill(bx - 1, 5, bz - 1, bx + 1, 5, bz + 1, CU)
    D.stair_ring(t, bx - 2, 5, bz - 2, bx + 2, bz + 2, CUS)
    D.stair_ring(t, bx - 1, 6, bz - 1, bx + 1, bz + 1, CUS)
    t.set(bx, 6, bz, CU)
    t.set(bx, 7, bz, GOLD)
    t.set(bx, 4, bz, mc("bell", facing="north", attachment="ceiling", powered=False))
    # 노점 셋
    goods = [("melon", "hay_block", "pumpkin"), ("hay_block", "melon", "honeycomb_block"), ("pumpkin", "cake", "melon")]
    for (x0, z0), col, g in zip(((19, 5), (5, 19), (19, 19)), ("orange", "yellow", "light_blue"), goods):
        for x in (0, 2):
            t.fill(x0 + x, 1, z0, x0 + x, 3, z0, fence("acacia"))
            t.fill(x0 + x, 1, z0 + 2, x0 + x, 2, z0 + 2, fence("acacia"))
        for x in range(3):
            k = "white" if x == 1 else col
            t.set(x0 + x, 4, z0, mc(k + "_wool"))
            t.set(x0 + x, 4, z0 + 1, mc(k + "_wool"))
            t.set(x0 + x, 3, z0 + 2, mc(k + "_wool"))
            t.set(x0 + x, 4, z0 + 2, mc(k + "_carpet"))
            t.set(x0 + x, 1, z0 + 1, mc(g[x], axis="y") if g[x] == "hay_block" else mc(g[x], bites=0) if g[x] == "cake" else mc(g[x]))
        t.set(x0 + 1, 3, z0 + 1, HANG)
        t.set(x0 + 1, 1, z0, mc("decorated_pot", facing="north", cracked=False, waterlogged=False))
    # 등불과 화분, 귀퉁이 나무
    for x, z in ((10, 3), (16, 3), (10, 23), (16, 23), (3, 10), (3, 16), (23, 10), (23, 16)):
        lamp(t, x, z)
    for x, z in ((1, 1), (25, 1), (1, 25), (25, 25)):
        t.set(x, 0, z, GRASS)
        S.tree(t, x, 1, z)
    q = flat_lot(t, n, n)
    st = "relic:sun_village/street"
    jig(q, c, F + 1, 0, "north", "relic:plaza", "relic:plaza", "minecraft:empty", final=AIR)
    for x, z, s in ((c, n - 1, "south"), (0, c, "west"), (n - 1, c, "east")):
        jig(q, x, F + 1, z, s, "relic:street", "relic:street", st, sel=10, plc=10, final=AIR)
    for i, (x, s) in enumerate(((0, "west"), (0, "west"), (n - 1, "east"), (n - 1, "east"))):
        jig(q, x, F + 1, 5 if i % 2 == 0 else 21, s, "relic:door", "relic:door", f"relic:sun_village/shop_{i}", sel=11, plc=9, final=AIR)
    for x in (5, 21):
        jig(q, x, F + 1, n - 1, "south", "relic:door", "relic:door", "relic:sun_village/house", sel=5, final=AIR)
    person(q, 10, 7, "minecraft:village/common/iron_golem")
    person(q, 17, 8, "minecraft:village/common/cats")
    person(q, 8, 17, "minecraft:village/common/cats")
    person(q, 18, 16)
    return q


def lamp(t, x, z, y=1):
    t.set(x, y, z, CS)
    t.fill(x, y + 1, z, x, y + 2, z, SWALL)
    t.set(x, y + 3, z, LANTERN)


# ---------------------------------------------------------------- 길 (땅 층 y=0, 연결 블록 y=1)
ROAD_H = 16                                              # 높이를 넉넉히 잡아 언덕에서도 집과 길이 겹치지 않게 한다


def road(w, d, doors=(), wide=5, bend=0, seed=0, deco=True):
    """d 칸 길. bend: 중간에서 옆으로 비키는 칸 수. doors: 양옆 집 자리 z"""
    t = Build(w, ROAD_H, d)
    half = wide // 2
    a, b = (half, w - 1 - half) if bend >= 0 else (w - 1 - half, half)
    for z in range(d):
        u = min(1, max(0, (z - d * 0.3) / (d * 0.4)))
        c = a + (b - a) * (u * u * (3 - 2 * u))
        for x in range(w):
            o = abs(x - c)
            if o <= half - 0.4 or (o <= half + 0.4 and (PATH_B(x + seed * 7 % 40, 0, z + seed * 3 % 30) > 0.42 or z in (0, d - 1))):
                t.set(x, 0, z, path((x + seed * 11) % 60, (z + seed * 5) % 60))
    street, node = "relic:street", "relic:sun_village/node"
    jig(t, a, 1, 0, "north", street, street, node, sel=10, plc=5)
    jig(t, b, 1, d - 1, "south", street, street, node, sel=10, plc=5)
    for z in doors:
        for x, s in ((0, "west"), (w - 1, "east")):
            jig(t, x, 1, z, s, "relic:door", "relic:door", "relic:sun_village/house")
    if deco:
        for i, z in enumerate(range(d // 4, d - 2, 11)):
            x = 0 if (i + seed) % 2 == 0 else w - 1
            if z not in doors and (x, 1, z) not in t.b:
                lamp(t, x, z)
    return t


def crossing(kind, n=7):
    """네거리. kind: plain 무늬 바닥, tree 나무 화단"""
    t = Build(n, ROAD_H, n)
    c = n // 2
    for x in range(n):
        for z in range(n):
            if abs(x - c) == c and abs(z - c) == c:
                continue
            r = math.hypot(x - c, z - c)
            t.set(x, 0, z, CU if kind == "plain" and 1.6 < r < 2.5 else QZ if r < 1 else path(x, z + 20))
    for x, z in ((1, 1), (n - 2, n - 2)):
        lamp(t, x, z)
    if kind == "tree":
        for x in range(c - 1, c + 2):
            for z in range(c - 1, c + 2):
                t.set(x, 1, z, CS if (x, z) != (c, c) else GRASS)
        for y in range(2, 5):
            t.set(c, y, c, log("acacia_log"))
        for x in range(c - 2, c + 3):
            for z in range(c - 2, c + 3):
                for y in range(5, 8):
                    if (x - c) ** 2 + (z - c) ** 2 + ((y - 5.4) * 1.4) ** 2 < 6.4 and (x, y, z) not in t.b:
                        t.set(x, y, z, mc("oak_leaves", persistent=True, distance=1, waterlogged=False))
    for x, z, s in ((c, 0, "north"), (c, n - 1, "south"), (0, c, "west"), (n - 1, c, "east")):
        jig(t, x, 1, z, s, "relic:street", "relic:street", "relic:sun_village/street", sel=5, plc=4)
    return t


def avenue(d=9):
    """신전 앞문과 해시계 광장을 잇는 넓은 길"""
    t = Build(9, ROAD_H, d)
    for z in range(d):
        for x in range(9):
            t.set(x, 0, z, QZ if x in (0, 8) else CU if x in (1, 7) else path(x, z))
    for z in (1, d - 2):
        for x in (0, 8):
            lamp(t, x, z)
    jig(t, 4, 1, 0, "north", "relic:avenue", "relic:avenue", "minecraft:empty")
    jig(t, 4, 1, d - 1, "south", "relic:plaza", "relic:plaza", "relic:sun_village/plaza", sel=20, plc=50)
    return t


def pieces():
    """이름 -> 조각"""
    out = {"avenue": avenue(), "plaza": plaza(), "shrine": shrine(), "well": well(), "sunflowers": sunflowers(),
           "grove_0": grove(0), "grove_1": grove(1),
           "road_0": road(5, 23, (5, 17), seed=1), "road_1": road(8, 23, (5, 17), bend=1, seed=2),
           "road_2": road(8, 23, (5, 17), bend=-1, seed=3), "road_3": road(5, 13, (6,), seed=4),
           "cross_0": crossing("plain"), "cross_1": crossing("tree"),
           "farm_0": farm(("wheat", "carrots")), "farm_1": farm(("beetroots", "wheat")), "farm_2": farm(("potatoes", "wheat"))}
    for i in range(10):
        out[f"house_{i}"] = cottage(i, 9 if i in (4, 9) else 7, 7)
    for i in range(6):
        out[f"villa_{i}"] = villa(i)
    for i, k in enumerate(("smith", "inn", "general", "food")):
        out[f"shop_{i}"] = shop(k)
    return out


POOLS = {   # 이름: ([(조각, 무게)], 자리가 모자랄 때 대신 쓰는 묶음, 놓는 방식)
    "avenue": ([("avenue", 1)], None, "terrain_matching"),
    "plaza": ([("plaza", 1)], None, "rigid"),
    "street": ([("road_0", 3), ("road_1", 3), ("road_2", 3), ("road_3", 2)], "short", "terrain_matching"),
    "short": ([("road_3", 1)], None, "terrain_matching"),
    "node": ([("cross_0", 3), ("cross_1", 2)], None, "terrain_matching"),
    "house": ([(f"house_{i}", 2) for i in range(10)] + [(f"villa_{i}", 3) for i in range(6)] +
              [("farm_0", 3), ("farm_1", 2), ("farm_2", 2), ("shrine", 2), ("sunflowers", 3)], "small", "rigid"),
    "small": ([("grove_0", 3), ("grove_1", 3), ("well", 2)], None, "rigid"),
    **{f"shop_{i}": ([(f"shop_{i}", 1)], "house", "rigid") for i in range(4)},
}
