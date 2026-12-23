"""천국 차원 데이터팩 만들기: python3 dimension-heaven/make_heaven.py
결과: dimension-heaven/datapack/ (폴더) 와 dimension-heaven/천국_데이터팩.zip

차원 이름: heaven:heaven
- 하얀 방해석으로 된 떠 있는 섬들. 섬 위는 잔디와 흙, 벚나무와 꽃, 풀.
- 섬 아래로 구름이 깔린다 (구름 높이 20). 비가 오지 않는다.
- 밝은 하늘색 하늘, 하얀 안개, 맑은 하늘색 물. 낮과 밤은 오버월드와 같이 간다.
- 몬스터는 저절로 생기지 않고, 양, 토끼, 닭만 나온다.
- 섬 위에 천상 신전과 하늘 마을이 저절로 생긴다 (heaven_structures.py).

마인크래프트 26.3 (데이터팩 형식 121) 의 바닐라 파일 형식을 따랐다.
섬 지형은 바닐라 '떠 있는 섬' 세계 유형과 같은 밀도 함수를 쓰고, 블록만 바꾼다.
"""

import json
import os
import shutil
import sys
import zipfile

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, "datapack")
ZIP = os.path.join(HERE, "천국_데이터팩.zip")
NS = "heaven"

FORMAT = 121                       # 마인크래프트 26.3

# ---------------------------------------------------------------- 섬 지형 (바닐라 떠 있는 섬과 같은 밀도 함수)
DENSITY = {
    "type": "minecraft:add",
    "left": {
        "type": "minecraft:squeeze",
        "input": {
            "type": "minecraft:interpolated", "cell_size_xz": 8, "cell_size_y": 4,
            "input": {
                "type": "minecraft:mul",
                "left": {
                    "type": "minecraft:blend_density",
                    "input": {
                        "type": "minecraft:lerp",
                        "alpha": {"type": "minecraft:gradient", "axis": "y",
                                  "from_coordinate": 4, "from_value": 0.0, "to_coordinate": 32, "to_value": 1.0},
                        "first": -0.234375,
                        "second": {
                            "type": "minecraft:lerp",
                            "alpha": {"type": "minecraft:gradient", "axis": "y",
                                      "from_coordinate": 184, "from_value": 1.0, "to_coordinate": 440, "to_value": 0.0},
                            "first": -23.4375,
                            "second": "minecraft:end/base_3d_noise",
                        },
                    },
                },
                "right": 0.64,
            },
        },
    },
    "right": {"type": "minecraft:beardifier"},
}

NOISE_SETTINGS = {
    "debug_functions": [{"function": DENSITY, "label": "N"}],
    "default_block": "minecraft:calcite",               # 섬 속은 하얀 방해석
    "default_fluid": "minecraft:water",
    "disable_mob_generation": False,
    "legacy_random_source": True,
    "material_rule": f"{NS}:heaven",
    "noise": {"height": 256, "min_y": 0},
    "noise_router": {
        "chunk_surface_level": 0.0, "continents": 0.0, "depth": 0.0, "erosion": 0.0,
        "final_density": DENSITY, "ridges": 0.0, "temperature": 0.0, "vegetation": 0.0,
    },
    "sea_level": -64,                                    # 바다 없음
    "spawn_target": [],
}


def depth(surface, add_surface_depth=False, offset=0):
    return {"type": "minecraft:stone_depth", "add_surface_depth": add_surface_depth, "offset": offset,
            "secondary_depth_range": 0, "surface_type": surface}


def block(name):
    return {"type": "minecraft:block", "result_state": name}


# 섬 윗면은 잔디, 그 아래 몇 칸은 흙, 섬 밑면은 석영 블록. 나머지 속은 방해석 (default_block)
MATERIAL_RULE = {
    "type": "minecraft:sequence",
    "sequence": [
        {"type": "minecraft:condition", "if_true": depth("floor"), "then_run": block("minecraft:grass_block")},
        {"type": "minecraft:condition", "if_true": depth("floor", True), "then_run": block("minecraft:dirt")},
        {"type": "minecraft:condition", "if_true": depth("ceiling"), "then_run": block("minecraft:quartz_block")},
    ],
}

# ---------------------------------------------------------------- 차원 규칙
DIMENSION_TYPE = {
    "ambient_light": 0.15,                               # 그늘도 너무 어둡지 않게
    "attributes": {
        "minecraft:audio/background_music": {
            "default": {"max_delay": 12000, "min_delay": 4000, "sound": "minecraft:music.overworld.meadow"},
        },
        "minecraft:gameplay/bed_rule": {
            "can_set_spawn": "always", "can_sleep": "when_dark",
            "error_message": {"translate": "block.minecraft.bed.no_sleep"},
        },
        "minecraft:gameplay/nether_portal_spawns_piglin": False,
        "minecraft:gameplay/respawn_anchor_works": False,
        "minecraft:visual/ambient_light_color": "#2a2a20",
        "minecraft:visual/cloud_color": "#f8ffffff",
        "minecraft:visual/cloud_height": 20.0,           # 섬들 아래로 구름이 깔린다
        "minecraft:visual/fog_color": "#eef6ff",
        "minecraft:visual/sky_color": "#9fd2ff",
    },
    "coordinate_scale": 1.0,
    "default_clock": "minecraft:overworld",
    "has_ceiling": False,
    "has_ender_dragon_fight": False,
    "has_skylight": True,
    "height": 256,
    "infiniburn": "#minecraft:infiniburn_overworld",
    "logical_height": 256,
    "min_y": 0,
    "monster_spawn_block_light_limit": 0,
    "monster_spawn_light_level": 0,
    "timelines": "#minecraft:in_overworld",
}

