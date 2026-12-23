"""지옥 신전 데이터팩 만들기: python3 structure-nether-temple/make_hell_temple.py
결과: structure-nether-temple/datapack/ (폴더), structure-nether-temple/지옥신전_데이터팩.zip, preview.png

네더(모든 네더 바이옴)에 저절로 생기는 신전 (hell:temple), 31 x 27 x 31. 천국의 천상 신전과 짝을 이루는 지옥 쪽 신전.
용암 바다 높이(y 31) 바로 위에 바닥(y 33)이 오도록 놓인다. 용암 바다 위면 현무암 기단이 용암 위로 솟고,
네더랙 속이면 신전 크기만큼 동굴을 파고 들어앉는다.

  - 흑요석빛 광장: 마름돌 바닥, 붉은 네더 벽돌 줄로 낸 네 갈래 길, 둘레 난간
  - 네 귀퉁이 화로 탑: 현무암 기둥 위 영혼 불
  - 정문: 앞(북쪽) 다리 앞에 높은 현무암 문기둥 두 개와 깎은 흑암 상인방, 사슬에 매단 영혼 등불
  - 용암 해자: 신전 둘레를 두 칸 너비 용암이 감싸고, 네 방향 다리가 건너간다
  - 본당 (17 x 17): 네더 벽돌 벽에 붉은 네더 벽돌 세로 기둥 줄, 붉은 유리 좁은 창, 아치 정문
    안: 현무암 기둥 두 줄, 천장에 버섯불 줄, 사슬에 매단 영혼 등불, 가운데 길 끝에 단 -> 용암 못 제단 -> 우는 흑요석 왕좌, 양옆 보물 상자
  - 위로 세 단 (11 x 11, 7 x 7, 3 x 3) 계단식 지붕, 단마다 모서리 현무암 기둥과 영혼 등불, 꼭대기 영혼 불
  - 지키는 몹: 신전 안팎에 블레이즈, 위더 스켈레톤, 마그마 큐브가 생긴다
무늬는 점 대신 줄과 판 모양만 쓴다. 바닐라 블록만 쓴다.
구조물 파일(.nbt) 쓰기는 dimension-heaven/heaven_structures.py 의 것을 같이 쓴다.
"""

import json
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
sys.path.insert(0, os.path.join(ROOT, "structure-ruins"))
import ruins  # noqa: E402   업화의 용광로 (hell:furnace) 도 이 데이터팩에 같이 넣는다

PACK = os.path.join(HERE, "datapack")
ZIP = os.path.join(HERE, "지옥신전_데이터팩.zip")
RP = os.path.join(HERE, "resourcepack")            # 석상 모델 (mythicmobs-tools/statues.py 가 채움)
RP_ZIP = os.path.join(HERE, "지옥신전_리소스팩.zip")
STATUE_SCALE = 2.0                                  # 석상 키 48칸 x 2.0 = 6블록
NS = "hell"
NAME = "temple"
FORMAT = 121                       # 마인크래프트 26.3

S = 31                             # 가로·세로
H = 27                             # 높이
F = 3                              # 바닥 높이 (구조물 안 y). 구조물 y=0 이 월드 y 30 -> 바닥 y 33
C = S // 2                         # 가운데 (15)

AIR = mc("air")
BRICK = mc("polished_blackstone_bricks")
PBS = mc("polished_blackstone")
BLACK = mc("blackstone")
CHIS = mc("chiseled_polished_blackstone")
NB = mc("nether_bricks")
RNB = mc("red_nether_bricks")
CRY = mc("crying_obsidian")
GOLD = mc("gold_block")
SHROOM = mc("shroomlight")
LAVA = mc("lava", level=0)
SOUL_SOIL = mc("soul_soil")
SOUL_FIRE = mc("soul_fire")
SOUL_LANTERN = mc("soul_lantern", hanging=False, waterlogged=False)
SOUL_LANTERN_HANG = mc("soul_lantern", hanging=True, waterlogged=False)
CHAIN = mc("iron_chain", axis="y", waterlogged=False)


def basalt(axis="y"):
    return mc("polished_basalt", axis=axis)


def stair(block, facing, half="bottom", shape="straight"):
    return mc(block + "_stairs", facing=facing, half=half, shape=shape, waterlogged=False)


