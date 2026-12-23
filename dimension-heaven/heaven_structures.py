"""천국 섬에 저절로 생기는 구조물 (천상 신전, 하늘 마을) - make_heaven.py 가 불러 데이터팩에 넣는다.

  python3 dimension-heaven/heaven_structures.py preview   구조물 미리보기 그림만 다시 만들기

구조물은 천국 블록(custom-items/heaven-blocks, 소리 블록 banjo 상태)과 바닐라 블록으로 짓는다.
구조물 파일(.nbt)은 여기서 직접 만든다 (구조물 블록으로 저장한 것과 같은 형식).

데이터팩에 들어가는 것 (네임스페이스 heaven)
  structure/temple.nbt, structure/village.nbt         구조물 모양
  worldgen/structure/<이름>.json                       직소 구조물 (조각 1개), 섬 윗면에 놓이고 아래를 땅으로 받친다
  worldgen/template_pool/<이름>/start.json
  worldgen/structure_set/<이름>.json                   얼마나 드물게 생기나
  loot_table/chests/<이름>.json                        상자 보물
"""

import gzip
import io
import json
import math
import os
import struct
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "custom-items", "tools"))
import heaven_blocks as HB  # noqa: E402

NS = "heaven"
DATA_VERSION = 4189            # 1.21.4 형식으로 저장 -> 서버가 읽을 때 지금 버전으로 올려 읽는다


# ---------------------------------------------------------------- NBT 쓰기
class Int(int):
    pass


class Byte(int):
    pass


class Long(int):
    pass


class Double(float):
    pass


class Float(float):
    pass


class NList(list):
    def __init__(self, tag, items):
        super().__init__(items)
        self.tag = tag


def _tag(v):
    if isinstance(v, Byte):
        return 1
    if isinstance(v, Long):
        return 4
    if isinstance(v, Double):
        return 6
    if isinstance(v, Float):
        return 5
    if isinstance(v, Int) or isinstance(v, int):
        return 3
    if isinstance(v, str):
        return 8
    if isinstance(v, NList):
        return 9
    if isinstance(v, dict):
        return 10
    raise TypeError(type(v))


def _payload(out, v):
    t = _tag(v)
    if t == 1:
        out.write(struct.pack(">b", v))
    elif t == 3:
        out.write(struct.pack(">i", v))
    elif t == 4:
        out.write(struct.pack(">q", v))
    elif t == 5:
        out.write(struct.pack(">f", v))
    elif t == 6:
        out.write(struct.pack(">d", v))
    elif t == 8:
        b = v.encode("utf-8")
        out.write(struct.pack(">H", len(b)) + b)
    elif t == 9:
        out.write(struct.pack(">bi", v.tag if v else 0, len(v)))
        for x in v:
            _payload(out, x)
    elif t == 10:
        for k, x in v.items():
            out.write(struct.pack(">b", _tag(x)))
            kb = k.encode("utf-8")
            out.write(struct.pack(">H", len(kb)) + kb)
            _payload(out, x)
        out.write(b"\x00")


def nbt_bytes(root):
    raw = io.BytesIO()
    raw.write(b"\x0a\x00\x00")
    _payload(raw, root)
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as g:
        g.write(raw.getvalue())
    return buf.getvalue()


# ---------------------------------------------------------------- 블록
def hb(bid):
    i = [b[0] for b in HB.BLOCKS].index(bid)
    return ("minecraft:note_block", {"instrument": HB.INSTRUMENT, "note": str(HB.note_of(i)), "powered": "false"})


def mc(name, **props):
    return ("minecraft:" + name, {k: str(v).lower() for k, v in props.items()})


AIR = mc("air")
PANE_X = mc("white_stained_glass_pane", east=True, west=True, north=False, south=False, waterlogged=False)
PANE_Z = mc("white_stained_glass_pane", east=False, west=False, north=True, south=True, waterlogged=False)
LANTERN_HANG = mc("lantern", hanging=True, waterlogged=False)
LANTERN = mc("lantern", hanging=False, waterlogged=False)