DIMENSION = {
    "type": f"{NS}:heaven",
    "generator": {
        "type": "minecraft:noise",
        "biome_source": {"type": "minecraft:fixed", "biome": f"{NS}:meadow"},
        "settings": f"{NS}:heaven",
    },
}


# ---------------------------------------------------------------- 바이옴: 천상의 초원
def spawn(mob, lo, hi, weight):
    return {"type": f"minecraft:{mob}", "count": {"type": "minecraft:uniform", "min_inclusive": lo, "max_inclusive": hi},
            "weight": weight}


BIOME = {
    "attributes": {
        "minecraft:audio/background_music": {
            "default": {"max_delay": 12000, "min_delay": 4000, "sound": "minecraft:music.overworld.meadow"},
        },
        "minecraft:gameplay/natural_mob_spawns": {
            "argument": {
                "spawn_costs": {},
                "spawns_by_category": {
                    "creature": [spawn("sheep", 2, 4, 4), spawn("rabbit", 2, 3, 3), spawn("chicken", 2, 4, 2)],
                },
            },
            "modifier": "overlay",
        },
        "minecraft:visual/sky_color": "#9fd2ff",
        "minecraft:visual/water_fog_color": "#bfeaff",
    },
    "carvers": [],
    "downfall": 0.5,
    "effects": {
        "foliage_color": "#a8ec8a",
        "grass_color": "#9ee27c",
        "water_color": "#a8e6ff",
    },
    "features": [
        [], [], [], [], [], [], [], [], [],
        [
            "minecraft:patch_tall_grass_2",
            "minecraft:patch_grass_meadow",
            "minecraft:flower_meadow",
            "minecraft:wildflowers_meadow",
            "minecraft:flower_cherry",
            "minecraft:trees_cherry",
        ],
        [],
    ],
    "has_precipitation": False,                          # 비가 오지 않는다
    "temperature": 0.7,
}

PACK_META = {
    "pack": {
        "description": "천국 차원 (heaven:heaven) - 발광석 틀에 물을 부으면 천국문이 열린다",
        "pack_format": FORMAT,
        "supported_formats": {"min_inclusive": FORMAT, "max_inclusive": 999},
        "min_format": FORMAT,
        "max_format": 999,
    }
}

FILES = {
    "pack.mcmeta": PACK_META,
    f"data/{NS}/dimension/heaven.json": DIMENSION,
    f"data/{NS}/dimension_type/heaven.json": DIMENSION_TYPE,
    f"data/{NS}/worldgen/noise_settings/heaven.json": NOISE_SETTINGS,
    f"data/{NS}/worldgen/material_rule/heaven.json": MATERIAL_RULE,
    f"data/{NS}/worldgen/biome/meadow.json": BIOME,
}

# 섬 위에 저절로 생기는 구조물 (천상 신전, 하늘 마을) - heaven_structures.py
import heaven_structures  # noqa: E402
FILES.update(heaven_structures.files())
# 별의 천문대 (heaven:observatory) - structure-ruins/ruins.py. 천상 신전과 같은 structure_set 이라 한 자리에 둘 중 하나만 생긴다
sys.path.insert(0, os.path.join(HERE, "..", "structure-ruins"))
import ruins  # noqa: E402
FILES.update(ruins.parts(NS, "observatory", ruins.observatory, {
    "biomes": f"{NS}:meadow", "terrain_adaptation": "beard_thin", "start_height": {"absolute": 0},
    "project_start_to_heightmap": "WORLD_SURFACE_WG", "dimension_padding": heaven_structures.PADDING}))


def main():
    if os.path.isdir(PACK):
        shutil.rmtree(PACK)
    for rel, obj in FILES.items():
        path = os.path.join(PACK, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if isinstance(obj, bytes):
            with open(path, "wb") as f:
                f.write(obj)
            continue
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.write("\n")
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in sorted(FILES):
            z.write(os.path.join(PACK, rel), rel)
    heaven_structures.preview([heaven_structures.temple(), heaven_structures.village()],
                              os.path.join(HERE, "structures_preview.png"))
    print(f"saved {len(FILES)} files -> {os.path.relpath(PACK)}, {os.path.relpath(ZIP)}")


if __name__ == "__main__":
    main()
