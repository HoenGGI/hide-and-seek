"""스폰 성 만들기 (큰 성 안에 마을이 있는 모양): python3 spawn-castle/make_castle.py

결과
  spawn-castle/spawn_castle.schem   월드에딧 설계도 (Sponge 3 형식)  ->  plugins/WorldEdit/schematics/
  spawn-castle/spawn_castle_1~4.schem  같은 성을 남북 네 조각으로 나눈 것 (서버가 오래 멈추지 않게)
  spawn-castle/preview.png          비스듬히 본 그림 (남동쪽 위에서)
  spawn-castle/preview_hall.png     본성을 반으로 자른 속
  spawn-castle/preview_town.png     남쪽 아랫마을만 가까이
  spawn-castle/map.png              위에서 본 지도

195 x 104 x 245. 두 겹 성: 남쪽은 마을이 있는 아랫성, 북쪽은 여섯 칸 높은 윗성(본성, 훈련장, 정원).
가게와 집은 spawn-village/make_village.py 의 것을 같이 쓴다.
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
from make_village import (AIR, GRASS, DIRT, STONE, LANTERN, HANG, WATER, HEDGE, HEDGE_F, Build, bed, cherry_tree,  # noqa: E402
                          connect, fence, log, mc, pane, paste_rot, shop, sign_nbt, slab, stair)

SX, SY, SZ = 195, 104, 245
C = 97                 # 남북으로 난 큰길 가운데 (x). 좌우 대칭: x <-> 194 - x
PZ = 160               # 분수 광장 가운데 (z)
G = 5                  # 땅 높이
UP = 6                 # 윗성 땅은 이만큼 높다
F = G + 3              # 본성 바닥 높이 (본성의 작은 좌표에서)
WT = G + 16            # 성벽 위 길 높이
IN = 22                # 바깥 성벽 안쪽이 시작하는 칸
IZ = 104               # 안쪽 성벽(윗성과 아랫성 사이) 가운데 z
V.G = G

SB, DB, SS = mc("stone_bricks"), mc("deepslate_bricks"), mc("smooth_stone")
PA, CSB, PD = mc("polished_andesite"), mc("chiseled_stone_bricks"), mc("polished_deepslate")
KW = mc("calcite")                                      # 본성 벽 (밝은 돌)
ROOF = mc("dark_prismarine")
GOLD, OAK = mc("gold_block"), mc("dark_oak_planks")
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
V.THEMES["house_c"] = dict(V.THEMES["house"], wall=mc("mushroom_stem"), roof="deepslate_tile", frame="stripped_dark_oak_log", door="dark_oak")


# ---------------------------------------------------------------- 탑
def flag(t, x, y, z, col="red"):
    t.fill(x, y, z, x, y + 5, z, fence("dark_oak"))
    for i in range(1, 5):
        t.fill(x + i, y + 3 + (i > 2), z, x + i, y + 5, z, mc(col + "_wool"))
    t.set(x, y + 6, z, GOLD)


def round_tower(t, cx, cz, r, h, roof_h, floors, doors=(), lad=-1):
    """둥근 탑. h: 꼭대기 바닥 높이(땅에서). floors: 층 바닥 높이들(땅에서).
    doors: (dx, dz, 높이) 문 방향과 문턱 바닥 높이. lad: 사다리가 달린 벽 (-1 북쪽, 1 남쪽)."""
    R = int(r + 3)
    top = G + h
    for x in range(cx - R, cx + R + 1):
        for z in range(cz - R, cz + R + 1):
            d = math.hypot(x - cx, z - cz)
            ang = math.degrees(math.atan2(z - cz, x - cx)) % 360
            if d <= r + 1:
                t.fill(x, 0, z, x, G, z, DB if d > r - 1.7 else SB)
                t.fill(x, G + 1, z, x, G + 2, z, DB if d > r - 1.7 else AIR)
            if d <= r:
                for y in range(G + 1, top + 1):
                    k = y - G
                    if d > r - 1.7:
                        t.set(x, y, z, DB if k <= 3 else SS if k in (WT - G, h - 6) else SB)
                    else:
                        t.set(x, y, z, OAK if k in floors else AIR)
            if r < d <= r + 1.1:                            # 튀어나온 총안 둘레
                t.set(x, top - 1, z, DB)
                t.set(x, top, z, SB)
            if d <= r:
                t.set(x, top, z, SB)
            if r < d <= r + 1.1:
                t.set(x, top + 1, z, SB)
                if int(ang / (360 / (4 * round(r / 1.6)))) % 2 == 0:
                    t.set(x, top + 2, z, SB)
    if True:
        for k in range(8):
            a = math.radians(45 * k + 22.5)
            for y0 in [f + 3 for f in floors] + [4]:
                if y0 + 1 >= h - 1:
                    continue
                for rr in (r - 1.2, r - 0.4):
                    x, z = round(cx + math.cos(a) * rr), round(cz + math.sin(a) * rr)
                    t.fill(x, G + y0, z, x, G + y0 + 1, z, pane("iron_bars"))
    # 원뿔 지붕 (속은 비움)
    for i in range(roof_h):
        rr = (r + 0.1) * (1 - i / roof_h) + 0.3
        for x in range(cx - R, cx + R + 1):
            for z in range(cz - R, cz + R + 1):
                d = math.hypot(x - cx, z - cz)
                if d <= rr:
                    t.set(x, top + 1 + i, z, ROOF if d > rr - 1.6 else AIR)
    flag(t, cx, top + roof_h + 1, cz)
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
        for k in range(int(r - 2), int(r + 3)):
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


def square_tower(t, x0, z0, x1, z1, y0, y1, roof=True, step=2, floors=(), windows=True, col="red", w=None):
    """네모 탑. y0: 바닥(이 위부터 벽), y1: 꼭대기 바닥. 귀퉁이는 어두운 기둥, 꼭대기는 튀어나온 총안 + 뾰족 지붕."""
    w = w or SB
    t.fill(x0, y0, z0, x1, y0, z1, SB)
    t.fill(x0, y0 + 1, z0, x1, y1, z1, w)
    t.fill(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y1 - 1, z1 - 1, AIR)
    for x in (x0, x1):
        for z in (z0, z1):
            t.fill(x, y0 + 1, z, x, y1, z, DB)
    for f in floors:
        t.fill(x0 + 1, f, z0 + 1, x1 - 1, f, z1 - 1, OAK)
        t.ring(x0, f, z0, x1, z1, SS)
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    if windows:
        levels = [f + 3 for f in floors] + ([] if floors else [y0 + 5]) + [y1 - 6]
        for y in sorted(set(levels)):
            for q in ((-1, 0, 1) if x1 - x0 >= 12 else (0,)):
                hgt = 3 if q == 0 else 2
                for x in (x0, x1):
                    t.fill(x, y, mz + q, x, y + hgt, mz + q, pane())
                for z in (z0, z1):
                    t.fill(mx + q, y, z, mx + q, y + hgt, z, pane())
    a, b, c, d = x0 - 1, z0 - 1, x1 + 1, z1 + 1
    for x in range(a, c + 1):
        for z in (b, d):
            t.set(x, y1 - 1, z, stair("stone_brick", "south" if z == b else "north", "top"))
    for z in range(b + 1, d):
        for x in (a, c):
            t.set(x, y1 - 1, z, stair("stone_brick", "east" if x == a else "west", "top"))
    t.ring(a, y1, b, c, d, SS)
    t.ring(a, y1 + 1, b, c, d, SB)
    for x in range(a, c + 1):
        for z in range(b, d + 1):
            if (x in (a, c) or z in (b, d)) and ((x - a) % 4 < 2 if z in (b, d) else (z - b) % 4 < 2):
                t.set(x, y1 + 2, z, SB)
    if roof:
        y = y1 + 1
        i = 0
        while x0 + i <= x1 - i and z0 + i <= z1 - i:
            for s in range(step):
                t.fill(x0 + i, y, z0 + i, x1 - i, y, z1 - i, AIR)
                t.ring(x0 + i, y, z0 + i, x1 - i, z1 - i, ROOF)
                y += 1
            i += 1
        flag(t, mx, y, mz, col)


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
    """성벽 단면 한 칸. d: 0 바깥으로 나온 총안 줄, 1~5 벽 몸통 (5 가 안쪽 면). side: 바깥쪽 방향."""
    if d == 0:
        t.fill(x, 1, z, x, G + 2, z, DB)
        t.set(x, G + 3, z, stair("deepslate_brick", FACE[side]))
        if along % 10 in (4, 5):                            # 버팀 기둥
            t.fill(x, G + 3, z, x, WT - 1, z, DB)
        else:
            t.set(x, WT - 1, z, stair("stone_brick", FACE[side], "top"))
        t.set(x, WT, z, SB)
        t.set(x, WT + 1, z, SB)
        if along % 4 < 2:
            t.set(x, WT + 2, z, SB)
        elif along % 20 == 2:
            t.set(x, WT + 2, z, LANTERN)
        return
    t.fill(x, 1, z, x, WT, z, SB)
    t.fill(x, G + 1, z, x, G + 2, z, DB)
    t.set(x, G + 11, z, SS)
    t.set(x, WT, z, PA if d in (2, 3, 4) else SB)
    if d == 1 and along % 10 == 0:                          # 화살 구멍
        t.fill(x, G + 6, z, x, G + 8, z, pane("iron_bars"))
    if d == 5:
        t.set(x, WT + 1, z, SWALL)
        if along % 10 in (4, 5):                            # 안쪽 벽의 세로 기둥
            t.fill(x, G + 1, z, x, WT, z, DB)
        if along % 10 == 9:
            t.set(x, WT + 2, z, LANTERN)


def walls(t):
    for x in range(SX):
        for z in range(SZ):
            off = min(x, SX - 1 - x, z, SZ - 1 - z)
            along = x if min(z, SZ - 1 - z) == off else z
            if 4 <= off <= 14:                              # 해자
                t.fill(x, 1, z, x, 1, z, SB)
                t.fill(x, 2, z, x, G - 1, z, WATER)
                t.set(x, G, z, AIR)
                if off in (4, 14):
                    t.fill(x, 1, z, x, G, z, SB if off == 14 else mc("cobblestone"))
            if 16 <= off <= 21:
                side = "north" if z == off else "south" if SZ - 1 - z == off else "west" if x == off else "east"
                wall_cell(t, x, z, off - 16, along, side)
    for x in range(IN, SX - IN):                            # 안쪽 성벽 (바깥쪽이 남쪽 마을을 본다)
        for d in range(6):
            wall_cell(t, x, IZ + 3 - d, d, x, "south")
    for x in (IN - 1, SX - IN):                             # 안쪽 성벽 위 길이 옆 성벽 길과 이어지는 자리
        for y in (WT + 1, WT + 2):
            t.fill(x, y, IZ - 1, x, y, IZ + 1, AIR)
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
        t.fill(x0, G + 1, z1, x0 + 8, G + 2, z1, DB)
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
        t.fill(56, G + 9, z, 62, G + 9, z, SS)
        t.fill(56, WT + 4, z, 62, WT + 4, z, SS)
        for x in range(56, 63):
            t.set(x, WT + 5, z, SB)
            if x % 2:
                t.set(x, WT + 6, z, SB)
    for x in range(57, 62):                                 # 올려 둔 쇠창살 문
        t.fill(x, G + 6, z1 - 2, x, G + 7, z1 - 2, pane("iron_bars"))
    # 통로 바닥과 등불, 성벽 위 길 연결
    t.fill(56, G, z0, 62, G, z1, PA)
    t.fill(58, G, z0, 60, G, z1, SS)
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
    t.ring(36, G + 1, 21, 82, 55, DB)
    t.ring(36, F, 21, 82, 55, SS)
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
    for y in (F + 1, F + 2):
        t.ring(X0, y, Z0, X1, Z1, DB)
    t.ring(X0, F + 15, Z0, X1, Z1, SS)
    a, b, c, d = X0 - 1, Z0 - 1, X1 + 1, Z1 + 1             # 처마 총안
    for x in range(a, c + 1):
        for z, f in ((b, "south"), (d, "north")):
            t.set(x, T - 1, z, stair("stone_brick", f, "top"))
            t.fill(x, T, z, x, T + 1, z, SB)
            if x % 4 < 2:
                t.set(x, T + 2, z, SB)
    for z in range(b, d + 1):
        for x, f in ((a, "east"), (c, "west")):
            t.set(x, T - 1, z, stair("stone_brick", f, "top"))
            t.fill(x, T, z, x, T + 1, z, SB)
            if z % 4 < 2:
                t.set(x, T + 2, z, SB)
    t.fill(X0, T, Z0, X1, T, Z1, PA)
    t.ring(X0, T, Z0, X1, Z1, SS)
    # 옆벽: 버팀 기둥과 색유리 창
    for z in (31, 36, 41, 46):
        for x in (X0 - 1, X1 + 1):
            t.fill(x, F + 1, z, x, F + 13, z, DB)
            t.set(x, F + 14, z, stair("deepslate_brick", "east" if x < C else "west"))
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
    for x in (47, 53, 65, 71):
        t.fill(x, F + 1, Z1 + 1, x, T - 2, Z1 + 1, DB)
        t.set(x, F + 1, Z1 + 1, CSB)
    for x in range(-4, 5):                                  # 앞으로 나온 문틀
        for y in range(1, 11):
            arch = 6 - max(0, abs(x) - 1)
            if y <= arch and abs(x) <= 3:
                t.fill(C + x, F + y, Z1 - 1, C + x, F + y, Z1 + 1, AIR)
            elif y <= arch + 2 + (abs(x) < 3):
                t.set(C + x, F + y, Z1 + 1, SS if y > arch or abs(x) == 4 else SB)
    for x in range(-4, 5):                                  # 장미창
        for y in range(-4, 5):
            r = math.hypot(x, y)
            p = (C + x, F + 12 + y)
            if p[1] <= F + 9 or p[1] > F + 14:
                continue
            if r <= 2.9:
                t.set(p[0], p[1], Z1, mc(("yellow" if r < 1.2 else "red" if r < 2 else "blue") + "_stained_glass"))
                t.set(p[0], p[1], Z1 - 1, AIR)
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
    for x0, z0, h in ((37, 46, 31), (73, 46, 31), (37, 22, 27), (73, 22, 27)):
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
    # ---- 가운데 큰 탑 (지붕 위)
    square_tower(t, 51, 27, 67, 43, T, T + 35, floors=(T + 10, T + 19), step=2, w=KW)
    t.fill(52, T + 1, 28, 66, T + 9, 42, AIR)
    t.fill(58, T + 1, 43, 60, T + 3, 43, AIR)               # 지붕 마당으로 나가는 문
    for x in (57, 61):
        t.fill(x, T + 1, 44, x, T + 3, 44, DB)
    t.fill(57, T + 4, 44, 61, T + 4, 44, SS)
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
    hall(t)
    # 양쪽 날개 건물로 가는 문 (홀 옆벽, 2층 계단 밑)
    for x in (41, 42, 76, 77):
        t.fill(x, F + 1, 38, x, F + 4, 39, AIR)
        t.fill(x, F + 5, 38, x, F + 5, 39, SS)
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
def street(t, x0, z0, x1, z1):
    """돌 테두리를 두른 길"""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = (x in (x0, x1)) if z1 - z0 > x1 - x0 else (z in (z0, z1))
            t.set(x, G, z, SB if e else PA)


def plaza(t):
    for x in range(C - 14, C + 15):
        for z in range(PZ - 14, PZ + 15):
            r = math.hypot(x - C, z - PZ)
            if r > 13.6:
                continue
            dx, dz = abs(x - C), abs(z - PZ)
            t.set(x, G, z, DB if r > 12.5 or 6.4 < r <= 7.4 else SS if dx == 0 or dz == 0 or dx == dz else PA)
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
            if r <= 2.3:
                t.fill(x, G, z, x, G + 2, z, SB)
                t.set(x, G + 3, z, WATER if r < 1.5 else slab("smooth_stone"))
                if 1.5 <= r:
                    t.set(x, G + 3, z, SB)
                    t.set(x, G + 4, z, slab("smooth_stone"))
                else:
                    t.set(x, G + 3, z, WATER)
    t.fill(C, G + 3, PZ, C, G + 6, PZ, CSB)
    for dx, dz, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
        t.set(C + dx, G + 6, PZ + dz, stair("stone_brick", f, "top"))
    t.set(C, G + 7, PZ, GOLD)
    t.set(C, G + 8, PZ, LANTERN)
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
        fl(43, f, z, 78, f, z, SS)
        fl(43, g + 1, z, 78, g + 1, z, DB)
    fl(43, f, 40, 43, f, 68, SS)
    fl(x0, f + 1, z0, x1, f + 14, z1, KW)
    fl(x0 + 1, f + 1, z0 + 1, x1, f + 13, z1 - 1, AIR)
    fl(x0 + 1, f, z0 + 1, x1, f, z1 - 1, PA)
    for z in (z0, z1):
        fl(x0, f + 1, z, x1, f + 2, z, DB)
        fl(x0, f + 14, z, x1, f + 14, z, SS)
        for x in range(53, 78, 5):                           # 버팀 기둥 사이 긴 색유리 창
            o = z + (-1 if z == z0 else 1)
            fl(x, f + 1, o, x, f + 12, o, DB)
            t.set(X(x), f + 13, o, stair("deepslate_brick", "south" if z == z0 else "north"))
            if x + 3 < 78:
                col = ("red" if (x // 5) % 2 else "yellow") if west else ("blue" if (x // 5) % 2 else "light_blue")
                fl(x + 2, f + 4, z, x + 3, f + 11, z, mc(col + "_stained_glass"))
    # 긴 지붕 (용마루 동서), 속은 비움
    for i in range(12):
        a, b, y = z0 - 1 + i, z1 + 1 - i, f + 14 + i
        if a > b:
            break
        fl(x0, y, a, x1, y, b, ROOF if i == 11 or a >= b - 1 else AIR)
        fl(x0, y, a, x1, y, a, ROOF)
        fl(x0, y, b, x1, y, b, ROOF)
        fl(x0, y, a + 1 if a < b else a, x0, y, b - 1 if a < b else b, KW)
    fl(x0, f + 26, 54, x1, f + 26, 54, SS)
    fl(x0, f + 17, 52, x0, f + 20, 56, mc("light_blue_stained_glass"))
    for x in range(53, 78, 5):                               # 지붕 들보와 매단 등불
        fl(x, f + 14, z0 + 1, x, f + 14, z1 - 1, log("stripped_dark_oak_log", "z"))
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
    t.fill(C - 5, g, 74, C + 5, g, IZ - 6, PA)
    for x in (C - 5, C + 5):
        t.fill(x, g, 74, x, g, IZ - 6, DB)
    t.fill(C, g, 74, C, g, IZ - 6, SS)
    for m in (0, 1):
        X = lambda v: SX - 1 - v if m else v
        t.fill(X(28), g, 72, X(92), g, 75, PA)               # 가로 길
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
    """둥근 과일나무"""
    h = 4 + seed % 2
    leaf = mc(kind + "_leaves", distance=1, persistent=True, waterlogged=False)
    for x in range(-3, 4):
        for z in range(-3, 4):
            for k in range(-2, 4):
                if x * x + z * z + (k * 1.25) ** 2 <= 9.5 and t.get(cx + x, y + h + k, cz + z) is None:
                    t.set(cx + x, y + h + k, cz + z, leaf)
    t.fill(cx, y, cz, cx, y + h, cz, log(kind + "_log"))


def barracks():
    """기사 숙소: 돌벽 이층, 1층 무기 걸이와 식탁, 2층 침대 줄"""
    w, d = 17, 9
    b = shop("barracks", w, d)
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
    t.fill(24, g, 32, 25, g, 74, PA)
    t.fill(SX - 26, g, 32, SX - 25, g, 74, PA)
    t.fill(24, g, 28, SX - 25, g, 31, PA)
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
    DT = mc("deepslate_tiles")
    t.fill(x0 - 1, G, z0 - 1, x1 + 1, f, z1 + 1, SB)
    t.ring(x0 - 1, f, z0 - 1, x1 + 1, z1 + 1, SS)
    t.fill(x0, f + 1, z0, x1, f + 13, z1, KW)
    t.fill(x0 + 1, f + 1, z0 + 1, x1 - 1, f + 13, z1 - 1, AIR)
    t.ring(x0, f + 13, z0, x1, z1, SS)
    for y in (f + 1, f + 2):
        t.ring(x0, y, z0, x1, z1, DB)
    for i in range(10):                                      # 뾰족 지붕 (용마루 남북)
        a, b, y = x0 - 1 + i, x1 + 1 - i, f + 13 + i * 2 - (i > 0) * i // 2
        for yy in range(y, y + 2):
            if a > b:
                break
            t.fill(a, yy, z0, b, yy, z1, AIR)
            t.fill(a, yy, z0, a, yy, z1, DT)
            t.fill(b, yy, z0, b, yy, z1, DT)
            for z in (z0, z1):
                t.fill(a + 1 if a < b else a, yy, z, b - 1 if a < b else b, yy, z, KW)
    for z in range(z0 + 3, z1 - 7, 5):                       # 버팀 기둥, 색유리 긴 창
        for x, fc in ((x0 - 1, "east"), (x1 + 1, "west")):
            t.fill(x, f + 1, z, x, f + 11, z, DB)
            t.set(x, f + 12, z, stair("deepslate_brick", fc))
        for x in (x0, x1):
            for k, col in ((2, "red"), (3, "yellow")):
                t.fill(x, f + 4, z + k, x, f + 10, z + k, mc(col + "_stained_glass"))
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
        t.fill(x, f + 1, z1 + 6, x, f + 6, z1 + 6, DB)
    t.fill(cx - 2, f + 7, z1 + 6, cx + 2, f + 7, z1 + 6, SS)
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
    t.fill(cx - 2, G + 1, z1 + 6, cx - 2, G + 7, z1 + 6, DB)
    t.fill(cx + 2, G + 1, z1 + 6, cx + 2, G + 7, z1 + 6, DB)
    t.fill(cx - 1, G + 1, z1 + 6, cx + 1, G + 1, z1 + 6, stair("stone_brick", "north"))
    t.fill(cx - 3, G, z1 + 6, cx + 3, G, PZ - 4, PA)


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


def house(kind, w=7, d=7):
    h = shop(kind, w, d)
    if kind != "house":
        V.interior(h, "house", 1, w, 1, d)
    if V.THEMES[kind].get("stories", 1) == 2:                # 2층: 사다리, 침대, 등불
        for y in range(1, 6):
            h.set(2, y, 6, LAD["east"])
        bed(h, 5, 6, 3, "north", "green")
        h.set(2, 6, 2, mc("chest", facing="south", type="single", waterlogged=False))
        h.set(4, 9, 4, HANG)
    return h


KINDS = ["house_t", "house_b", "house", "house_u", "house_c"]


def put_house(t, n, k, x, z):
    paste_rot(t, house(KINDS[n % len(KINDS)]), k, x, G, z)


SHOPS = [  # (가게, 폭, 깊이, 회전, x, z)   회전: 0 남쪽을 봄, 1 서쪽, 2 북쪽, 3 동쪽
    ("weapon", 13, 11, 1, 101, 174), ("armor", 13, 11, 1, 101, 189),        # 큰길 동쪽
    ("inn", 13, 11, 3, 80, 174), ("general", 13, 11, 3, 80, 189),           # 큰길 서쪽
    ("magic", 13, 11, 0, 114, 143), ("smith", 13, 11, 2, 116, 164),         # 동쪽 길
    ("flower", 13, 11, 0, 66, 143), ("food", 13, 11, 2, 64, 164),           # 서쪽 길
]


def town(t):
    street(t, C - 3, 114, C + 3, SZ - 25)                    # 큰길 (윗성 계단 -> 성문)
    street(t, 26, PZ - 3, SX - 27, PZ + 3)                   # 가로 길 (동서 탑 사이)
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
        paste_rot(t, shop(th, w, d), k, x, G, z)
    n = 0
    M = lambda x, wd: SX - x - wd                            # 동쪽 거울 자리
    for m in (0, 1):                                         # 가게 뒤 골목의 집 (62..71)
        for z in (179, 188, 197):
            put_house(t, n, 3 if m else 1, M(62, 10) if m else 62, z)
            n += 1
    for z in (111, 121, 131, 141):                           # 북서 집 마을
        put_house(t, n, 1, 30, z)
        put_house(t, n + 1, 3, 48, z)
        n += 2
    for z in (165, 175, 185, 195):                           # 남동 집 마을
        put_house(t, n, 3, M(30, 10), z)
        put_house(t, n + 1, 1, M(48, 10), z)
        n += 2
    for x in (63, 73, 83):                                   # 윗성 앞 집 두 줄
        put_house(t, n, 0, x, 128)
        put_house(t, n + 1, 2, x, 118)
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
    paste_rot(t, shop("barn", 9, 7), 3, 47, G, 196)
    for x, z in ((44, 200), (44, 201), (45, 184), (46, 184)):
        t.set(x, G + 1, z, mc("hay_block", axis="y"))
    cathedral(t)
    # 동쪽 장터: 돌바닥에 노점 여섯
    t.fill(104, G, 119, 132, G, 137, PA)
    t.ring(104, G, 119, 132, 137, DB)
    t.ring(113, G, 125, 123, 131, SS)
    goods = [["melon", "hay_block", "pumpkin"], ["melon", "iron_block", "pumpkin"], ["cake", "hay_block", "melon"],
             ["flowering_azalea", "moss_block", "azalea"], ["pumpkin", "gold_block", "melon"], ["hay_block", "cake", "hay_block"]]
    spots = [(107, 121, 0), (117, 121, 0), (127, 121, 0), (107, 133, 2), (117, 133, 2), (127, 133, 2)]
    spots += [(104, 145, 0), (88, 145, 0), (104, 169, 2), (88, 169, 2)]
    cols = ["red", "orange", "yellow", "lime", "blue", "purple"]
    for i, (x, z, k) in enumerate(spots):
        s = Build(3, G + 6, 3)
        V.stall(s, 0, 0, cols[i % 6], goods[i % 6])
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
    free = lambda x, z: t.get(x, G + 1, z) is None and t.get(x, G, z)[0].split(":")[1] in ("grass_block", "stone_bricks")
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
    kinds = ["poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "short_grass", "short_grass"]
    for x in range(IN, SX - IN):
        for z in range(IN, SZ - IN):
            g = G + UP if z < IZ - 2 else G
            if t.get(x, g, z) == GRASS and t.get(x, g + 1, z) is None and (x * 73 + z * 151) % 23 < 2:
                t.set(x, g + 1, z, mc(kinds[(x + z) % len(kinds)]))


# ---------------------------------------------------------------- 어두운 자리 밝히기 (몹이 생기지 않게)
GLOW = {"lantern": 15, "soul_lantern": 10, "campfire": 15, "lava_cauldron": 15, "blast_furnace": 13, "furnace": 13,
        "smoker": 13, "light": 12}
CLEAR = ("air", "light", "stairs", "slab", "glass", "pane", "bars", "fence", "_wall", "leaves", "water", "potted", "chain",
         "carpet", "sign", "banner", "ladder", "door", "lantern", "petals", "tulip", "poppy", "dandelion", "cornflower",
         "daisy", "bluet", "allium", "short_grass", "candle", "plate", "wheat", "carrots", "potatoes", "anvil", "chest",
         "lectern", "campfire", "cauldron", "bed", "cluster", "brewing", "enchant", "lily")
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
                if lv.get(p, 0) == 0 and nm(p) == "air" and nm((x, y + 1, z)) == "air" and not has(nm((x, y - 1, z)), NO_SPAWN):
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
    connect(t)
    light_up(t)
    return t



# ---------------------------------------------------------------- 미리보기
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


def crop_preview(t, path, x0, x1, y0, z0, z1, a):
    c = Build(x1 - x0 + 1, SY - y0, z1 - z0 + 1)
    c.b = {(x - x0, y - y0, z - z0): st for (x, y, z), st in t.b.items() if x0 <= x <= x1 and z0 <= z <= z1 and y >= y0}
    c.size = (x1 - x0 + 1, max(y for _, y, _ in c.b) + 2, z1 - z0 + 1)
    V.iso_preview(c, path, a=a)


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
    out = lambda n: os.path.join(HERE, n)
    V.iso_preview(vis, out("preview.png"), a=5)
    crop_preview(vis, out("preview_hall.png"), 40, C, G + UP - 1, 34, 78, 9)      # 본성과 연회장을 동쪽에서 자른 속
    crop_preview(vis, out("preview_town.png"), 31, SX - 32, G - 1, IZ + 8, 214, 8)
    map_preview(vis, out("map.png"))
    n = sum(1 for st in t.b.values() if st != AIR)
    print(f"spawn_castle.schem {len(data)} bytes, palette {npal}, blocks {n}, signs {len(t.nbt)}, top {max(y for (_, y, _), s in t.b.items() if s != AIR)}")



if __name__ == "__main__":
    main()
