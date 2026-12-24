"""태양 대신전 + 신전 마을: 자동 생성(직소 구조물) 파일 만들기.

이 폴더의 결과는 structure-ruins/make_ruins.py 가 불러다 차원유적_데이터팩.zip 에 함께 넣는다
(거목 성소와 같은 structure_set 을 써야 서로 겹치지 않기 때문이다).

  python3 structure-ruins/make_ruins.py                                   데이터팩 다시 만들기
  python3 structure-sun-temple/make_sun_temple.py <블록 텍스처 폴더>        그림 다시 그리기 (preview*.jpg)

구조: 신전은 15조각으로 나뉘고(청크마다 전체를 다시 훑지 않게), 가운데 조각에서 시작해 나머지가 정해진 자리에 붙는다.
신전 문 다섯 곳에서 길 조각이 뻗고, 길 옆에 집이 무작위로 붙는다. assemble() 이 게임의 조립 규칙을 흉내 내서
마을이 얼마나 커지는지, 겹치는 조각이 없는지 확인하고 그림을 그릴 때 쓴다.
"""

import json
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
for p in (HERE, os.path.join(ROOT, "structure-ruins"), os.path.join(ROOT, "spawn-castle")):
    sys.path.insert(0, p)
import galaxy_altar as GA  # noqa: E402
import make_castle as C  # noqa: E402
import ruins as R  # noqa: E402
import sun_temple as S  # noqa: E402
import sun_village as VV  # noqa: E402
from heaven_structures import Byte, Int, NList  # noqa: E402

HS, V, D, G = R.HS, S.V, S.D, S.G
XC, ZC = [0, 22, 43, S.W], [0, 17, 33, 56, 73, S.L]       # 신전을 나누는 자리
START = (1, 2)                                            # 가운데(시작) 조각
SIZE, REACH = 9, 96                                       # 이어지는 단계 수, 가운데에서 뻗는 거리(칸)
CLEAR_H = 16                                              # 신전 땅 위로 이만큼은 언덕을 걷어 낸다


def light(t, g):
    C.SX, C.SY, C.SZ = t.size
    C.G = g
    C.light_up(t)


def finish(t, g=None):
    D.shape_stairs(t)
    jigs = {p: st for p, st in t.b.items() if st[0] == "minecraft:jigsaw"}
    V.connect(t)
    t.b.update(jigs)
    if g is not None:
        light(t, g)
    return t