class Build:
    def __init__(self, sx, sy, sz):
        self.size = (sx, sy, sz)
        self.b = {}
        self.nbt = {}
        self.ents = []
        self.keep = None              # 함수(x, y, z): 참이면 비어 있는 칸을 공기로 채우지 않고 원래 땅을 그대로 둔다

    def set(self, x, y, z, st, nbt=None):
        if 0 <= x < self.size[0] and 0 <= y < self.size[1] and 0 <= z < self.size[2]:
            self.b[(x, y, z)] = st
            if nbt is not None:
                self.nbt[(x, y, z)] = nbt
            else:
                self.nbt.pop((x, y, z), None)

    def fill(self, x0, y0, z0, x1, y1, z1, st):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, st)

    def ring(self, x0, y, z0, x1, z1, st):
        for x in range(x0, x1 + 1):
            self.set(x, y, z0, st)
            self.set(x, y, z1, st)
        for z in range(z0, z1 + 1):
            self.set(x0, y, z, st)
            self.set(x1, y, z, st)

    def chest(self, x, y, z, facing, loot):
        self.set(x, y, z, mc("chest", facing=facing, type="single", waterlogged=False),
                 {"id": "minecraft:chest", "LootTable": f"{NS}:chests/{loot}"})

    def villager(self, x, y, z):
        self.ents.append({"pos": NList(6, [Double(x + 0.5), Double(y), Double(z + 0.5)]),
                          "blockPos": NList(3, [Int(x), Int(y), Int(z)]),
                          "nbt": {"id": "minecraft:villager", "PersistenceRequired": Byte(1)}})

    def statue(self, x, y, z, model, yaw, scale, brightness=None):
        """석상 (아이템 디스플레이에 3D 모델을 입힌 것). x, z 는 받침 가운데 칸, y 는 발이 닿는 높이.
        모델(statues.py)은 발이 모델 좌표 y=-16 에 있으므로 디스플레이 중심을 1.5 x 배율만큼 올린다.
        yaw: 바라보는 방향 (180 = 북쪽, 0 = 남쪽). 구조물이 돌아가 놓이면 함께 돈다."""
        f = lambda v: Float(v)
        nbt = {"id": "minecraft:item_display",
               "item": {"id": "minecraft:paper", "count": Int(1), "components": {"minecraft:item_model": model}},
               "item_display": "none",
               "Rotation": NList(5, [f(yaw), f(0)]),
               "view_range": f(2.0),
               "transformation": {"left_rotation": NList(5, [f(0), f(0), f(0), f(1)]),
                                  "right_rotation": NList(5, [f(0), f(0), f(0), f(1)]),
                                  "translation": NList(5, [f(0), f(0), f(0)]),
                                  "scale": NList(5, [f(scale), f(scale), f(scale)])}}
        if brightness:
            nbt["brightness"] = {"sky": Int(brightness[0]), "block": Int(brightness[1])}
        cy = y + 1.5 * scale
        self.ents.append({"pos": NList(6, [Double(x + 0.5), Double(cy), Double(z + 0.5)]),
                          "blockPos": NList(3, [Int(x), Int(int(cy)), Int(z)]), "nbt": nbt})

    def to_nbt(self):
        """비어 있는 칸은 모두 공기로 채운다 (구조물 자리의 섬 흙을 걷어 낸다)."""
        sx, sy, sz = self.size
        for x in range(sx):
            for y in range(sy):
                for z in range(sz):
                    if (x, y, z) not in self.b and not (self.keep and self.keep(x, y, z)):
                        self.b[(x, y, z)] = AIR
        palette, index = [], {}
        blocks = []
        for pos in sorted(self.b, key=lambda p: (p[1], p[2], p[0])):
            st = self.b[pos]
            key = (st[0], tuple(sorted(st[1].items())))
            if key not in index:
                index[key] = len(palette)
                ent = {"Name": st[0]}
                if st[1]:
                    ent["Properties"] = dict(sorted(st[1].items()))
                palette.append(ent)
            blk = {"pos": NList(3, [Int(v) for v in pos]), "state": Int(index[key])}
            if pos in self.nbt:
                blk["nbt"] = self.nbt[pos]
            blocks.append(blk)
        return {"DataVersion": Int(DATA_VERSION), "size": NList(3, [Int(v) for v in self.size]),
                "palette": NList(10, palette), "blocks": NList(10, blocks), "entities": NList(10, self.ents)}


ANGEL_SCALE = 1.55                   # 석상 키 48칸 x 1.55 = 4.65블록 (받침 위 y 3 ~ 7.65, 천장 y 8)