def slab(block, typ="bottom"):
    return mc(block + "_slab", type=typ, waterlogged=False)


def wall(n="none", e="none", s="none", w="none", up=True):
    return mc("polished_blackstone_brick_wall", up=up, north=n, east=e, south=s, west=w, waterlogged=False)


def glass(axis):
    """붉은 유리 판: axis x 면 동서로 이어진 판 (북·남 벽), z 면 남북으로 이어진 판 (동·서 벽)."""
    if axis == "x":
        return mc("red_stained_glass_pane", east=True, west=True, north=False, south=False, waterlogged=False)
    return mc("red_stained_glass_pane", east=False, west=False, north=True, south=True, waterlogged=False)


def sym4(fn):
    """가운데를 기준으로 네 방향(북·동·남·서)으로 돌려 같은 것을 놓는다. fn(set) 은 북쪽 기준으로 짓는다.
    rot(x, z) 로 돌린 좌표를 받는다."""
    def r0(x, z):
        return x, z

    def r1(x, z):                                          # 북 -> 동
        return S - 1 - z, x

    def r2(x, z):
        return S - 1 - x, S - 1 - z

    def r3(x, z):
        return z, S - 1 - x
    for i, r in enumerate((r0, r1, r2, r3)):
        fn(r, i)


FACE = ["north", "east", "south", "west"]


def turn(facing, i):
    """북쪽 기준 방향을 i 번 시계 방향으로 돌린다."""
    return FACE[(FACE.index(facing) + i) % 4]


