"""신전 석상 만들기: python3 mythicmobs-tools/statues.py
천상 신전(천국)과 지옥 신전(네더)에 서 있는 석상 두 가지. 몹이 아니라 움직이지 않는 장식이다.

  천상의 수호천사 (heaven:angel_statue)  흰 대리석. 접은 날개, 머리 뒤 금 후광, 감은 눈, 땅에 꽂은 검 위에 두 손을 모았다.
  지옥의 문지기  (hell:demon_statue)    흑암. 뿔, 엄니, 펼친 박쥐 날개, 갈라진 틈으로 비치는 용암 줄, 삼지창을 짚고 선 굽은 다리.

만드는 것
  dimension-heaven/resourcepack/assets/heaven/{items,models/item,textures/item}/angel_statue.*
  structure-nether-temple/resourcepack/assets/hell/{items,models/item,textures/item}/demon_statue.*
  dimension-heaven/angel_statue.bbmodel, structure-nether-temple/demon_statue.bbmodel  (Blockbench 로 열어 보기용, 미리보기 그림용)
그 다음 천국 리소스팩 zip (make_portal_pack.py) 과 지옥 신전 리소스팩 zip 을 다시 묶는다.

석상은 구조물 파일 안에 아이템 디스플레이(item_display) 엔티티로 들어간다 (heaven_structures.Build.statue).
바닐라 아이템 모델이라 큐브 회전은 한 축, 22.5도 단위만 쓰고, 좌표는 -16 ~ 32 칸 안에 넣는다
(발 = 모델 y -16, 키 48칸). 디스플레이 배율로 키운다.
무늬는 점 대신 줄과 판 모양만 쓴다. 눈은 없거나(악마: 어두운 홈) 감은 눈 줄(천사)이다.
"""

import json
import math
import os
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from bbmodel_lib import Model, keys, ry  # noqa: E402

CLEAR = (0, 0, 0, 0)
OFF = (8, -16, 8)                       # 모델 좌표 (발 가운데 = 0,0,0) -> 아이템 모델 좌표


def solid(c):
    return lambda *a: c


def bevel(hi, mid, lo):
    def fn(x, y, w, h):
        if h > 2 and y == h - 1:
            return lo
        if w > 2 and x == w - 1:
            return lo
        if h > 2 and y == 0:
            return hi
        if w > 2 and x == 0:
            return hi
        return mid
    return fn