# ---------------------------------------------------------------- 천상 신전 (17 x 14 x 17)
def temple():
    t = Build(17, 14, 17)
    # 기단: 아래 넓은 마름돌 단 + 한 칸 높은 바닥 (금테 둘레, 대리석 타일, 가운데 하늘 타일)
    t.fill(0, 0, 0, 16, 0, 16, hb("marble_bricks"))
    t.fill(1, 1, 1, 15, 1, 15, hb("marble_tiles"))
    t.ring(1, 1, 1, 15, 15, hb("gilded_marble"))
    t.fill(5, 1, 5, 11, 1, 11, hb("sky_tiles"))
    for x in (7, 8, 9):                                        # 앞(북쪽) 계단
        t.set(x, 1, 0, mc("quartz_stairs", facing="south", half="bottom", shape="straight", waterlogged=False))
    # 기둥 (2~7층): 둘레에 3칸 간격
    cols = [(x, z) for x in (2, 5, 8, 11, 14) for z in (2, 14)] + [(x, z) for x in (2, 14) for z in (5, 8, 11)]
    for x, z in cols:
        t.fill(x, 2, z, x, 7, z, hb("marble_pillar"))
    # 지붕: 금테 띠 -> 마름돌 천장 -> 구름 벽돌 계단식 -> 깎은 대리석 -> 꼭대기 별빛
    t.fill(1, 8, 1, 15, 8, 15, hb("marble_bricks"))
    t.ring(1, 8, 1, 15, 15, hb("gilded_marble"))
    t.fill(2, 9, 2, 14, 9, 14, hb("cloud"))
    t.ring(2, 9, 2, 14, 14, hb("cloud_bricks"))
    t.fill(4, 10, 4, 12, 10, 12, hb("cloud_bricks"))
    t.fill(6, 11, 6, 10, 11, 10, hb("marble_chiseled"))
    t.fill(7, 12, 7, 9, 12, 9, hb("gilded_marble"))
    t.set(8, 13, 8, hb("starlight"))
    # 제단: 별빛 블록 위 깎은 대리석, 뒤에 보물 상자, 네 귀퉁이 등불
    t.set(8, 2, 8, hb("starlight"))
    t.set(8, 3, 8, hb("marble_chiseled"))
    for x, z in ((7, 8), (9, 8), (8, 7)):
        t.set(x, 2, z, mc("quartz_stairs", facing={(7, 8): "east", (9, 8): "west", (8, 7): "south"}[(x, z)],
                          half="bottom", shape="straight", waterlogged=False))
    t.chest(8, 2, 10, "north", "temple")
    for x, z in ((5, 5), (11, 5)):
        t.set(x, 7, z, LANTERN_HANG)
    for x, z in ((4, 4), (12, 4)):                            # 바닥 등불 받침 (앞쪽)
        t.set(x, 2, z, hb("gilded_marble"))
        t.set(x, 3, z, LANTERN)
    # 제단 뒤 양옆: 수호천사 석상 둘 (3 x 3 받침 위, 정문 쪽을 본다). 석상 모델은 mythicmobs-tools/statues.py
    for cx in (5, 11):
        t.fill(cx - 1, 2, 10, cx + 1, 2, 12, hb("marble_bricks"))
        t.set(cx, 2, 11, hb("gilded_marble"))
        for y in range(3, 7):
            t.set(cx, y, 11, mc("barrier"))                     # 몸통 자리에 보이지 않는 벽 (부딪히게)
        t.statue(cx, 3, 11, "heaven:angel_statue", 180, ANGEL_SCALE)
    return t