# ---------------------------------------------------------------- 신전을 조각으로
def tiles():
    t = finish(S.temple(), G)
    for x in range(S.W):
        for z in range(S.L):
            for y in range(G + 1, G + 1 + CLEAR_H):
                if (x, y, z) not in t.b:
                    t.b[(x, y, z)] = S.AIR
    out, box = {}, {}
    for i in range(3):
        for j in range(5):
            x0, x1, z0, z1 = XC[i], XC[i + 1], ZC[j], ZC[j + 1]
            y0 = G if (i, j) == START else 0
            top = max(y for (x, y, z), st in t.b.items() if x0 <= x < x1 and z0 <= z < z1) + 1
            q = S.Build(x1 - x0, top - y0, z1 - z0)
            for (x, y, z), st in t.b.items():
                if x0 <= x < x1 and z0 <= z < z1 and y >= y0:
                    q.set(x - x0, y - y0, z - z0, st, t.nbt.get((x, y, z)))
            out[(i, j)], box[(i, j)] = q, (x0, y0, z0)
    ax, ay, az = S.ALTAR                                  # 은하 제단의 엔티티는 고리가 있는 조각에
    for key, (x0, y0, z0) in box.items():
        if x0 <= ax < x0 + out[key].size[0] and z0 <= az < z0 + out[key].size[2]:
            out[key].ents = GA.entities(ax - x0, ay - y0, az - z0, True)
    # 조각끼리 잇기: 시작 조각에서 바깥으로 (땅 층, 경계 한가운데)
    done, todo = {START}, [START]
    while todo:
        i, j = todo.pop(0)
        for di, dj, s in ((0, 1, "south"), (0, -1, "north"), (1, 0, "east"), (-1, 0, "west")):
            n = (i + di, j + dj)
            if n in done or n not in out:
                continue
            done.add(n)
            todo.append(n)
            a, b = out[(i, j)], out[n]
            o = {"south": "north", "north": "south", "east": "west", "west": "east"}[s]
            def at(q, side, key):
                w, _, d = q.size
                y = G - box[key][1]
                return {"south": (w // 2, y, d - 1), "north": (w // 2, y, 0), "east": (w - 1, y, d // 2), "west": (0, y, d // 2)}[side]
            link = f"relic:tile_{n[0]}_{n[1]}"
            VV.jig(a, *at(a, s, (i, j)), s, "relic:tile", link, f"relic:sun_village/tile_{n[0]}_{n[1]}", sel=100, plc=100)
            VV.jig(b, *at(b, o, n), o, link, "relic:tile", "minecraft:empty")
    # 가운데 표시 (이 자리가 구조물 좌표가 된다)
    c = out[START]
    VV.jig(c, S.CX - box[START][0], 0, 44 - box[START][2], "up", "relic:sun_center", "relic:none", "minecraft:empty", "rollable")
    # 마을 길이 나가는 문
    def gate(x, z, s, *a, **k):
        for key, (x0, y0, z0) in box.items():
            q = out[key]
            if x0 <= x < x0 + q.size[0] and z0 <= z < z0 + q.size[2]:
                VV.jig(q, x - x0, G + 1 - y0, z - z0, s, *a, final=S.AIR, **k)
                return
    gate(S.CX, S.L - 1, "south", "relic:avenue", "relic:avenue", "relic:sun_village/avenue", sel=20, plc=50)
    gate(S.CX, 0, "north", "relic:street", "relic:street", "relic:sun_village/node", sel=5, plc=5)
    for z in S.GATES["west"]:
        gate(0, z, "west", "relic:street", "relic:street", "relic:sun_village/node", sel=5, plc=5)
        gate(S.W - 1, z, "east", "relic:street", "relic:street", "relic:sun_village/node", sel=5, plc=5)
    # 신전 앞마당의 철 골렘 둘
    for x in (26, 38):
        for key, (x0, y0, z0) in box.items():
            q = out[key]
            if x0 <= x < x0 + q.size[0] and z0 <= 77 < z0 + q.size[2]:
                VV.person(q, x - x0, 77 - z0, "minecraft:village/common/iron_golem", y=G - y0)
    return {f"tile_{i}_{j}": q for (i, j), q in out.items()}


_CACHE = {}


def all_pieces():
    if not _CACHE:
        _CACHE.update(tiles())
        for n, t in VV.pieces().items():
            _CACHE[n] = finish(t, None if n.startswith(("road", "cross", "avenue")) else VV.F)
    return _CACHE


def pools():
    out = {k: (list(v[0]), v[1], v[2]) for k, v in VV.POOLS.items()}
    for i in range(3):
        for j in range(5):
            out[f"tile_{i}_{j}"] = ([(f"tile_{i}_{j}", 1)], None, "rigid")
    return out


# ---------------------------------------------------------------- 파일
def conv(v):
    """스폰 마을 표지판 글자 등을 구조물 nbt 형식(1.21.4)으로"""
    if isinstance(v, tuple) and v and v[0] == "int":
        return Int(v[1])
    if isinstance(v, V.Byte):
        return Byte(int(v))
    if isinstance(v, dict):
        return {k: conv(x) for k, x in v.items()}
    if isinstance(v, list):
        return NList(8, [json.dumps(x, ensure_ascii=False) for x in v])
    return v


def nbt(t):
    b = HS.Build(*t.size)
    b.keep = lambda x, y, z: True
    b.b = dict(t.b)
    b.nbt = {p: conv(n) for p, n in t.nbt.items() if p in t.b}
    b.ents = getattr(t, "ents", [])
    for p, n in b.nbt.items():
        if t.b[p][0].endswith("_sign"):
            n["id"] = "minecraft:sign"
    return HS.nbt_bytes(b.to_nbt())


ROAD_BLOCKS = ("packed_mud", "sandstone", "cut_sandstone", "smooth_sandstone", "smooth_quartz", "waxed_cut_copper")


def element(name, w, proj):
    return {"weight": w, "element": {"element_type": "minecraft:single_pool_element", "location": f"relic:sun_village/{name}",
                                     "projection": proj, "processors": "relic:sun_street" if proj == "terrain_matching" else "minecraft:empty"}}


def files():
    P = all_pieces()
    out = {f"data/relic/structure/sun_village/{n}.nbt": nbt(t) for n, t in P.items()}
    out.update(GA.files())
    a = S.Build(7, 8, 1)                                  # 제단만 따로: /place template relic:galaxy_altar
    GA.altar(a, 3, 0, 0, S)
    a.ents = GA.entities(3, 0, 0)
    out["data/relic/structure/galaxy_altar.nbt"] = nbt(a)
    base = "data/relic/worldgen/"
    for n, (els, fb, proj) in pools().items():
        out[f"{base}template_pool/sun_village/{n}.json"] = {
            "fallback": f"relic:sun_village/{fb}" if fb else "minecraft:empty", "elements": [element(e, w, proj) for e, w in els]}
    vil = [{"weight": w, "element": {"element_type": "minecraft:legacy_single_pool_element", "location": f"minecraft:village/plains/villagers/{n}",
                                     "projection": "rigid", "processors": "minecraft:empty"}} for n, w in (("unemployed", 10), ("baby", 1), ("nitwit", 1))]
    vil.append({"weight": 16, "element": {"element_type": "minecraft:empty_pool_element"}})      # 주민은 집 다섯 채에 둘쯤 (서버가 버벅이지 않게)
    out[f"{base}template_pool/sun_village/villagers.json"] = {"fallback": "minecraft:empty", "elements": vil}
    out[f"{base}processor_list/sun_street.json"] = {"processors": [{"processor_type": "minecraft:rule", "rules": [
        {"input_predicate": {"predicate_type": "minecraft:block_match", "block": "minecraft:" + b},
         "location_predicate": {"predicate_type": "minecraft:block_match", "block": "minecraft:water"},
         "output_state": "minecraft:oak_planks"} for b in ROAD_BLOCKS]}]}
    out[f"{base}structure/sun_temple.json"] = {
        "type": "minecraft:jigsaw", "biomes": "#relic:has_sun_temple", "step": "surface_structures", "spawn_overrides": {},
        "terrain_adaptation": "beard_thin", "start_pool": f"relic:sun_village/tile_{START[0]}_{START[1]}", "start_jigsaw_name": "relic:sun_center",
        "size": SIZE, "start_height": {"absolute": 0}, "project_start_to_heightmap": "WORLD_SURFACE_WG",
        "max_distance_from_center": REACH, "use_expansion_hack": True}
    out["data/relic/tags/worldgen/biome/has_sun_temple.json"] = {"values": ["minecraft:" + b for b in (
        "plains", "sunflower_plains", "savanna", "desert", "meadow", "snowy_plains")]}
    for n in ("sun_temple", "sun_temple_small", "sun_village"):
        out[f"data/relic/loot_table/chests/{n}.json"] = R.LOOT[n]
    return out


# ---------------------------------------------------------------- 게임의 조립 규칙 흉내 (평평한 땅)
CW = {"north": "east", "east": "south", "south": "west", "west": "north", "up": "up", "down": "down"}


def turned(size, pos, k):
    x, y, z = pos
    w, d = size[0], size[2]
    for _ in range(k):
        x, z, w, d = d - 1 - z, x, d, w
    return x, y, z


def side_of(s, k):
    for _ in range(k):
        s = CW[s]
    return s


def assemble(seed, water=None):
    """놓인 조각 [(이름, 돌린 횟수, x, y, z, 단계)]. y 는 땅 층이 0 이 되게."""
    r, P, PL = random.Random(seed), all_pieces(), pools()
    vec = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0)}
    start = f"tile_{START[0]}_{START[1]}"
    c = P[start].size
    placed = [(start, 0, 0, 0, 0, 0)]
    boxes = [(0, 0, 0, c[0] - 1, c[1] - 1, c[2] - 1)]
    mid = (c[0] // 2, c[1] // 2, c[2] // 2)
    lim = (mid[0] - REACH, -99, mid[2] - REACH, mid[0] + REACH, 199, mid[2] + REACH)
    queue, k = [(0, 0, 0)], 0
    while queue:
        queue.sort(key=lambda q: (-q[0], q[1]))
        _, _, idx = queue.pop(0)
        name, rot, ox, oy, oz, depth = placed[idx]
        t = P[name]
        jigs = [j for j in t.jigs if j["pool"].startswith("relic:")]
        r.shuffle(jigs)
        jigs.sort(key=lambda j: -j["sel"])
        for j in jigs:
            pool = j["pool"].split("/")[1]
            if pool == "villagers" or j["side"] in ("up", "down"):
                continue
            a = turned(t.size, j["pos"], rot)
            s = side_of(j["side"], rot)
            q = (ox + a[0] + vec[s][0], oy + a[1], oz + a[2] + vec[s][2])
            els = []
            if depth < SIZE:
                e = [n for n, w in PL[pool][0] for _ in range(w)]
                r.shuffle(e)
                els += e
            if PL[pool][1]:
                e = [n for n, w in PL[PL[pool][1]][0] for _ in range(w)]
                r.shuffle(e)
                els += e
            ok, tried = False, set()
            for n in els:
                if n in tried:
                    continue
                tried.add(n)
                u = P[n]
                rots = [0, 1, 2, 3]
                r.shuffle(rots)
                for kr in rots:
                    for m in u.jigs:
                        if m["name"] != j["target"] or side_of(m["side"], kr) != {"north": "south", "south": "north", "east": "west", "west": "east"}[s]:
                            continue
                        b = turned(u.size, m["pos"], kr)
                        w, d = (u.size[0], u.size[2]) if kr % 2 == 0 else (u.size[2], u.size[0])
                        x0, y0, z0 = q[0] - b[0], q[1] - b[1], q[2] - b[2]
                        bb = (x0, y0, z0, x0 + w - 1, y0 + u.size[1] - 1, z0 + d - 1)
                        if any(bb[i] < lim[i] or bb[i + 3] > lim[i + 3] for i in range(3)):
                            continue
                        if any(all(bb[i] <= o[i + 3] and o[i] <= bb[i + 3] for i in range(3)) for o in boxes):
                            continue
                        placed.append((n, kr, x0, y0, z0, depth + 1))
                        boxes.append(bb)
                        if depth + 1 <= SIZE:
                            k += 1
                            queue.append((j["plc"], k, len(placed) - 1))
                        ok = True
                        break
                    if ok:
                        break
                if ok:
                    break
    return placed


def final_state(t, p):
    n, _, pr = t.nbt[p]["final_state"].partition("[")
    return None if n.endswith("structure_void") else (n, dict(q.split("=") for q in pr.rstrip("]").split(",")) if pr else {})


def scene(seed, pad=6):
    """조립한 마을 전체를 평평한 풀밭에 놓은 큰 그림용 블록 모음. 돌려주는 값: (블록 모음, 신전 원점)"""
    P, pl = all_pieces(), assemble(seed)
    ext = []
    for n, k, x, y, z, _ in pl:
        w, d = (P[n].size[0], P[n].size[2]) if k % 2 == 0 else (P[n].size[2], P[n].size[0])
        ext.append((x, z, x + w, z + d))
    x0, z0 = min(e[0] for e in ext) - pad, min(e[1] for e in ext) - pad
    W, L = max(e[2] for e in ext) + pad - x0, max(e[3] for e in ext) + pad - z0
    t = S.Build(W, 80, L)
    base = 4
    for x in range(W):
        for z in range(L):
            t.b[(x, base, z)] = S.GRASS
    for n, k, x, y, z, _ in pl:
        q = P[n]
        for p, st in q.b.items():
            if st[0] == "minecraft:jigsaw":
                st = final_state(q, p)
            if st is None or st[0] == "minecraft:light":
                continue
            a = turned(q.size, p, k)
            t.set(x + a[0] - x0, y + a[1] + base, z + a[2] - z0, V.rot_state(st, k))
    return t, (-x0 - XC[START[0]], base, -z0 - ZC[START[1]]), pl


def show_galaxy(t, o, render, state="whole"):
    """그림용: 게임에서는 엔티티로 보이는 조각을 얇은 상자 블록으로 그려 넣는다 (한 칸 = 그림 16칸)"""
    from PIL import Image
    FR = GA.FR
    im = Image.new("RGBA", (80, 80), (0, 0, 0, 0))        # 5 x 5칸, 원은 지름 4칸
    if state == "whole":
        im.paste(FR.image(FR.GALAXY), (8, 8))
    else:
        for it in FR.ITEMS:
            if it["id"] in state:
                im.paste(FR.image(it), (7 + it["pos"][0] * 34, 7 + it["pos"][1] * 34))
    a = render.np.asarray(im, dtype=render.np.float32) / 255
    orig = render.model
    def model(T, st):
        if not st[0].startswith("minecraft:galaxy_"):
            return orig(T, st)
        i, j = map(int, st[0].split("_")[1:])
        k = len(T.data)
        p = a[j * 16:j * 16 + 16, i * 16:i * 16 + 16].copy()
        p[..., :3] = p[..., :3] ** 2.2
        T.data.append(p)
        return 2, [((0, 0, 7, 16, 16, 9), [k] * 6, 0)], 0
    render.model = model
    x, y, z = S.ALTAR
    for i in range(5):
        for j in range(5):
            if t.get(x + o[0] + i - 2, y + 5 - j + o[1] - G, z + o[2]) in (None, S.AIR) and a[j * 16:j * 16 + 16, i * 16:i * 16 + 16, 3].any():
                t.set(x + o[0] + i - 2, y + 5 - j + o[1] - G, z + o[2], (f"minecraft:galaxy_{i}_{j}", {}))


def report(seeds=range(60)):
    rows = []
    for s in seeds:
        n = [p[0] for p in assemble(s)]
        rows.append((sum(x.startswith("tile") for x in n), sum(x.startswith(("house", "villa")) for x in n), sum(x.startswith("shop") for x in n),
                     sum(x.startswith("farm") for x in n), n.count("shrine"), n.count("plaza"), len(n)))
    cols = list(zip(*rows))
    for name, c in zip(("신전 조각", "집", "가게", "밭", "사당", "광장", "모든 조각"), cols):
        print(f"{name}: {min(c)}~{max(c)} (평균 {sum(c) / len(c):.1f})")


VIEWS = {   # 이름: 신전 좌표 기준 (카메라, 바라보는 곳, 화각)
    "preview": ((178, 105, 205), (32, 8, 62), 48),
    "preview_front": ((32, 13, 132), (32, 30, 50), 60),
    "preview_temple": ((112, 46, 122), (32, 22, 42), 46),
    "preview_inside": ((32, 13, 48), (32, 19, 22), 85),
    "preview_village": ((66, 26, 158), (18, 4, 108), 62),
    "preview_altar": ((32, 15, 40), (32, 15.6, 30), 62),
    "preview_vault": ((32, 4, 25), (32, 4, 36), 85),
}


def main():
    report()
    if len(sys.argv) < 2:
        return
    sys.path.insert(0, os.path.join(ROOT, "spawn-castle", "render"))
    import render
    seed = int(os.environ.get("SEED", "3"))
    t, (ox, oy, oz), _ = scene(seed)
    show_galaxy(t, (ox, oy, oz), render, os.environ.get("GALAXY", "whole"))
    s = render.Scene(sys.argv[1], t)
    out, spp = os.environ.get("OUT", HERE), int(os.environ.get("SPP", "20"))
    for n in sys.argv[2:] or VIEWS:
        p, q, f = VIEWS[n]
        o = lambda v: (v[0] + ox, v[1] + oy, v[2] + oz)
        s.shot(os.path.join(out, n + ".jpg"), o(p), o(q), f, spp=spp)


if __name__ == "__main__":
    main()
