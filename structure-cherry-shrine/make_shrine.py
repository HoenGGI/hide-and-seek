"""벚꽃 신사 데이터팩 만들기: python3 structure-cherry-shrine/make_shrine.py
결과: structure-cherry-shrine/datapack/ (폴더), structure-cherry-shrine/벚꽃신사_데이터팩.zip, preview.png

오버월드의 벚나무 숲(minecraft:cherry_grove)에서만 저절로 생기는 신사 (shrine:cherry_shrine), 35 x 18 x 47.
  - 돌담과 꽃잎 잔디 띠, 네 귀퉁이 벚나무
  - 큰 붉은 기둥 문 -> 연못 위 무지개다리 -> 돌 등롱이 늘어선 참배길
  - 손 씻는 정자, 작은 기둥 문 터널과 작은 사당, 소원 나무판 걸이
  - 두 단 기단 위 배전 (우진각 지붕, 금줄과 종) -> 복도 -> 본전 (맞배지붕, 금 거울, 보물 상자)
  - 마당 바닥은 흙길이라 나중에 나무가 마당 안에서 자라지 않는다
바닐라 블록만 쓴다. 구조물 파일(.nbt) 쓰기는 dimension-heaven/heaven_structures.py 의 것을 같이 쓴다.
"""

import json
import math
import os
import shutil
import sys
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "dimension-heaven"))
import heaven_structures as HS  # noqa: E402
from heaven_structures import Build, mc, item, pool  # noqa: E402

PACK = os.path.join(HERE, "datapack")
ZIP = os.path.join(HERE, "벚꽃신사_데이터팩.zip")
NS = "shrine"
NAME = "cherry_shrine"
FORMAT = 121                       # 마인크래프트 26.3

RED = mc("red_concrete")
BLACK = mc("polished_blackstone")
WHITE = mc("white_terracotta")
STONE = mc("stone_bricks")
PAVE = mc("polished_andesite")
YARD = mc("dirt_path")
ATTIC = mc("dark_oak_planks")
TILE = mc("deepslate_tiles")
MAT = mc("bamboo_mosaic")
WOOD = mc("mangrove_planks")
AIR = mc("air")
G = 2                              # 땅 높이 (0~1 은 땅속, 연못 바닥)


def stair(block, facing, half="bottom", shape="straight"):
    return mc(block + "_stairs", facing=facing, half=half, shape=shape, waterlogged=False)


def slab(block, typ="bottom"):
    return mc(block + "_slab", type=typ, waterlogged=False)


def wall(block):
    return mc(block + "_wall", up=True, east="none", west="none", north="none", south="none", waterlogged=False)


def fence(block):
    return mc(block + "_fence", east=False, west=False, north=False, south=False, waterlogged=False)


def beam(axis):
    return mc("stripped_dark_oak_log", axis=axis)


LEAF = mc("cherry_leaves", persistent=True, distance=1, waterlogged=False)
CANDLE = mc("white_candle", candles=3, lit=True, waterlogged=False)
CCW = {"north": "west", "west": "south", "south": "east", "east": "north"}


# ---------------------------------------------------------------- 부품
def hip_roof(t, x0, z0, x1, z1, y, block="deepslate_tile", fill=ATTIC, tips=True):
    """우진각 지붕: 한 층마다 한 칸씩 안으로 들어가며 올라간다. 층 안쪽은 다락으로 채운다."""
    first = (x0, z0, x1, z1, y)
    while True:
        if z1 - z0 <= 2 or x1 - x0 <= 2:
            break
        t.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, fill)
        for x in range(x0 + 1, x1):
            t.set(x, y, z0, stair(block, "south"))
            t.set(x, y, z1, stair(block, "north"))
        for z in range(z0 + 1, z1):
            t.set(x0, y, z, stair(block, "east"))
            t.set(x1, y, z, stair(block, "west"))
        # 귀퉁이: 앞 블록의 방향이 이 블록 방향의 반시계 방향이면 outer_left
        t.set(x0, y, z0, stair(block, "south", shape="outer_left"))
        t.set(x1, y, z0, stair(block, "south", shape="outer_right"))
        t.set(x0, y, z1, stair(block, "north", shape="outer_right"))
        t.set(x1, y, z1, stair(block, "north", shape="outer_left"))
        x0, z0, x1, z1, y = x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 1
    # 용마루 (긴 쪽 방향)
    if x1 - x0 >= z1 - z0:
        mid = (z0 + z1) // 2
        for z in range(z0, z1 + 1):
            if z < mid:
                t.fill(x0, y, z, x1, y, z, stair(block, "south"))
            elif z > mid:
                t.fill(x0, y, z, x1, y, z, stair(block, "north"))
            else:
                t.fill(x0, y, z, x1, y, z, mc(block + "s"))
        t.fill(x0 + 1, y + 1, mid, x1 - 1, y + 1, mid, mc(block + "s"))
        ends = [(x0 + 1, mid), (x1 - 1, mid)]
    else:
        mid = (x0 + x1) // 2
        for x in range(x0, x1 + 1):
            if x < mid:
                t.fill(x, y, z0, x, y, z1, stair(block, "east"))
            elif x > mid:
                t.fill(x, y, z0, x, y, z1, stair(block, "west"))
            else:
                t.fill(x, y, z0, x, y, z1, mc(block + "s"))
        t.fill(mid, y + 1, z0 + 1, mid, y + 1, z1 - 1, mc(block + "s"))
        ends = [(mid, z0 + 1), (mid, z1 - 1)]
    for ex, ez in ends:                                       # 용마루 끝 금 장식
        t.set(ex, y + 2, ez, mc("gold_block"))
    if tips:                                                  # 처마 귀퉁이가 위로 들림
        fx0, fz0, fx1, fz1, fy = first
        for cx, cz in ((fx0, fz0), (fx1, fz0), (fx0, fz1), (fx1, fz1)):
            t.set(cx, fy + 1, cz, slab(block))
    return y