# ---------------------------------------------------------------- 하늘 마을 (31 x 11 x 31)
def house(t, x0, z0, door):
    """7x7 집. door: 문이 있는 쪽 (north / south / east / west). 바닥 대리석 타일, 벽 하늘 돌 벽돌,
    모서리 기둥, 창문, 금테 띠, 계단식 구름 지붕, 침대·작업대·상자·등불."""
    x1, z1 = x0 + 6, z0 + 6
    t.fill(x0, 0, z0, x1, 0, z1, hb("marble_tiles"))
    t.fill(x0, 1, z0, x1, 4, z1, hb("sky_bricks"))
    t.fill(x0 + 1, 1, z0 + 1, x1 - 1, 5, z1 - 1, AIR)
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        t.fill(x, 1, z, x, 4, z, hb("marble_pillar"))
    t.ring(x0, 5, z0, x1, z1, hb("gilded_marble"))
    t.fill(x0, 6, z0, x1, 6, z1, hb("cloud_bricks"))
    t.fill(x0 + 1, 7, z0 + 1, x1 - 1, 7, z1 - 1, hb("cloud"))
    t.fill(x0 + 2, 8, z0 + 2, x1 - 2, 8, z1 - 2, hb("cloud_bricks"))
    t.set(x0 + 3, 9, z0 + 3, hb("starlight"))
    cx, cz = x0 + 3, z0 + 3
    # 창문 (문 없는 세 벽 가운데, 2~3층)
    walls = {"north": (cx, z0, PANE_X), "south": (cx, z1, PANE_X), "west": (x0, cz, PANE_Z), "east": (x1, cz, PANE_Z)}
    for side, (wx, wz, pane) in walls.items():
        if side == door:
            continue
        for y in (2, 3):
            for d in (-1, 0, 1):
                if pane is PANE_X:
                    t.set(wx + d, y, wz, pane)
                else:
                    t.set(wx, y, wz + d, pane)
    # 문 (벚나무 문) + 문틀 금테
    dx, dz, _ = walls[door]
    t.set(dx, 1, dz, mc("cherry_door", facing=door, half="lower", hinge="left", open=False, powered=False))
    t.set(dx, 2, dz, mc("cherry_door", facing=door, half="upper", hinge="left", open=False, powered=False))
    t.set(dx, 3, dz, hb("gilded_marble"))
    # 안: 문 맞은편 벽 쪽에 침대, 옆에 작업대와 상자, 천장 등불
    opp = {"north": "south", "south": "north", "east": "west", "west": "east"}[door]
    if opp in ("north", "south"):
        bz = z0 + 1 if opp == "north" else z1 - 1
        head = opp
        foot_z = bz + (1 if opp == "north" else -1)
        t.set(x0 + 1, 1, bz, mc("white_bed", facing=head, part="head", occupied=False))
        t.set(x0 + 1, 1, foot_z, mc("white_bed", facing=head, part="foot", occupied=False))
        t.set(x1 - 1, 1, bz, mc("crafting_table"))
        t.chest(x1 - 2, 1, bz, door, "village")
    else:
        bx = x0 + 1 if opp == "west" else x1 - 1
        head = opp
        foot_x = bx + (1 if opp == "west" else -1)
        t.set(bx, 1, z0 + 1, mc("white_bed", facing=head, part="head", occupied=False))
        t.set(foot_x, 1, z0 + 1, mc("white_bed", facing=head, part="foot", occupied=False))
        t.set(bx, 1, z1 - 1, mc("crafting_table"))
        t.chest(bx, 1, z1 - 2, door, "village")
    t.set(cx, 5, cz, LANTERN_HANG)
    t.villager(cx, 1, cz)


def village():
    t = Build(31, 11, 31)
    t.fill(0, 0, 0, 30, 0, 30, mc("grass_block", snowy=False))
    # 광장 길: 가운데 십자 (3칸 너비) + 둘레 고리
    t.fill(14, 0, 0, 16, 0, 30, hb("marble_tiles"))
    t.fill(0, 0, 14, 30, 0, 16, hb("marble_tiles"))
    t.ring(11, 0, 11, 19, 19, hb("marble_tiles"))
    t.fill(12, 0, 12, 18, 0, 18, hb("sky_tiles"))
    # 분수: 금테 둘레 안에 물, 가운데 기둥과 별빛 꼭대기
    t.ring(13, 1, 13, 17, 17, hb("gilded_marble"))
    t.fill(14, 1, 14, 16, 1, 16, mc("water", level=0))
    t.fill(15, 1, 15, 15, 3, 15, hb("marble_pillar"))
    t.set(15, 4, 15, hb("starlight"))
    # 집 넷 (문이 광장을 본다)
    house(t, 3, 3, "south")
    house(t, 21, 3, "south")
    house(t, 3, 21, "north")
    house(t, 21, 21, "north")
    # 가로등: 광장 네 귀퉁이
    for x, z in ((11, 11), (19, 11), (11, 19), (19, 19)):
        t.fill(x, 1, z, x, 2, z, hb("marble_pillar"))
        t.set(x, 3, z, LANTERN)
    # 길가 화단 (꽃)
    for x, z, f in ((13, 3, "allium"), (17, 3, "cornflower"), (13, 27, "oxeye_daisy"), (17, 27, "allium"),
                    (3, 13, "cornflower"), (3, 17, "oxeye_daisy"), (27, 13, "allium"), (27, 17, "cornflower")):
        t.set(x, 1, z, mc(f))
    return t


