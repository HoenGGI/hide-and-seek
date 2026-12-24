"""스폰 성 그림 그리기: python3 spawn-castle/render/render.py <블록 텍스처 폴더> [그림 이름 ...]

블록 텍스처 폴더: 마인크래프트 클라이언트 jar 안의 assets/minecraft/textures/block (stone_bricks.png 등이 있는 폴더).
텍스처는 저작물이라 저장소에 넣지 않는다. gcc, numpy, Pillow 가 필요하다.
"""
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

GREEN, OAKL, BIRCH, VINE = (0.57, 0.74, 0.35), (0.42, 0.62, 0.2), (0.5, 0.65, 0.33), (0.45, 0.64, 0.25)
CROSS = {"short_grass": GREEN, "fern": GREEN, "poppy": None, "dandelion": None, "cornflower": None, "oxeye_daisy": None, "azure_bluet": None,
         "allium": None, "red_tulip": None, "white_tulip": None, "pink_tulip": None, "orange_tulip": None, "sugar_cane": None,
         "cobweb": None, "dead_bush": None, "lily_of_the_valley": None, "sweet_berry_bush": None, "bush": GREEN, "firefly_bush": None,
         "wildflowers": None}
ALIAS = {"smooth_quartz": "quartz_block_bottom", "smooth_sandstone": "sandstone_top", "quartz_block": "quartz_block_side", "snow_block": "snow",
         "waxed_oxidized_cut_copper": "oxidized_cut_copper", "waxed_weathered_cut_copper": "weathered_cut_copper",
         "waxed_exposed_cut_copper": "exposed_cut_copper", "waxed_cut_copper": "cut_copper", "waxed_copper_block": "copper_block", "waxed_chiseled_copper": "chiseled_copper",
         "smooth_red_sandstone": "red_sandstone_top", "ochre_froglight": "ochre_froglight_side", "water_cauldron": "cauldron_side", "lava_cauldron": "cauldron_side",
         "smooth_stone_slab": "smooth_stone", "iron_chain": "chain", "chain": "chain", "campfire": "campfire_log_lit", "hay_block": "hay_block_side",
         "enchanting_table": "enchanting_table_side", "lectern": "lectern_sides", "grindstone": "grindstone_side", "chest": "oak_planks",
         "brewing_stand": "brewing_stand", "bell": "gold_block", "smooth_stone": "smooth_stone", "decorated_pot": "terracotta", "smooth_quartz_block": "quartz_block_bottom", "composter": "composter_side"}