def gable_roof(t, x0, x1, z0, z1, y, block="deepslate_tile", fill=ATTIC, inner=None):
    """맞배지붕 (용마루가 x 방향). z0~z1 은 홀수 칸. inner=(x0, x1): 다락을 채울 가로 범위."""
    n = (z1 - z0) // 2
    mid = z0 + n
    ix0, ix1 = inner or (x0 + 1, x1 - 1)
    for i in range(n):
        t.fill(x0, y + i, z0 + i, x1, y + i, z0 + i, stair(block, "south"))
        t.fill(x0, y + i, z1 - i, x1, y + i, z1 - i, stair(block, "north"))
        if i > 0:
            t.fill(ix0, y, z0 + i, ix1, y + i - 1, z0 + i, fill)
            t.fill(ix0, y, z1 - i, ix1, y + i - 1, z1 - i, fill)
    t.fill(x0, y + n - 1, mid, x1, y + n - 1, mid, mc(block + "s"))
    t.fill(ix0, y, mid, ix1, y + n - 2, mid, fill)
    t.fill(x0, y + n, mid, x1, y + n, mid, mc(block + "s"))
    return y + n


def stone_lantern(t, x, z, y=G + 1):
    t.set(x, y, z, PAVE)
    t.set(x, y + 1, z, wall("andesite"))
    t.set(x, y + 2, z, HS.LANTERN)
    t.set(x, y + 3, z, slab("polished_andesite"))


def cherry_tree(t, cx, cz, y=G + 1, h=5):
    """벚나무: 줄기 + 네 갈래 가지 + 둥근 잎 덩어리 몇 개, 아래로 드리운 꽃잎. 이미 놓인 블록은 건드리지 않는다."""
    logs = {}
    for yy in range(y, y + h):
        logs[(cx, yy, cz)] = mc("cherry_log", axis="y")
    blobs = [(cx, y + h + 2, cz, 3.3)]
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ax = "x" if dx else "z"
        logs[(cx + dx, y + h - 1, cz + dz)] = mc("cherry_log", axis=ax)
        logs[(cx + 2 * dx, y + h, cz + 2 * dz)] = mc("cherry_log", axis="y")
        blobs.append((cx + 2.6 * dx, y + h + 1.5, cz + 2.6 * dz, 2.6))
    for p, st in logs.items():
        if p not in t.b:
            t.set(*p, st)
    leaves = set()
    for bx, by, bz, r in blobs:
        for x in range(int(bx - r) - 1, int(bx + r) + 2):
            for z in range(int(bz - r) - 1, int(bz + r) + 2):
                for yy in range(int(by - r) - 1, int(by + r) + 2):
                    if ((x - bx) ** 2 + (z - bz) ** 2) / r ** 2 + ((yy - by) * 1.6) ** 2 / r ** 2 <= 1:
                        leaves.add((x, yy, z))
    for p in sorted(leaves):
        if p not in t.b and p not in logs:
            t.set(*p, LEAF)
    # 드리운 꽃잎: 잎 덩어리 아래 가장자리에서 1~2칸
    for (x, yy, z) in sorted(leaves):
        if (x, yy - 1, z) in leaves or (x, yy - 1, z) in logs:
            continue
        d = math.hypot(x - cx, z - cz)
        if d >= 3.5 and (x * 3 + z * 5) % 4 == 0:
            for k in (1, 2) if (x + z) % 3 == 0 else (1,):
                if (x, yy - k, z) not in t.b and yy - k > G + 2:
                    t.set(x, yy - k, z, LEAF)


def small_torii(t, x, z0, z1, y=G + 1, h=4):
    """작은 붉은 기둥 문 (x 한 줄, 기둥 z0, z1)."""
    for z in (z0, z1):
        t.fill(x, y, z, x, y + h - 1, z, RED)
    t.fill(x, y + h - 1, z0, x, y + h - 1, z1, RED)
    t.fill(x, y + h, z0 - 1, x, y + h, z1 + 1, BLACK)


