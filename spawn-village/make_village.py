"""스폰 마을 만들기: python3 spawn-village/make_village.py

결과
  spawn-village/spawn_village.schem   월드에딧 설계도 (Sponge 3 형식)  ->  plugins/WorldEdit/schematics/
  spawn-village/preview.png           비스듬히 본 그림
  spawn-village/map.png               위에서 본 지도 (건물 이름)

63 x 28 x 63. 가운데 분수 광장에서 네 방향으로 길이 나가고, 길 끝마다 마을 문(아치)이 있다.
광장과 길 사이 네 구역에 상점 두 채씩 (무기점, 방어구점, 대장간, 마법 상점, 식당, 잡화점, 여관, 꽃집),
구역 구석마다 작은 집, 광장 가장자리에 노점과 벚나무. 마을 둘레는 낮은 생울타리.
땅 아래 3칸(흙, 돌)과 땅 위 24칸(공기)까지 함께 들어 있어서 붙여 넣으면 그 자리의 언덕과 나무를 걷어 낸다.

붙여 넣기: 광장 한가운데가 될 자리의 땅 위에 서서  //schem load spawn_village  ->  //paste
(서 있던 발 위치 = 분수 한가운데. 붙여 넣은 뒤 분수 기둥 안에 있게 되니 위로 올라오면 된다.)
바닐라 블록만 쓴다.
"""

import gzip
import io
import math
import os
import struct
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))

N = 63                 # 가로, 세로
C = 31                 # 가운데
G = 3                  # 땅 높이 (0~2 는 땅속)
H = 28
ROAD = 2               # 길 반폭 (C-2 ~ C+2)
PLAZA = 12.5


# ---------------------------------------------------------------- 블록 상태
def mc(name, **props):
    return ("minecraft:" + name, {k: (str(v).lower() if isinstance(v, bool) else str(v)) for k, v in props.items()})


def stair(block, facing, half="bottom", shape="straight"):
    return mc(block + "_stairs", facing=facing, half=half, shape=shape, waterlogged=False)


def slab(block, typ="bottom"):
    return mc(block + "_slab", type=typ, waterlogged=False)


def log(kind, axis="y"):
    return mc(kind, axis=axis)


def door(kind, facing, half, hinge="left"):
    return mc(kind + "_door", facing=facing, half=half, hinge=hinge, open=False, powered=False)


def fence(block):
    return mc(block + "_fence", east=False, west=False, north=False, south=False, waterlogged=False)


def pane(block="glass_pane"):
    return mc(block, east=False, west=False, north=False, south=False, waterlogged=False)


AIR = mc("air")
GRASS = mc("grass_block", snowy=False)
DIRT = mc("dirt")
STONE = mc("stone")
LANTERN = mc("lantern", hanging=False, waterlogged=False)
HANG = mc("lantern", hanging=True, waterlogged=False)
SOUL_HANG = mc("soul_lantern", hanging=True, waterlogged=False)
LEAF = mc("cherry_leaves", persistent=True, distance=1, waterlogged=False)
HEDGE = mc("azalea_leaves", persistent=True, distance=1, waterlogged=False)
HEDGE_F = mc("flowering_azalea_leaves", persistent=True, distance=1, waterlogged=False)
WATER = mc("water", level=0)

CW = {"north": "east", "east": "south", "south": "west", "west": "north"}


def rot_state(st, k):
    name, props = st
    p = dict(props)
    for _ in range(k % 4):
        if p.get("facing") in CW:
            p["facing"] = CW[p["facing"]]
        if p.get("axis") in ("x", "z"):
            p["axis"] = "z" if p["axis"] == "x" else "x"
        if "rotation" in p:
            p["rotation"] = str((int(p["rotation"]) + 4) % 16)
        if all(d in p for d in CW):
            p = dict(p, **{CW[d]: props_d for d, props_d in ((d, p[d]) for d in CW)})
    return (name, p)


# ---------------------------------------------------------------- 블록 모음
class Build:
    def __init__(self, sx, sy, sz):
        self.size = (sx, sy, sz)
        self.b = {}
        self.nbt = {}

    def inside(self, x, y, z):
        return 0 <= x < self.size[0] and 0 <= y < self.size[1] and 0 <= z < self.size[2]

    def set(self, x, y, z, st, nbt=None):
        if self.inside(x, y, z):
            self.b[(x, y, z)] = st
            if nbt is not None:
                self.nbt[(x, y, z)] = nbt
            else:
                self.nbt.pop((x, y, z), None)

    def get(self, x, y, z):
        return self.b.get((x, y, z))

    def fill(self, x0, y0, z0, x1, y1, z1, st):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, st)


def paste_rot(dst, src, k, ox, oy, oz):
    """src 를 시계 방향(위에서 볼 때, 북쪽이 위)으로 k*90도 돌려 dst 의 (ox, oy, oz) 에 붙인다."""
    sx, _, sz = src.size
    for (x, y, z), st in src.b.items():
        nx, nz, w, d = x, z, sx, sz
        for _ in range(k % 4):
            nx, nz, w, d = d - 1 - nz, nx, d, w
        dst.set(ox + nx, oy + y, oz + nz, rot_state(st, k), src.nbt.get((x, y, z)))


def sign_nbt(lines, color="white", glow=True, back=None):
    msgs = (list(lines) + ["", "", "", ""])[:4]
    b = (list(back) + ["", "", "", ""])[:4] if back else ["", "", "", ""]
    return {"front_text": {"messages": NL(msgs), "color": color, "has_glowing_text": Byte(1 if glow else 0)},
            "back_text": {"messages": NL(b), "color": color, "has_glowing_text": Byte(1 if (glow and back) else 0)},
            "is_waxed": Byte(1)}


# ---------------------------------------------------------------- 지붕, 나무, 연결
def gable_roof(t, x0, x1, z0, z1, y, block, fill):
    """맞배지붕 (용마루가 x 방향). z1 - z0 는 짝수. 안쪽(x0+1 ~ x1-1)은 fill 로 채운다 (박공벽, 천장)."""
    n = (z1 - z0) // 2
    mid = z0 + n
    for i in range(n):
        t.fill(x0, y + i, z0 + i, x1, y + i, z0 + i, stair(block, "south"))
        t.fill(x0, y + i, z1 - i, x1, y + i, z1 - i, stair(block, "north"))
        if i > 0:
            t.fill(x0 + 1, y, z0 + i, x1 - 1, y + i - 1, z0 + i, fill)
            t.fill(x0 + 1, y, z1 - i, x1 - 1, y + i - 1, z1 - i, fill)
    t.fill(x0 + 1, y, mid, x1 - 1, y + n - 1, mid, fill)
    t.fill(x0, y + n, mid, x1, y + n, mid, slab(block, "bottom"))
    t.fill(x0, y + n - 1, mid, x1, y + n - 1, mid, mc(block + "s"))
    return y + n