# 섬이 없는 허공 자리면 땅 높이가 세계 바닥으로 잡힌다. 바닥에서 이만큼 안쪽이 아니면 짓지 않게 한다
PADDING = {"bottom": 10, "top": 4}

STRUCTURES = {
    # 이름: (만드는 함수, 사이 간격(청크), 최소 간격(청크), salt, 땅 받침)
    "temple": (temple, 30, 12, 731805117, "beard_thin"),     # 별의 천문대와 자리를 나눠 쓴다
    "village": (village, 30, 12, 284190563, "beard_thin"),
}


# ---------------------------------------------------------------- 상자 보물
def hb_entry(bid, w, lo, hi):
    b = next(b for b in HB.BLOCKS if b[0] == bid)
    return {"type": "minecraft:item", "name": "minecraft:note_block", "weight": w, "modifier": [
        {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}},
        {"type": "minecraft:set_components", "components": {"minecraft:item_model": f"{HB.NS}:{bid}"}},
        {"type": "minecraft:set_name", "target": "custom_name",
         "name": {"text": b[1], "color": "white", "italic": False}},
        {"type": "minecraft:set_lore", "mode": "replace_all", "lore": [
            {"text": "천국 블록 · 건축", "color": "aqua", "italic": False},
            {"text": b[5], "color": "gray", "italic": False}]},
    ]}