class Tex:
    def __init__(self, folder):
        self.f, self.ids, self.data = folder, {}, []

    def has(self, n):
        return os.path.exists(os.path.join(self.f, n + ".png"))

    def get(self, n, tint=None):
        k = (n, tint)
        if k not in self.ids:
            im = np.asarray(Image.open(os.path.join(self.f, n + ".png")).convert("RGBA"), dtype=np.float32)[:16, :16] / 255
            if im.shape[:2] != (16, 16):
                im = np.tile(im, (16 // im.shape[0] + 1, 16 // im.shape[1] + 1, 1))[:16, :16]
            im = im.copy()
            if tint:
                im[..., :3] *= tint
            im[..., :3] = im[..., :3] ** 2.2
            self.ids[k] = len(self.data)
            self.data.append(im)
        return self.ids[k]

    def base(self, n):
        for c in (ALIAS.get(n), ALIAS.get(n + "_block"), n, n + "s", n + "_planks", n + "_side", n + "_block", n + "_top"):
            if c and self.has(c):
                return c
        return None


def stair_boxes(p):
    """계단: 반 칸 판 + 위(또는 아래) 사분면들"""
    f, shape, top = p["facing"], p.get("shape", "straight"), p["half"] == "top"
    order = ["north", "east", "south", "west"]
    vec = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
    fv = vec[f]
    left = vec[order[(order.index(f) - 1) % 4]]
    q = set()
    for a in (0, 1):
        for b in (0, 1):
            u, v = (a * 2 - 1), (b * 2 - 1)
            fr = u * fv[0] + v * fv[1] > 0
            lf = u * left[0] + v * left[1] > 0
            on = fr if shape == "straight" else (fr and lf) if shape == "outer_left" else (fr and not lf) if shape == "outer_right" \
                else (fr or lf) if shape == "inner_left" else (fr or not lf)
            if on:
                q.add((a, b))
    y = (8, 16) if top else (0, 8)
    yy = (0, 8) if top else (8, 16)
    return [(0, y[0], 0, 16, y[1], 16)] + [(a * 8, yy[0], b * 8, a * 8 + 8, yy[1], b * 8 + 8) for a, b in sorted(q)]


def model(T, st):
    """(kind, boxes[(6 좌표), 6 텍스처, rot], glow)"""
    n, p = st[0].split(":")[1], st[1]
    if n in ("air", "light", "cave_air", "structure_void"):
        return 0, [], 0
    one = lambda t, tint=None: [T.get(t, tint)] * 6
    if n in CROSS:
        return 3, [((0, 0, 0, 16, 16, 16), one("short_grass" if n == "bush" and not T.has("bush") else n, CROSS[n]), 0)], 0
    if n == "sunflower":
        return 3, [((0, 0, 0, 16, 16, 16), one("sunflower_front" if p.get("half") == "upper" else "sunflower_bottom"), 0)], 0
    if n in ("wheat", "carrots", "potatoes", "beetroots"):
        return 3, [((0, 0, 0, 16, 16, 16), one({"wheat": "wheat_stage7"}.get(n, n + "_stage3")), 0)], 0
    if n.startswith("potted_"):
        k = n[7:]
        r = [((5, 0, 5, 11, 6, 11), one("flower_pot"), 0)]
        t = T.base(k) or "oak_leaves"
        r.append(((4, 6, 4, 12, 15, 12), one(t, GREEN if k == "fern" else None), 0))
        return 2, r, 0
    if n == "water":
        w = T.get("water_still", (0.2, 0.36, 0.72))
        T.data[w][..., 3] = 0.8
        return 2, [((0, 0, 0, 16, 14.2, 16), [w] * 6, 0)], 0
    if n == "grass_block":
        s = T.get("dirt")
        return 1, [((0, 0, 0, 16, 16, 16), [T.get("grass_block_side"), T.get("grass_block_side"), s, T.get("grass_block_top", GREEN), T.get("grass_block_side"), T.get("grass_block_side")], 0)], 0
    if n in ("lantern", "soul_lantern"):
        t = one("glowstone" if n == "lantern" else "sea_lantern")
        d = one("dark_oak_planks")
        o = 1 if p.get("hanging") == "true" else 0
        r = [((5, o, 5, 11, o + 7, 11), t, 0), ((6, o + 7, 6, 10, o + 9, 10), d, 0)]
        return 2, r, 1
    if n in ("vine", "ladder", "glow_lichen") or n.endswith("wall_banner") or n.endswith("wall_sign"):
        if n == "vine":
            t, r = one("vine", VINE), []
            for f, b in (("north", (0, 0, 0, 16, 16, .8)), ("south", (0, 0, 15.2, 16, 16, 16)), ("west", (0, 0, 0, .8, 16, 16)), ("east", (15.2, 0, 0, 16, 16, 16))):
                if p.get(f) == "true":
                    r.append((b, t, 0))
            return 2, r, 0
        th = 1 if n == "ladder" else 2
        t = one("ladder") if n == "ladder" else one(n.replace("_wall_banner", "_wool") if "banner" in n else "dark_oak_planks")
        y0, y1, a = (0, 16, 0) if n != "ladder" and "sign" not in n else (0, 16, 0) if n == "ladder" else (4.5, 12.5, 0)
        if "banner" in n:
            y0, a = -13, 1
        f = p["facing"]
        b = {"south": (a, y0, 0, 16 - a, y1, th), "north": (a, y0, 16 - th, 16 - a, y1, 16), "east": (0, y0, a, th, y1, 16 - a), "west": (16 - th, y0, a, 16, y1, 16 - a)}[f]
        if "banner" in n:                                    # 아래 칸으로 늘어진 부분은 두 칸 짜리 그림에서만 보인다
            b = (b[0], 0, b[2], b[3], 16, b[5])
        return 2, [(b, t, 0)], 0
    for suf in ("_stairs", "_slab", "_wall", "_fence_gate", "_fence", "_trapdoor", "_door", "_carpet", "_pressure_plate", "_button", "_wall_hanging_sign", "_hanging_sign", "_candle", "_bed", "_pane"):
        if not n.endswith(suf):
            continue
        b = n[:-len(suf)]
        if suf == "_door":
            t = one(n + ("_top" if p["half"] == "upper" else "_bottom"))
        elif suf == "_trapdoor":
            t = one(n)
        elif suf == "_pane":
            t = one("glass" if b == "glass" else b)
        elif suf in ("_carpet",):
            t = one("moss_block" if b == "moss" else b + "_wool")
        elif suf == "_bed":
            t = one(b + "_wool")
        elif suf == "_candle":
            t = one("glowstone")
        else:
            t = one(T.base(b) or T.base(b + "_planks") or "stone")
        if suf == "_stairs":
            return 2, [(q, t, 0) for q in stair_boxes(p)], 0
        if suf == "_slab":
            if p["type"] == "double":
                return 1, [((0, 0, 0, 16, 16, 16), t, 0)], 0
            return 2, [((0, 8 * (p["type"] == "top"), 0, 16, 8 + 8 * (p["type"] == "top"), 16), t, 0)], 0
        on = [d for d in ("north", "south", "west", "east") if p.get(d) not in (None, "none", "false")]
        if suf == "_wall":
            r = [((4, 0, 4, 12, 16, 12), t, 0)] if p.get("up") == "true" else []
            for d in on:
                h = 16 if p[d] == "tall" else 14
                r.append(({"north": (5, 0, 0, 11, h, 8), "south": (5, 0, 8, 11, h, 16), "west": (0, 0, 5, 8, h, 11), "east": (8, 0, 5, 16, h, 11)}[d], t, 0))
            return 2, r, 0
        if suf == "_fence":
            r = [((6, 0, 6, 10, 16, 10), t, 0)]
            for d in on:
                for y in (6, 12):
                    r.append(({"north": (7, y, 0, 9, y + 3, 6), "south": (7, y, 10, 9, y + 3, 16), "west": (0, y, 7, 6, y + 3, 9), "east": (10, y, 7, 16, y + 3, 9)}[d], t, 0))
            return 2, r, 0
        if suf == "_fence_gate":
            z = p["facing"] in ("north", "south")
            return 2, [((0, 5, 7, 16, 15, 9) if z else (7, 5, 0, 9, 15, 16), t, 0)], 0
        if suf == "_pane":
            return 2, pane_boxes(on, t), 0
        if suf == "_door":
            f = p["facing"]
            return 2, [({"north": (0, 0, 13, 16, 16, 16), "south": (0, 0, 0, 16, 16, 3), "west": (13, 0, 0, 16, 16, 16), "east": (0, 0, 0, 3, 16, 16)}[f], t, 0)], 0
        if suf == "_trapdoor":
            if p["open"] == "true":
                f = p["facing"]
                return 2, [({"north": (0, 0, 13, 16, 16, 16), "south": (0, 0, 0, 16, 16, 3), "west": (13, 0, 0, 16, 16, 16), "east": (0, 0, 0, 3, 16, 16)}[f], t, 0)], 0
            return 2, [((0, 13, 0, 16, 16, 16) if p["half"] == "top" else (0, 0, 0, 16, 3, 16), t, 0)], 0
        if suf in ("_carpet", "_pressure_plate"):
            return 2, [((0, 0, 0, 16, 1, 16), t, 0)], 0
        if suf == "_candle":
            return 2, [((6, 0, 6, 10, 6, 10), t, 0)], 1
        if suf == "_bed":
            return 2, [((0, 3, 0, 16, 9, 16), t, 0)], 0
        return 2, [((1, 2, 7, 15, 11, 9), t, 0)], 0
    if n == "iron_bars":
        on = [d for d in ("north", "south", "west", "east") if p.get(d) == "true"]
        return 2, pane_boxes(on, one("iron_bars")), 0
    if n in ("iron_chain", "chain"):
        t = one("iron_block", (0.3, 0.32, 0.38))
        a = p["axis"]
        return 2, [({"y": (7, 0, 7, 9, 16, 9), "x": (0, 7, 7, 16, 9, 9), "z": (7, 7, 0, 9, 9, 16)}[a], t, 0)], 0
    if n in ("lightning_rod", "end_rod") or n.endswith("lightning_rod"):
        return 2, [((7, 0, 7, 9, 12, 9), one("copper_block"), 0), ((6, 12, 6, 10, 16, 10), one("copper_block"), 0)], 0
    if n in ("pink_petals", "wildflowers", "leaf_litter"):
        t = "pink_petals" if n == "pink_petals" else n if T.has(n) else "moss_block"
        return 2, [((0, 0, 0, 16, .6, 16), one(t), 0)], 0
    if n == "lily_pad":
        return 2, [((0, 0, 0, 16, .4, 16), one("lily_pad", (0.2, 0.5, 0.2)), 0)], 0
    if n.endswith("_leaves"):
        tint = {"oak_leaves": OAKL, "birch_leaves": BIRCH, "spruce_leaves": (0.38, 0.6, 0.38), "dark_oak_leaves": OAKL}.get(n)
        return 2, [((0, 0, 0, 16, 16, 16), one(n, tint), 0)], 0
    if n in ("campfire", "soul_campfire"):
        return 2, [((0, 0, 1, 16, 4, 15), one("oak_log"), 0), ((4, 4, 4, 12, 12, 12), one("shroomlight"), 0)], 1
    if n in ("cauldron", "water_cauldron", "lava_cauldron", "lectern", "grindstone", "anvil", "brewing_stand", "enchanting_table", "chest", "bell", "cake", "decorated_pot", "stonecutter"):
        h = {"cauldron": 16, "water_cauldron": 16, "lectern": 14, "chest": 14, "cake": 8, "enchanting_table": 12, "bell": 12, "stonecutter": 9}.get(n, 15)
        t = {"cake": "cake_side", "anvil": "anvil"}.get(n, T.base(n) or "stone")
        q = 1 if h > 9 else 0
        return 2, [((q, 0, q, 16 - q, h, 16 - q), one(t if T.has(t) else "stone"), 0)], 0
    if n in ("dirt_path", "farmland"):
        top = "dirt_path_top" if n == "dirt_path" else "farmland_moist"
        s = T.get("dirt")
        return 2, [((0, 0, 0, 16, 15, 16), [s, s, s, T.get(top), s, s], 0)], 0
    if n.endswith("_wood"):
        n = n.replace("_wood", "_log")
    b = ALIAS.get(n)
    side = next((c for c in (b, n + "_side", n, n + "_front") if c and T.has(c)), None)
    if side is None:
        side = T.base(n)
    if side is None:
        print("텍스처 없음:", n)
        side = "stone"
    end = next((c for c in (n + "_top", n + "_end", side.replace("_side", "_top"), side) if T.has(c)), side)
    s, e, a = T.get(side), T.get(end), p.get("axis", "y")
    tx = {"y": [s, s, e, e, s, s], "x": [e, e, s, s, s, s], "z": [s, s, s, s, e, e]}[a]
    rot = {"y": 0, "x": 0b110, "z": 0b001}[a]
    glow = 1 if n in ("ochre_froglight", "glowstone", "sea_lantern", "shroomlight", "magma_block") else 0
    solid = T.data[s][..., 3].min() > 0.99
    return (1 if solid else 2), [((0, 0, 0, 16, 16, 16), tx, rot)], glow


def pane_boxes(on, t):
    if not on:
        return [((7, 0, 7, 9, 16, 9), t, 0)]
    r = []
    ns, we = [d in on for d in ("north", "south")], [d in on for d in ("west", "east")]
    if any(ns):
        r.append(((7, 0, 0 if ns[0] else 7, 9, 16, 16 if ns[1] else 9), t, 0))
    if any(we):
        r.append(((0 if we[0] else 7, 0, 7, 16 if we[1] else 9, 16, 9), t, 0))
    return r


class Scene:
    def __init__(self, folder, t, keep=None):
        T = Tex(folder)
        self.tmp = tempfile.mkdtemp()
        self.exe = os.path.join(self.tmp, "trace")
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-o", self.exe, os.path.join(HERE, "trace.c"), "-lm", "-lpthread"], check=True)
        sx, sy, sz = t.size
        g = np.zeros((sy, sz, sx), dtype=np.uint16)
        pal, boxes, idx = [(0, 0, 0, 0)], [], {}
        for (x, y, z), st in t.b.items():
            if keep and not keep(x, y, z):
                continue
            k = (st[0], tuple(sorted(st[1].items())))
            if k not in idx:
                kind, bs, glow = model(T, st)
                pal.append((len(boxes), len(bs), kind, glow))
                boxes += bs
                idx[k] = len(pal) - 1 if kind else 0
            g[y, z, x] = idx[k]
        self.path = os.path.join(self.tmp, "scene.bin")
        with open(self.path, "wb") as f:
            f.write(struct.pack("6i", sx, sy, sz, len(pal), len(boxes), len(T.data)))
            g.tofile(f)
            for q in pal:
                f.write(struct.pack("4i", *q))
            for b, tx, rot in boxes:
                f.write(struct.pack("6f6ii", *[v / 16 for v in b], *tx, rot))
            np.stack(T.data).astype(np.float32).tofile(f)

    def shot(self, out, pos, target, fov=45, size=(1600, 1000), spp=10, sun=(0.6, 0.72, 0.5)):
        raw = os.path.join(self.tmp, "o.raw")
        subprocess.run([self.exe, self.path, raw, *map(str, size), str(spp), *map(str, pos), *map(str, target), str(fov), *map(str, sun)], check=True)
        im = np.fromfile(raw, dtype=np.float32).reshape(size[1], size[0], 3)
        im = im * (1 + im / 6.5) / (1 + im * 0.42)
        im = np.clip(im, 0, 1) ** (1 / 2.2)
        Image.fromarray((im * 255).astype(np.uint8)).save(out, **({"quality": 90} if out.endswith(".jpg") else {}))


VIEWS = {   # 이름: (카메라 위치, 바라보는 곳, 화각)
    "preview": ((262, 92, 292), (100, 20, 128), 46),
    "preview_town": ((150, 75, 260), (97, 15, 120), 55),
    "preview_street": ((97, 14, 215), (97, 22, 100), 62),
    "preview_plaza": ((99, 8, 178), (95, 15, 140), 78),
    "preview_keep": ((97, 16, 100), (97, 30, 60), 75),
    "preview_gate": ((60, 18, 262), (105, 18, 215), 58),
    "preview_hall": ((97, 22, 66), (97, 18, 40), 80),
}


def main():
    import make_castle as M
    folder, names = sys.argv[1], sys.argv[2:] or list(VIEWS)
    s = Scene(folder, M.castle())
    for n in names:
        p, q, f = VIEWS[n]
        s.shot(os.path.join(HERE, "..", n + ".jpg"), p, q, f, spp=24)


if __name__ == "__main__":
    main()