def temple():
    t = Build(S, H, S)

    # ------------------------------------------------ 기단과 광장
    t.fill(0, 0, 0, S - 1, F - 1, S - 1, BLACK)
    for y in range(0, F):                                   # 기단 둘레는 세로 현무암 판
        t.ring(0, y, 0, S - 1, S - 1, basalt())
    t.fill(0, F, 0, S - 1, F, S - 1, BRICK)
    t.ring(0, F, 0, S - 1, S - 1, PBS)
    t.ring(1, F, 1, S - 2, S - 2, PBS)

    # 해자: 본당 둘레 두 칸 용암 (x 4..5, 25..26)
    for k in (4, 5):
        t.ring(k, F, k, S - 1 - k, S - 1 - k, LAVA)
        t.ring(k, F - 1, k, S - 1 - k, S - 1 - k, PBS)       # 용암 바닥
    t.ring(3, F, 3, S - 4, S - 4, CHIS)                      # 해자 바깥 테
    t.ring(6, F, 6, S - 7, S - 7, CHIS)                      # 해자 안쪽 테 (본당 둘레 길)

    def side(r, i):
        # 바깥 난간 (북쪽 줄 z=0, 가운데 13..17 은 입구)
        for x in range(0, S):
            if 13 <= x <= 17:
                continue
            e = "low" if x < S - 1 and not (x + 1 == 13) else "none"
            w = "low" if x > 0 and not (x - 1 == 17) else "none"
            if x in (0, S - 1):
                continue                                    # 귀퉁이는 화로 탑이 차지
            px, pz = r(x, 0)
            if i % 2 == 0:
                t.set(px, F + 1, pz, wall(e=e, w=w, up=(x % 4 == 0)))
            else:
                t.set(px, F + 1, pz, wall(n=w if i == 1 else e, s=e if i == 1 else w, up=(x % 4 == 0)))
        # 다리 (해자 위, x 13..17 / z 3..6) : 마름돌 + 붉은 줄, 양옆 난간
        for z in range(3, 7):
            for x in range(13, 18):
                px, pz = r(x, z)
                t.set(px, F, pz, RNB if x == C else BRICK)
            for x in (13, 17):
                px, pz = r(x, z)
                if i % 2 == 0:
                    t.set(px, F + 1, pz, wall(n="low" if z > 3 else "none", s="low" if z < 6 else "none", up=z in (3, 6)))
                else:
                    t.set(px, F + 1, pz, wall(e="low" if z > 3 else "none", w="low" if z < 6 else "none", up=z in (3, 6)))
        # 광장 길: 바깥 입구에서 다리까지 붉은 네더 벽돌 줄 두 가닥 + 가운데 줄
        for z in range(0, 3):
            for x in (13, C, 17):
                px, pz = r(x, z)
                t.set(px, F, pz, RNB)
        # 다리 머리 기둥 (해자 바깥 테 위) 에 영혼 등불
        for x in (12, 18):
            px, pz = r(x, 3)
            t.fill(px, F + 1, pz, px, F + 3, pz, basalt())
            t.set(px, F + 4, pz, CHIS)
            t.set(px, F + 5, pz, SOUL_LANTERN)
    sym4(side)

    # ------------------------------------------------ 네 귀퉁이 화로 탑 (3 x 3, 높이 10)
    for cx, cz in ((1, 1), (S - 4, 1), (1, S - 4), (S - 4, S - 4)):
        t.fill(cx, F + 1, cz, cx + 2, F + 1, cz + 2, BRICK)
        t.fill(cx, F + 2, cz, cx + 2, F + 2, cz + 2, PBS)
        for dx, dz in ((0, 0), (2, 0), (0, 2), (2, 2)):
            t.fill(cx + dx, F + 3, cz + dz, cx + dx, F + 8, cz + dz, basalt())
        t.fill(cx + 1, F + 3, cz + 1, cx + 1, F + 8, cz + 1, RNB)
        for dx, dz in ((1, 0), (0, 1), (2, 1), (1, 2)):
            t.fill(cx + dx, F + 3, cz + dz, cx + dx, F + 8, cz + dz, NB)
            t.set(cx + dx, F + 5, cz + dz, glass("x" if dz != 1 else "z"))
        t.fill(cx, F + 9, cz, cx + 2, F + 9, cz + 2, CHIS)
        t.set(cx + 1, F + 9, cz + 1, SOUL_SOIL)
        t.set(cx + 1, F + 10, cz + 1, SOUL_FIRE)
        for dx, dz in ((0, 0), (2, 0), (0, 2), (2, 2)):
            t.set(cx + dx, F + 10, cz + dz, wall())

    # ------------------------------------------------ 정문 (앞 북쪽, 광장 입구 바로 안)
    for x in (11, 19):
        t.fill(x, F + 1, 1, x, F + 11, 2, basalt())
        t.fill(x, F + 1, 1, x, F + 1, 2, BRICK)
        t.set(x, F + 6, 1, RNB)
        t.set(x, F + 6, 2, RNB)
    t.fill(10, F + 12, 1, 20, F + 12, 2, CHIS)
    t.fill(11, F + 13, 1, 19, F + 13, 2, BRICK)
    t.fill(13, F + 14, 1, 17, F + 14, 2, PBS)
    t.fill(C, F + 15, 1, C, F + 15, 2, CRY)
    for x in (12, 18):                                      # 상인방 끝 아래 받침 계단
        t.set(x, F + 11, 1, stair("polished_blackstone_brick", "west" if x == 12 else "east", "top"))
        t.set(x, F + 11, 2, stair("polished_blackstone_brick", "west" if x == 12 else "east", "top"))
    for x in (13, 17):
        t.fill(x, F + 9, 1, x, F + 11, 1, CHAIN)
        t.set(x, F + 8, 1, SOUL_LANTERN_HANG)
    t.fill(10, F + 12, 0, 20, F + 12, 0, slab("polished_blackstone_brick", "top"))

    # ------------------------------------------------ 본당 (x, z 7..23)
    A, B = 7, S - 8
    top = F + 8                                             # 벽 꼭대기 (y 11)
    t.fill(A, F + 1, A, B, top, B, NB)
    t.fill(A + 1, F + 1, A + 1, B - 1, top, B - 1, AIR)
    t.ring(A, F + 1, A, B, B, BRICK)                         # 밑동 줄
    t.ring(A, top, A, B, B, PBS)                             # 윗 띠
    t.ring(A, top - 1, A, B, B, RNB)
    for x, z in ((A, A), (B, A), (A, B), (B, B)):           # 모서리 현무암
        t.fill(x, F + 1, z, x, top + 1, z, basalt())
    # 세로 기둥 줄 (붉은 네더 벽돌) 과 좁은 창 (붉은 유리)
    for k in range(A + 2, B - 1, 4):                        # 9, 13, 17, 21
        for y in range(F + 2, top - 1):
            for (x, z) in ((k, A), (k, B), (A, k), (B, k)):
                t.set(x, y, z, RNB)
    for k in range(A + 4, B - 1, 4):                        # 11, 15, 19 칸 가운데에 창
        for y in range(F + 3, F + 6):
            t.set(k, y, B, glass("x"))
            t.set(A, y, k, glass("z"))
            t.set(B, y, k, glass("z"))
            if k != C:
                t.set(k, y, A, glass("x"))
    # 정문 (북쪽 벽 가운데, 3칸 x 5칸) + 깎은 흑암 문틀과 아치
    t.fill(14, F + 1, A, 16, F + 5, A, AIR)
    t.fill(13, F + 1, A, 13, F + 6, A, CHIS)
    t.fill(17, F + 1, A, 17, F + 6, A, CHIS)
    t.fill(13, F + 6, A, 17, F + 6, A, CHIS)
    t.set(14, F + 5, A, stair("polished_blackstone_brick", "east", "top"))
    t.set(16, F + 5, A, stair("polished_blackstone_brick", "west", "top"))
    t.fill(14, F + 7, A, 16, F + 7, A, GOLD)                 # 문 위 금 띠
    t.fill(12, F + 1, A - 1, 12, F + 6, A - 1, basalt())     # 문 양옆 앞으로 나온 기둥
    t.fill(18, F + 1, A - 1, 18, F + 6, A - 1, basalt())
    t.set(12, F + 7, A - 1, SOUL_LANTERN)
    t.set(18, F + 7, A - 1, SOUL_LANTERN)

    # 지붕 (y 12): 흑암 판 + 바깥으로 나온 반 블록 처마
    t.fill(A, top + 1, A, B, top + 1, B, PBS)
    for x in range(A - 1, B + 2):
        for z in (A - 1, B + 1):
            t.set(x, top + 1, z, slab("polished_blackstone_brick"))
            t.set(z, top + 1, x, slab("polished_blackstone_brick"))
    # 천장 버섯불 줄 (가운데 길 위, 문에서 제단까지) + 양옆 짧은 가로 줄
    for z in range(A + 2, B - 1):
        t.set(C, top, z, SHROOM)
    for x in range(A + 3, B - 2):
        if x != C:
            t.set(x, top, 12, SHROOM)
    # 안 바닥: 마름돌, 가운데 길은 붉은 줄 두 가닥 사이 깎은 흑암
    t.fill(A + 1, F, A + 1, B - 1, F, B - 1, BRICK)
    for z in range(A + 1, 16):
        t.set(13, F, z, RNB)
        t.set(17, F, z, RNB)
        t.set(14, F, z, PBS)
        t.set(15, F, z, PBS)
        t.set(16, F, z, PBS)
    # 안 기둥 두 줄 (현무암, 위아래 깎은 흑암)
    for x in (10, 20):
        for z in (10, 14, 18):
            t.set(x, F + 1, z, CHIS)
            t.fill(x, F + 2, z, x, top - 2, z, basalt())
            t.fill(x, top - 1, z, x, top, z, CHIS)
        # 기둥 사이 천장 아래 사슬 영혼 등불
        for z in (12, 16):
            t.fill(x, top - 2, z, x, top, z, CHAIN)
            t.set(x, top - 3, z, SOUL_LANTERN_HANG)
    for z in (10, 13):
        t.fill(C, top - 1, z, C, top - 1, z, CHAIN)
        t.set(C, top - 2, z, SOUL_LANTERN_HANG)

    # 제단 단 (x 11..19, z 16..21, 한 칸 높음) + 앞 계단
    t.fill(11, F + 1, 16, 19, F + 1, 21, BRICK)
    t.ring(11, F + 1, 16, 19, 21, PBS)
    for x in range(11, 20):
        t.set(x, F + 1, 15, stair("polished_blackstone_brick", "south"))
    # 용암 못 (x 14..16, z 17..18) + 둘레 낮은 난간과 금 테
    t.fill(13, F + 1, 16, 17, F + 1, 19, GOLD)
    t.fill(14, F + 1, 17, 16, F + 1, 18, LAVA)
    t.fill(14, F, 17, 16, F, 18, PBS)
    for x in (13, 17):
        for z in (16, 19):
            t.set(x, F + 2, z, wall())
            t.set(x, F + 3, z, SOUL_LANTERN)
    # 왕좌: 우는 흑요석 등받이, 깎은 흑암 테, 앉는 계단
    t.set(C, F + 2, 21, stair("polished_blackstone", "south"))     # 앉는 쪽이 북쪽(문)을 본다
    t.set(14, F + 2, 21, wall(e="low"))
    t.set(16, F + 2, 21, wall(w="low"))
    t.fill(14, F + 2, 22, 16, F + 7, 22, CHIS)
    t.fill(C, F + 3, 22, C, F + 6, 22, CRY)
    t.set(14, F + 8, 22, wall())
    t.set(16, F + 8, 22, wall())
    t.set(C, F + 8, 22, GOLD)
    # 보물 상자 둘 (왕좌 양옆) + 작은 상자 하나 (문 옆 구석)
    t.chest(12, F + 2, 20, "north", NAME)
    t.chest(18, F + 2, 20, "north", NAME)
    t.chest(A + 1, F + 1, A + 1, "east", "temple_small")

    # ------------------------------------------------ 2단 (x, z 10..20, y 13..17)
    def tier(a, b, y0, y1, pil=()):
        t.fill(a, y0, a, b, y1, b, NB)
        t.ring(a, y0, a, b, b, BRICK)
        t.ring(a, y1, a, b, b, PBS)
        for x, z in ((a, a), (b, a), (a, b), (b, b)):
            t.fill(x, y0, z, x, y1 + 1, z, basalt())
            t.set(x, y1 + 2, z, SOUL_LANTERN)
        for k in pil:
            for y in range(y0 + 1, y1):
                for (x, z) in ((k, a), (k, b), (a, k), (b, k)):
                    t.set(x, y, z, RNB)
        for y in range(y0 + 1, y1):                         # 면 가운데 우는 흑요석 세로 줄
            for (x, z) in ((C, a), (C, b), (a, C), (b, C)):
                t.set(x, y, z, CRY)
        t.fill(a, y1 + 1, a, b, y1 + 1, b, PBS)
        for x in range(a - 1, b + 2):                        # 처마
            for z in (a - 1, b + 1):
                t.set(x, y1 + 1, z, slab("polished_blackstone_brick"))
                t.set(z, y1 + 1, x, slab("polished_blackstone_brick"))

    tier(10, 20, top + 2, top + 5, (C - 3, C + 3))          # y 13..16, 지붕 17
    tier(12, 18, top + 7, top + 9)                          # y 18..20, 지붕 21
    # 꼭대기 첨탑 (3 x 3): 현무암 모서리, 깎은 흑암 면, 가운데 우는 흑요석 줄, 위에 영혼 불
    y0 = top + 11
    t.fill(14, y0, 14, 16, y0 + 2, 16, CHIS)
    for x, z in ((14, 14), (16, 14), (14, 16), (16, 16)):
        t.fill(x, y0, z, x, y0 + 3, z, basalt())
    for (x, z) in ((C, 14), (C, 16), (14, C), (16, C)):
        t.fill(x, y0, z, x, y0 + 2, z, CRY)
    t.set(C, y0 + 3, C, SOUL_SOIL)
    for (x, z) in ((C, 14), (C, 16), (14, C), (16, C)):
        t.set(x, y0 + 3, z, GOLD)
    t.set(C, y0 + 4, C, SOUL_FIRE)
    for x, z in ((14, 14), (16, 14), (14, 16), (16, 16)):
        t.set(x, y0 + 4, z, wall())

    # ------------------------------------------------ 지붕 앞 두 귀퉁이의 문지기 석상 (바깥쪽으로 비스듬히 본다)
    for cx, yaw in ((8, 135), (S - 9, 225)):
        t.fill(cx - 1, top + 2, 7, cx + 1, top + 2, 9, BRICK)            # 3 x 3 받침
        t.ring(cx - 1, top + 2, 7, cx + 1, 9, BRICK)
        t.set(cx, top + 2, 8, CHIS)
        for y in range(top + 3, top + 8):                                 # 몸통 자리에 보이지 않는 벽 (부딪히게)
            t.set(cx, y, 8, mc("barrier"))
        t.statue(cx, top + 3, 8, "hell:demon_statue", yaw, STATUE_SCALE, brightness=(0, 12))
    return t