def item(name, w, lo=1, hi=1, extra=None):
    e = {"type": "minecraft:item", "name": "minecraft:" + name, "weight": w}
    fns = []
    if hi > 1:
        fns.append({"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}})
    if extra:
        fns += extra
    if fns:
        e["modifier"] = fns
    return e


def pool(lo, hi, entries):
    return {"rolls": {"type": "minecraft:uniform", "min": lo, "max": hi}, "entries": entries}


LOOT = {
    "temple": {"type": "minecraft:chest", "pools": [
        pool(3, 6, [item("gold_ingot", 10, 2, 6), item("diamond", 5, 1, 3), item("golden_apple", 6),
                    item("experience_bottle", 6, 3, 8), item("emerald", 6, 2, 6), item("amethyst_shard", 6, 3, 8),
                    item("book", 4, extra=[{"type": "minecraft:enchant_randomly"}]),
                    item("enchanted_golden_apple", 1), item("totem_of_undying", 1)]),
        pool(1, 2, [hb_entry("marble_chiseled", 3, 4, 8), hb_entry("gilded_marble", 3, 8, 16),
                    hb_entry("starlight", 2, 4, 8), hb_entry("marble_pillar", 3, 4, 8)]),
    ]},
    "village": {"type": "minecraft:chest", "pools": [
        pool(2, 5, [item("bread", 10, 1, 4), item("apple", 8, 1, 3), item("cherry_sapling", 5, 1, 2),
                    item("emerald", 5, 1, 3), item("iron_ingot", 5, 1, 3), item("wheat_seeds", 5, 2, 6),
                    item("feather", 5, 1, 4), item("white_wool", 4, 1, 4)]),
        pool(1, 2, [hb_entry("cloud", 3, 8, 16), hb_entry("sky_stone", 3, 8, 16), hb_entry("marble", 3, 8, 16),
                    hb_entry("cloud_bricks", 2, 4, 8)]),
    ]},
}


# ---------------------------------------------------------------- 데이터팩 파일
def files():
    """{데이터팩 안 경로: dict(JSON) 또는 bytes(NBT)}"""
    out = {}
    for name, (fn, spacing, sep, salt, adapt) in STRUCTURES.items():
        out[f"data/{NS}/structure/{name}.nbt"] = nbt_bytes(fn().to_nbt())
        out[f"data/{NS}/worldgen/template_pool/{name}/start.json"] = {
            "fallback": "minecraft:empty",
            "elements": [{"weight": 1, "element": {"element_type": "minecraft:single_pool_element",
                                                   "location": f"{NS}:{name}", "projection": "rigid",
                                                   "processors": "minecraft:empty"}}]}
        out[f"data/{NS}/worldgen/structure/{name}.json"] = {
            "type": "minecraft:jigsaw",
            "biomes": f"{NS}:meadow",
            "step": "surface_structures",
            "spawn_overrides": {},
            "terrain_adaptation": adapt,
            "start_pool": f"{NS}:{name}/start",
            "size": 1,
            "start_height": {"absolute": 0},
            "project_start_to_heightmap": "WORLD_SURFACE_WG",
            "max_distance_from_center": 80,
            "dimension_padding": PADDING,
            "use_expansion_hack": False,
        }
        placement = {"type": "minecraft:random_spread", "spacing": spacing, "separation": sep, "salt": salt}
        if name == "village":
            placement["exclusion_zone"] = {"other_set": f"{NS}:temple", "chunk_count": 6}
        out[f"data/{NS}/worldgen/structure_set/{name}.json"] = {
            "structures": [{"structure": f"{NS}:{name}", "weight": 1}]
            + ([{"structure": f"{NS}:observatory", "weight": 1}] if name == "temple" else []), "placement": placement}
        out[f"data/{NS}/loot_table/chests/{name}.json"] = LOOT[name]
    return out


# ---------------------------------------------------------------- 미리보기 (비스듬히 본 그림)
VAN_COLOR = {
    "grass_block": ((118, 190, 82), (134, 112, 78)), "water": ((90, 170, 240), (70, 150, 220)),
    "quartz_stairs": ((236, 232, 226), (220, 214, 206)), "lantern": ((255, 210, 120), (90, 80, 70)),
    "white_stained_glass_pane": ((236, 244, 250), (220, 230, 240)), "cherry_door": ((226, 160, 168), (196, 130, 140)),
    "chest": ((176, 124, 60), (150, 100, 46)), "white_bed": ((236, 236, 236), (196, 60, 60)),
    "crafting_table": ((170, 120, 70), (140, 96, 54)), "allium": ((190, 120, 230), (90, 160, 70)),
    "cornflower": ((90, 120, 230), (90, 160, 70)), "oxeye_daisy": ((250, 250, 240), (90, 160, 70)),
}


SMALL = ("lantern", "allium", "cornflower", "oxeye_daisy", "pane", "fence", "candle", "bell", "lily_pad",
         "trapdoor")


def preview(builders, path):
    from PIL import Image
    a = 7
    sprites = {}

    def sprite(st):
        key = (st[0], tuple(sorted(st[1].items())))
        if key in sprites:
            return sprites[key]
        name = st[0].split(":")[1]
        if name == "note_block":
            n = int(st[1]["note"])
            b = HB.BLOCKS[n - 1]
            tx = HB.textures(b)
            side = tx[b[0]].image()
            top = tx.get(b[0] + "_top", tx[b[0]]).image()
        else:
            top_c, side_c = VAN_COLOR.get(name, ((200, 200, 200), (170, 170, 170)))
            top = Image.new("RGB", (16, 16), top_c)
            side = Image.new("RGB", (16, 16), side_c)
        img = HB.iso_cube(side, top, a)
        if any(k in name for k in SMALL):
            img = img.resize((img.width // 2, img.height // 2))
        sprites[key] = img
        return img

    tiles = []
    for t in builders:
        sx, sy, sz = t.size
        W = (sx + sz) * a + 4
        H = (sx + sz) * a // 2 + sy * a + 4 * a
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        solid = {p for p, st in t.b.items() if st[0] not in ("minecraft:air", "minecraft:barrier")}
        order = sorted(solid, key=lambda p: (p[0] + p[2] + p[1], p[1]))
        for (x, y, z) in order:
            if (x + 1, y, z) in solid and (x, y + 1, z) in solid and (x, y, z + 1) in solid:
                continue
            spr = sprite(t.b[(x, y, z)])
            px = (x - z) * a + sz * a + 2 - spr.width // 2
            py = (x + z) * a // 2 - y * a + sy * a + 2 * a - spr.height // 2
            img.alpha_composite(spr, (px, py))
        tiles.append(img)
    W = sum(i.width for i in tiles) + 20 * (len(tiles) + 1)
    H = max(i.height for i in tiles) + 40
    out = Image.new("RGBA", (W, H), (150, 196, 236, 255))
    x = 20
    for i in tiles:
        out.alpha_composite(i, (x, 20))
        x += i.width + 20
    out.save(path)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "preview":
    preview([temple(), village()], os.path.join(HERE, "structures_preview.png"))