def connect(t):
    """울타리, 담, 유리판이 옆 블록에 이어지도록 상태를 정한다 (구조물은 놓을 때 모양을 다시 계산하지 않는다)."""
    def solid(st):
        n = st[0].split(":")[1]
        return not any(k in n for k in ("air", "water", "lantern", "slab", "stairs", "fence", "_wall", "pane",
                                         "trapdoor", "door", "candle", "bell", "lily_pad", "chest", "petals"))
    dirs = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
    for (x, y, z), st in list(t.b.items()):
        n = st[0]
        kind = "fence" if n.endswith("_fence") else "wall" if n.endswith("_wall") else "pane" if n.endswith("_pane") else None
        if not kind:
            continue
        props = dict(st[1])
        on = {}
        for d, (dx, dz) in dirs.items():
            o = t.b.get((x + dx, y, z + dz))
            if o is None:
                on[d] = False
                continue
            on_n = o[0]
            if kind == "fence":
                on[d] = on_n.endswith("_fence") or solid(o)
            else:
                on[d] = on_n.endswith("_wall") or on_n.endswith("_pane") or solid(o)
        for d, v in on.items():
            props[d] = ("low" if v else "none") if kind == "wall" else ("true" if v else "false")
        if kind == "wall":
            straight = (on["north"] and on["south"] and not on["east"] and not on["west"]) or \
                       (on["east"] and on["west"] and not on["north"] and not on["south"])
            above = t.b.get((x, y + 1, z))
            props["up"] = "false" if straight and (above is None or above[0] == "minecraft:air") else "true"
        t.b[(x, y, z)] = (n, props)


# ---------------------------------------------------------------- 신사 전체
W, H, D = 35, 18, 47
CX = 17                            # 가운데 줄