# ---------------------------------------------------------------- 상자 보물
def potion(name, w, pid):
    return {"type": "minecraft:item", "name": "minecraft:potion", "weight": w,
            "modifier": [{"type": "minecraft:set_potion", "id": "minecraft:" + pid}]}


LOOT = {
    NAME: {"type": "minecraft:chest", "pools": [
        pool(4, 7, [item("gold_ingot", 10, 3, 9), item("gold_block", 3, 1, 2), item("diamond", 5, 1, 3),
                    item("netherite_scrap", 3, 1, 2), item("ancient_debris", 2), item("blaze_rod", 6, 2, 5),
                    item("ghast_tear", 4, 1, 2), item("magma_cream", 5, 2, 5), item("crying_obsidian", 4, 2, 6),
                    item("experience_bottle", 6, 3, 8), item("golden_apple", 5), potion("fire", 4, "long_fire_resistance"),
                    item("book", 4, extra=[{"type": "minecraft:enchant_randomly"}]),
                    item("enchanted_golden_apple", 1), item("totem_of_undying", 1)]),
        pool(1, 1, [item("netherite_upgrade_smithing_template", 2), item("rib_armor_trim_smithing_template", 3),
                    item("snout_armor_trim_smithing_template", 3), item("music_disc_pigstep", 1),
                    {"type": "minecraft:empty", "weight": 6}]),
    ]},
    "temple_small": {"type": "minecraft:chest", "pools": [
        pool(2, 4, [item("gold_nugget", 10, 4, 12), item("quartz", 8, 4, 12), item("soul_lantern", 4, 1, 3),
                    item("blaze_powder", 6, 2, 6), item("nether_wart", 6, 2, 6), item("magma_cream", 4, 1, 3),
                    item("arrow", 5, 4, 12), item("cooked_porkchop", 5, 1, 4)]),
    ]},
}

