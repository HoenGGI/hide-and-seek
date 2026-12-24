"""태양 대신전의 모양 (65 x 89, 높이 약 66). 앞은 +z(남쪽). 게임에서는 무작위로 돌아가 놓인다.

  땅(G)          돌마당, 낮은 담, 앞마당 거울못 둘
  첫째 단 (+4)    석상 둘, 오벨리스크 넷, 화단, 폭포가 떨어지는 못
  둘째 단 (+8)    겹기둥 회랑이 두른 본당, 구리 박공지붕
  본당 뒤쪽       반지름 10 짜리 구리 돔, 꼭대기에 태양 고리
  단 속           제단 뒤 계단으로 내려가는 보물방

땅 밑으로 G 칸만큼 기초가 있어서 비탈에 놓여도 바닥이 뜨지 않는다.
"""

import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
for p in ("spawn-village", "spawn-castle"):
    sys.path.insert(0, os.path.join(ROOT, p))
import detail as D  # noqa: E402
import galaxy_altar as GA  # noqa: E402
import make_village as V  # noqa: E402
from detail import OPP, VEC, put  # noqa: E402
from make_village import AIR, GRASS, HANG, LANTERN, WATER, Build, fence, log, mc, pane, slab, stair  # noqa: E402

G = 10                                                   # 땅 높이 (이 아래는 기초)
W, L, H = 65, 89, G + 72
CX, DZ = 32, 30                                          # 남북 가운데 줄, 돔 한가운데 z
T1, T2 = G + 4, G + 8                                    # 첫째 단, 둘째 단 바닥
ALTAR = (CX, T2 + 4, DZ)                                 # 은하 제단 고리의 맨 아래 칸
GATES = {"north": [CX], "south": [CX], "west": [22, 64], "east": [22, 64]}   # 마을 길이 이어지는 곳

SS, CS, QZ, QP = mc("smooth_sandstone"), mc("cut_sandstone"), mc("smooth_quartz"), log("quartz_pillar")
CHS, QB, CHQ = mc("chiseled_sandstone"), mc("quartz_bricks"), mc("chiseled_quartz_block")
CU, CUB, GOLD, SUN = mc("waxed_cut_copper"), mc("waxed_copper_block"), mc("gold_block"), log("ochre_froglight")
YEL = mc("yellow_concrete")                             # 멀리서 금처럼 보이는 자리 (진짜 금은 몇 개만)
CHC = mc("waxed_chiseled_copper")
FIRE = mc("campfire", facing="south", lit=True, signal_fire=False, waterlogged=False)
FALL = mc("water", level=8)
CHAIN = mc("iron_chain", axis="y", waterlogged=False)
SWALL = mc("sandstone_wall", up=True, east="none", west="none", north="none", south="none", waterlogged=False)
LEAF = [mc(n + "_leaves", persistent=True, distance=1, waterlogged=False) for n in ("azalea", "flowering_azalea", "jungle")]
VINE = {f: mc("vine", up=False, **{d: d == f for d in VEC}) for f in VEC}
QS, SST, CUS = "smooth_quartz", "smooth_sandstone", "waxed_cut_copper"


def ring(self, x0, y, z0, x1, z1, st):
    self.fill(x0, y, z0, x1, y, z0, st)
    self.fill(x0, y, z1, x1, y, z1, st)
    self.fill(x0, y, z0, x0, y, z1, st)
    self.fill(x1, y, z0, x1, y, z1, st)


Build.ring = ring


def chest(t, x, y, z, facing, table):
    t.set(x, y, z, mc("chest", facing=facing, type="single", waterlogged=False), {"id": "minecraft:chest", "LootTable": table})


def disc(t, cx, cz, y, r, st):
    for x in range(int(cx - r), int(cx + r) + 1):
        for z in range(int(cz - r), int(cz + r) + 1):
            d = math.hypot(x - cx, z - cz)
            if d <= r + 0.3:
                s = st(x, z, d) if callable(st) else st
                if s:
                    t.set(x, y, z, s)


def brazier(t, x, y, z, h=2):
    """돌기둥 위 구리 화로. y: 바닥 위 첫 칸"""
    t.set(x, y, z, CHS)
    t.fill(x, y + 1, z, x, y + h - 1, z, QP)
    t.set(x, y + h, z, CUB)
    for f, (dx, dz) in VEC.items():
        t.set(x + dx, y + h, z + dz, stair(CUS, OPP[f], "top"))
        put(t, x + dx, y, z + dz, stair(SST, OPP[f]))
    t.set(x, y + h + 1, z, FIRE)


def column(t, x, z, y0, y1):
    """다섯 칸짜리 십자 기둥: 넓은 받침과 벌어진 머리"""
    D.stair_ring(t, x - 1, y0, z - 1, x + 1, z + 1, QS)
    t.set(x, y0, z, QZ)
    for dx, dz in [(0, 0)] + list(VEC.values()):
        t.fill(x + dx, y0 + (1 if (dx or dz) else 0), z + dz, x + dx, y1 - 1, z + dz, QP)
        t.set(x + dx, y0, z + dz, QZ)
    for f, (dx, dz) in VEC.items():
        put(t, x + 2 * dx, y0, z + 2 * dz, slab(QS))
    t.fill(x - 1, y1, z - 1, x + 1, y1, z + 1, QZ)
    t.set(x, y1 - 1, z, QP)
    for dx in (-1, 1):
        for dz in (-1, 1):
            t.set(x + dx, y1 - 1, z + dz, stair(QS, "west" if dx > 0 else "east", "top"))
            t.b.pop((x + dx, y0, z + dz), None)
            t.set(x + dx, y0, z + dz, slab(QS))