def shrine():
    """x 0~34, z 0~46 (z=0 이 입구), 땅 윗면 y=2."""
    t = Build(W, H, D)
    t.chest = lambda x, y, z, facing, loot: t.set(
        x, y, z, mc("chest", facing=facing, type="single", waterlogged=False),
        {"id": "minecraft:chest", "LootTable": f"{NS}:chests/{loot}"})
    y = G + 1                                                 # 땅 위 첫 칸

    # 땅: 흙 두 겹 위에 흙길 마당
    t.fill(0, 0, 0, W - 1, G - 1, D - 1, mc("dirt"))
    t.fill(0, G, 0, W - 1, G, D - 1, YARD)
    # 담 안쪽 두 줄 잔디 띠 (나중에 분홍 꽃잎을 깐다)
    for x in range(1, W - 1):
        for z in range(1, D - 1):
            if x <= 2 or x >= W - 3 or z <= 2 or z >= D - 3:
                t.set(x, G, z, mc("grass_block", snowy=False))
    # 나무 밑 잔디
    trees = [(5, 9), (29, 9), (5, 41), (29, 41)]
    for tx, tz in trees:
        for x in range(tx - 3, tx + 4):
            for z in range(tz - 3, tz + 4):
                if (x - tx) ** 2 + (z - tz) ** 2 <= 10:
                    t.set(x, G, z, mc("grass_block", snowy=False))

    # 둘레 낮은 돌담 (입구 쪽은 문 자리를 비움)
    for x in range(W):
        t.set(x, y, D - 1, wall("stone_brick"))
        if not 11 <= x <= 23:
            t.set(x, y, 0, wall("stone_brick"))
    for z in range(D):
        t.set(0, y, z, wall("stone_brick"))
        t.set(W - 1, y, z, wall("stone_brick"))

    # 참배길: 가장자리 돌 벽돌, 안쪽 매끈한 안산암, 4칸마다 가로줄
    for z in range(0, 29):
        t.fill(CX - 2, G, z, CX + 2, G, z, STONE)
        t.fill(CX - 1, G, z, CX + 1, G, z, STONE if z % 4 == 0 else PAVE)

    # 큰 붉은 기둥 문 (z=3)
    tz = 3
    for x in (CX - 4, CX + 4):
        t.set(x, y, tz, BLACK)
        t.fill(x, y + 1, tz, x, y + 7, tz, RED)
    t.fill(CX - 5, y + 5, tz, CX + 5, y + 5, tz, RED)           # 아래 가로대
    t.set(CX, y + 6, tz, BLACK)                               # 가운데 현판
    t.fill(CX - 6, y + 7, tz, CX + 6, y + 7, tz, RED)           # 위 붉은 띠
    t.fill(CX - 7, y + 8, tz, CX + 7, y + 8, tz, BLACK)         # 검은 갓돌
    for x in (CX - 7, CX + 7):
        t.set(x, y + 9, tz, slab("polished_blackstone"))
    for x in (CX - 7, CX + 7):                                # 입구 돌 등롱
        stone_lantern(t, x, 1)

    # 연못과 붉은 무지개다리 (z 5~13)
    t.fill(7, G, 5, 27, G, 13, mc("stone"))
    t.fill(8, 0, 6, 26, 0, 12, mc("clay"))
    t.fill(8, 1, 6, 26, G, 12, mc("water", level=0))
    for x, z in ((9, 11), (10, 11), (10, 10), (11, 7), (23, 7), (24, 7), (24, 8), (22, 11), (12, 12)):
        t.set(x, G + 1, z, mc("lily_pad"))
    # 다리: 바닥 맹그로브(붉은 나무), 가운데가 솟은 무지개 모양, 밑은 반원으로 비움
    prof = {5: ("s", 3, "south"), 6: ("f", 3), 7: ("s", 4, "south"), 8: ("f", 4), 9: ("f", 4), 10: ("f", 4),
            11: ("s", 4, "north"), 12: ("f", 3), 13: ("s", 3, "north")}
    for z, p in prof.items():
        for x in range(CX - 2, CX + 3):
            if p[0] == "s":
                t.set(x, p[1], z, stair("mangrove", p[2]))
                if p[1] > 3:
                    t.set(x, 3, z, WOOD)
            else:
                t.set(x, p[1], z, WOOD)
        top = p[1] + 1
        for x in (CX - 2, CX + 2):
            t.set(x, top, z, fence("mangrove"))
    for x in range(CX - 2, CX + 3):
        t.set(x, 3, 7, stair("mangrove", "north", "top"))
        t.set(x, 3, 11, stair("mangrove", "south", "top"))
        for z in (8, 9, 10):
            t.set(x, 3, z, AIR)
    for x, z in ((CX - 2, 4), (CX + 2, 4), (CX - 2, 14), (CX + 2, 14)):   # 다리 끝 기둥 + 등불
        t.fill(x, y, z, x, y + 1, z, RED)
        t.set(x, y + 2, z, HS.LANTERN)

    # 길가 돌 등롱
    for z in (17, 26):
        stone_lantern(t, CX - 4, z)
        stone_lantern(t, CX + 4, z)
    stone_lantern(t, CX + 4, 21)

    # 왼쪽: 작은 기둥 문 터널 -> 작은 사당
    t.fill(5, G, 21, CX - 3, G, 23, PAVE)
    for x in (12, 10, 8, 6):
        small_torii(t, x, 20, 24)
    t.fill(1, y, 20, 4, y, 24, STONE)                          # 사당 기단
    for x, z in ((2, 21), (2, 23), (3, 21), (3, 23)):
        t.fill(x, y + 1, z, x, y + 2, z, RED)
    t.fill(2, y + 1, 22, 2, y + 2, 22, WHITE)
    t.set(3, y + 1, 22, CANDLE)
    t.set(3, y + 2, 22, RED)
    gable_roof(t, 1, 4, 20, 24, y + 3, inner=(2, 3))
    # 왼쪽 앞: 소원 나무판 걸이 (울타리 기둥 + 열린 나무 뚜껑문)
    for x in (5, 11):
        t.fill(x, y, 16, x, y + 1, 16, fence("dark_oak"))
    t.fill(4, y + 2, 16, 12, y + 2, 16, slab("dark_oak"))
    for x in range(6, 11):
        t.set(x, y + 1, 16, mc("birch_trapdoor", facing="north", half="bottom", open=True, powered=False,
                               waterlogged=False))

    # 오른쪽: 손 씻는 정자 (기둥 넷, 맞배지붕, 돌 물통)
    for x, z in ((25, 16), (29, 16), (25, 20), (29, 20)):
        t.fill(x, y, z, x, y + 2, z, mc("stripped_spruce_log", axis="y"))
    t.ring(25, y + 3, 16, 29, 20, ATTIC)
    gable_roof(t, 24, 30, 15, 21, y + 3, inner=(25, 29))
    t.ring(26, y, 17, 28, 19, PAVE)
    t.set(27, y, 18, mc("water", level=0))
    t.set(28, y + 1, 18, mc("bamboo_block", axis="x"))         # 대나무 물대

    # 기단 (두 단) 과 앞 계단
    P = G + 2                                                 # 기단 윗면 블록 y=4
    t.fill(8, G + 1, 29, 26, P, 46, STONE)
    t.fill(9, P, 29, 25, P, 29, PAVE)
    for x in range(CX - 2, CX + 3):
        t.set(x, G + 1, 27, stair("stone_brick", "south"))
        t.set(x, G + 1, 28, STONE)
        t.set(x, P, 28, stair("stone_brick", "south"))
    for x in (CX - 3, CX + 3):
        t.fill(x, G + 1, 27, x, P, 28, STONE)
    stone_lantern(t, 9, 30, P + 1)
    stone_lantern(t, 25, 30, P + 1)

    # 배전 (참배하는 건물): 벽 x10~24, z31~37
    w0 = P + 1                                                # 벽 맨 아래 y=5
    x0, x1, z0, z1 = 10, 24, 31, 37
    t.fill(x0, w0, z0, x1, w0 + 3, z1, WHITE)
    t.fill(x0 + 1, w0, z0 + 1, x1 - 1, w0 + 4, z1 - 1, AIR)
    t.fill(x0 + 1, P, z0 + 1, x1 - 1, P, z1 - 1, MAT)
    for x in (x0, 14, 20, x1):
        for z in (z0, z1):
            t.fill(x, w0, z, x, w0 + 3, z, RED)
    for z in (34,):
        for x in (x0, x1):
            t.fill(x, w0, z, x, w0 + 3, z, RED)
    for x in range(x0, x1 + 1):                               # 벽 위 검은 들보
        t.set(x, w0 + 4, z0, beam("x"))
        t.set(x, w0 + 4, z1, beam("x"))
    for z in range(z0, z1 + 1):
        t.set(x0, w0 + 4, z, beam("z"))
        t.set(x1, w0 + 4, z, beam("z"))
    t.fill(CX - 2, w0, z0, CX + 2, w0 + 2, z0, AIR)            # 정면 입구
    t.fill(CX - 2, w0 + 3, z0, CX + 2, w0 + 3, z0, RED)
    for xs in ((11, 13), (21, 23)):                           # 정면 창 (흰 유리판 = 창호지)
        t.fill(xs[0], w0 + 1, z0, xs[1], w0 + 2, z0, HS.PANE_X)
    for zs in ((32, 33), (35, 36)):                           # 옆 창
        for x in (x0, x1):
            t.fill(x, w0 + 1, zs[0], x, w0 + 2, zs[1], HS.PANE_Z)
    t.fill(CX - 1, w0, z1, CX + 1, w0 + 2, z1, AIR)            # 뒷문 -> 복도
    # 앞 툇마루: 짚 금줄과 종, 새전함
    t.fill(CX - 3, w0 + 4, 30, CX + 3, w0 + 4, 30, mc("hay_block", axis="x"))
    t.set(CX, w0 + 3, 30, mc("bell", attachment="ceiling", facing="north", powered=False))
    t.set(CX, w0, 30, mc("barrel", facing="up", open=False))
    # 안: 제단, 등불
    t.set(CX - 1, w0, z1 - 1, mc("stripped_cherry_wood", axis="y"))
    t.set(CX + 1, w0, z1 - 1, mc("stripped_cherry_wood", axis="y"))
    t.set(CX - 1, w0 + 1, z1 - 1, CANDLE)
    t.set(CX + 1, w0 + 1, z1 - 1, CANDLE)
    for x in (13, 21):
        t.set(x, w0 + 4, 34, HS.LANTERN_HANG)
    # 배전 지붕 (처마 2칸)
    hip_roof(t, x0 - 2, z0 - 2, x1 + 2, z1 + 2, w0 + 5)

    # 복도 (z38~40) 와 본전 (조금 더 높은 기단 위)
    t.fill(CX - 2, w0, 38, CX + 2, w0 + 4, 40, ATTIC)
    t.fill(CX - 1, w0, 38, CX + 1, w0 + 2, 40, AIR)
    t.fill(CX - 1, P, 38, CX + 1, P, 38, MAT)
    for x in range(CX - 1, CX + 2):
        t.set(x, P + 1, 39, stair("dark_oak", "south"))
        t.set(x, P + 1, 40, MAT)
    for x, z in ((CX - 2, 38), (CX + 2, 38), (CX - 2, 40), (CX + 2, 40)):
        t.fill(x, w0, z, x, w0 + 3, z, RED)
    t.fill(CX - 2, w0 + 1, 39, CX - 2, w0 + 2, 39, HS.PANE_Z)
    t.fill(CX + 2, w0 + 1, 39, CX + 2, w0 + 2, 39, HS.PANE_Z)
    t.fill(CX - 2, w0 + 5, 40, CX + 2, w0 + 5, 40, ATTIC)

    hp = P + 1                                                # 본전 기단 윗면 y=5
    t.fill(12, hp, 40, 22, hp, 46, STONE)
    t.fill(CX - 1, hp, 40, CX + 1, hp, 40, MAT)
    hw = hp + 1                                               # 본전 벽 맨 아래 y=6
    bx0, bx1, bz0, bz1 = 13, 21, 41, 45
    t.fill(bx0, hw, bz0, bx1, hw + 3, bz1, WHITE)
    t.fill(bx0 + 1, hw, bz0 + 1, bx1 - 1, hw + 3, bz1 - 1, AIR)
    t.fill(bx0 + 1, hp, bz0 + 1, bx1 - 1, hp, bz1 - 1, MAT)
    for x in (bx0, 15, 19, bx1):
        t.fill(x, hw, bz0, x, hw + 3, bz0, RED)
    for x, z in ((bx0, bz1), (bx1, bz1), (bx0, 43), (bx1, 43)):
        t.fill(x, hw, z, x, hw + 3, z, RED)
    t.fill(CX - 1, hw, bz0, CX + 1, hw + 2, bz0, AIR)
    t.fill(CX - 1, hw + 3, bz0, CX + 1, hw + 3, bz0, mc("gold_block"))
    for x in range(bx0, bx1 + 1):
        t.set(x, hw + 4, bz0, beam("x"))
        t.set(x, hw + 4, bz1, beam("x"))
    for z in range(bz0, bz1 + 1):
        t.set(bx0, hw + 4, z, beam("z"))
        t.set(bx1, hw + 4, z, beam("z"))
    t.fill(bx0 + 1, hw + 4, bz0 + 1, bx1 - 1, hw + 4, bz1 - 1, ATTIC)
    # 본전 안: 깎은 석영 받침 위 금 거울, 양옆 촛불, 앞에 보물 상자
    t.set(CX, hw, 44, mc("chiseled_quartz_block"))
    t.set(CX, hw + 1, 44, mc("gold_block"))
    for x in (CX - 2, CX + 2):
        t.set(x, hw, 44, mc("stripped_cherry_wood", axis="y"))
        t.set(x, hw + 1, 44, CANDLE)
    t.chest(CX, hw, 43, "north", NAME)
    t.set(CX, hw + 3, 42, HS.LANTERN_HANG)
    # 본전 둘레 붉은 울타리 (기단 가장자리, 복도 자리는 비움)
    for x in range(12, 23):
        t.set(x, hw, 46, fence("mangrove"))
        if not CX - 2 <= x <= CX + 2:
            t.set(x, hw, 40, fence("mangrove"))
    for z in range(40, 47):
        t.set(12, hw, z, fence("mangrove"))
        t.set(22, hw, z, fence("mangrove"))
    # 본전 지붕 (맞배) + 용마루 위 가로 통나무, 양 끝 솟은 X자 장식
    ry = gable_roof(t, 11, 23, 40, 46, hw + 5, inner=(bx0, bx1))
    for x in range(13, 22, 2):
        t.set(x, ry + 1, 43, mc("stripped_dark_oak_log", axis="z"))
    for x in (11, 23):
        t.fill(x, ry + 1, 43, x, ry + 2, 43, fence("dark_oak"))

    # 벚나무 넷
    for tx, tz in trees:
        cherry_tree(t, tx, tz)
    # 잔디 위 분홍 꽃잎 (빈 칸만)
    for (x, yy, z), st in list(t.b.items()):
        if yy == G and st[0] == "minecraft:grass_block" and (x, G + 1, z) not in t.b:
            t.set(x, G + 1, z, mc("pink_petals", facing=("north", "east", "south", "west")[(x + 2 * z) % 4],
                                  flower_amount=2 + (x * 7 + z * 3) % 3))
    connect(t)
    return t