def spawn(mob, lo, hi, weight):
    """26.x 형식: 마릿수는 count (정수 범위). 예전 minCount/maxCount 는 서버가 못 읽는다 (천국 바이옴과 같은 형식)."""
    return {"type": f"minecraft:{mob}", "count": {"type": "minecraft:uniform", "min_inclusive": lo, "max_inclusive": hi},
            "weight": weight}


STRUCT = {
    "type": "minecraft:jigsaw",
    "biomes": "#minecraft:is_nether",
    "step": "surface_structures",
    "spawn_overrides": {
        "monster": {"bounding_box": "full", "spawns": [
            spawn("blaze", 1, 2, 10),
            spawn("wither_skeleton", 1, 2, 8),
            spawn("magma_cube", 1, 3, 4),
        ]}},
    "terrain_adaptation": "beard_box",
    "start_pool": f"{NS}:{NAME}/start",
    "size": 1,
    "start_height": {"absolute": 30},                    # 구조물 y=3 (바닥) 이 월드 y 33, 용암 바다(31) 바로 위
    "max_distance_from_center": 80,
    "use_expansion_hack": False,
}

FILES = {
    "pack.mcmeta": {"pack": {
        "description": "지옥 신전과 업화의 용광로 - 네더에 저절로 생기는 구조물 (hell:temple, hell:furnace)",
        "pack_format": FORMAT, "supported_formats": {"min_inclusive": FORMAT, "max_inclusive": 999},
        "min_format": FORMAT, "max_format": 999}},
    f"data/{NS}/structure/{NAME}.nbt": None,                # main 에서 채움
    f"data/{NS}/worldgen/template_pool/{NAME}/start.json": {
        "fallback": "minecraft:empty",
        "elements": [{"weight": 1, "element": {"element_type": "minecraft:single_pool_element",
                                               "location": f"{NS}:{NAME}", "projection": "rigid",
                                               "processors": "minecraft:empty"}}]},
    f"data/{NS}/worldgen/structure/{NAME}.json": STRUCT,
    f"data/{NS}/worldgen/structure_set/{NAME}.json": {
        # 한 자리에 신전 아니면 업화의 용광로 (둘이 겹쳐 생기지 않는다)
        "structures": [{"structure": f"{NS}:{NAME}", "weight": 1}, {"structure": f"{NS}:furnace", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "spacing": 20, "separation": 8, "salt": 664813027,
                      "exclusion_zone": {"other_set": "minecraft:nether_complexes", "chunk_count": 3}}},
    f"data/{NS}/loot_table/chests/{NAME}.json": LOOT[NAME],
    f"data/{NS}/loot_table/chests/temple_small.json": LOOT["temple_small"],
}

# ---------------------------------------------------------------- 미리보기 색
HS.VAN_COLOR.update({
    "polished_blackstone_bricks": ((58, 52, 62), (48, 42, 52)), "polished_blackstone": ((64, 58, 70), (52, 46, 58)),
    "blackstone": ((44, 38, 46), (36, 30, 38)), "chiseled_polished_blackstone": ((76, 68, 82), (60, 54, 66)),
    "nether_bricks": ((62, 32, 38), (48, 24, 30)), "red_nether_bricks": ((118, 20, 24), (92, 14, 18)),
    "polished_basalt": ((96, 96, 102), (74, 74, 80)), "crying_obsidian": ((70, 30, 130), (50, 16, 96)),
    "gold_block": ((250, 210, 70), (220, 176, 40)), "shroomlight": ((250, 170, 90), (236, 140, 70)),
    "lava": ((250, 120, 30), (220, 90, 20)), "soul_soil": ((90, 70, 56), (74, 56, 44)),
    "soul_fire": ((90, 220, 230), (60, 190, 210)), "soul_lantern": ((110, 220, 230), (60, 70, 80)),
    "iron_chain": ((70, 74, 84), (60, 64, 74)), "red_stained_glass_pane": ((200, 50, 50), (170, 40, 40)),
    "polished_blackstone_brick_wall": ((62, 56, 66), (50, 44, 54)),
    "polished_blackstone_brick_slab": ((60, 54, 64), (48, 42, 52)),
    "polished_blackstone_brick_stairs": ((60, 54, 64), (48, 42, 52)),
    "polished_blackstone_stairs": ((66, 60, 72), (52, 46, 58)),
})
for k in ("chain", "soul_fire", "_wall"):
    if k not in HS.SMALL:
        HS.SMALL = HS.SMALL + (k,)


def zip_resourcepack():
    """석상 모델 리소스팩 묶기 (모델은 mythicmobs-tools/statues.py 가 만든다)."""
    with open(os.path.join(RP, "pack.mcmeta"), "w", encoding="utf-8") as f:
        json.dump({"pack": {"description": "지옥 신전 석상 (hell:demon_statue)",
                            "pack_format": 46, "supported_formats": {"min_inclusive": 46, "max_inclusive": 999},
                            "min_format": 46, "max_format": 999}}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with zipfile.ZipFile(RP_ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, names in os.walk(RP):
            for n in sorted(names):
                full = os.path.join(root, n)
                z.write(full, os.path.relpath(full, RP))
    print("saved", os.path.relpath(RP_ZIP))


def main():
    t = temple()
    FILES[f"data/{NS}/structure/{NAME}.nbt"] = HS.nbt_bytes(t.to_nbt())
    FILES.update(ruins.parts(NS, "furnace", ruins.furnace, {
        "biomes": "#minecraft:is_nether", "terrain_adaptation": "beard_box", "start_height": {"absolute": 30},
        "spawn_overrides": {"monster": {"bounding_box": "full", "spawns": [
            spawn("blaze", 1, 2, 10), spawn("magma_cube", 1, 3, 8), spawn("wither_skeleton", 1, 1, 4)]}}}))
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
    # 미리보기: 앞(북쪽, 정문)이 보이도록 180도 돌려 그리고, 하늘색 바탕을 지옥 빛으로 바꾼다
    front = Build(*t.size)
    front.b = {(S - 1 - x, y, S - 1 - z): st for (x, y, z), st in t.b.items()}
    cut = Build(*t.size)                                     # 오른쪽: 지붕을 걷어 낸 본당 안 (높이 F+6 까지)
    cut.b = {p: st for p, st in front.b.items() if p[1] <= F + 6}
    out = os.path.join(HERE, "preview.png")
    HS.preview([front, cut], out)
    from PIL import Image
    im = Image.open(out).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y] == (150, 196, 236, 255):
                px[x, y] = (70, 22, 22, 255)
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(out)
    blocks = sum(1 for st in t.b.values() if st[0] != "minecraft:air")
    print(f"saved {len(FILES)} files -> {os.path.relpath(PACK)}, {os.path.relpath(ZIP)} ({blocks} blocks)")


if __name__ == "__main__":
    main()