def cherry_tree(t, cx, cz, y, h=5, seed=0):
    logs = {}
    for yy in range(y, y + h):
        logs[(cx, yy, cz)] = log("cherry_log")
    blobs = [(cx, y + h + 2, cz, 3.2)]
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        logs[(cx + dx, y + h - 1, cz + dz)] = log("cherry_log", "x" if dx else "z")
        logs[(cx + 2 * dx, y + h, cz + 2 * dz)] = log("cherry_log")
        blobs.append((cx + 2.5 * dx, y + h + 1.4, cz + 2.5 * dz, 2.5))
    for p, st in logs.items():
        if p not in t.b or t.b[p] == AIR:
            t.set(*p, st)
    for bx, by, bz, r in blobs:
        for x in range(int(bx - r) - 1, int(bx + r) + 2):
            for z in range(int(bz - r) - 1, int(bz + r) + 2):
                for yy in range(int(by - r) - 1, int(by + r) + 2):
                    if ((x - bx) ** 2 + (z - bz) ** 2) / r ** 2 + ((yy - by) * 1.6) ** 2 / r ** 2 <= 1:
                        if (x, yy, z) not in t.b and (x, yy, z) not in logs:
                            t.set(x, yy, z, LEAF)
    # 나무 밑 꽃잎
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            if 1 < dx * dx + dz * dz <= 9 and (dx * 7 + dz * 3 + seed) % 3 == 0:
                p = (cx + dx, y, cz + dz)
                if p not in t.b and t.get(cx + dx, y - 1, cz + dz) == GRASS:
                    t.set(*p, mc("pink_petals", facing=["north", "east", "south", "west"][(dx + dz) % 4],
                                 flower_amount=1 + (dx * dz) % 4))


THIN = ("fence", "_wall", "pane", "iron_bars")


def connect(t):
    """울타리, 담, 유리판이 옆 블록과 이어지게 상태를 정한다 (설계도는 붙일 때 모양을 다시 계산하지 않는다)."""
    def solid(st):
        n = st[0].split(":")[1]
        return not any(k in n for k in ("air", "water", "lantern", "slab", "stairs", "fence", "_wall", "pane",
                                         "trapdoor", "door", "candle", "bell", "leaves", "chest", "petals", "sign",
                                         "flower", "potted", "banner", "carpet", "bars", "torch", "pressure", "campfire",
                                         "short_grass", "poppy", "dandelion", "tulip", "cornflower", "daisy", "allium",
                                         "azure", "bed", "cauldron", "anvil", "grindstone", "brewing", "cluster",
                                         "lectern", "enchanting", "hay", "bush", "rose", "fern", "dripleaf"))
    dirs = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
    for (x, y, z), st in list(t.b.items()):
        n = st[0]
        kind = "fence" if n.endswith("_fence") else "wall" if n.endswith("_wall") else \
            "pane" if (n.endswith("pane") or n.endswith("iron_bars")) else None
        if not kind:
            continue
        props = dict(st[1])
        for d, (dx, dz) in dirs.items():
            o = t.b.get((x + dx, y, z + dz))
            if o is None:
                on = False
            elif kind == "fence":
                on = o[0].endswith("_fence") or o[0].endswith("fence_gate") or solid(o)
            else:
                on = o[0].endswith("_wall") or o[0].endswith("pane") or o[0].endswith("iron_bars") or solid(o)
            props[d] = ("low" if on else "none") if kind == "wall" else ("true" if on else "false")
        if kind == "wall":
            props["up"] = "true"
        t.b[(x, y, z)] = (n, props)


# ---------------------------------------------------------------- 건물 (앞이 +z 남쪽)
# 몸체 x 1..w, z 1..d. 앞벽 z=d, 처마/차양 z=d+1, 앞 디딤 z=d+2. 둘레 한 칸은 지붕 처마 자리.
THEMES = {
    "weapon": dict(name="무기점", sub="검 · 활 · 창", wall=mc("white_terracotta"), frame="stripped_dark_oak_log",
                   base=mc("stone_bricks"), roof="deepslate_tile", floor=mc("spruce_planks"), awn=("red", "white"),
                   door="dark_oak", color="red"),
    "armor": dict(name="방어구점", sub="투구 · 갑옷 · 방패", wall=mc("smooth_stone"), frame="stripped_spruce_log",
                  base=mc("cobblestone"), roof="deepslate_tile", floor=mc("polished_andesite"), awn=("blue", "white"),
                  door="spruce", color="light_blue"),
    "smith": dict(name="대장간", sub="수리 · 제작", wall=mc("bricks"), frame="stripped_dark_oak_log",
                  base=mc("cobblestone"), roof="deepslate_brick", floor=mc("cobblestone"), awn=("black", "gray"),
                  door="dark_oak", color="orange", open=True),
    "magic": dict(name="마법 상점", sub="지팡이 · 물약 · 마법서", wall=mc("purpur_block"), frame="stripped_crimson_stem",
                  base=mc("polished_blackstone_bricks"), roof="polished_blackstone_brick", floor=mc("dark_oak_planks"),
                  awn=("purple", "magenta"), door="crimson", color="magenta"),
    "food": dict(name="식당", sub="수프 · 구이 · 디저트", wall=mc("white_terracotta"), frame="stripped_oak_log",
                 base=mc("stone_bricks"), roof="brick", floor=mc("oak_planks"), awn=("orange", "white"),
                 door="oak", color="orange"),
    "general": dict(name="잡화점", sub="생활 용품 · 재료", wall=mc("smooth_sandstone"), frame="stripped_spruce_log",
                    base=mc("stone_bricks"), roof="mud_brick", floor=mc("spruce_planks"), awn=("green", "white"),
                    door="spruce", color="lime"),
    "inn": dict(name="여관", sub="쉬어 가세요", wall=mc("white_terracotta"), frame="stripped_spruce_log",
                base=mc("stone_bricks"), roof="deepslate_tile", floor=mc("spruce_planks"), awn=("brown", "white"),
                door="spruce", color="yellow", stories=2),
    "flower": dict(name="꽃집", sub="꽃 · 묘목 · 씨앗", wall=mc("white_terracotta"), frame="stripped_cherry_log",
                   base=mc("stone_bricks"), roof="tuff_brick", floor=mc("cherry_planks"), awn=("pink", "white"),
                   door="cherry", color="pink"),
    "house": dict(name=None, wall=mc("white_terracotta"), frame="stripped_spruce_log", base=mc("cobblestone"),
                  roof="brick", floor=mc("spruce_planks"), awn=None, door="spruce"),
}


