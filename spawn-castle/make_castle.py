"""스폰 성 만들기 (큰 성 안에 마을이 있는 모양): python3 spawn-castle/make_castle.py

결과
  spawn-castle/spawn_castle.schem   월드에딧 설계도 (Sponge 3 형식)  ->  plugins/WorldEdit/schematics/
  spawn-castle/preview.png          비스듬히 본 그림 (남동쪽 위에서)
  spawn-castle/preview_hall.png     본성을 반으로 자른 속
  spawn-castle/map.png              위에서 본 지도

119 x 78 x 151. 북쪽에 본성, 남쪽에 성문. 가게와 집은 spawn-village/make_village.py 의 것을 같이 쓴다.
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

SX, SY, SZ = 119, 78, 151
C = 59                 # 남북으로 난 큰길 가운데 (x)
PZ = 78                # 분수 광장 가운데 (z)
G = 5                  # 땅 높이
F = G + 3              # 본성 바닥 높이
WT = G + 13            # 성벽 위 길 높이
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
V.THEMES["house_c"] = dict(V.THEMES["house"], wall=mc("mushroom_stem"), roof="deepslate_tile", frame="stripped_dark_oak_log", door="dark_oak")


# ---------------------------------------------------------------- 탑
def flag(t, x, y, z, col="red"):
    t.fill(x, y, z, x, y + 5, z, fence("dark_oak"))
    for i in range(1, 5):
        t.fill(x + i, y + 3 + (i > 2), z, x + i, y + 5, z, mc(col + "_wool"))
    t.set(x, y + 6, z, GOLD)


def round_tower(t, cx, cz, r, h, roof_h, floors, slits=True):
    """둥근 탑. h: 꼭대기 바닥 높이(땅에서). floors: 층 바닥 높이들(땅에서). 안에 사다리(북쪽 벽)."""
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
                        t.set(x, y, z, DB if k <= 3 else SS if k in (13, h - 6) else SB)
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
    if slits:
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
    s = 1 if cz > PZ else -1
    lz = cz + s * int(r - 1.7)
    for y in range(G + 1, G + max(floors) + 1):
        t.set(cx, y, lz, LAD["north" if s > 0 else "south"])
        t.set(cx, y, lz + s, SB)
    for f in [0] + list(floors):
        ceil = min([g for g in list(floors) + [h] if g > f])
        t.set(cx + 2, G + ceil - 1, cz + 1, HANG)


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


def walls(t):
    for x in range(SX):
        for z in range(SZ):
            off = min(x, SX - 1 - x, z, SZ - 1 - z)
            along = x if min(z, SZ - 1 - z) == off else z
            if 4 <= off <= 11:                              # 해자
                t.fill(x, 1, z, x, 1, z, SB)
                t.fill(x, 2, z, x, G - 1, z, WATER)
                t.set(x, G, z, AIR)
                if off in (4, 11):
                    t.fill(x, 1, z, x, G, z, SB if off == 11 else mc("cobblestone"))
            if off == 12:
                t.set(x, G, z, GRASS)
            if not 13 <= off <= 18:
                continue
            if off >= 14:
                t.fill(x, 1, z, x, WT, z, SB)
                for y in (G + 1, G + 2):
                    t.set(x, y, z, DB)
                t.set(x, G + 9, z, SS)
                t.set(x, WT, z, PA if off in (15, 16, 17) else SB)
            side = "north" if z == off else "south" if SZ - 1 - z == off else "west" if x == off else "east"
            if off == 13:
                t.fill(x, 1, z, x, G + 2, z, DB)
                t.set(x, G + 3, z, stair("deepslate_brick", {"north": "south", "south": "north", "west": "east", "east": "west"}[side]))
                if along % 10 in (4, 5):                    # 버팀 기둥
                    t.fill(x, G + 3, z, x, WT - 1, z, DB)
                else:
                    t.set(x, WT - 1, z, stair("stone_brick", {"north": "south", "south": "north", "west": "east", "east": "west"}[side], "top"))
                t.set(x, WT, z, SB)
                t.set(x, WT + 1, z, SB)
                if along % 4 < 2:
                    t.set(x, WT + 2, z, SB)
                elif along % 20 in (2, 3) and along % 2 == 0:
                    t.set(x, WT + 2, z, LANTERN)
            if off == 14 and along % 10 in (0,):          # 화살 구멍
                t.fill(x, G + 5, z, x, G + 7, z, pane("iron_bars"))
            if off == 18:
                t.set(x, WT + 1, z, SWALL)
                if along % 10 in (4, 5):                    # 안쪽 벽의 세로 기둥
                    t.fill(x, G + 1, z, x, WT, z, DB)
                if along % 10 == 9:
                    t.set(x, WT + 2, z, LANTERN)
    # 귀퉁이 둥근 탑 + 동서 가운데 탑
    for cx in (16, SX - 17):
        for cz in (16, SZ - 17):
            round_tower(t, cx, cz, 8, 24, 15, (6, 13, 19))
    for cx in (16, SX - 17):
        round_tower(t, cx, PZ, 6.4, 21, 13, (6, 13))
    # 탑으로 드나드는 문: 성벽 위 길에서, 마당에서
    for cx, cz, r in ((16, 16, 8), (SX - 17, 16, 8), (16, SZ - 17, 8), (SX - 17, SZ - 17, 8)):
        sx, sz = (1 if cx < C else -1), (1 if cz < PZ else -1)
        for k in range(5, 11):
            for w in (-1, 0, 1):
                t.fill(cx + sx * k, WT + 1, cz + w, cx + sx * k, WT + 3, cz + w, AIR)
                t.fill(cx + w, WT + 1, cz + sz * k, cx + w, WT + 3, cz + sz * k, AIR)
        for a in range(3, 9):
            for b in range(3, 9):
                if abs(a - b) <= 1 and math.hypot(a, b) > 5.5:
                    t.fill(cx + sx * a, G + 1, cz + sz * b, cx + sx * a, G + 3, cz + sz * b, AIR)
                    t.set(cx + sx * a, G, cz + sz * b, PA)
    for cx in (16, SX - 17):
        s = 1 if cx < C else -1
        for w in (-1, 0, 1):
            for k in range(4, 8):
                t.fill(cx + w, WT + 1, PZ + k, cx + w, WT + 3, PZ + k, AIR)
                t.fill(cx + w, WT + 1, PZ - k, cx + w, WT + 3, PZ - k, AIR)
                t.fill(cx + s * k, G + 1, PZ + w, cx + s * k, G + 3 + (w == 0), PZ + w, AIR)


def gatehouse(t):
    z0, z1 = 129, 138
    for x in range(47, 72):                                 # 해자 둑과 겹치는 바닥
        t.fill(x, 0, z0, x, G, z1, SB)
    for x0 in (47, 63):
        square_tower(t, x0, z0, x0 + 8, z1, G, G + 23, floors=(G + 6, WT), step=2)
        t.fill(x0, G + 1, z1, x0 + 8, G + 2, z1, DB)
        t.set(x0 + 5, G + 5, 133, HANG)
        t.set(x0 + 5, WT - 1, 133, HANG)
        t.set(x0 + 5, G + 22, 133, HANG)
        for y in range(G + 1, G + 19):
            t.set(x0 + 4, y, z0 + 1, LAD["south"])
    # 가운데: 아치 통로 위 방
    t.fill(56, G + 1, z0 + 1, 62, G + 17, z1 - 1, SB)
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
        t.fill(56, G + 17, z, 62, G + 17, z, SS)
        for x in range(56, 63):
            t.set(x, G + 18, z, SB)
            if x % 2:
                t.set(x, G + 19, z, SB)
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
            for y in (G + 11, G + 14):
                t.set(x, y, z, mc("red_wall_banner", facing=f))
    for z, f, l in ((z1, "south", ["", "스폰 성", "어서 오세요", ""]), (z0, "north", ["", "스폰 성", "안녕히 가세요", ""])):
        for x in (58, 59, 60):
            t.set(x, G + 8, z, mc("dark_oak_wall_sign", facing=f, waterlogged=False), sign_nbt(l if x == 59 else ["", "- - - - -", "", ""], "yellow"))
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
        for i in range(13):
            for z in (130, 131):
                t.fill(X(33 + i), G + 1, z, X(33 + i), G + i, z, SB) if i else None
                t.set(X(33 + i), G + 1 + i, z, stair("stone_brick", "west" if m else "east"))
                t.fill(X(33 + i), G + 2 + i, z, X(33 + i), G + 5 + i, z, AIR)
        for z in (130, 131):
            t.fill(X(46), G + 1, z, X(46), WT, z, SB)
        t.set(X(45), WT + 1, 132, AIR)
        t.set(X(46), WT + 1, 132, AIR)
        t.set(X(46), WT + 1, 130, SWALL)


# ---------------------------------------------------------------- 본성
def arch_window(t, cells, y0, y1, st):
    """cells: 가로로 늘어선 칸 목록(가운데가 가장 높다)"""
    n = len(cells)
    for i, (x, z) in enumerate(cells):
        t.fill(x, y0, z, x, y1 - (1 if n > 1 and i in (0, n - 1) else 0), z, st)


def keep(t):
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
    square_tower(t, 51, 27, 67, 43, T, T + 21, floors=(T + 10,), step=2, w=KW)
    t.fill(52, T + 1, 28, 66, T + 9, 42, AIR)
    t.fill(58, T + 1, 43, 60, T + 3, 43, AIR)               # 지붕 마당으로 나가는 문
    for x in (57, 61):
        t.fill(x, T + 1, 44, x, T + 3, 44, DB)
    t.fill(57, T + 4, 44, 61, T + 4, 44, SS)
    for y in range(F + 16, T + 17):                         # 2층 -> 탑 꼭대기 방 사다리
        t.set(C, y, 28, LAD["south"])
        t.set(C, y, 27, KW)
    for x, z in ((55, 31), (63, 31), (55, 39), (63, 39)):
        t.set(x, T + 9, z, HANG)
        t.set(x, T + 20, z, HANG)
    for x in (51, 67):
        for y in range(T + 13, T + 17):
            for z in (32, 38):
                t.set(x, y, z, pane())
    for z in (27, 43):
        for y in range(T + 13, T + 17):
            for x in (56, 62):
                t.set(x, y, z, pane())
    hall(t)


def hall(t):
    """큰 홀 (x 43~75, z 28~50, 높이 14) 와 2층"""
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


SHOPS = [  # (가게, 폭, 깊이, 회전, x, z)   회전: 0 남쪽을 봄, 1 서쪽, 2 북쪽, 3 동쪽
    ("weapon", 13, 11, 1, 63, 92), ("armor", 13, 11, 1, 63, 107),           # 큰길 동쪽
    ("inn", 13, 11, 3, 42, 92), ("general", 13, 11, 3, 42, 107),            # 큰길 서쪽
    ("magic", 13, 11, 0, 76, 61), ("smith", 13, 11, 2, 78, 82),             # 동쪽 길
    ("flower", 13, 11, 0, 28, 61), ("food", 13, 11, 2, 26, 82),             # 서쪽 길
]
HOUSES = [("house", 97), ("house_b", 106), ("house_c", 115)]


def town(t):
    street(t, C - 3, 56 + 3, C + 3, 131)                     # 큰길 (본성 계단 -> 성문)
    street(t, 23, PZ - 3, SX - 24, PZ + 3)                   # 가로 길 (동서 탑 사이)
    for m in (0, 1):
        X = lambda a, b: (SX - 1 - b, SX - 1 - a) if m else (a, b)
        a, b = X(20, 23)
        street(t, a, PZ + 4, b, 127)                         # 성벽 밑 골목
        a, b = X(24, 55)
        street(t, a, 124, b, 127)                            # 성문 앞 가로 골목
        a, b = X(20, 23)
        street(t, a, 56, b, PZ - 4)
        a, b = X(24, 55)
        street(t, a, 57, b, 59)                              # 본성 앞 가로 골목
    plaza(t)
    for th, w, d, k, x, z in SHOPS:
        paste_rot(t, shop(th, w, d), k, x, G, z)
    for m in (0, 1):
        for i, (th, z) in enumerate(HOUSES):
            h = shop(th if not m else HOUSES[(i + 1) % 3][0], 7, 7)
            if th != "house" or m:
                V.interior(h, "house", 1, 7, 1, 7)
            if m:
                paste_rot(t, h, 3, 85, G, z)                 # 동쪽 골목을 본다
            else:
                paste_rot(t, h, 1, 24, G, z)
            # 집 뒤 텃밭
            xs = range(79, 84) if m else range(35, 40)
            for x in xs:
                for zz in range(z + 2, z + 7):
                    edge_ = x in (xs[0], xs[-1]) or zz in (z + 2, z + 6)
                    if edge_:
                        t.set(x, G + 1, zz, fence("spruce"))
                    elif zz == z + 4:
                        t.set(x, G, zz, WATER)
                    else:
                        t.set(x, G, zz, mc("farmland", moisture=7))
                        t.set(x, G + 1, zz, mc(["wheat", "carrots", "potatoes"][i], age=7))
            t.set(xs[-1] if m else xs[0], G + 1, z + 3, mc("spruce_fence_gate", facing="east", in_wall=False, open=False, powered=False))
    # 노점 넷, 벚나무 넷
    goods = [["melon", "hay_block", "pumpkin"], ["melon", "iron_block", "pumpkin"], ["cake", "hay_block", "melon"],
             ["flowering_azalea", "moss_block", "azalea"]]
    for i, (x, z, k) in enumerate(((66, 63, 0), (50, 63, 0), (66, 87, 2), (50, 87, 2))):
        s = Build(3, G + 6, 3)
        V.stall(s, 0, 0, ["red", "orange", "yellow", "lime"][i], goods[i])
        paste_rot(t, s, k, x, 0, z)
    for i, (x, z) in enumerate(((71, 65), (47, 65), (74, 87), (44, 87))):
        cherry_tree(t, x, z, G + 1, 5, seed=i)
    # 길가 등불
    for z in (62, 91, 122):
        for x in (C - 4, C + 4):
            V.lamp(t, x, z, G + 1) if t.get(x, G + 1, z) is None else None
    for x in (25, 93):
        for z in (PZ - 4, PZ + 4):
            V.lamp(t, x, z, G + 1) if t.get(x, G + 1, z) is None else None
    for m in (0, 1):
        for x, z in ((40, 122), (24, 128), (24, 60), (40, 60), (34, 100), (34, 113), (52, 128)):
            x = SX - 1 - x if m else x
            if t.get(x, G + 1, z) is None:
                V.lamp(t, x, z, G + 1)


def yards(t):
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
            if t.get(x, G + 1, z) is None and t.get(x, G, z) == GRASS:
                t.set(x, G + 1, z, mc(["red_tulip", "allium", "white_tulip", "cornflower"][(x // 2) % 4]))


def flowers(t):
    kinds = ["poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "short_grass", "short_grass"]
    for x in range(19, SX - 19):
        for z in range(19, 132):
            if t.get(x, G, z) == GRASS and t.get(x, G + 1, z) is None and (x * 73 + z * 151) % 23 < 2:
                t.set(x, G + 1, z, mc(kinds[(x + z) % len(kinds)]))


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
    yards(t)
    keep(t)
    gatehouse(t)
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
    "calcite": (222, 222, 216), "ladder": (150, 116, 70), "red_wall_banner": (180, 40, 36), "lily_pad": (50, 120, 40), "target": (226, 180, 170),
})
V.SMALL = V.SMALL + ("iron_chain", "ladder", "lily_pad")


def map_preview(t, path, s=8):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (SX * s, SZ * s + 40), (40, 44, 52))
    d = ImageDraw.Draw(img)
    for x in range(SX):
        for z in range(SZ):
            for y in range(SY - 1, -1, -1):
                st = t.b.get((x, y, z))
                if st and st != AIR:
                    f = 0.62 + 0.38 * min(1, y / 45)
                    d.rectangle([x * s, z * s, x * s + s - 1, z * s + s - 1], fill=tuple(min(255, int(v * f)) for v in V.color_of(st)))
                    break
    font = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 32)
    small = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 16)

    def label(x, z, text, ft=font, h=17):
        tw = d.textlength(text, font=ft)
        cx, cz = x * s, z * s
        d.rectangle([cx - tw / 2 - 5, cz - h - 2, cx + tw / 2 + 5, cz + h], fill=(20, 20, 24))
        d.text((cx - tw / 2, cz - h), text, font=ft, fill=(255, 236, 150))
    for th, w, dp, k, x, z in SHOPS:
        fw, fd = (w + 2, dp + 3) if k % 2 == 0 else (dp + 3, w + 2)
        label(x + fw / 2, z + fd / 2, V.THEMES[th]["name"])
    for x, z, n in ((C + .5, 38, "본성"), (C + .5, PZ + .5, "분수 광장"), (C + .5, 134, "성문"), (27.5, 40, "훈련장"), (91.5, 40, "정원")):
        label(x, z, n)
    for x in (29, 90):
        for _, z in HOUSES:
            label(x, z + 4.5, "집", small, 8)
    d.text((10, SZ * s + 10), "북쪽 ↑   (붙여 넣을 때 서 있는 자리 = 분수 한가운데)", font=small, fill=(220, 220, 220))
    img.save(path)


def cut_preview(t, path):
    """본성을 동쪽에서 자른 속"""
    c = Build(SX, SY, SZ)
    c.b = {p: st for p, st in t.b.items() if 35 <= p[0] <= C and 20 <= p[2] <= 60 and p[1] >= G}
    c.b = {(x - 35, y - G, z - 20): st for (x, y, z), st in c.b.items()}
    c.size = (C - 34, SY - G, 41)
    V.iso_preview(c, path, a=12)


def main():
    t = castle()
    vis = Build(SX, SY, SZ)
    vis.b = {p: st for p, st in t.b.items() if st[0] != "minecraft:light"}
    data, npal = V.schem_bytes(t, (C, G + 1, PZ), "spawn_castle")
    data_name = os.path.join(HERE, "spawn_castle.schem")
    with open(data_name, "wb") as f:
        f.write(data)
    V.iso_preview(vis, os.path.join(HERE, "preview.png"), a=7)
    cut_preview(vis, os.path.join(HERE, "preview_hall.png"))
    map_preview(vis, os.path.join(HERE, "map.png"))
    n = sum(1 for st in t.b.values() if st != AIR)
    print(f"spawn_castle.schem {len(data)} bytes, palette {npal}, blocks {n}, signs {len(t.nbt)}, top {max(y for (_, y, _), s in t.b.items() if s != AIR)}")


if __name__ == "__main__":
    main()
