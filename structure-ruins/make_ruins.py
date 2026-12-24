"""차원 유적 데이터팩 만들기: python3 structure-ruins/make_ruins.py
결과: structure-ruins/datapack/ (폴더), structure-ruins/차원유적_데이터팩.zip, preview_*.png

  relic:elder_tree   거목 성소    오버월드 초원·숲
  relic:void_ring    공허의 고리   엔드 고지대
  relic:sun_temple   태양 대신전과 마을  평원·사막·사바나 (모양은 structure-sun-temple/)

네더의 업화의 용광로는 make_hell_temple.py, 천국의 별의 천문대는 make_heaven.py 가 각자의 데이터팩에 넣는다.
모양은 ruins.py, 상자에서 나오는 조각은 custom-items/tools/fragments.py.
"""

import json
import os
import shutil
import sys
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "structure-sun-temple"))
import ruins as R  # noqa: E402
import make_sun_temple as SUN  # noqa: E402

PACK = os.path.join(HERE, "datapack")
ZIP = os.path.join(HERE, "차원유적_데이터팩.zip")
NS = "relic"
FORMAT = 121                       # 마인크래프트 26.3


def struct_set(name, spacing, sep, salt, other, chunks):
    return {"structures": [{"structure": f"{NS}:{name}", "weight": 1}],
            "placement": {"type": "minecraft:random_spread", "spacing": spacing, "separation": sep, "salt": salt,
                          "exclusion_zone": {"other_set": other, "chunk_count": chunks}}}


def overworld_set():
    """거목 성소와 태양 대신전은 한 자리에 하나씩 (서로 192칸 넘게 떨어진다). 보통 마을과는 160칸 넘게 띄운다."""
    s = struct_set("elder_tree", 32, 12, 918273641, "minecraft:villages", 10)
    s["structures"].append({"structure": f"{NS}:sun_temple", "weight": 2})
    return s


def tag(*names):
    return {"values": ["minecraft:" + n for n in names]}


def files():
    surface = {"terrain_adaptation": "beard_thin", "start_height": {"absolute": -2},     # y=2 가 땅 높이
               "project_start_to_heightmap": "WORLD_SURFACE_WG"}
    out = {
        "pack.mcmeta": {"pack": {
            "description": "차원 유적 - 거목 성소 (relic:elder_tree), 태양 대신전 (relic:sun_temple), 공허의 고리 (relic:void_ring)",
            "pack_format": FORMAT, "supported_formats": {"min_inclusive": FORMAT, "max_inclusive": 999},
            "min_format": FORMAT, "max_format": 999}},
        f"data/{NS}/tags/worldgen/biome/has_elder_tree.json": tag(
            "plains", "sunflower_plains", "forest", "flower_forest", "birch_forest", "meadow", "savanna", "taiga"),
        f"data/{NS}/worldgen/structure_set/elder_tree.json":
            overworld_set(),
        f"data/{NS}/worldgen/structure_set/void_ring.json":
            struct_set("void_ring", 22, 9, 377104259, "minecraft:end_cities", 5),
    }
    out.update(R.parts(NS, "elder_tree", R.elder_tree, dict(surface, biomes=f"#{NS}:has_elder_tree")))
    out.update(R.parts(NS, "void_ring", R.void_ring, dict(
        surface, biomes="minecraft:end_highlands", dimension_padding={"bottom": 30, "top": 4})))
    out.update(SUN.files())
    return out


def previews():
    for name, fn, bg in (("elder_tree", R.elder_tree, (150, 196, 236)), ("furnace", R.furnace, (80, 30, 30)),
                         ("observatory", R.observatory, (120, 170, 220)), ("void_ring", R.void_ring, (40, 34, 54))):
        t = fn()
        mid = t.size[2] // 2
        out = os.path.join(HERE, f"preview_{name}.png")
        R.HS.preview([R.show(t), R.show(t, lambda x, y, z: z >= mid)], out)      # 오른쪽: 반으로 자른 속
        R.recolor(out, bg)


def main():
    out = files()
    if os.path.isdir(PACK):
        shutil.rmtree(PACK)
    for rel, obj in out.items():
        path = os.path.join(PACK, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(obj if isinstance(obj, bytes) else (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in sorted(out):
            z.write(os.path.join(PACK, rel), rel)
    previews()
    print(f"saved {len(out)} files -> {os.path.relpath(PACK)}, {os.path.relpath(ZIP)}")


if __name__ == "__main__":
    main()