class Statue:
    """bbmodel_lib 모델 위에 '한 축 회전만 하는 큐브' 를 쌓고, 바닐라 아이템 모델 JSON 으로도 내보낸다."""

    def __init__(self, name, ns, palette, tex=256, seed=3):
        self.name, self.ns = name, ns
        self.m = Model(name, (tex, tex), palette, seed=seed)
        self.m.bone("root", (0, 0, 0))
        self.rots = []                  # 큐브마다 (angle, axis, origin) 또는 None
        self.n = 0

    def part(self, frm, size, painters, rot=None):
        """rot = (angle, axis, origin). angle 은 -45, -22.5, 22.5, 45 중 하나."""
        self.n += 1
        nm = f"p{self.n}"
        if rot:
            a, axis, o = rot
            assert a in (-45, -22.5, 22.5, 45), a
            r = {"x": (a, 0, 0), "y": (0, a, 0), "z": (0, 0, a)}[axis]
            self.m.bone(nm, o, r, parent="root")
            self.m.cube(nm, nm, frm, size, painters)
        else:
            self.m.cube("root", nm, frm, size, painters)
        self.rots.append(rot)

    def item_model(self):
        tw = self.m.tw
        els = []
        for e, rot in zip(self.m.elements, self.rots):
            fr = [round(e["from"][i] + OFF[i], 3) for i in range(3)]
            to = [round(e["to"][i] + OFF[i], 3) for i in range(3)]
            for v in fr + to:
                assert -16 <= v <= 32, (self.name, e["name"], fr, to)
            faces = {}
            for f, fc in e["faces"].items():
                u0, v0, u1, v1 = fc["uv"]
                if u0 == u1 or v0 == v1:
                    continue                                 # 두께 없는 판의 옆면
                faces[f] = {"uv": [round(u0 * 16 / tw, 4), round(v0 * 16 / tw, 4),
                                   round(u1 * 16 / tw, 4), round(v1 * 16 / tw, 4)], "texture": "#0"}
            el = {"from": fr, "to": to, "faces": faces}
            if rot:
                a, axis, o = rot
                el["rotation"] = {"angle": a, "axis": axis, "origin": [round(o[i] + OFF[i], 3) for i in range(3)]}
            els.append(el)
        return {
            "credit": "hide-and-seek statues.py",
            "textures": {"0": f"{self.ns}:item/{self.name}", "particle": f"{self.ns}:item/{self.name}"},
            "elements": els,
            "display": {
                "gui": {"rotation": [15, 160, 0], "translation": [0, -2, 0], "scale": [0.36, 0.36, 0.36]},
                "ground": {"translation": [0, 2, 0], "scale": [0.2, 0.2, 0.2]},
                "fixed": {"rotation": [0, 180, 0], "scale": [0.36, 0.36, 0.36]},
            },
        }

    def write(self, rp_dir, bb_dir):
        a = os.path.join(rp_dir, "assets", self.ns)
        for sub in ("items", "models/item", "textures/item"):
            os.makedirs(os.path.join(a, sub), exist_ok=True)
        with open(os.path.join(a, "items", self.name + ".json"), "w", encoding="utf-8") as f:
            json.dump({"model": {"type": "minecraft:model", "model": f"{self.ns}:item/{self.name}"}}, f, indent=2)
            f.write("\n")
        with open(os.path.join(a, "models", "item", self.name + ".json"), "w", encoding="utf-8") as f:
            json.dump(self.item_model(), f, separators=(",", ":"))
            f.write("\n")
        self.m.img.save(os.path.join(a, "textures", "item", self.name + ".png"))
        # 미리보기용: 앞, 비스듬히, 옆, 뒤에서 본 모습 (모델 전체를 돌린다)
        for nm, ang in (("front", 0), ("angle", -35), ("side", -90), ("back", 180)):
            self.m.anim(nm, 1.0, "loop", {("root", "rotation"): keys([0, 1], [ry(ang), ry(ang)])})
        tmp = os.path.join(bb_dir, "_statue_tmp")
        self.m.save(tmp, visible_box=(3, 3, 1))
        shutil.move(os.path.join(tmp, self.name + ".bbmodel"), os.path.join(bb_dir, self.name + ".bbmodel"))
        shutil.rmtree(tmp)
        print(f"{self.ns}:{self.name}: {len(self.m.elements)} cubes, texture used to y={self.m._shelf[1] + self.m._shelf[2]}")


def plane_front(cx0, cy1, shape):
    """앞뒤로 선 판: 텍스처 칸 -> 모델 좌표 (x, y). shape(x, y, front)."""
    def north(x, y, w, h):
        return shape(cx0 + (w - 1 - x) + 0.5, cy1 - y - 0.5, True)

    def south(x, y, w, h):
        return shape(cx0 + x + 0.5, cy1 - y - 0.5, False)
    return {"*": solid(CLEAR), "north": north, "south": south}


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def in_poly(x, y, pts):
    inside = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