LOOT = {"type": "minecraft:chest", "pools": [
    # 매화 부적: 30% (나머지는 빈 칸)
    {"rolls": 1, "entries": [None, {"type": "minecraft:empty", "weight": 7}]},
    pool(3, 6, [item("cherry_sapling", 8, 1, 3), item("pink_petals", 8, 2, 8), item("emerald", 8, 2, 6),
                item("gold_ingot", 6, 1, 4), item("experience_bottle", 6, 2, 6), item("amethyst_shard", 5, 2, 6),
                item("golden_apple", 4), item("honey_bottle", 4, 1, 2), item("white_candle", 4, 1, 3),
                item("book", 3, extra=[{"function": "minecraft:enchant_randomly"}]),
                item("diamond", 2, 1, 2), item("totem_of_undying", 1)]),
]}

FILES = {
    "pack.mcmeta": {"pack": {
        "description": "벚꽃 신사 - 벚나무 숲에 저절로 생기는 신사 (shrine:cherry_shrine)",
        "pack_format": FORMAT, "supported_formats": {"min_inclusive": FORMAT, "max_inclusive": 999},
        "min_format": FORMAT, "max_format": 999}},
    f"data/{NS}/structure/{NAME}.nbt": None,            # main 에서 채움
    f"data/{NS}/worldgen/template_pool/{NAME}/start.json": {
        "fallback": "minecraft:empty",
        "elements": [{"weight": 1, "element": {"element_type": "minecraft:single_pool_element",
                                               "location": f"{NS}:{NAME}", "projection": "rigid",
                                               "processors": "minecraft:empty"}}]},
    f"data/{NS}/worldgen/structure/{NAME}.json": {
        "type": "minecraft:jigsaw",
        "biomes": "minecraft:cherry_grove",
        "step": "surface_structures",
        "spawn_overrides": {},
        "terrain_adaptation": "beard_thin",
        "start_pool": f"{NS}:{NAME}/start",
        "size": 1,
        "start_height": {"absolute": -2},               # 구조물 y=2 (마당) 가 땅 높이에 오게
        "project_start_to_heightmap": "WORLD_SURFACE_WG",
        "max_distance_from_center": 80,
        "use_expansion_hack": False,
    },
    f"data/{NS}/worldgen/structure_set/{NAME}.json": {
        "structures": [{"structure": f"{NS}:{NAME}", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "spacing": 18, "separation": 7, "salt": 562019843}},
    f"data/{NS}/loot_table/chests/{NAME}.json": LOOT,
}

# ---------------------------------------------------------------- 매화 부적 (의식 재료) 아이템 그림
CHARM_ART = [
    "................",
    "....oooooooo....",
    "....oPPPPPQo....",
    "....oPPkkPQo....",
    "....oPkyykQo....",
    "....oPkyykQo....",
    "....oPPkkPQo....",
    "....orrrrrro....",
    "....oPPiiPQo....",
    "....oPiiiiQo....",
    "....oPPiiPQo....",
    "....oPiiiiQo....",
    "....oPSSSSQo....",
    "....oPSSSSQo....",
    "....oooooooo....",
    "......tttt......",
]
CHARM_COL = {"o": (92, 62, 52), "P": (246, 238, 222), "Q": (222, 208, 186), "k": (240, 150, 190), "y": (236, 196, 80),
             "r": (196, 50, 44), "i": (60, 44, 56), "S": (206, 56, 48), "t": (236, 140, 180)}
CHARM_NAME = "매화 부적"
CHARM_LORE1 = "신사 유물 · 의식 재료"
RP = os.path.join(HERE, "resourcepack")
RP_ZIP = os.path.join(HERE, "벚꽃신사_리소스팩.zip")


def charm_png():
    from PIL import Image
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(CHARM_ART):
        for x, ch in enumerate(row):
            if ch in CHARM_COL:
                im.putpixel((x, y), CHARM_COL[ch] + (255,))
    return im


def charm_components():
    return {
        "minecraft:item_model": f"{NS}:plum_charm",
        "minecraft:custom_name": {"text": CHARM_NAME, "color": "light_purple", "italic": False},
        "minecraft:lore": [
            {"text": CHARM_LORE1, "color": "light_purple", "italic": False},
            {"text": "", "italic": False},
            {"text": "밤에 이것을 들고 벚꽃 신사 본전의", "color": "gray", "italic": False},
            {"text": "금 거울을 우클릭하면 매화 검령이 깨어난다.", "color": "gray", "italic": False},
            {"text": "언데드만 의식을 치를 수 있다.", "color": "dark_purple", "italic": False},
            {"text": "", "italic": False},
            {"text": "거울 속 검객이 아직 칼을 놓지 않았다", "color": "dark_gray", "italic": True},
        ],
        "minecraft:enchantment_glint_override": True,
        "minecraft:custom_data": {"shrine": {"item": "plum_charm"}},
    }


def charm_entry(weight):
    return {"type": "minecraft:item", "name": "minecraft:debug_stick", "weight": weight,
            "functions": [{"function": "minecraft:set_components", "components": charm_components()}]}


def snbt(v):
    """명령어용 SNBT (아이템 구성 요소)."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, list):
        return "[" + ",".join(snbt(x) for x in v) + "]"
    return "{" + ",".join(f"{k}:{snbt(x)}" for k, x in v.items()) + "}"


def write_skript():
    """shrine_ritual.sk.in -> skript/shrine_ritual.sk (매화 부적 이름, 설명, give 명령을 채운다)."""
    comps = ",".join(f"{k}={snbt(v)}" for k, v in charm_components().items())
    give = ("minecraft:debug_stick[" + comps + "]").replace('"', '""')
    with open(os.path.join(HERE, "shrine_ritual.sk.in"), encoding="utf-8") as f:
        text = f.read()
    text = text.replace("{CHARM_NAME}", CHARM_NAME).replace("{CHARM_LORE1}", CHARM_LORE1).replace("{CHARM_GIVE}", give)
    os.makedirs(os.path.join(HERE, "skript"), exist_ok=True)
    with open(os.path.join(HERE, "skript", "shrine_ritual.sk"), "w", encoding="utf-8") as f:
        f.write(text)


def build_resourcepack():
    files = {
        "pack.mcmeta": json.dumps({"pack": {"description": "벚꽃 신사 (매화 부적)", "pack_format": 46,
                                            "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
                                            "min_format": 46, "max_format": 999}}, ensure_ascii=False, indent=2),
        f"assets/{NS}/items/plum_charm.json": json.dumps(
            {"model": {"type": "minecraft:model", "model": f"{NS}:item/plum_charm"}}, indent=2),
        f"assets/{NS}/models/item/plum_charm.json": json.dumps(
            {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/plum_charm"}}, indent=2),
    }
    if os.path.isdir(RP):
        shutil.rmtree(RP)
    for rel, text in files.items():
        path = os.path.join(RP, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    tex = os.path.join(RP, f"assets/{NS}/textures/item/plum_charm.png")
    os.makedirs(os.path.dirname(tex), exist_ok=True)
    charm_png().save(tex)
    with zipfile.ZipFile(RP_ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in os.walk(RP):
            for fn in sorted(fs):
                full = os.path.join(d, fn)
                z.write(full, os.path.relpath(full, RP).replace(os.sep, "/"))
    big = charm_png().resize((128, 128), 0)
    big.save(os.path.join(HERE, "charm_preview.png"))


HS.VAN_COLOR.update({
    "pink_petals": ((246, 176, 206), (246, 176, 206)), "dirt": ((134, 96, 66), (110, 78, 52)), "clay": ((160, 166, 178), (140, 146, 158)), "stone": ((128, 128, 128), (108, 108, 108)),
    "lily_pad": ((60, 130, 50), (60, 130, 50)), "mangrove_planks": ((150, 56, 50), (122, 44, 40)),
    "mangrove_stairs": ((150, 56, 50), (122, 44, 40)), "mangrove_fence": ((150, 56, 50), (122, 44, 40)),
    "hay_block": ((214, 180, 60), (176, 140, 40)), "gold_block": ((250, 214, 70), (220, 176, 40)),
    "chiseled_quartz_block": ((236, 232, 224), (214, 208, 200)), "bamboo_mosaic": ((214, 196, 104), (190, 170, 84)),
    "bamboo_block": ((150, 170, 60), (126, 146, 46)), "cherry_log": ((60, 36, 48), (54, 30, 42)),
    "cherry_leaves": ((240, 170, 200), (226, 150, 184)), "stripped_spruce_log": ((150, 112, 70), (126, 92, 56)),
    "birch_trapdoor": ((220, 204, 150), (196, 180, 126)), "dark_oak_fence": ((74, 50, 30), (58, 38, 22)),
    "dark_oak_slab": ((74, 50, 30), (58, 38, 22)), "dark_oak_stairs": ((74, 50, 30), (58, 38, 22)),
    "stripped_dark_oak_log": ((86, 64, 44), (70, 50, 34)), "andesite_wall": ((136, 138, 136), (112, 114, 112)),
    "polished_andesite_slab": ((160, 164, 162), (134, 138, 136)), "red_concrete": ((200, 52, 40), (172, 40, 32)),
    "red_concrete": ((200, 52, 40), (172, 40, 32)), "polished_blackstone": ((52, 48, 56), (40, 36, 44)),
    "polished_blackstone_slab": ((52, 48, 56), (40, 36, 44)), "white_terracotta": ((226, 214, 204), (204, 190, 180)),
    "cherry_planks": ((232, 190, 186), (210, 164, 160)), "stone_bricks": ((136, 136, 136), (112, 112, 112)),
    "polished_andesite": ((160, 164, 162), (134, 138, 136)), "dirt_path": ((170, 140, 84), (140, 104, 64)),
    "dark_oak_planks": ((74, 50, 30), (58, 38, 22)), "deepslate_tiles": ((64, 64, 70), (48, 48, 54)),
    "deepslate_tile_stairs": ((70, 70, 78), (50, 50, 56)), "deepslate_tile_slab": ((70, 70, 78), (50, 50, 56)),
    "deepslate_tile_wall": ((70, 70, 78), (50, 50, 56)), "stone_brick_wall": ((136, 136, 136), (112, 112, 112)),
    "stone_brick_slab": ((140, 140, 140), (112, 112, 112)), "stone_brick_stairs": ((136, 136, 136), (112, 112, 112)),
    "stripped_cherry_log": ((226, 160, 168), (210, 140, 150)), "stripped_cherry_wood": ((226, 160, 168), (210, 140, 150)),
    "bell": ((240, 200, 60), (210, 170, 40)), "barrel": ((140, 100, 56), (110, 76, 40)),
    "white_candle": ((250, 246, 236), (230, 226, 216)),
})


def main():
    LOOT["pools"][0]["entries"][0] = charm_entry(3)
    build_resourcepack()
    write_skript()
    t = shrine()
    FILES[f"data/{NS}/structure/{NAME}.nbt"] = HS.nbt_bytes(t.to_nbt())
    if os.path.isdir(PACK):
        shutil.rmtree(PACK)
    for rel, obj in FILES.items():
        path = os.path.join(PACK, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if isinstance(obj, bytes):
            with open(path, "wb") as f:
                f.write(obj)
        else:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(obj, f, ensure_ascii=False, indent=2)
                f.write("\n")
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in sorted(FILES):
            z.write(os.path.join(PACK, rel), rel)
    front = Build(*t.size)                                    # 앞(붉은 문 쪽)이 보이도록 앞뒤를 뒤집어 그린다
    front.b = {(t.size[0] - 1 - x, y, t.size[2] - 1 - z): st for (x, y, z), st in t.b.items()}   # 180도 돌림
    for (x, y, z), st in list(front.b.items()):               # 꽃잎은 납작하니 그 아래 땅을 분홍으로 칠해 보여 준다
        if st[0] == "minecraft:pink_petals":
            del front.b[(x, y, z)]
            front.b[(x, y - 1, z)] = mc("pink_petals")
    out = os.path.join(HERE, "preview.png")
    HS.preview([front], out)
    from PIL import Image
    im = Image.open(out)
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(out)
    print(f"saved {len(FILES)} files -> {os.path.relpath(PACK)}, {os.path.relpath(ZIP)}")


if __name__ == "__main__":
    main()