def dome(t, cx, cz, y0, R, h, mat, rib=None, ribs=8, th=1.6):
    """반 칸 단위로 깎은 매끈한 돔. rib: 갈비 블록"""
    prof = lambda r, RR, hh: hh * max(0.0, 1 - (r / RR) ** 2.1) ** 0.56 if r < RR else -1
    for x in range(cx - R - 1, cx + R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            r = math.hypot(x - cx, z - cz)
            top = prof(r, R + 0.5, h)
            if top < 0:
                continue
            low = max(0, prof(r, R + 0.5 - th, h - th))
            a = math.atan2(z - cz, x - cx) / (2 * math.pi) * ribs
            on = rib and abs(a - round(a)) * 2 * math.pi / ribs * r < 0.62 and r > 1
            n = round(top * 2)
            for y in range(int(low), n // 2):
                t.set(x, y0 + y, z, rib[0] if on else mat(y / h, x, z)[0])
            if n % 2:
                t.set(x, y0 + n // 2, z, slab(rib[1] if on else mat(top / h, x, z)[1]))


def copper(noise):
    """구리 지붕: 덩어리로 색이 조금씩 바랜다"""
    def f(u, x, z):
        k = "waxed_exposed_cut_copper" if noise(x, 0, z) > 0.6 + u * 0.35 else "waxed_cut_copper"
        return mc(k), k
    return f


def sun_face(t, cx, y, z, r, half=False, rays=True):
    """벽에 새긴 태양: 빛나는 가운데, 구리 고리, 뻗는 빛살"""
    for x in range(cx - r - 3, cx + r + 4):
        for yy in range(y if half else y - r - 3, y + r + 4):
            d = math.hypot(x - cx, yy - y)
            a = math.degrees(math.atan2(yy - y, x - cx)) % 45
            st = SUN if d < r - 1.6 else YEL if d < r - 0.7 else CUB if d <= r + 0.3 else None
            if st is None and rays and d <= r + 2.6 and min(a, 45 - a) * d * 0.01745 < 0.55:
                st = CU
            if st:
                t.set(x, yy, z, st)


def guardian(t, x, y, z):
    """태양 수호자 석상 (키 약 19): 두건 쓴 얼굴, 긴 옷, 두 손으로 짚은 큰 검, 머리 뒤 해무리"""
    P = lambda a, b, c, st: t.set(x + a, y + b, z + c, st)
    t.fill(x - 4, y, z - 3, x + 4, y, z + 3, CS)                             # 받침
    D.stair_ring(t, x - 4, y + 1, z - 3, x + 4, z + 3, SST)
    t.fill(x - 3, y + 1, z - 2, x + 3, y + 2, z + 2, CHS)
    for a in (-3, 3):
        for c in (-2, 2):
            t.fill(x + a, y + 1, z + c, x + a, y + 2, z + c, QP)
    D.stair_ring(t, x - 4, y + 3, z - 3, x + 4, z + 3, QS, "top")
    t.fill(x - 3, y + 3, z - 2, x + 3, y + 3, z + 2, QZ)
    b = 4
    for q in range(10):                                                      # 옷: 밑이 퍼지고 세로 주름이 있다
        w = 2 if q < 7 else 1
        for a in range(-w, w + 1):
            for c in range(-1, 2):
                if abs(a) == 2 and c and q >= 4:
                    continue
                P(a, b + q, c, QP if a % 2 else QZ)
    for a in range(-2, 3):
        P(a, b, 2, stair(QS, "north"))
        P(a, b, -2, stair(QS, "south"))
    P(-3, b, 0, stair(QS, "east"))
    P(3, b, 0, stair(QS, "west"))
    for a in range(-2, 3):                                                   # 허리띠
        P(a, b + 7, 1, CU if abs(a) < 2 else stair(CUS, "north"))
    for q in range(8, 12):                                                   # 가슴, 어깨
        for a in range(-2, 3):
            for c in range(-1, 2):
                if not (abs(a) == 2 and c and q < 10):
                    P(a, b + q, c, QZ)
    for c in range(-1, 2):
        for m, f in ((-3, "east"), (3, "west")):
            P(m, b + 11, c, stair(CUS, f))
            P(m, b + 10, c, CU if c == 0 else stair(CUS, "south" if c < 0 else "north", "top"))
    for m, f in ((-1, "east"), (1, "west")):                                 # 팔: 어깨에서 가운데 손잡이로
        P(3 * m, b + 9, 0, QP)
        P(3 * m, b + 8, 0, stair(QS, f, "top"))
        P(3 * m, b + 8, 1, QZ)
        P(2 * m, b + 8, 1, QZ)
        P(2 * m, b + 8, 2, stair(QS, "north", "top"))
        P(m, b + 8, 2, QZ)
    P(0, b + 10, 2, SUN)                                                     # 가슴의 해
    P(0, b + 9, 2, stair(CUS, "north", "top"))
    P(-1, b + 10, 2, stair(CUS, "east"))
    P(1, b + 10, 2, stair(CUS, "west"))
    P(0, b + 11, 2, slab(CUS))
    for q in range(0, 6):                                                    # 검
        P(0, b + q, 3, CUB if q else SWALL)
    P(0, b + 6, 3, GOLD)
    P(-1, b + 6, 3, stair(CUS, "east", "top"))
    P(1, b + 6, 3, stair(CUS, "west", "top"))
    P(0, b + 7, 3, SWALL)
    P(0, b + 8, 3, SWALL)
    t.set(x, y + 3, z + 3, QZ)
    t.fill(x - 1, y + b + 12, z - 1, x + 1, y + b + 15, z + 1, QZ)           # 머리와 두건
    for q in range(12, 16):
        for m, f in ((-2, "east"), (2, "west")):
            P(m, b + q, 0, QP if q < 15 else stair(QS, f))
            P(m, b + q, -1, QZ if q < 15 else stair(QS, f))
    P(0, b + 13, 1, SS)
    for a in (-1, 1):                                                        # 눈썹 그늘만 있고 빛나지 않는다
        P(a, b + 13, 1, SS)
        P(a, b + 14, 1, CHQ)
        P(a, b + 12, 1, SS)
    P(0, b + 14, 1, SS)
    P(0, b + 13, 2, stair(SST, "north", "top"))
    P(0, b + 12, 1, SS)
    for a in (-1, 0, 1):
        P(a, b + 15, 2, stair(CUS, "north", "top"))
    D.stair_ring(t, x - 1, y + b + 16, z - 1, x + 1, z + 1, QS)
    t.set(x, y + b + 16, z, CU)
    t.set(x, y + b + 17, z, slab(CUS))
    for a in range(-6, 7):                                                   # 해무리: 가는 고리 하나와 짧은 빛살
        for q in range(-6, 7):
            r = math.hypot(a, q)
            if 3.6 < r < 4.6:
                P(a, b + 14 + q, -2, CU)
            elif 4.6 <= r < 6.3 and (a == 0 or q == 0 or (abs(a) == abs(q) and r < 6)) and q > -4:
                P(a, b + 14 + q, -2, CUB)
            elif 1.5 < r <= 3.6 and q == 0:
                P(a, b + 14 + q, -2, CUB)


def obelisk(t, x, z, y, h):
    t.fill(x - 2, y, z - 2, x + 2, y, z + 2, CS)
    D.stair_ring(t, x - 2, y + 1, z - 2, x + 2, z + 2, SST)
    t.fill(x - 1, y + 1, z - 1, x + 1, y + 3, z + 1, SS)
    for f, (dx, dz) in VEC.items():
        t.set(x + dx, y + 2, z + dz, CHS)
    for q in range(4, h):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                corner = dx and dz
                if corner and q > h * 0.55:
                    continue
                t.set(x + dx, y + q, z + dz, SS if q % 5 or corner else CHS)
    D.stair_ring(t, x - 1, y + h, z - 1, x + 1, z + 1, CUS)
    t.set(x, y + h, z, CU)
    t.set(x, y + h + 1, z, GOLD)
    t.set(x, y + h + 2, z, mc("lightning_rod", facing="up", powered=False, waterlogged=False))


def podium(t, x0, x1, z0, z1, y0, y1):
    """기단 한 단: 벽기둥, 안으로 들어간 판, 위아래 띠. 바깥 벽 자리가 x0..x1, z0..z1"""
    t.fill(x0 + 1, y0, z0 + 1, x1 - 1, y1, z1 - 1, SS)
    for y in range(y0, y1 + 1):
        t.ring(x0, y, z0, x1, z1, CS)
    # 벽기둥 (네 칸마다 한 칸 내밀기), 밑단과 윗단
    D.stair_ring(t, x0 - 1, y0, z0 - 1, x1 + 1, z1 + 1, SST)
    D.stair_ring(t, x0 - 1, y1, z0 - 1, x1 + 1, z1 + 1, QS, "top")
    for x in range(x0, x1 + 1):
        if (x - x0) % 4 == 0:
            for z in (z0 - 1, z1 + 1):
                t.fill(x, y0, z, x, y1 - 1, z, SS)
                t.set(x, y1, z, QZ)
    for z in range(z0, z1 + 1):
        if (z - z0) % 4 == 0:
            for x in (x0 - 1, x1 + 1):
                t.fill(x, y0, z, x, y1 - 1, z, SS)
                t.set(x, y1, z, QZ)
    for x in range(x0, x1 + 1):                                              # 윗면 테두리
        for z in (z0, z1):
            t.set(x, y1, z, QZ)
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            t.set(x, y1, z, QZ)


def steps(t, xa, xb, z, y0, n, face="south", carpet=True):
    """n 단 계단. face 쪽으로 내려간다. z: 맨 아랫단의 자리(face 가 동서면 x). 양옆은 낮은 담."""
    for i in range(n):
        for a in range(xa, xb + 1):
            v = z - i if face in ("south", "east") else z + i
            p = (a, v) if face in ("south", "north") else (v, a)
            t.fill(p[0], y0, p[1], p[0], y0 + i, p[1], SS)
            edge = a in (xa, xb)
            mid = abs(a - (xa + xb) / 2) <= (xb - xa) / 2 - 3 and carpet
            t.set(p[0], y0 + i, p[1], QZ if edge else stair(CUS if mid and abs(a - (xa + xb) / 2) == (xb - xa) / 2 - 3 else QS if mid else SST, OPP[face]))
            t.fill(p[0], y0 + i + 1, p[1], p[0], y0 + i + 6, p[1], AIR)
            if edge:
                t.set(p[0], y0 + i + 1, p[1], slab(QS))


# ================================================================ 짓기
def temple():
    t = Build(W, H, L)
    n1, n2 = D.Noise(t.size, 5, 21), D.Noise((W, 1, L), 4, 22)
    roof = copper(D.Noise((W, 1, L), 6, 23))

    # ---- 기초와 마당
    for x in range(W):
        for z in range(L):
            rim = x in (0, W - 1) or z in (0, L - 1)
            for y in range(G):
                inset = (G - 1 - y) // 4
                if min(x, z, W - 1 - x, L - 1 - z) >= inset and (min(x, z, W - 1 - x, L - 1 - z) < inset + 4 or y >= G - 2):
                    t.set(x, y, z, CS if rim else mc("sandstone"))
            v = n2(x, 0, z)
            t.set(x, G, z, SS if v < 0.45 else CS if v < 0.62 else mc("sandstone"))
    for x in range(CX - 4, CX + 5):                                          # 앞마당 큰길
        for z in range(71, L):
            t.set(x, G, z, QZ if abs(x - CX) == 4 else CU if abs(x - CX) == 3 else QB if (z % 4 == 0 or x == CX) else SS)

    # ---- 낮은 담과 문
    gate = lambda x, z: (z in (0, L - 1) and abs(x - CX) <= (4 if z else 2)) or (x in (0, W - 1) and any(abs(z - g) <= 2 for g in GATES["west"]))
    for x in range(W):
        for z in range(L):
            if (x in (0, W - 1) or z in (0, L - 1)) and not gate(x, z):
                k = (x if z in (0, L - 1) else z)
                near = any(gate(x + a, z + b) for a, b in VEC.values() if 0 <= x + a < W and 0 <= z + b < L)
                corner = x in (0, W - 1) and z in (0, L - 1)
                if near or corner or k % 8 == 4:
                    t.fill(x, G + 1, z, x, G + 2, z, SS)
                    t.set(x, G + 3, z, CHS if near or corner else slab(QS))
                    if near or corner:
                        t.set(x, G + 4, z, LANTERN)
                else:
                    t.set(x, G + 1, z, CS)
                    t.set(x, G + 2, z, slab(SST))

    # ---- 첫째 단, 둘째 단
    podium(t, 6, 58, 5, 69, G + 1, T1)
    podium(t, 14, 50, 9, 58, T1 + 1, T2)
    for x in range(5, 60):                                                   # 단 위 바닥 무늬
        for z in range(5, 70):
            if t.get(x, T1, z) == SS and not (14 <= x <= 50 and 9 <= z <= 58):
                t.set(x, T1, z, CS if n2(x, 0, z) > 0.6 else SS)
    steps(t, 22, 42, 74, G + 1, 4)
    steps(t, 24, 40, 63, T1 + 1, 4)
    t.fill(22, T1, 70, 42, T1, 70, QZ)
    t.fill(24, T2, 59, 40, T2, 59, QZ)
    for face, z0 in (("west", 1), ("east", 63)):                             # 옆 계단
        steps(t, DZ - 4, DZ + 4, z0 + (1 if face == "west" else -1), G + 1, 4, face, False)
        steps(t, DZ - 3, DZ + 3, 10 if face == "west" else 54, T1 + 1, 4, face, False)
        x = 13 if face == "west" else 51
        t.fill(x, T2, DZ - 3, x, T2, DZ + 3, QZ)
    steps(t, CX - 4, CX + 4, 1, G + 1, 4, "north", False)
    t.fill(CX - 4, T1, 4, CX + 4, T1, 5, QZ)

    # ---- 회랑: 기둥 두 줄(앞뒤), 옆 한 줄
    y0, y1 = T2 + 1, T2 + 13
    xs, zs = [17, 23, 29, 35, 41, 47], [12, 18, 24, 30, 36, 42, 48, 54]
    t.fill(16, T2, 11, 48, T2, 55, QB)
    for x in xs:
        for z in zs:
            if x in (17, 47) or z in (12, 54):
                column(t, x, z, y0, y1)
    # 들보 띠 (세 칸) + 덴틸
    for y in range(y1 + 1, y1 + 4):
        m = QZ if y != y1 + 2 else SS
        for x in range(16, 49):
            for z in (11, 12, 13, 53, 54, 55):
                t.set(x, y, z, m)
        for z in range(11, 56):
            for x in (16, 17, 18, 46, 47, 48):
                t.set(x, y, z, m)
    t.fill(19, y1 + 3, 14, 45, y1 + 3, 52, QZ)                               # 회랑 천장
    for x in range(16, 49):
        for z, f in ((10, "south"), (56, "north")):
            if (x - 17) % 6 in (2, 3, 4) or (x - 17) % 6 == 0:
                t.set(x, y1 + 2, z, stair(CUS, f, "top") if (x - 17) % 6 == 0 else mc("cut_sandstone_slab", type="top", waterlogged=False))
    for z in range(11, 56):
        for x, f in ((15, "east"), (49, "west")):
            if (z - 12) % 6 in (0, 2, 3, 4):
                t.set(x, y1 + 2, z, stair(CUS, f, "top") if (z - 12) % 6 == 0 else mc("cut_sandstone_slab", type="top", waterlogged=False))
    D.stair_ring(t, 15, y1 + 3, 10, 49, 56, QS, "top")

    # ---- 본당 벽
    c0, c1, w0, w1 = 21, 43, 18, 50                                          # x, z 벽 자리
    for y in range(y0, y1 + 3):
        for x in range(c0, c1 + 1):
            for z in (w0, w1):
                t.set(x, y, z, SS)
        for z in range(w0, w1 + 1):
            for x in (c0, c1):
                t.set(x, y, z, SS)
    t.fill(c0 + 1, y0, w0 + 1, c1 - 1, y1 + 2, w1 - 1, AIR)
    for z in range(w0, w1 + 1, 4):                                           # 벽기둥과 창
        for x, o, f in ((c0, -1, "east"), (c1, 1, "west")):
            t.fill(x + o, y0, z, x + o, y1 + 1, z, QP)
            t.set(x + o, y0, z, CHQ)
            t.set(x + o, y1 + 1, z, CHQ)
            if z + 2 < w1:
                g = pane("yellow_stained_glass_pane")
                t.fill(x, y0 + 3, z + 1, x, y0 + 8, z + 3, pane("orange_stained_glass_pane"))
                t.fill(x, y0 + 4, z + 2, x, y0 + 9, z + 2, g)
                t.set(x, y0 + 9, z + 1, stair(QS, "north", "top"))
                t.set(x, y0 + 9, z + 3, stair(QS, "south", "top"))
                for q in (1, 2, 3):
                    t.set(x + o, y0 + 2, z + q, stair(QS, f, "top"))
                    put(t, x + o, y0 + 10, z + q, stair(CUS, f, "top"))
    for x in range(c0, c1 + 1):                                              # 벽 밑단
        for z, o in ((w0, -1), (w1, 1)):
            put(t, x, y0, z + o, stair(SST, "south" if o < 0 else "north"))
    for z in range(w0, w1 + 1):
        for x, o in ((c0, -1), (c1, 1)):
            put(t, x + o, y0, z, stair(SST, "east" if o < 0 else "west"))
    # 큰 문: 겹겹이 물러나는 아치
    for x in range(CX - 5, CX + 6):
        for y in range(y0, y0 + 13):
            a, b = abs(x - CX), y - y0
            r = math.hypot(a, max(0, b - 7))
            if r <= 2.4:
                for z in (w1 - 1, w1, w1 + 1):
                    t.set(x, y, z, AIR)
            elif r <= 3.5:
                t.set(x, y, w1, QP if b < 7 else QZ)
                t.set(x, y, w1 + 1, AIR)
            elif r <= 4.5:
                t.set(x, y, w1 + 1, QP if b < 7 else CU if b < 12 else CHC)
            elif r <= 5.5 and b < 12:
                t.set(x, y, w1 + 1, QZ)
    for x in (CX - 8, CX + 8):                                               # 문 옆 태양 휘장
        t.fill(x - 1, y0 + 4, w1 + 1, x + 1, y0 + 11, w1 + 1, mc("orange_wool"))
        t.fill(x, y0 + 3, w1 + 1, x, y0 + 11, w1 + 1, mc("yellow_wool"))
        t.fill(x - 2, y0 + 12, w1 + 1, x + 2, y0 + 12, w1 + 1, log("stripped_acacia_log", "x"))
        t.set(x, y0 + 8, w1 + 1, GOLD)

    # ---- 박공지붕 (반 칸 기울기)
    ry = y1 + 4
    for x in range(14, 51):
        for z in range(9, 58):
            k = 18 - abs(x - CX)
            edge = z in (9, 57)
            full, half = k // 2, k % 2
            m, s = (QZ, QS) if edge else roof(full / 9, x, z)
            if edge and full:
                t.set(x, ry + full - 1, z, m)
                if full > 1:
                    put(t, x, ry + full - 2, z, stair(QS, "west" if x < CX else "east", "top"))
            elif full:
                t.set(x, ry + full - 1, z, m)
            if half:
                t.set(x, ry + full, z, slab(s))
            for y in range(ry, ry + full - 1):
                if z in (11, 55):
                    t.set(x, y, z, SS)
                elif 11 < z < 55:
                    t.set(x, y, z, AIR)
            if abs(x - CX) % 6 == 0 and not edge and full:                   # 기왓골
                t.set(x, ry + full + half, z, slab("waxed_exposed_cut_copper"))
    for z in range(9, 58):
        t.set(CX, ry + 9, z, QZ if z % 4 == 1 else slab(QS))
    for z in (11, 55):                                                       # 박공 속 태양
        o = 1 if z == 55 else -1
        sun_face(t, CX, ry, z, 4, half=True)
        for x in range(CX - 13, CX + 14):
            if abs(x - CX) > 8:
                k = (18 - abs(x - CX)) // 2
                if k >= 3:
                    t.fill(x, ry, z, x, ry + k - 3, z, CS)
                    t.set(x, ry, z + o, slab(CUS))
    for z in (9, 57):                                                        # 지붕 귀퉁이 장식
        for x in (14, 50):
            t.set(x, ry + 0, z, QZ)
            t.set(x, ry + 1, z, CUB)
            t.set(x, ry + 2, z, slab(CUS))
        t.set(CX, ry + 9, z, CUB)
        t.set(CX, ry + 10, z, GOLD)
        t.set(CX, ry + 11, z, mc("lightning_rod", facing="up", powered=False, waterlogged=False))

    # ---- 돔: 네모에서 둥글게 (펜던티브), 북통, 돔
    R = 10
    d0 = y1 + 3
    for y in range(d0, ry + 12):
        for x in range(CX - R - 2, CX + R + 3):
            for z in range(DZ - R - 2, DZ + R + 3):
                r = math.hypot(x - CX, z - DZ)
                if r <= R - 0.6:
                    t.set(x, y, z, AIR)
                elif r <= R + 0.5:
                    t.set(x, y, z, SS)
    dy = ry + 12                                                             # 돔이 앉는 높이
    for i in range(16):                                                      # 북통 창과 기둥
        a = 2 * math.pi * i / 16
        x, z = CX + R * math.cos(a), DZ + R * math.sin(a)
        if i % 2 == 0:
            ix, iz = round(CX + (R + 1) * math.cos(a)), round(DZ + (R + 1) * math.sin(a))
            t.fill(ix, ry + 1, iz, ix, dy - 2, iz, QP)
            t.set(ix, dy - 1, iz, CHQ)
        else:
            for u in (-0.09, 0, 0.09):
                p, q = round(CX + R * math.cos(a + u)), round(DZ + R * math.sin(a + u))
                t.fill(p, ry + 6, q, p, dy - 3, q, mc("yellow_stained_glass"))
    disc(t, CX, DZ, dy - 1, R + 1.2, lambda x, z, d: None if d < R - 0.6 else QZ)
    disc(t, CX, DZ, dy, R + 2, lambda x, z, d: None if d < R - 0.6 else QZ if d < R + 0.6 else slab(QS))
    disc(t, CX, DZ, ry + 4, R + 1.2, lambda x, z, d: None if d < R - 0.6 or t.get(x, ry + 4, z) == QP else CHC if d < R + 0.6 else slab(QS, "top") if t.get(x, ry + 4, z) in (None, AIR) else None)
    dome(t, CX, DZ, dy + 1, R, 11, roof, (QZ, QS))
    ty = dy + 12                                                             # 꼭대기 등롱
    disc(t, CX, DZ, ty, 3, lambda x, z, d: QZ if d > 1 else SUN)
    for i in range(8):
        x, z = CX + round(2.3 * math.cos(i * math.pi / 4)), DZ + round(2.3 * math.sin(i * math.pi / 4))
        if i % 2 == 0:
            t.fill(x, ty + 1, z, x, ty + 4, z, QP)
        else:
            t.fill(x, ty + 1, z, x, ty + 1, z, SWALL)
    disc(t, CX, DZ, ty + 5, 3, lambda x, z, d: QZ if d < 2.5 else slab(QS, "bottom"))
    dome(t, CX, DZ, ty + 6, 2, 3, roof, th=9)
    t.set(CX, ty + 1, DZ, CUB)
    t.set(CX, ty + 2, DZ, SUN)
    # 태양 고리
    sy = ty + 16
    t.fill(CX, ty + 8, DZ, CX, sy - 6, DZ, CUB)
    for x in range(CX - 9, CX + 10):
        for y in range(sy - 9, sy + 10):
            r = math.hypot(x - CX, y - sy)
            ang = math.degrees(math.atan2(y - sy, x - CX))
            a = min(ang % 45, 45 - ang % 45) * r * 0.01745                   # 가장 가까운 빛살 축까지의 거리
            if 4.6 <= r <= 6.3:
                t.set(x, y, DZ, GOLD if a < 0.6 and r > 5.4 else CUB if r < 5.5 else CU)
            elif 6.3 < r <= (9.4 if ang % 90 in (0, 90) else 8.6) and a < 0.5:
                t.set(x, y, DZ, CU if r < 8.3 else GOLD if ang % 90 == 0 else CU)
            elif 2.2 < r < 4.6 and ang % 90 == 0:
                t.set(x, y, DZ, CUB)
            for z in range(DZ - 2, DZ + 3):
                if math.hypot(r, z - DZ) <= 2.3:
                    t.set(x, y, z, SUN)

    inside(t, y0, y1, d0)
    vault(t)
    outside(t)
    sunny(t)
    return t


def inside(t, y0, y1, d0):
    """본당 안: 태양 무늬 바닥, 안기둥, 은하 제단, 격자 천장"""
    c0, c1, w0, w1 = 22, 42, 19, 49
    for x in range(c0, c1 + 1):
        for z in range(w0, w1 + 1):
            t.set(x, T2, z, QB if (x + z) % 2 else QZ)
    for z in range(41, w1 + 3):                                              # 문에서 제단까지 융단 길
        for x in range(CX - 2, CX + 3):
            t.set(x, T2, z, CU if abs(x - CX) == 2 else mc("orange_wool") if abs(x - CX) == 1 else mc("yellow_wool"))
    def mosaic(x, z, d):
        a = math.degrees(math.atan2(z - DZ, x - CX)) % 45
        return QZ if d > 9 else CU if d > 8.2 else CUB if min(a, 45 - a) < 9 - d * 0.6 else SS
    disc(t, CX, DZ, T2, 10, mosaic)
    # 격자 천장 (돔 바깥 부분) 과 샹들리에
    for z in range(41, w1 + 1):
        for x in range(c0, c1 + 1):
            if (x - CX) % 5 == 0 or (z - 41) % 4 == 0:
                t.set(x, y1 + 2, z, log("stripped_acacia_log", "x" if (z - 41) % 4 == 0 else "z"))
    for z in range(w0, w1 + 1):                                              # 돔 네 귀퉁이를 메우는 삼각 받침
        for x in range(c0, c1 + 1):
            r = math.hypot(x - CX, z - DZ)
            if z <= 40 and r > 9.4:
                for y in range(y1 + 3 - int(min(8, (r - 9.4) * 2.2)), y1 + 3):
                    t.set(x, y, z, SS)
    for x, z in ((26, 45), (38, 45)):
        t.fill(x, y1 - 1, z, x, y1 + 1, z, CHAIN)
        t.set(x, y1 - 2, z, CUB)
        for dx, dz in VEC.values():
            t.set(x + dx, y1 - 2, z + dz, SWALL)
            t.set(x + dx, y1 - 1, z + dz, LANTERN)
        t.set(x, y1 - 3, z, HANG)
    for x in (c0 + 3, c1 - 3):                                               # 안기둥
        for z in (41, 48):
            column(t, x, z, y0, y1 + 1)
    # 제단: 세 단 둥근 단, 구리 난간, 떠 있는 태양
    for i, r in enumerate((6.4, 5.2, 4)):
        disc(t, CX, DZ, y0 + i, r, lambda x, z, d, r=r: QZ if d > r - 0.8 else SS)
    for i, r in enumerate((6, 5, 4)):
        for x in range(CX - 1, CX + 2):                                      # 앞 계단
            t.set(x, y0 + i, DZ + 7 - i, stair(QS, "north"))
            t.fill(x, y0 + i + 1, DZ + 7 - i, x, y0 + 5, DZ + 7 - i, AIR)
    ay = y0 + 3
    GA.altar(t, CX, ay, DZ, sys.modules[__name__])                           # 은하 제단 (조각을 꽂는 고리)
    for x in (CX - 3, CX + 3):
        t.set(x, ay, DZ + 1, mc("yellow_candle", candles=3, lit=True, waterlogged=False))
    for dx, dz in ((-3, -2), (3, -2), (-3, 2), (3, 2)):
        t.set(CX + dx, ay, DZ + dz, QZ)
        t.set(CX + dx, ay + 1, DZ + dz, LANTERN)
    for x in range(CX - 2, CX + 3):                                          # 사슬에 매달린 태양 구슬
        for y in range(y1 + 3, y1 + 8):
            for z in range(DZ - 2, DZ + 3):
                if math.dist((x, y, z), (CX, y1 + 5, DZ)) <= 2.3:
                    t.set(x, y, z, SUN)
    for f, (dx, dz) in VEC.items():
        t.set(CX + 3 * dx, y1 + 5, DZ + 3 * dz, GOLD)
    t.fill(CX, y1 + 8, DZ, CX, y1 + 26, DZ, CHAIN)
    # 신도 자리
    for z in range(42, 48, 2):
        for a, b in ((27, 29), (35, 37)):
            for x in range(a, b + 1):
                t.set(x, y0, z, stair("acacia", "south"))
    # 벽을 따라 놓인 화로, 제물 탁자, 책장
    for x in (c0 + 1, c1 - 1):
        for z in (23, 37):
            brazier(t, x + (1 if x < CX else -1), y0, z, 2)
    for z in range(28, 33):
        for x, f in ((c0, "east"), (c1, "west")):
            t.fill(x, y0, z, x, y0 + 1, z, mc("bookshelf"))
            t.set(x, y0 + 2, z, slab("acacia"))
    chest(t, c0, y0, 26, "east", "relic:chests/sun_temple_small")
    chest(t, c1, y0, 34, "west", "relic:chests/sun_temple_small")
    for x, f in ((c0, "east"), (c1, "west")):
        t.set(x, y0, 40, mc("lectern", facing=f, has_book=False, powered=False))
    # 뒷벽: 은하 제단 뒤로 퍼지는 후광 (가운데는 비워 제단이 또렷하게)
    for x in range(c0, c1 + 1):
        for y in range(y0, y0 + 17):
            d = math.hypot(x - CX, y - (y0 + 6))
            a = math.degrees(math.atan2(y - (y0 + 6), x - CX)) % 45
            st = YEL if 5.4 <= d < 6.4 else CUB if 6.4 <= d < 7.3 else CU if 7.3 <= d < 10 and min(a, 45 - a) * d * 0.01745 < 0.55 else None
            if st and t.get(x, y, w0 - 1) not in (None, AIR):
                t.set(x, y, w0 - 1, st)
    for x in (CX - 9, CX + 9):
        t.fill(x - 1, y0 + 4, w0, x + 1, y0 + 10, w0, mc("orange_wool"))
        t.fill(x, y0 + 3, w0, x, y0 + 10, w0, mc("yellow_wool"))
        t.fill(x - 1, y0 + 11, w0, x + 1, y0 + 11, w0, log("stripped_acacia_log", "x"))


def vault(t):
    """제단 뒤 바닥 구멍에서 계단으로 내려가는 보물방"""
    lo = G + 1                                                               # 보물방 바닥
    t.fill(24, lo, 18, 40, T2 - 1, 38, CS)
    t.fill(26, lo + 1, 24, 38, T2 - 1, 36, AIR)
    t.fill(25, lo, 23, 39, lo, 37, QB)
    for i in range(7):                                                       # 계단: 동쪽으로 내려간다
        x = 27 + i
        for z in (20, 21):
            t.fill(x, T2 - i, z, x, T2 + 2 if i < 4 else T2 - 1, z, AIR)
            t.fill(x, T2 - i + 0, z, x, T2 - i + 0, z, stair(SST, "west"))
            t.fill(x, lo, z, x, T2 - i - 1, z, SS)
    t.fill(34, lo + 1, 20, 37, lo + 3, 21, AIR)
    t.fill(34, lo + 1, 22, 36, lo + 3, 23, AIR)
    t.set(37, lo + 1, 20, LANTERN)
    for x in range(26, 32):                                                  # 구멍 둘레 난간
        for z in (19, 22):
            if t.get(x, T2 + 1, z) in (None, AIR):
                t.set(x, T2 + 1, z, SWALL)
    for z in (20, 21):
        t.set(31, T2 + 1, z, SWALL)
        t.set(26, T2 + 1, z, AIR)
    for x in (27, 37):                                                       # 기둥, 바닥 태양, 보물
        for z in (25, 35):
            t.fill(x, lo + 1, z, x, T2 - 1, z, QP)
            t.set(x, lo + 1, z, CHQ)
    for y, m in ((lo + 1, CHS), (T2 - 1, CU)):
        for x in range(25, 40):
            for z in (23, 37):
                if t.get(x, y, z) == CS:
                    t.set(x, y, z, m)
        for z in range(23, 38):
            for x in (25, 39):
                t.set(x, y, z, m)
    for z in (27, 33):
        for x in (25, 39):
            t.set(x, lo + 3, z, SUN)
            t.set(x, lo + 4, z, CHC)
            t.set(x, lo + 2, z, CHC)
    sun_face(t, CX, lo + 4, 37, 2, rays=False)
    disc(t, CX, DZ, lo, 4, lambda x, z, d: SUN if d < 1 else CU if d > 3.2 else CUB if (x == CX or z == DZ) else SS)
    t.fill(CX - 1, lo + 1, 35, CX + 1, lo + 1, 36, QZ)
    t.fill(CX - 1, lo + 1, 34, CX + 1, lo + 1, 34, stair(QS, "south"))
    chest(t, CX, lo + 2, 36, "north", "relic:chests/sun_temple")
    for x in (CX - 1, CX + 1):
        t.set(x, lo + 2, 36, mc("decorated_pot", facing="north", cracked=False, waterlogged=False))
    chest(t, 26, lo + 1, 30, "east", "relic:chests/sun_temple_small")
    chest(t, 38, lo + 1, 30, "west", "relic:chests/sun_temple_small")
    for x, z in ((26, 28), (26, 32), (38, 28), (38, 32), (29, 36), (35, 36)):
        t.set(x, lo + 1, z, mc("decorated_pot", facing="north", cracked=False, waterlogged=False))
    for x in (29, 35):
        for z in (28, 32):
            t.set(x, T2 - 1, z, HANG)


def outside(t):
    # ---- 석상, 오벨리스크, 화로
    guardian(t, 15, T1 + 1, 64)
    guardian(t, 49, T1 + 1, 64)
    for x in (10, 54):
        obelisk(t, x, 8, T1 + 1, 18)
    for x in (9, 55):
        obelisk(t, x, 80, G + 1, 20)
    for x in (22, 42):
        brazier(t, x, G + 1, 77, 3)
        brazier(t, x, T1 + 1, 67, 2)
    # ---- 앞마당 거울못
    for x0, x1 in ((13, 24), (40, 51)):
        for x in range(x0, x1 + 1):
            for z in range(79, 87):
                rim = x in (x0, x1) or z in (79, 86)
                t.fill(x, G - 2, z, x, G - 1, z, SS)
                t.set(x, G - 1, z, mc("prismarine_bricks") if not rim else SS)
                t.set(x, G, z, QZ if rim else WATER)
                if rim:
                    t.set(x, G + 1, z, slab(QS))
        for x in ((x0 + 3), (x1 - 3)):
            t.set(x, G, 82, CUB)
            t.set(x, G + 1, 82, SWALL)
            t.set(x, G + 2, 82, LANTERN)
        for x, z in ((x0 + 1, 81), (x0 + 6, 84), (x1 - 1, 84), (x1 - 5, 80)):
            t.set(x, G + 1, z, mc("lily_pad"))
    # ---- 폭포: 둘째 단에서 첫째 단 못으로, 다시 마당 못으로
    for m in (1, -1):
        X = lambda x: x if m > 0 else 64 - x
        f = "east" if m > 0 else "west"
        for z in range(46, 51):
            edge = z in (46, 50)
            t.set(X(14), T2, z, QZ if edge else WATER)                       # 둘째 단 물길
            t.set(X(15), T2, z, QZ if edge else WATER)
            t.set(X(15), T2 + 1, z, slab(QS)) if edge else None
            t.set(X(16), T2, z, QZ)
            t.set(X(14), T2 - 1, z, SS)
            t.set(X(15), T2 - 1, z, SS)
            t.fill(X(13), T1 + 1, z, X(13), T2, z, QZ if edge else FALL)
            for x in range(9, 14):                                           # 첫째 단 못
                rim = edge or x == 9
                t.set(X(x), T1 - 1, z, SS)
                t.set(X(x), T1, z, QZ if rim else WATER)
                if rim and x < 13:
                    t.set(X(x), T1 + 1, z, slab(QS))
        for z in (47, 48, 49):
            t.set(X(13), T2, z, FALL)
        for z in (45, 51):
            t.fill(X(12), T1 + 1, z, X(12), T1 + 2, z, QP)
            t.set(X(12), T1 + 3, z, LANTERN)
    # ---- 화단과 늘어진 덩굴
    for m in (1, -1):
        X = lambda x: x if m > 0 else 64 - x
        for a, b in ((14, 21), (39, 44), (53, 57)):
            for z in range(a, b + 1):
                for x in range(8, 11):
                    rim = z in (a, b) or x in (8, 10)
                    t.set(X(x), T1 + 1, z, CS if rim else GRASS)
                    if rim:
                        t.set(X(x), T1 + 1, z, CS)
                if z not in (a, b):
                    t.set(X(9), T1 + 1, z, GRASS)
                    t.set(X(9), T1 + 2, z, LEAF[(z * 3) % 2])
                    t.set(X(8), T1 + 2, z, LEAF[(z + 1) % 2]) if z % 3 else None
                    t.set(X(10), T1 + 2, z, LEAF[z % 2]) if z % 2 else None
        for z in (17, 42):
            tree(t, X(9), T1 + 2, z)
        for z in list(range(11, 22)) + list(range(38, 45)) + list(range(53, 58)):   # 둘째 단 가장자리 풀숲과 덩굴
            if z % 7 not in (0, 1):
                t.set(X(14), T2 + 1, z, LEAF[(z // 2) % 2])
                f = "east" if m > 0 else "west"
                for q in range(1 + (z * 5) % 4):
                    put(t, X(13), T2 - q, z, VINE[f]) if t.get(X(13), T2 - q, z) is None else None
                    if t.get(X(12), T2 - q, z) is None and t.get(X(13), T2 - q, z) not in (None, VINE[f]):
                        t.set(X(12), T2 - q, z, VINE[f])
        for z in list(range(8, 20)) + list(range(40, 60)):                    # 마당 화단 (기단 밑)
            if abs(z - 22) > 3:
                t.set(X(3), G, z, GRASS)
                t.set(X(3), G + 1, z, LEAF[(z // 3) % 2])
                t.set(X(4), G, z, GRASS) if t.get(X(4), G + 1, z) is None else None
                if t.get(X(4), G + 1, z) is None and z % 3:
                    t.set(X(4), G + 1, z, LEAF[(z // 2 + 1) % 2])
    for x in (15, 49):                                                       # 앞마당 나무
        for z in (75,):
            for a in range(-2, 3):
                for b in range(-1, 2):
                    rim = abs(a) == 2 or abs(b) == 1
                    t.set(x + a, G + 1, z + b, CS if rim else GRASS)
            tree(t, x, G + 2, z)


def tree(t, x, y, z):
    """가지가 휜 올리브 나무 같은 작은 나무"""
    lg = log("acacia_log")
    w = mc("acacia_wood", axis="y")
    for q in range(3):
        t.set(x, y + q, z, lg)
    s = 1 if z % 2 else -1
    for p in ((0, 3, s), (0, 4, s), (0, 5, 2 * s), (0, 3, -s), (0, 4, -2 * s)):
        t.set(x + p[0], y + p[1], z + p[2], w)
    for bx, by, bz, r in ((0, 6, 2 * s, 2.4), (0, 5, -2 * s, 2.1), (0, 6, 0, 1.9)):
        for a in range(-3, 4):
            for b in range(-2, 3):
                for c in range(-3, 4):
                    if (a * a + c * c) / r ** 2 + (b * 1.5) ** 2 / r ** 2 <= 1 + 0.15 * math.sin(a * 2 + c * 3 + z):
                        put(t, x + a, y + by + b, z + bz + c, mc("oak_leaves", persistent=True, distance=1, waterlogged=False))


def sunny(t, g=G):
    """모래돌을 높이에 따라 바꾼다: 밑은 짙은 진흙 벽돌과 켜 있는 사암, 위로 갈수록 밝고 매끈한 사암. 얼룩은 덩어리로."""
    big, mid = D.Noise(t.size, 7, 31), D.Noise(t.size, 3.4, 32, 0.7)
    for p, st in list(t.b.items()):
        n = st[0].split(":")[1]
        if n not in ("cut_sandstone", "smooth_sandstone", "sandstone"):
            continue
        k = p[1] - g
        if k == 0:
            continue
        v = k + (big(*p) - 0.5) * 5 + (mid(*p) - 0.5) * 2
        if n == "cut_sandstone" and v < 1.0 and k < 4:
            t.b[p] = mc("mud_bricks" if k < 0 else "sandstone")
        elif n == "smooth_sandstone" and k > 9 and mid(*p) > 0.7:
            t.b[p] = mc("cut_sandstone")
        elif n == "cut_sandstone" and mid(*p) < 0.3:
            t.b[p] = SS