# ================================================================ 천상의 수호천사
def angel():
    s = Statue("angel_statue", "heaven", {
        "m_hi": (246, 244, 238), "m": (228, 224, 216), "m_d": (200, 194, 186), "m_dd": (166, 160, 154),
        "g_hi": (255, 232, 140), "g": (232, 190, 72), "g_d": (184, 138, 44),
    })

    def marble(x, y, w, h):
        """대리석: 위·왼쪽 밝게, 아래·오른쪽 어둡게, 비스듬한 엷은 결 줄."""
        b = bevel("m_hi", "m", "m_d")(x, y, w, h)
        if b == "m" and (x + 2 * y) % 19 == 0:
            return "m_d"
        return b

    def folds(x, y, w, h):
        """옷 주름: 세로 줄."""
        if y == 0:
            return "m_hi"
        if y == h - 1:
            return "m_d"
        if x % 3 == 1:
            return "m_d"
        return "m_hi" if x % 3 == 0 else "m"

    def gold(x, y, w, h):
        return bevel("g_hi", "g", "g_d")(x, y, w, h)

    M = {"*": marble, "up": solid("m_hi"), "down": solid("m_d")}
    FOLD = {"*": folds, "up": solid("m_hi"), "down": solid("m_d")}
    G = {"*": gold, "up": solid("g_hi"), "down": solid("g_d")}

    # 옷자락 (발끝까지), 금 단
    s.part((-6.5, 0, -4.5), (13, 2, 10), G)
    s.part((-6, 2, -4), (12, 10, 9), FOLD)
    s.part((-5.5, 12, -3.5), (11, 9, 8), FOLD)
    s.part((-4, 0, -5.75), (3, 1.5, 1.5), M)                    # 발끝
    s.part((1, 0, -5.75), (3, 1.5, 1.5), M)
    # 허리띠와 버클
    s.part((-5.75, 21, -3.75), (11.5, 2, 7.5), G)
    s.part((-1.5, 20.5, -4.25), (3, 3, 0.5), {"*": solid("g_d"), "north": gold})

    # 몸통: 가슴 위 V 자 옷깃 줄
    def chest(x, y, w, h):
        c = (w - 1) / 2
        if abs(abs(x - c) - (h - 1 - y) * 0.9) < 0.6 and y > 0:
            return "m_d"
        return marble(x, y, w, h)
    s.part((-5, 23, -3), (10, 10, 6), {**M, "north": chest})
    s.part((-7, 31, -3), (14, 2, 6), M)                         # 어깨
    # 팔: 위팔은 내려오고, 아래팔은 앞으로 모여 칼자루 위에서 두 손을 모은다
    s.part((5, 24, -2), (3, 8, 4), FOLD)
    s.part((-8, 24, -2), (3, 8, 4), FOLD)
    s.part((4.5, 23.5, -7), (3, 3, 5.5), M)
    s.part((-7.5, 23.5, -7), (3, 3, 5.5), M)
    s.part((4.25, 19.5, -6.5), (3.5, 4, 4), FOLD)               # 늘어진 소매
    s.part((-7.75, 19.5, -6.5), (3.5, 4, 4), FOLD)

    def hands(x, y, w, h):
        if x % 2 == 1 and y > 0:
            return "m_d"                                         # 손가락 줄
        return marble(x, y, w, h)
    s.part((-4.5, 23.5, -9.5), (9, 3, 3), {**M, "north": hands})
    # 검: 땅에 꽂은 검, 두 손이 칼자루를 덮는다
    s.part((-1, 26.5, -8.75), (2, 2, 1.5), G)                   # 칼자루 끝
    s.part((-4.5, 21.75, -8.75), (9, 1.5, 1.5), G)              # 코등이
    s.part((-5.25, 21.25, -9), (1, 2.5, 2), G)
    s.part((4.25, 21.25, -9), (1, 2.5, 2), G)

    def blade(x, y, w, h):
        c = (w - 1) / 2
        if abs(x - c) < 0.6:
            return "m_d"                                         # 홈 줄
        return "m_hi" if x == 0 else "m"
    s.part((-1.5, 2.5, -8.5), (3, 19.25, 1), {"*": blade, "up": solid("m"), "down": solid("m")})
    s.part((-1, 1, -8.5), (2, 1.5, 1), M)
    s.part((-0.5, 0, -8.5), (1, 1, 1), M)
    # 목, 머리 (감은 눈, 콧날, 입은 줄로만)
    s.part((-1.5, 33, -1.5), (3, 2, 3), M)

    def face(x, y, w, h):
        if y == 2 and 1 <= x <= 5:
            return "m_d"                                         # 눈썹 줄
        if y == 3 and x in (1, 2, 4, 5):
            return "m_dd"                                        # 감은 눈
        if x == 3 and 3 <= y <= 4:
            return "m_d"                                         # 콧날
        if y == 5 and 2 <= x <= 4:
            return "m_d"                                         # 입
        return "m_hi" if y < 2 else "m"
    s.part((-3.5, 35, -3.5), (7, 7, 7), {**M, "north": face})

    def hair(x, y, w, h):
        if x % 3 == 2:
            return "m_d"                                         # 머리카락 결 줄
        return "m_hi" if (y == 0 or x % 3 == 0) else "m"
    HAIR = {"*": hair, "up": hair, "down": solid("m_d")}
    s.part((-4, 40.5, -4), (8, 2.5, 8.5), HAIR)
    s.part((-4, 32, 2), (8, 9, 2.5), HAIR)
    s.part((-4.25, 34, -2.5), (1, 6.5, 4.5), HAIR)
    s.part((3.25, 34, -2.5), (1, 6.5, 4.5), HAIR)
    s.part((-3.75, 39.5, -3.75), (7.5, 1, 7.5), G)              # 금 머리띠

    # 후광: 머리 뒤 금 고리 두 장
    def halo(x, y, front):
        r = math.hypot(x, y - 40)
        if 5.3 <= r <= 7.0:
            if r > 6.4:
                return "g_d"
            return "g_hi" if r < 5.8 else "g"
        if r < 7.0 and (abs(x) < 0.5 or abs(y - 40) < 0.5) and r > 4.3:
            return "g"                                           # 고리 안쪽 십자 살
        return CLEAR
    for z in (4.7, 5.25):
        s.part((-7, 33, z), (14, 14, 0), plane_front(-7, 47, halo))

    # 날개: 등에서 위로 접혀 솟은 깃털 날개 두 장씩 (오른쪽 = +x), 바깥이 뒤로 22.5도
    def top_of(u):
        return 34 + u * 1.05 if u <= 11 else 45.55 - (u - 11) * 1.6

    def bottom_of(u):
        return 27 - u * 0.85 - (1.5 if (int(u) // 2) % 2 == 0 else 0)

    def wing(sign):
        def fn(x, y, front):
            u = sign * x - 3
            if u < 0 or u > 18.5:
                return CLEAR
            top, bot = top_of(u), bottom_of(u)
            if y > top or y < bot:
                return CLEAR
            d = top - y
            if d < 1.0:
                return "m_hi" if front else "m"
            if d < 11:
                if d % 4.5 < 0.7:
                    return "m_d"                                 # 겹친 깃 줄 (위 테를 따라)
                return "m" if front else "m_d"
            if (u + (y - bot) * 0.15) % 2.2 < 0.6:
                return "m_d"                                     # 긴 깃 줄
            return "m_hi" if front and y - bot < 1 else ("m" if front else "m_d")
        return fn
    for sign in (1, -1):
        x0 = 3 if sign > 0 else -21.5
        for k, z in enumerate((3.6, 4.2)):
            s.part((x0, 9, z), (18.5, 38, 0), plane_front(x0, 47, wing(sign)),
                   rot=(-22.5 * sign, "y", (3 * sign, 30, 3.9)))
    return s


# ================================================================ 지옥의 문지기
def demon():
    s = Statue("demon_statue", "hell", {
        "b_hi": (86, 78, 92), "b": (60, 54, 66), "b_d": (42, 37, 48), "b_dd": (26, 22, 30),
        "l_hi": (255, 196, 80), "l": (240, 116, 32), "l_d": (176, 60, 20),
        "g_hi": (250, 214, 110), "g": (214, 164, 50), "g_d": (150, 106, 30),
        "mem": (74, 32, 38), "mem_d": (52, 22, 28), "bone": (214, 204, 176), "bone_d": (170, 160, 132),
    }, seed=11)

    def stone(x, y, w, h):
        return bevel("b_hi", "b", "b_d")(x, y, w, h)

    def cracked(x, y, w, h):
        """흑암에 갈라진 용암 줄 (세로 줄과 그 가지)."""
        c = w // 2
        if w >= 6 and h >= 5:
            if x == c and 1 <= y <= h - 2:
                return "l"
            if 2 <= y <= h - 2 and abs((x - c) - (y - 2) * 0.9) < 0.5 and x > c:
                return "l_d"
            if 3 <= y <= h - 2 and abs((c - x) - (y - 3) * 0.9) < 0.5 and x < c:
                return "l_d"
        return stone(x, y, w, h)

    def gold(x, y, w, h):
        return bevel("g_hi", "g", "g_d")(x, y, w, h)

    def banded(x, y, w, h):
        if y in (1, h - 2):
            return "g"
        return stone(x, y, w, h)

    B = {"*": stone, "up": solid("b_hi"), "down": solid("b_dd")}
    BD = {"*": bevel("b", "b_d", "b_dd"), "up": solid("b"), "down": solid("b_dd")}
    CR = {"*": cracked, "up": solid("b_hi"), "down": solid("b_dd")}
    G = {"*": gold, "up": solid("g_hi"), "down": solid("g_d")}
    BAND = {"*": banded, "up": solid("b_hi"), "down": solid("b_dd")}

    # 굽은 다리: 넓적다리는 앞으로, 정강이는 뒤로, 발굽
    for sx in (1, -1):
        xc = 4.5 * sx
        s.part((xc - 2.5, 0, -3.5), (5, 3, 6.5), {"*": lambda x, y, w, h: "g" if y == 0 else "b_dd",
                                                   "up": solid("b_d"), "down": solid("b_dd")})
        s.part((xc - 2, 2.7, -5.4), (4, 8, 4), BAND, rot=(-22.5, "x", (xc, 10.7, -3.4)))
        s.part((xc - 2.5, 10, -2.5), (5, 9, 5), CR, rot=(22.5, "x", (xc, 19, 0)))
    # 허리: 골반, 띠, 앞뒤로 늘어진 천 (용암 테)
    s.part((-6.5, 16, -3.5), (13, 5, 7), B)

    def cloth(x, y, w, h):
        if y >= h - 1:
            return "l_d"
        if x in (0, w - 1):
            return "mem_d"
        return "mem" if x % 3 else "mem_d"
    s.part((-3.5, 8, -4.25), (7, 10, 0.75), {"*": cloth, "up": solid("mem"), "down": solid("l_d")})
    s.part((-3.5, 9, 3.5), (7, 9, 0.75), {"*": cloth, "up": solid("mem"), "down": solid("l_d")})
    s.part((-7, 19, -4), (14, 3, 8), {"*": lambda x, y, w, h: "g" if y == 1 else "b_d", "up": solid("b"), "down": solid("b_dd")})
    s.part((-2, 18.5, -4.5), (4, 4, 0.5), {"*": solid("g_d"), "north": gold})
    # 배, 가슴 (용암 줄), 어깨
    s.part((-6, 22, -3.5), (12, 4, 7), {**B, "north": lambda x, y, w, h: "b_d" if y == 2 or x == w // 2 else stone(x, y, w, h)})
    s.part((-8, 26, -4.5), (16, 8, 9), CR)
    s.part((-9, 33, -4), (18, 3, 8), B)
    # 어깨 갑옷 + 바깥으로 기운 가시 둘씩
    for sx in (1, -1):
        x0 = 8 if sx > 0 else -14
        s.part((x0, 30, -4.5), (6, 5, 9), {"*": lambda x, y, w, h: "l" if y == h - 1 else stone(x, y, w, h),
                                            "up": solid("b_hi"), "down": solid("b_dd")})
        for z in (-3, 0.5):
            s.part((x0 + 2, 35, z), (2, 4.5, 2), B, rot=(-22.5 * sx, "z", (x0 + 3, 35, z + 1)))
    # 오른팔: 앞으로 굽혀 삼지창을 쥔다
    s.part((9, 22, -2.5), (5, 9, 5), CR)
    s.part((9.25, 14.5, -2.25), (4.5, 8, 4.5), BAND, rot=(45, "x", (11.5, 22.5, 0)))
    s.part((9, 15, -8.5), (5, 4.5, 5), BD)
    # 삼지창 (오른손이 쥔 채 땅에 짚음)
    s.part((10.75, 0, -6.75), (1.5, 39, 1.5), {"*": lambda x, y, w, h: "b_dd" if (y // 3) % 2 else "b_d",
                                               "up": solid("b_d"), "down": solid("b_dd")})
    for y in (6, 28):
        s.part((10.5, y, -7), (2, 1, 2), G)
    s.part((8.5, 38, -7.25), (6, 1.5, 2), G)
    s.part((10.75, 39.5, -6.75), (1.5, 7, 1.5), B)
    s.part((11, 46.5, -6.5), (1, 1.5, 1), G)
    for x in (8.5, 13):
        s.part((x, 39.5, -6.75), (1.5, 5, 1.5), B)
        s.part((x + 0.25, 44.5, -6.5), (1, 1.5, 1), G)
    # 왼팔: 늘어뜨린 채 주먹, 금 팔찌
    s.part((-14, 22, -2.5), (5, 9, 5), CR)
    s.part((-14.5, 14, -3), (5.5, 8, 6), BAND)
    s.part((-15, 17, -3.5), (6.5, 2, 7), G)
    s.part((-14.25, 10, -2.75), (5, 4.5, 5.5), BD)
    # 목과 머리: 이마 턱, 움푹한 눈 (어두운 홈, 빛나지 않음), 주둥이, 엄니
    s.part((-3, 34, -4), (6, 3, 5), B)

    def face(x, y, w, h):
        if y == 3 and (1 <= x <= 3 or w - 4 <= x <= w - 2):
            return "b_dd"                                        # 움푹한 눈 홈
        if y == 2 and 1 <= x <= w - 2:
            return "b_d"
        return stone(x, y, w, h)
    s.part((-4.5, 35, -7), (9, 8, 8), {**B, "north": face})

    def snout(x, y, w, h):
        if y == h - 1:
            return "b_dd"                                        # 다문 입 줄
        return bevel("b", "b_d", "b_dd")(x, y, w, h)
    s.part((-3.5, 35, -9.5), (7, 3.5, 2.5), {"*": snout, "up": solid("b"), "down": solid("b_dd")})
    s.part((-5, 40.5, -7.75), (10, 1.5, 2), {"*": solid("b_hi"), "down": solid("b_dd")})
    for x in (-4.25, 3.25):                                      # 엄니: 주둥이 양옆 아래에서 위로
        s.part((x, 34.25, -9.25), (1, 2.5, 1), {"*": solid("bone_d"), "up": solid("bone"), "down": solid("bone_d")})
    # 뿔: 옆으로 뻗었다가 위로 (두 마디 + 끝)
    for sx in (1, -1):
        HORN = {"*": lambda x, y, w, h: "bone_d" if y in (1, 3) else "bone", "up": solid("bone"), "down": solid("bone_d")}
        s.part((3.5 * sx - 1.5, 41, -4.5), (3, 5, 3), HORN, rot=(-45 * sx, "z", (5 * sx, 41, -3)))
        hx = 5 * sx + 5 * 0.7071 * sx
        s.part((hx - 1.25, 44.5, -4.25), (2.5, 3, 2.5), HORN, rot=(-22.5 * sx, "z", (hx, 44.5, -3)))
        tx = hx + 3 * 0.3827 * sx
        s.part((tx - 0.5, 47.25, -3.5), (1, 0.75, 1), {"*": solid("bone")})
    # 등 가시 셋 (뒤로 기움)
    for y in (24, 28, 32):
        s.part((-0.75, y, 4.25), (1.5, 3, 2.5), B, rot=(22.5, "x", (0, y, 5.5)))
    # 꼬리: 뒤로 뻗어 땅에 닿는 세 마디 + 가래 모양 끝
    s.part((-1.25, 13, 3.5), (2.5, 2.5, 6), CR, rot=(22.5, "x", (0, 15, 3.5)))
    s.part((-1, 10.5, 8.5), (2, 2, 6), B, rot=(45, "x", (0, 11.5, 8.5)))
    s.part((-0.75, 6.5, 12.5), (1.5, 1.5, 6), B, rot=(45, "x", (0, 7.25, 12.5)))

    def spade(x, y, front):
        if abs(x) + abs(y - 2.0) * 1.2 > 2.4:
            return CLEAR
        return "l" if abs(x) < 0.5 else ("b" if front else "b_d")
    s.part((-2.5, 0.5, 16.75), (5, 3, 0), plane_front(-2.5, 3.5, spade))

    # 박쥐 날개: 팔뼈(어깨 -> 손목)와 세 손가락뼈 사이 막. 바깥이 뒤로 22.5도
    P0, W = (0, 34), (10, 46)
    T1, T2, T3, T4 = (19, 40), (18, 26), (11, 17), (3, 23)

    def mid(a, b, pull=0.28):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        return mx + (W[0] - mx) * pull, my + (W[1] - my) * pull
    POLY = [P0, W, T1, mid(T1, T2), T2, mid(T2, T3), T3, mid(T3, T4), T4]

    def wing(sign):
        def fn(x, y, front):
            u = sign * x - 4
            if not in_poly(u, y, POLY) and seg_dist(u, y, *P0, *W) > 0.9:
                return CLEAR
            if seg_dist(u, y, *P0, *W) < 0.9:
                return "b_hi" if front else "b"                  # 팔뼈
            for t in (T1, T2, T3):
                if seg_dist(u, y, *W, *t) < 0.55:
                    return "b" if front else "b_d"               # 손가락뼈
            return "mem" if front else "mem_d"
        return fn
    for sign in (1, -1):
        x0 = 4 if sign > 0 else -23
        for z in (5.0, 5.6):
            s.part((x0, 16, z), (19, 31, 0), plane_front(x0, 47, wing(sign)),
                   rot=(-22.5 * sign, "y", (4 * sign, 34, 5.3)))
    return s


def main():
    heaven_rp = os.path.join(ROOT, "dimension-heaven", "resourcepack")
    hell_rp = os.path.join(ROOT, "structure-nether-temple", "resourcepack")
    angel().write(heaven_rp, os.path.join(ROOT, "dimension-heaven"))
    demon().write(hell_rp, os.path.join(ROOT, "structure-nether-temple"))
    # 리소스팩 zip 다시 묶기
    sys.path.insert(0, os.path.join(ROOT, "dimension-heaven"))
    sys.path.insert(0, os.path.join(ROOT, "structure-nether-temple"))
    import make_portal_pack
    make_portal_pack.build()
    import make_hell_temple
    make_hell_temple.zip_resourcepack()


if __name__ == "__main__":
    main()