def shop(theme, w, d):
    T = THEMES[theme]
    stories = T.get("stories", 1)
    top = 5 * stories                                      # 맨 위 들보 높이
    t = Build(w + 2, top + 2 + (d + 2) // 2 + 4, d + 3)
    fr = T["frame"]
    x0, x1, z0, z1 = 1, w, 1, d
    dx = (x0 + x1) // 2                                    # 문 자리
    # 바닥
    t.fill(x0, 0, z0, x1, 0, z1, T["floor"])
    t.fill(x0 - 1, 0, z1 + 1, x1 + 1, 0, z1 + 2, mc("stone_bricks"))       # 앞 마당 디딤돌
    t.fill(x0 - 1, 0, z1 + 2, x1 + 1, 0, z1 + 2, mc("polished_andesite"))
    for s in range(stories):
        b = 5 * s
        # 벽
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                t.set(x, b + 1, z, T["base"] if s == 0 else T["wall"])
                t.fill(x, b + 2, z, x, b + 4, z, T["wall"])
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                t.set(x, b + 1, z, T["base"] if s == 0 else T["wall"])
                t.fill(x, b + 2, z, x, b + 4, z, T["wall"])
        # 기둥 (네 귀퉁이 + 4칸마다), 들보
        posts_x = sorted({x0, x1} | set(range(x0, x1 + 1, 4)) - ({dx} if s == 0 else set()))
        posts_z = sorted({z0, z1} | set(range(z0, z1 + 1, 4)))
        for x in posts_x:
            for z in (z0, z1):
                t.fill(x, b + 1, z, x, b + 4, z, log(fr))
        for z in posts_z:
            for x in (x0, x1):
                t.fill(x, b + 1, z, x, b + 4, z, log(fr))
        t.fill(x0, b + 5, z0, x1, b + 5, z0, log(fr, "x"))
        t.fill(x0, b + 5, z1, x1, b + 5, z1, log(fr, "x"))
        t.fill(x0, b + 5, z0, x0, b + 5, z1, log(fr, "z"))
        t.fill(x1, b + 5, z0, x1, b + 5, z1, log(fr, "z"))
        for x in (x0, x1):
            for z in (z0, z1):
                t.set(x, b + 5, z, log(fr))
        # 옆, 뒤 창문 (기둥 사이 가운데)
        for a, c in zip(posts_z, posts_z[1:]):
            if c - a >= 3:
                for x in (x0, x1):
                    t.fill(x, b + 2, a + 1, x, b + 3, c - 1, pane())
        for a, c in zip(posts_x, posts_x[1:]):
            if c - a >= 3:
                t.fill(a + 1, b + 2, z0, c - 1, b + 3, z0, pane())
                if s > 0:
                    t.fill(a + 1, b + 2, z1, c - 1, b + 3, z1, pane())
        # 안: 2층이면 위층 바닥
        if s > 0:
            t.fill(x0 + 1, b, z0 + 1, x1 - 1, b, z1 - 1, T["floor"])
        # 안 비우기, 천장 (매다는 등불이 붙을 자리)
        t.fill(x0 + 1, b + 1, z0 + 1, x1 - 1, b + 4, z1 - 1, AIR)
        t.fill(x0 + 1, b + 5, z0 + 1, x1 - 1, b + 5, z1 - 1, T["floor"])
    # 앞: 큰 진열창 + 문
    if T.get("open"):
        t.fill(x0 + 1, 1, z1, x1 - 1, 4, z1, AIR)          # 대장간: 앞이 트여 있다
        for x in range(x0 + 1, x1):
            t.set(x, 4, z1, stair(fr.replace("stripped_", "").replace("_log", "").replace("_stem", ""), "south", "top")
                  if "dark_oak" in fr else log(fr, "x"))
        t.set(dx, 4, z1, log(fr, "x"))
    else:
        for x in range(x0 + 1, x1):
            if t.get(x, 2, z1) and t.get(x, 2, z1)[0].endswith("_log"):
                continue
            if abs(x - dx) >= 2:
                t.fill(x, 2, z1, x, 3, z1, pane())
                t.set(x, 1, z1, T["base"])
        t.set(dx - 1, 1, z1, log(fr))
        t.set(dx + 1, 1, z1, log(fr))
        t.fill(dx - 1, 2, z1, dx - 1, 4, z1, log(fr))
        t.fill(dx + 1, 2, z1, dx + 1, 4, z1, log(fr))
        t.set(dx, 1, z1, door(T["door"], "north", "lower"))
        t.set(dx, 2, z1, door(T["door"], "north", "upper"))
        t.set(dx, 3, z1, log(fr, "x"))
        t.set(dx, 4, z1, log(fr, "x"))
        t.set(dx, 0, z1 + 1, stair("stone_brick", "north"))
    # 지붕
    roof_y = top + 1
    attic = T["wall"]
    ry = gable_roof(t, x0 - 1, x1 + 1, z0 - 1, z1 + 1, roof_y, T["roof"], attic)
    # 박공벽에 둥근 창
    for x in (x0, x1):
        if t.get(x, roof_y + 1, (z0 + z1) // 2) == attic:
            t.set(x, roof_y + 1, (z0 + z1) // 2, pane())
    # 차양 (줄무늬 양털)
    if T.get("awn"):
        a, b2 = T["awn"]
        for x in range(x0, x1 + 1):
            if x == dx:
                continue
            col = a if (x - x0) % 2 == 0 else b2
            t.set(x, 4, z1 + 1, mc(col + "_wool"))
            t.set(x, 5, z1 + 1, mc(col + "_carpet"))
        # 간판
        t.set(dx, 3, z1 + 1, mc("spruce_wall_sign", facing="south", waterlogged=False),
              sign_nbt(["", T["name"], T["sub"], ""], T.get("color", "white")))
        t.set(dx, 4, z1 + 1, slab("spruce", "top"))
        # 앞 등불
        for x in (x0 - 1, x1 + 1):
            t.set(x, 1, z1 + 1, fence("spruce"))
            t.set(x, 2, z1 + 1, fence("spruce"))
            t.set(x, 3, z1 + 1, LANTERN)
    else:
        t.set(dx - 1, 1, z1 + 1, mc("potted_poppy"))
        t.set(dx + 1, 1, z1 + 1, mc("potted_cornflower"))
    interior(t, theme, x0, x1, z0, z1)
    return t


def bed(t, x, y, z, facing, color="red"):
    """머리가 facing 쪽. (x, z) 는 발."""
    dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[facing]
    t.set(x, y, z, mc(color + "_bed", facing=facing, part="foot", occupied=False))
    t.set(x + dx, y, z + dz, mc(color + "_bed", facing=facing, part="head", occupied=False))


def table(t, x, y, z, chairs="ns"):
    t.set(x, y, z, fence("spruce"))
    t.set(x, y + 1, z, mc("spruce_pressure_plate", powered=False))
    if "n" in chairs:
        t.set(x, y, z - 1, stair("spruce", "north"))
    if "s" in chairs:
        t.set(x, y, z + 1, stair("spruce", "south"))
    if "w" in chairs:
        t.set(x - 1, y, z, stair("spruce", "west"))
    if "e" in chairs:
        t.set(x + 1, y, z, stair("spruce", "east"))


def counter(t, xa, xb, z, block=None, gap=None):
    block = block or log("stripped_spruce_log", "x")
    for x in range(xa, xb + 1):
        if x != gap:
            t.set(x, 1, z, block)


def interior(t, theme, x0, x1, z0, z1):
    ix0, ix1, iz0, iz1 = x0 + 1, x1 - 1, z0 + 1, z1 - 1
    cx = (x0 + x1) // 2
    # 천장 등불
    for x in range(ix0 + 1, ix1, 4):
        for z in range(iz0 + 1, iz1, 4):
            t.set(x, 4, z, SOUL_HANG if theme == "magic" else HANG)
    if theme in ("weapon", "armor", "general", "magic", "flower", "food"):
        cz = iz0 + 3                                       # 계산대 줄
        counter(t, ix0, ix1, cz, gap=ix1)
    if theme == "weapon":
        t.set(ix0, 1, iz0, mc("grindstone", face="floor", facing="south"))
        t.set(ix0 + 1, 1, iz0, mc("anvil", facing="east"))
        t.set(ix0 + 2, 1, iz0, mc("smithing_table"))
        t.set(ix1, 1, iz0, mc("barrel", facing="up", open=False))
        t.set(ix1 - 1, 1, iz0, mc("chest", facing="south", type="single", waterlogged=False))
        for x in range(ix0, ix1 + 1, 2):
            t.set(x, 3, iz0, mc("red_wall_banner", facing="south"))
        for z in range(cz + 2, iz1 + 1, 2):                # 손님 쪽: 무기 걸이 (울타리 + 다락문)
            for x, f in ((ix0, "east"), (ix1, "west")):
                t.set(x, 1, z, mc("spruce_trapdoor", facing=f, half="bottom", open=True, powered=False, waterlogged=False))
                t.set(x, 2, z, mc("spruce_trapdoor", facing=f, half="bottom", open=True, powered=False, waterlogged=False))
        t.set(cx - 2, 2, cz, mc("lantern", hanging=False, waterlogged=False))
    elif theme == "armor":
        for x in range(ix0, ix1 + 1, 2):
            t.set(x, 1, iz0, mc("iron_block"))
            t.set(x, 2, iz0, mc("heavy_weighted_pressure_plate", power=0))
            t.set(x, 3, iz0, mc("blue_wall_banner", facing="south"))
        t.set(ix0 + 1, 1, iz0, mc("smithing_table"))
        t.set(ix1 - 1, 1, iz0, mc("chest", facing="south", type="single", waterlogged=False))
        for z in range(cz + 2, iz1 + 1, 2):
            for x in (ix0, ix1):
                t.set(x, 1, z, mc("polished_andesite"))
                t.set(x, 2, z, mc("iron_bars", east=False, west=False, north=False, south=False, waterlogged=False))
    elif theme == "smith":
        t.fill(ix0, 1, iz0, ix0 + 1, 1, iz0, mc("blast_furnace", facing="south", lit=True))
        t.set(ix0 + 2, 1, iz0, mc("furnace", facing="south", lit=True))
        t.set(ix0 + 3, 1, iz0, mc("lava_cauldron"))
        t.set(ix0 + 4, 1, iz0, mc("water_cauldron", level=3))
        t.set(cx, 1, iz0 + 3, mc("anvil", facing="east"))
        t.set(cx + 2, 1, iz0 + 3, mc("anvil", facing="east"))
        t.set(ix1, 1, iz0, mc("grindstone", face="floor", facing="south"))
        t.set(ix1, 1, iz0 + 1, mc("smithing_table"))
        t.set(ix1, 1, iz0 + 2, mc("barrel", facing="up", open=False))
        t.set(ix1, 2, iz0 + 2, mc("barrel", facing="up", open=False))
        # 굴뚝 (뒤 귀퉁이 바깥에서 지붕 위까지)
        hx, hz = x1 - 1, z0
        for y in range(1, 15):
            t.set(hx, y, hz, mc("bricks"))
            t.set(hx, y, hz - 1, mc("bricks")) if y > 5 else None
        t.set(hx, 15, hz, mc("campfire", facing="south", lit=True, signal_fire=False, waterlogged=False))
    elif theme == "magic":
        for y in (1, 2, 3):
            for x in range(ix0, ix1 + 1):
                t.set(x, y, iz0, mc("bookshelf"))
            for z in range(iz0, iz0 + 3):
                t.set(ix0, y, z, mc("bookshelf"))
                t.set(ix1, y, z, mc("bookshelf"))
        for x in range(ix0, ix1 + 1, 2):
            t.set(x, 4, iz0, mc("amethyst_cluster", facing="up", waterlogged=False))
        t.set(cx, 1, iz0 + 1, mc("enchanting_table"))
        t.set(ix0 + 1, 2, iz0 + 3, mc("brewing_stand", has_bottle_0=True, has_bottle_1=True, has_bottle_2=False))
        t.set(ix1 - 2, 2, iz0 + 3, mc("purple_candle", candles=3, lit=True, waterlogged=False))
        t.set(cx, 2, iz0 + 3, mc("amethyst_cluster", facing="up", waterlogged=False))
        for z in range(iz0 + 5, iz1 + 1, 2):
            for x, f in ((ix0, "east"), (ix1, "west")):
                t.set(x, 1, z, mc("lectern", facing=f, has_book=False, powered=False))
    elif theme == "food":
        t.set(ix0, 1, iz0, mc("smoker", facing="south", lit=True))
        t.set(ix0 + 1, 1, iz0, mc("campfire", facing="south", lit=True, signal_fire=False, waterlogged=False))
        t.set(ix0 + 2, 1, iz0, mc("water_cauldron", level=3))
        t.set(ix0 + 3, 1, iz0, mc("furnace", facing="south", lit=True))
        t.set(ix1, 1, iz0, mc("barrel", facing="up", open=False))
        t.set(ix1 - 1, 1, iz0, mc("composter", level=5))
        t.set(ix1, 2, iz0, mc("hay_block", axis="y"))
        t.set(ix0 + 1, 2, iz0 + 3, mc("cake", bites=0))
        t.set(ix1 - 2, 2, iz0 + 3, mc("potted_red_tulip"))
        tz = iz0 + 5
        for x in range(ix0 + 1, ix1, 3):
            if tz + 1 <= iz1:
                table(t, x, 1, tz + 0, "ns" if tz + 1 <= iz1 else "n")
    elif theme == "general":
        for x in range(ix0, ix1 + 1):
            t.set(x, 1, iz0, mc("barrel", facing="south", open=False))
            t.set(x, 2, iz0, mc("barrel", facing="south", open=False) if x % 2 else mc("chest", facing="south", type="single", waterlogged=False))
        t.set(ix0, 2, iz0 + 3, mc("potted_dandelion"))
        t.set(ix0 + 2, 2, iz0 + 3, mc("lantern", hanging=False, waterlogged=False))
        t.set(ix1 - 1, 1, iz0 + 1, mc("cartography_table"))
        t.set(ix0, 1, iz0 + 1, mc("loom", facing="east"))
        t.set(ix0, 1, iz0 + 2, mc("fletching_table"))
        for z in range(iz0 + 5, iz1 + 1, 2):
            t.set(ix0, 1, z, mc("hay_block", axis="y"))
            t.set(ix1, 1, z, mc("melon"))
            t.set(ix1, 2, z, mc("pumpkin"))
    elif theme == "flower":
        pots = ["potted_poppy", "potted_dandelion", "potted_blue_orchid", "potted_allium", "potted_azure_bluet",
                "potted_pink_tulip", "potted_cornflower", "potted_lily_of_the_valley", "potted_oxeye_daisy"]
        for i, x in enumerate(range(ix0, ix1 + 1)):
            t.set(x, 1, iz0, mc("moss_block"))
            t.set(x, 2, iz0, mc(["allium", "pink_tulip", "cornflower", "oxeye_daisy", "azure_bluet", "poppy"][i % 6]))
            t.set(x, 2, iz0 + 3, mc(pots[i % len(pots)])) if x != ix1 else None
        t.set(ix0, 1, iz0 + 1, mc("flowering_azalea"))
        t.set(ix1, 1, iz0 + 1, mc("azalea"))
        for z in range(iz0 + 5, iz1 + 1, 2):
            for x in (ix0, ix1):
                t.set(x, 1, z, mc("rooted_dirt"))
                t.set(x, 2, z, mc(["red_tulip", "orange_tulip", "white_tulip"][z % 3]))
        t.set(cx, 4, iz0 + 5, mc("spore_blossom")) if iz0 + 5 <= iz1 else None
    elif theme == "inn":
        # 1층: 접수대, 벽난로, 탁자
        counter(t, ix0, ix0 + 3, iz0 + 2)
        t.set(ix0, 1, iz0, mc("barrel", facing="up", open=False))
        t.set(ix0 + 1, 1, iz0, mc("barrel", facing="up", open=False))
        hx = ix1 - 2
        t.fill(hx - 1, 1, iz0, hx + 1, 3, iz0, mc("bricks"))
        t.set(hx, 1, iz0, mc("campfire", facing="south", lit=True, signal_fire=False, waterlogged=False))
        t.set(hx, 2, iz0, AIR)
        for y in range(4, 18):
            t.set(hx, y, iz0 - 1, mc("bricks"))
        t.set(hx, 1, iz0 - 1, mc("bricks"))
        for x in range(ix0 + 1, ix1 - 1, 3):
            if iz1 - 1 > iz0 + 4:
                table(t, x, 1, iz1 - 2, "ns")
        # 위층 계단 (오른쪽 벽을 따라)
        sx = ix1
        for i in range(4):
            t.set(sx, 1 + i, iz1 - i, stair("spruce", "north"))
            t.set(sx, 5, iz1 - i, AIR)
        # 2층: 침대 네 개
        for i, x in enumerate(range(ix0, ix1 - 1, 3)):
            bed(t, x, 6, iz1 - 1, "north", ["red", "blue", "green", "yellow"][i % 4])
            t.set(x + 1, 6, iz1, mc("chest", facing="north", type="single", waterlogged=False)) if x + 1 < ix1 - 1 else None
        for x in range(ix0 + 1, ix1, 4):
            t.set(x, 9, iz0 + 2, HANG)
    elif theme == "house":
        bed(t, ix0, 1, iz0 + 1, "north", "light_blue")
        t.set(ix1, 1, iz0, mc("crafting_table"))
        t.set(ix1, 1, iz0 + 1, mc("furnace", facing="west", lit=False))
        t.set(ix1, 1, iz1, mc("chest", facing="west", type="single", waterlogged=False))
        t.set(ix0 + 2, 1, iz0, mc("potted_poppy"))
        t.set(ix0 + 1, 1, iz0, mc("barrel", facing="up", open=False))


# ---------------------------------------------------------------- 노점, 등불, 마을 문
def stall(t, x0, z0, col, goods):
    """3x3 노점: 네 기둥 + 줄무늬 천막 + 판매대"""
    for x in (x0, x0 + 2):
        for z in (z0, z0 + 2):
            t.fill(x, G + 1, z, x, G + 2, z, fence("spruce"))
    for x in range(x0, x0 + 3):
        for z in range(z0, z0 + 3):
            t.set(x, G + 3, z, mc((col if x % 2 == 0 else "white") + "_wool"))
    t.set(x0 + 1, G + 4, z0 + 1, mc((col) + "_carpet"))
    for i, g in enumerate(goods):
        t.set(x0 + i, G + 1, z0 + 2 if i != 1 else z0 + 2, mc(g) if isinstance(g, str) else g)


def lamp(t, x, z, y=G + 1):
    t.set(x, y, z, mc("stone_bricks"))
    t.fill(x, y + 1, z, x, y + 2, z, fence("spruce"))
    t.set(x, y + 3, z, LANTERN)


def gate():
    """북쪽 길 끝 마을 문 (돌기둥 둘 + 들보 + 매다는 간판). 나머지 셋은 돌려서."""
    g = Build(7, 10, 1)
    for x in (0, 6):
        g.fill(x, 0, 0, x, 4, 0, mc("stone_bricks"))
        g.set(x, 5, 0, mc("chiseled_stone_bricks"))
        g.set(x, 6, 0, slab("stone_brick"))
    g.fill(1, 5, 0, 5, 5, 0, log("stripped_dark_oak_log", "x"))
    g.fill(1, 6, 0, 5, 6, 0, slab("dark_oak"))
    g.set(3, 6, 0, mc("dark_oak_planks"))
    g.set(3, 7, 0, LANTERN)
    g.set(3, 4, 0, mc("spruce_hanging_sign", rotation=8, attached=False, waterlogged=False),
          sign_nbt(["", "스폰 마을", "어서 오세요", ""], "yellow", back=["", "스폰 마을", "안녕히 가세요", ""]))
    for x in (1, 5):
        g.set(x, 4, 0, HANG)
    return g


# ---------------------------------------------------------------- 한 구역 (북동쪽 기준, 돌려서 네 구역)
QUADRANTS = [("weapon", "armor"), ("smith", "magic"), ("food", "general"), ("inn", "flower")]


def quadrant(a_theme, b_theme, k):
    q = Build(N, H, N)
    # 동쪽 길 북쪽 건물 (앞이 남쪽, 13 x 11)
    q_a = shop(a_theme, 13, 11)
    paste_rot(q, q_a, 0, 45, G, 15)
    # 북쪽 길 동쪽 건물 (앞이 서쪽, 11 x 9)
    q_b = shop(b_theme, 11, 9)
    paste_rot(q, q_b, 1, 34, G, 2)
    # 구석 작은 집 (앞이 남쪽, 7 x 7)
    hs = shop("house", 7, 7)
    paste_rot(q, hs, 0, 49, G, 2)
    # 집 앞 텃밭 (울타리 + 밭)
    for x in range(50, 57):
        q.set(x, G, 12, mc("farmland", moisture=7))
        q.set(x, G + 1, 12, mc(["wheat", "carrots", "potatoes", "beetroots"][x % 4], age=3 if x % 4 == 3 else 7))
    q.set(57, G, 12, WATER)
    # 노점 (광장 가장자리)
    goods = {0: ["melon", "hay_block", "pumpkin"], 1: ["barrel", "iron_block", "barrel"],
             2: ["cake", "barrel", "bee_nest"], 3: ["flowering_azalea", "moss_block", "azalea"]}[k]
    goods = [g if g != "bee_nest" else ("minecraft:bee_nest", {"facing": "north", "honey_level": "5"}) for g in goods]
    goods = [g if g != "barrel" else ("minecraft:barrel", {"facing": "up", "open": "false"}) for g in goods]
    stall(q, 37, 15, ["red", "orange", "yellow", "lime"][k], goods)
    # 벚나무 둘
    cherry_tree(q, 41, 21, G + 1, 5, seed=k)
    # 생울타리 (북쪽, 동쪽 가장자리)
    for x in range(C + ROAD + 3, N):
        q.set(x, G + 1, 0, HEDGE_F if x % 5 == 0 else HEDGE)
    for z in range(0, C - ROAD - 2):
        q.set(N - 1, G + 1, z, HEDGE_F if z % 5 == 0 else HEDGE)
    # 길가 등불 (동쪽 길 북쪽 줄)
    for x in (44, 61):
        lamp(q, x, C - ROAD - 1)
    lamp(q, C + ROAD + 1, 16)
    # 풀밭에 꽃 조금
    flowers = ["poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "short_grass", "short_grass"]
    for x in range(C + ROAD + 2, N - 1):
        for z in range(1, C - ROAD - 1):
            if math.hypot(x - C, z - C) <= PLAZA + 1:
                continue
            h = (x * 73 + z * 151 + k * 31) % 29
            if h < 2 and (x, G + 1, z) not in q.b:
                q.set(x, G + 1, z, mc(flowers[(x + z + k) % len(flowers)]))
    return q


# ---------------------------------------------------------------- 마을 전체
def village():
    t = Build(N, H, N)
    # 땅: 아래 3칸 + 풀, 그 위는 비움
    t.fill(0, 0, 0, N - 1, 0, N - 1, STONE)
    t.fill(0, 1, 0, N - 1, 2, N - 1, DIRT)
    t.fill(0, G, 0, N - 1, G, N - 1, GRASS)
    # 길 (네 방향, 가운데 줄은 흙길, 양옆은 돌)
    for i in range(N):
        for j in range(C - ROAD, C + ROAD + 1):
            st = mc("stone_bricks") if abs(j - C) == ROAD else mc("dirt_path")
            t.set(i, G, j, st)
            t.set(j, G, i, st)
    # 광장
    for x in range(N):
        for z in range(N):
            r = math.hypot(x - C, z - C)
            if r > PLAZA:
                continue
            ang = math.degrees(math.atan2(z - C, x - C)) % 45
            if 11.5 <= r:
                st = mc("stone_bricks")
            elif 5.5 <= r < 6.5:
                st = mc("stone_bricks")
            elif x == C or z == C or abs(x - C) == abs(z - C):
                st = mc("smooth_stone")
            else:
                st = mc("polished_andesite")
            t.set(x, G, z, st)
    # 분수: 물 웅덩이 + 둘레 + 가운데 기둥
    for x in range(C - 5, C + 6):
        for z in range(C - 5, C + 6):
            r = math.hypot(x - C, z - C)
            if r <= 3.6:
                t.set(x, G - 1, z, mc("stone_bricks"))
                t.set(x, G, z, WATER)
            elif r <= 4.6:
                t.set(x, G, z, mc("stone_bricks"))
                t.set(x, G + 1, z, slab("stone_brick"))
    t.fill(C, G - 1, C, C, G + 3, C, mc("chiseled_stone_bricks"))
    for dx, dz, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
        t.set(C + dx, G + 3, C + dz, stair("stone_brick", f, "top"))
        t.set(C + dx, G + 1, C + dz, mc("stone_bricks"))
    t.set(C, G + 4, C, slab("smooth_stone"))
    t.set(C, G + 5, C, LANTERN)
    # 광장 의자, 등불
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        x, z = round(C + 8.6 * math.cos(a)), round(C + 8.6 * math.sin(a))
        ox, oz = math.cos(a), math.sin(a)
        f = ("east" if ox > 0 else "west") if abs(ox) > abs(oz) else ("south" if oz > 0 else "north")
        t.set(x, G + 1, z, stair("spruce", f))
        side = (-oz, ox)
        sx, sz = round(x + side[0]), round(z + side[1])
        t.set(sx, G + 1, sz, mc("potted_azure_bluet") if i % 2 else mc("potted_red_tulip"))
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        lamp(t, C + 7 * dx, C + 7 * dz)
    # 네 구역
    for k, (a, b) in enumerate(QUADRANTS):
        q = quadrant(a, b, k)
        rotated = Build(N, H, N)
        paste_rot(rotated, q, k, 0, 0, 0)
        for p, st in rotated.b.items():
            t.set(*p, st, rotated.nbt.get(p))
    # 마을 문 (네 길 끝)
    g = gate()
    north = Build(N, H, N)
    paste_rot(north, g, 0, C - 3, G + 1, 0)
    for k in range(4):
        r = Build(N, H, N)
        paste_rot(r, north, k, 0, 0, 0)
        for p, st in r.b.items():
            t.set(*p, st, r.nbt.get(p))
    connect(t)
    return t


# ---------------------------------------------------------------- Sponge 설계도 (NBT)
class Byte(int):
    pass


class Short(int):
    pass


class Int(int):
    pass


class IntArray(list):
    pass


class NL(list):
    """문자열 목록"""


def _w(out, tag, v):
    if tag == 1:
        out.write(struct.pack(">b", v))
    elif tag == 2:
        out.write(struct.pack(">h", v))
    elif tag == 3:
        out.write(struct.pack(">i", v))
    elif tag == 4:
        out.write(struct.pack(">q", v))
    elif tag == 6:
        out.write(struct.pack(">d", v))
    elif tag == 7:
        out.write(struct.pack(">i", len(v)))
        out.write(bytes(v))
    elif tag == 8:
        b = v.encode("utf-8")
        out.write(struct.pack(">H", len(b)))
        out.write(b)
    elif tag == 9:
        et = _tag(v[0]) if v else 0
        out.write(struct.pack(">bi", et, len(v)))
        for x in v:
            _w(out, et, x)
    elif tag == 10:
        for k, x in v.items():
            t = _tag(x)
            out.write(struct.pack(">b", t))
            _w(out, 8, k)
            _w(out, t, x)
        out.write(b"\x00")
    elif tag == 11:
        out.write(struct.pack(">i", len(v)))
        for x in v:
            out.write(struct.pack(">i", x))


def _tag(v):
    if isinstance(v, Byte):
        return 1
    if isinstance(v, Short):
        return 2
    if isinstance(v, (bytes, bytearray)):
        return 7
    if isinstance(v, IntArray):
        return 11
    if isinstance(v, int):
        return 3
    if isinstance(v, float):
        return 6
    if isinstance(v, str):
        return 8
    if isinstance(v, list):
        return 9
    if isinstance(v, dict):
        return 10
    raise TypeError(type(v))


def varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def state_str(st):
    name, props = st
    if not props:
        return name
    return name + "[" + ",".join(f"{k}={v}" for k, v in sorted(props.items())) + "]"


BE_ID = {"sign": "minecraft:sign", "hanging_sign": "minecraft:hanging_sign"}


def schem_bytes(t, origin, title="spawn_village"):
    sx, sy, sz = t.size
    palette, data = {}, bytearray()
    for y in range(sy):
        for z in range(sz):
            for x in range(sx):
                s = state_str(t.b.get((x, y, z), AIR))
                if s not in palette:
                    palette[s] = len(palette)
                data += varint(palette[s])
    bes = []
    for (x, y, z), nbt in sorted(t.nbt.items()):
        name = t.b[(x, y, z)][0]
        bid = "minecraft:hanging_sign" if "hanging_sign" in name else "minecraft:sign"
        bes.append({"Id": bid, "Pos": IntArray([x, y, z]), "Data": nbt})
    ox, oy, oz = origin
    root = {"Schematic": {
        "Version": Int(3),
        "DataVersion": Int(-1),               # 버전 변환 없이 그대로 읽게 (블록 이름은 26.x 기준)
        "Metadata": {"Name": title, "Author": "hide-and-seek",
                     "WorldEdit": {"Origin": IntArray([0, 0, 0])}},
        "Width": Short(sx), "Height": Short(sy), "Length": Short(sz),
        "Offset": IntArray([-ox, -oy, -oz]),  # 붙여 넣을 때 서 있는 자리 = 설계도의 (ox, oy, oz)
        "Blocks": {"Palette": {k: Int(v) for k, v in palette.items()}, "Data": bytes(data),
                   "BlockEntities": bes},
    }}
    raw = io.BytesIO()
    raw.write(b"\x0a")
    _w(raw, 8, "")
    _w(raw, 10, root)
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as g:
        g.write(raw.getvalue())
    return buf.getvalue(), len(palette)


# ---------------------------------------------------------------- 미리보기
COL = {
    "grass_block": (112, 176, 78), "dirt": (134, 96, 66), "stone": (125, 125, 125), "dirt_path": (160, 132, 82),
    "stone_bricks": (128, 128, 128), "polished_andesite": (150, 152, 150), "smooth_stone": (166, 166, 166),
    "chiseled_stone_bricks": (120, 120, 120), "stone_brick": (128, 128, 128), "water": (64, 120, 220),
    "white_terracotta": (210, 180, 162), "smooth_sandstone": (222, 208, 160), "purpur_block": (170, 126, 170),
    "bricks": (150, 82, 70), "brick": (150, 82, 70), "cobblestone": (118, 118, 118), "smooth_stone_slab": (166, 166, 166),
    "deepslate_tile": (54, 54, 58), "deepslate_tiles": (54, 54, 58), "deepslate_brick": (70, 70, 72),
    "deepslate_bricks": (70, 70, 72), "mud_brick": (138, 106, 80), "mud_bricks": (138, 106, 80),
    "tuff_brick": (98, 104, 96), "tuff_bricks": (98, 104, 96), "polished_blackstone_brick": (46, 40, 50),
    "polished_blackstone_bricks": (46, 40, 50), "spruce": (104, 78, 48), "spruce_planks": (114, 84, 50),
    "oak_planks": (162, 130, 78), "dark_oak_planks": (66, 44, 22), "cherry_planks": (226, 178, 172),
    "dark_oak": (66, 44, 22), "stripped_dark_oak_log": (96, 76, 50), "stripped_spruce_log": (116, 90, 52),
    "stripped_oak_log": (176, 144, 86), "stripped_cherry_log": (220, 160, 160), "stripped_crimson_stem": (130, 56, 84),
    "cherry_log": (60, 34, 40), "cherry_leaves": (240, 170, 200), "azalea_leaves": (96, 128, 40),
    "flowering_azalea_leaves": (130, 140, 70), "glass_pane": (200, 230, 240), "iron_bars": (160, 160, 160),
    "lantern": (250, 200, 110), "soul_lantern": (120, 220, 230), "pink_petals": (240, 160, 200),
    "red_wool": (170, 40, 36), "white_wool": (236, 236, 236), "blue_wool": (54, 60, 160), "black_wool": (30, 30, 34),
    "gray_wool": (70, 74, 78), "purple_wool": (122, 44, 172), "magenta_wool": (190, 70, 180),
    "orange_wool": (240, 118, 20), "green_wool": (84, 110, 28), "brown_wool": (114, 72, 40), "pink_wool": (238, 140, 172),
    "lime_wool": (112, 186, 26), "yellow_wool": (248, 198, 40), "farmland": (100, 66, 40), "wheat": (200, 180, 80),
    "carrots": (80, 160, 50), "potatoes": (80, 150, 50), "beetroots": (90, 140, 50), "hay_block": (200, 170, 40),
    "melon": (110, 150, 40), "pumpkin": (210, 130, 30), "iron_block": (220, 220, 220), "moss_block": (90, 120, 50),
    "bookshelf": (120, 90, 60), "campfire": (220, 120, 40), "gold_block": (240, 200, 60),
}
SMALL = ("lantern", "petals", "pane", "fence", "candle", "bars", "potted", "poppy", "dandelion", "cornflower",
         "daisy", "bluet", "short_grass", "wheat", "carrots", "potatoes", "beetroots", "sign", "banner", "tulip", "allium")


def color_of(st):
    n = st[0].split(":")[1]
    for k in (n, n.replace("_stairs", "").replace("_slab", "").replace("_carpet", "_wool"),
              n.replace("_fence", "_planks").replace("_trapdoor", "_planks").replace("_door", "_planks")):
        if k in COL:
            return COL[k]
    if "door" in n or "fence" in n or "trapdoor" in n or "sign" in n:
        return (110, 82, 50)
    return (150, 140, 130)


def iso_preview(t, path, a=6, rotate=0):
    from PIL import Image, ImageDraw
    sx, sy, sz = t.size
    b = {}
    for (x, y, z), st in t.b.items():
        if st == AIR:
            continue
        for _ in range(rotate):
            x, z = N - 1 - z, x
        b[(x, y, z)] = st
    W = (sx + sz) * a + 20
    Hh = (sx + sz) * a // 2 + sy * a + 40
    img = Image.new("RGB", (W, Hh), (156, 200, 238))
    d = ImageDraw.Draw(img)
    for (x, y, z) in sorted(b, key=lambda p: (p[0] + p[2], p[1])):
        if (x + 1, y, z) in b and (x, y + 1, z) in b and (x, y, z + 1) in b:
            continue
        st = b[(x, y, z)]
        c = color_of(st)
        n = st[0]
        small = any(k in n for k in SMALL)
        h = 0.5 if (small or "slab" in n or "carpet" in n or "path" in n) else 1.0
        if "water" in n:
            h = 0.9
        px = (x - z) * a + sz * a + 10
        py = (x + z) * a / 2 - y * a + sy * a + 20

        def P(u, v, w):  # u: x, v: y, w: z (0~1)
            return (px + (u - w) * a, py + (u + w) * a / 2 - v * a)
        s = 0.35 if small else 0
        top = [P(s, h, s), P(1 - s, h, s), P(1 - s, h, 1 - s), P(s, h, 1 - s)]
        left = [P(s, h, 1 - s), P(1 - s, h, 1 - s), P(1 - s, 0, 1 - s), P(s, 0, 1 - s)]
        right = [P(1 - s, h, s), P(1 - s, h, 1 - s), P(1 - s, 0, 1 - s), P(1 - s, 0, s)]
        k = lambda f: tuple(int(v * f) for v in c)
        d.polygon(left, fill=k(0.8))
        d.polygon(right, fill=k(0.64))
        d.polygon(top, fill=k(1.0))
        if not small and a >= 5:
            d.line(top + [top[0]], fill=k(0.88))
    img.save(path)


def map_preview(t, path, scale=10):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (N * scale, N * scale + 40), (40, 44, 52))
    d = ImageDraw.Draw(img)
    for x in range(N):
        for z in range(N):
            for y in range(H - 1, -1, -1):
                st = t.b.get((x, y, z))
                if st and st != AIR:
                    c = color_of(st)
                    f = 0.75 + 0.25 * (y / H)
                    d.rectangle([x * scale, z * scale, x * scale + scale - 1, z * scale + scale - 1],
                                fill=tuple(min(255, int(v * f)) for v in c))
                    break
    font = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 32)
    small = ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", 16)

    def label(x, z, s):
        tw = d.textlength(s, font=font)
        cx, cz = x * scale, z * scale
        d.rectangle([cx - tw / 2 - 6, cz - 20, cx + tw / 2 + 6, cz + 18], fill=(20, 20, 24))
        d.text((cx - tw / 2, cz - 17), s, font=font, fill=(255, 236, 150))
    # 건물 위치 (북동 기준 좌표를 돌려서)
    def rot(x, z, k):
        for _ in range(k):
            x, z = N - 1 - z, x
        return x, z
    for k, (a, b) in enumerate(QUADRANTS):
        for (x, z), th in (((52, 21), a), ((39, 8), b), ((53, 6), "house")):
            rx, rz = rot(x, z, k)
            label(rx + 0.5, rz + 0.5, THEMES[th]["name"] or "집")
    label(C + 0.5, C + 0.5, "분수 광장")
    d.text((10, N * scale + 10), "북쪽 ↑   (붙여 넣을 때 서 있는 자리 = 분수 한가운데)", font=small, fill=(220, 220, 220))
    img.save(path)


def main():
    t = village()
    data, npal = schem_bytes(t, (C, G + 1, C))
    with open(os.path.join(HERE, "spawn_village.schem"), "wb") as f:
        f.write(data)
    iso_preview(t, os.path.join(HERE, "preview.png"), a=8)
    map_preview(t, os.path.join(HERE, "map.png"))
    names = sorted({st[0] for st in t.b.values()})
    print(f"spawn_village.schem {len(data)} bytes, palette {npal}, block types {len(names)}, signs {len(t.nbt)}")


if __name__ == "__main__":
    main()
