"""벚꽃 신사 데이터팩 만들기: python3 structure-cherry-shrine/make_shrine.py
결과: structure-cherry-shrine/datapack/ (폴더), structure-cherry-shrine/벚꽃신사_데이터팩.zip, preview.png

오버월드의 벚나무 숲(minecraft:cherry_grove)에서만 저절로 생기는 신사 (shrine:cherry_shrine).
  - 붉은 기둥 문 -> 돌길과 돌 등롱 -> 손 씻는 돌 물통 -> 돌 기단 위의 본전 (흰 벽, 붉은 기둥, 기와 지붕, 종)
  - 본전 안 제단 위 촛불, 뒤에 보물 상자
  - 마당 바닥은 흙길이라 나중에 나무가 마당 안에서 자라지 않는다
바닐라 블록만 쓴다. 구조물 파일(.nbt) 쓰기는 dimension-heaven/heaven_structures.py 의 것을 같이 쓴다.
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

PACK = os.path.join(HERE, "datapack")
ZIP = os.path.join(HERE, "벚꽃신사_데이터팩.zip")
NS = "shrine"
NAME = "cherry_shrine"
FORMAT = 121                       # 마인크래프트 26.3

RED = mc("red_concrete")
BLACK = mc("polished_blackstone")
WHITE = mc("white_terracotta")
FLOOR = mc("cherry_planks")
STONE = mc("stone_bricks")
PAVE = mc("polished_andesite")
YARD = mc("dirt_path")
ATTIC = mc("dark_oak_planks")
TILE = mc("deepslate_tiles")


def stair(block, facing, half="bottom"):
    return mc(block + "_stairs", facing=facing, half=half, shape="straight", waterlogged=False)


def slab(block, typ="bottom"):
    return mc(block + "_slab", type=typ, waterlogged=False)


def wall_post(block):
    return mc(block + "_wall", up=True, east="none", west="none", north="none", south="none", waterlogged=False)


def shrine():
    # x 0~14 (가로), z 0~23 (앞 -> 뒤, 문은 z=0 쪽), y 0 = 땅
    t = Build(15, 12, 24)
    t.chest = lambda x, y, z, facing, loot: t.set(
        x, y, z, mc("chest", facing=facing, type="single", waterlogged=False),
        {"id": "minecraft:chest", "LootTable": f"{NS}:chests/{loot}"})

    # 마당: 흙길 바닥, 가운데 돌길 (가장자리 돌 벽돌 줄 + 안쪽 매끈한 안산암)
    t.fill(0, 0, 0, 14, 0, 23, YARD)
    t.fill(5, 0, 0, 9, 0, 12, STONE)
    t.fill(6, 0, 0, 8, 0, 12, PAVE)

    # 붉은 기둥 문 (z=2): 기둥 x=4, x=10 / 아래 가로대 y3 / 가운데 받침 / 위 붉은 띠 y5 / 검은 갓돌 y6, 끝이 들림
    for x in (4, 10):
        t.set(x, 1, 2, BLACK)
        t.fill(x, 2, 2, x, 5, 2, RED)
    t.fill(3, 3, 2, 11, 3, 2, RED)
    t.set(7, 4, 2, RED)
    t.fill(2, 5, 2, 12, 5, 2, RED)
    t.fill(1, 6, 2, 13, 6, 2, BLACK)
    t.set(1, 7, 2, slab("polished_blackstone"))
    t.set(13, 7, 2, slab("polished_blackstone"))

    # 돌 등롱: 길 양옆 두 쌍 (돌 벽 기둥 + 등불 + 반 블록 갓)
    for z in (5, 9):
        for x in (4, 10):
            t.set(x, 1, z, wall_post("stone_brick"))
            t.set(x, 2, z, HS.LANTERN)
            t.set(x, 3, z, slab("stone_brick"))

    # 손 씻는 돌 물통 (오른쪽, 길 옆): 안산암 테두리 안에 물, 네 귀퉁이 기둥과 지붕
    t.ring(12, 1, 8, 14, 10, PAVE)
    t.set(13, 1, 9, mc("water", level=0))
    for x, z in ((12, 8), (14, 8), (12, 10), (14, 10)):
        t.fill(x, 2, z, x, 3, z, mc("stripped_cherry_log", axis="y"))
    t.fill(12, 4, 8, 14, 4, 10, slab("deepslate_tile"))

    # 본전 기단 (z 13~22, 돌 벽돌) 과 앞 계단
    t.fill(3, 1, 13, 11, 1, 22, STONE)
    for x in (6, 7, 8):
        t.set(x, 1, 12, stair("stone_brick", "south"))

    # 본전 벽 (x 4~10, z 16~21, y 2~4) - 흰 벽, 붉은 기둥, 맨 위 붉은 띠 y5
    t.fill(4, 2, 16, 10, 4, 21, WHITE)
    t.fill(5, 2, 17, 9, 5, 20, mc("air"))
    t.fill(5, 1, 17, 9, 1, 20, FLOOR)
    for x, z in ((4, 16), (10, 16), (4, 21), (10, 21), (7, 21), (4, 18), (4, 19), (10, 18), (10, 19)):
        t.fill(x, 2, z, x, 4, z, RED)
    t.ring(4, 5, 16, 10, 21, RED)
    t.fill(6, 2, 16, 8, 3, 16, mc("air"))                      # 입구
    for z in (17, 20):                                        # 옆 창 (흰 유리판)
        for x in (4, 10):
            t.set(x, 3, z, HS.PANE_Z)

    # 앞 툇마루: 붉은 기둥 둘과 붉은 들보, 들보에 종, 바로 아래 새전함(통)
    for x in (4, 10):
        t.fill(x, 2, 14, x, 4, 14, RED)
    t.fill(4, 5, 14, 10, 5, 14, RED)
    t.set(7, 4, 14, mc("bell", attachment="ceiling", facing="north", powered=False))
    t.set(7, 2, 15, mc("barrel", facing="up", open=False))

    # 지붕: 앞뒤로 기울어진 기와 (계단), 처마가 앞 z=13, 뒤 z=22 로 나온다, 용마루 y10~11
    rows = [(13, 6), (14, 7), (15, 8), (16, 9)]
    for z, y in rows:
        t.fill(2, y, z, 12, y, z, stair("deepslate_tile", "south"))
        t.fill(2, y, 35 - z, 12, y, 35 - z, stair("deepslate_tile", "north"))
    t.fill(2, 10, 17, 12, 10, 18, TILE)
    t.fill(2, 11, 17, 12, 11, 18, slab("deepslate_tile"))
    for x in (2, 12):                                         # 용마루 양 끝 들림
        t.set(x, 11, 17, mc("deepslate_tile_wall", up=True, east="none", west="none", north="none", south="none",
                            waterlogged=False))
        t.set(x, 11, 18, mc("deepslate_tile_wall", up=True, east="none", west="none", north="none", south="none",
                            waterlogged=False))
    # 지붕 밑 다락 (지붕 아래를 막아 안이 어둡지 않게 등불)
    roof_y = {z: y for z, y in rows}
    roof_y.update({35 - z: y for z, y in rows})
    roof_y.update({17: 10, 18: 10})
    for zz in range(16, 22):
        t.fill(4, 6, zz, 10, roof_y[zz] - 1, zz, ATTIC)
    t.set(7, 5, 18, HS.LANTERN_HANG)

    # 안: 제단 (벚나무 판자 + 촛불), 가운데 보물 상자, 앞에 두 등불
    t.set(6, 2, 20, mc("stripped_cherry_wood", axis="y"))
    t.set(8, 2, 20, mc("stripped_cherry_wood", axis="y"))
    t.set(6, 3, 20, mc("white_candle", candles=3, lit=True, waterlogged=False))
    t.set(8, 3, 20, mc("white_candle", candles=3, lit=True, waterlogged=False))
    t.chest(7, 2, 20, "north", NAME)
    t.set(5, 2, 17, HS.LANTERN)
    t.set(9, 2, 17, HS.LANTERN)
    return t


LOOT = {"type": "minecraft:chest", "pools": [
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
        "start_height": {"absolute": 0},
        "project_start_to_heightmap": "WORLD_SURFACE_WG",
        "max_distance_from_center": 80,
        "use_expansion_hack": False,
    },
    f"data/{NS}/worldgen/structure_set/{NAME}.json": {
        "structures": [{"structure": f"{NS}:{NAME}", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "spacing": 16, "separation": 6, "salt": 562019843}},
    f"data/{NS}/loot_table/chests/{NAME}.json": LOOT,
}

HS.VAN_COLOR.update({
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
    front.b = {(x, y, t.size[2] - 1 - z): st for (x, y, z), st in t.b.items()}
    out = os.path.join(HERE, "preview.png")
    HS.preview([front], out)
    from PIL import Image
    im = Image.open(out)
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(out)
    print(f"saved {len(FILES)} files -> {os.path.relpath(PACK)}, {os.path.relpath(ZIP)}")


if __name__ == "__main__":
    main()
