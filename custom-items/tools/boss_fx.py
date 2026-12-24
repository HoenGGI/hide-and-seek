"""보스 스킬 이펙트 생성: python3 custom-items/tools/boss_fx.py

보스 여섯(제우스, 공허의 군주, 매화 검령, 화산 거북, 티라노사우루스, 엔더 레비아탄)의 기술에 그림 이펙트를 붙인다.
매화도·검 세트 이펙트와 같은 방식: 빛나는 도트 그림을 붙인 판을 '아이템 디스플레이'로 띄워 커지고 / 돌고 / 프레임을 넘긴다.

부르는 법 (MythicMobs 스킬 두 줄. 어느 차원에서나 그 몹 자리에서 나온다):
  - addtag{tag=bfx} @self
  - command{c="execute as @e[tag=bfx] at @s run function bossfx:zeus/nova"} @self
한 사람을 노리는 기술은 그 앞에 - addtag{tag=bfx_t} @target 를 더한다.

움직이는 방법: 디스플레이마다 item 의 custom_data 에 자기 종류(k)를 적어 두고, 매 틱 bossfx:age 가 매크로로 bossfx:fx/<k> 하나만 부른다.
              그래서 이펙트 종류가 많아도 안 나온 것은 서버에 짐이 되지 않는다.

결과 (custom-items/boss-fx/): resourcepack/, datapack/, 보스이펙트_리소스팩.zip, 보스이펙트_데이터팩.zip
그림은 boss_fx_art.py. 어느 스킬 몇 틱째에 무엇을 부르는지는 HOOKS 표에 있고, wire() 가 몹 스킬 파일에 그 줄을 넣는다 (끝에 '# 이펙트' 표시).
"""

import json
import math
import os
import re
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "..", "boss-fx")
RP, DP = os.path.join(OUT, "resourcepack"), os.path.join(OUT, "datapack")
NS = "bossfx"
sys.path.insert(0, HERE)
import boss_fx_art as A  # noqa: E402
import sakura_fx as sf  # noqa: E402

FRAMES = {}                                              # 그림 이름 -> 프레임 수 (main 에서 채운다)
KINDS = {}                                               # 종류 이름 -> 움직임
FUNCS = {}                                               # 함수 이름 -> 동작 목록


# ---------------------------------------------------------------- 표기
def n_(x):
    return f"{round(x, 4):g}"


def f(x):
    return n_(x) + "f"


def quat(*rots):
    """(각도, 축) 회전을 앞에서부터 차례로 곱한 사원수 (맨 뒤 것이 먼저 적용된다)"""
    q = (0, 0, 0, 1)
    for deg, ax in rots:
        h = math.radians(deg) / 2
        b = tuple(a * math.sin(h) for a in ax) + (math.cos(h),)
        x1, y1, z1, w1 = q
        x2, y2, z2, w2 = b
        q = (w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
             w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2)
    return q


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ID = quat()
STAND = quat((-90, X))                                   # 판을 세운다 (그림 위쪽이 하늘)


def tr(scale=None, left=None, right=None, move=None):
    t = []
    if move is not None:
        t.append("translation:[%s]" % ",".join(map(f, move)))
    if left is not None:
        t.append("left_rotation:[%s]" % ",".join(map(f, left)))
    if scale is not None:
        t.append("scale:[%s]" % ",".join(map(f, scale)))
    if right is not None:
        t.append("right_rotation:[%s]" % ",".join(map(f, right)))
    return "transformation:{%s}" % ",".join(t)


# ---------------------------------------------------------------- 이펙트 한 장
def fx(name, art, life, start, moves=(), frames=(), pos="~ ~ ~", bill=None, face=False, rot=None, end=None, fly=0, yaw=0, first=0, block=None):
    """종류 name 을 등록하고 띄우는 동작을 돌려준다.
    art: 그림 이름 (block 이면 블록 아이템). start: 처음 모습 (scale/left/right/move). moves: [(틱, 걸리는 틱, 모습)]
    frames: [(틱, 프레임)]. bill: vertical/center (보는 사람을 향함). face: 부른 몹이 보는 방향으로 돌린다.
    rot: 처음 방향(도). yaw: 틱마다 도는 각도 (first: 첫 틱에 미리 돌려 둘 각도). fly: 틱마다 앞으로 나아가는 칸 (0 이 아니면 부딪힐 때 end). end: 사라질 때 부를 함수"""
    base = dict(scale=(1, 1, 1), left=ID, right=ID, move=(0, 0, 0))
    k = dict(art=art, life=life, start={**base, **start}, moves=sorted(moves, key=lambda m: m[0]), frames=list(frames), bill=bill, end=end, fly=fly, yaw=yaw, first=first, block=block)
    assert KINDS.get(name, k) == k, f"이름이 겹친다: {name}"
    assert all(a < life for a, *_ in k["moves"]) and all(a < life for a, _ in k["frames"]), name
    if art:
        assert art in A.FX, art
        assert all(i < FRAMES[art] for _, i in frames), (name, art, FRAMES[art])
    KINDS[name] = k
    return ("fx", name, pos, face or bool(fly), rot)


def summon_line(op):
    _, name, pos, face, rot = op
    k = KINDS[name]
    s = k["start"]
    item = f'{{id:"minecraft:{k["block"]}",count:1,components:{{"minecraft:custom_data":{{k:"{name}"}}}}}}' if k["block"] else \
        f'{{id:"minecraft:paper",count:1,components:{{"minecraft:item_model":"{NS}:{k["art"]}_0","minecraft:custom_data":{{k:"{name}"}}}}}}'
    return (f'summon minecraft:item_display {pos} {{Tags:["{NS}"' + (f',"{NS}_new"' if face else "") + "],brightness:{sky:15,block:15},view_range:3f,"
            + (f'billboard:"{k["bill"]}",' if k["bill"] else "") + ("teleport_duration:1," if k["fly"] or k["yaw"] else "")
            + (f"Rotation:[{f(rot)},0f]," if rot else "") + f"item:{item},{tr(**s)}}}")


def kind_lines(name):
    k = KINDS[name]
    ages = {}
    for age, dur, d in k["moves"]:
        ages.setdefault(age, []).append(f"start_interpolation:0,interpolation_duration:{dur},{tr(**d)}")
    for age, i in k["frames"]:
        ages.setdefault(age, []).append(f'item:{{components:{{"minecraft:item_model":"{NS}:{k["art"]}_{i}"}}}}')
    out = [f"execute if score @s {NS} matches {a} run data merge entity @s {{{','.join(p)}}}" for a, p in sorted(ages.items())]
    if k["first"]:
        out.append(f"execute if score @s {NS} matches 1 run rotate @s ~{n_(k['first'])} ~")
    if k["yaw"]:
        out.append((f"execute if score @s {NS} matches 2.. run " if k["first"] else "") + f"rotate @s ~{n_(k['yaw'])} ~")
    if k["fly"]:                                         # 벽이나 사람에 닿으면 터진다
        out += [f"execute positioned ^ ^ ^{n_(k['fly'])} unless block ~ ~ ~ #minecraft:air run scoreboard players set @s {NS} {k['life']}",
                f"execute positioned ~ ~-1 ~ if entity @a[distance=..1.7,gamemode=!spectator] run scoreboard players set @s {NS} {k['life']}",
                f"tp @s ^ ^ ^{n_(k['fly'])}"]
    if k["end"]:
        out.append(f"execute if score @s {NS} matches {k['life']}.. run function {NS}:{k['end']}")
    out.append(f"execute if score @s {NS} matches {k['life']}.. run kill @s")
    return out


def func_lines(name):
    out = []
    ops = FUNCS[name]
    top = not name.split("/")[-1].startswith("_")
    if top:
        out.append("tag @a remove bfx_d" if name in DEAD else "tag @s remove bfx")
    for op in ops:
        if op[0] == "fx":
            out.append(summon_line(op))
        elif op[0] == "players":
            out.append(f"execute at @a[distance=..{n_(op[1])},gamemode=!spectator] run function {NS}:{op[2]}")
        elif op[0] == "target":
            out += [f"execute at @a[tag=bfx_t] run function {NS}:{op[1]}", "tag @a remove bfx_t"]
        elif op[0] == "aim":                             # 노린 사람 쪽을 보며 (없으면 몹이 보는 쪽)
            out += [f"execute positioned {op[1]} facing entity @p[tag=bfx_t] eyes run function {NS}:{op[2]}",
                    f"execute positioned {op[1]} unless entity @a[tag=bfx_t] run function {NS}:{op[2]}", "tag @a remove bfx_t"]
    if any(op[0] == "fx" and op[3] for op in ops):
        flat = "" if any(op[0] == "fx" and KINDS[op[1]]["fly"] for op in ops) else "rotated ~ 0 "
        out.append(f"execute {flat}as @e[type=minecraft:item_display,tag={NS}_new,distance=..40] run rotate @s ~ ~")
        out.append(f"tag @e[type=minecraft:item_display,tag={NS}_new] remove {NS}_new")
    return out


# ---------------------------------------------------------------- 자주 쓰는 모양
def sq(d):
    return (d, 1, d)


def even(art, a, b, first=1):
    """프레임을 a~b 틱에 고르게"""
    n = FRAMES[art]
    return [(max(1, round(a + (b - a) * (i - first) / max(1, n - first))), i) for i in range(first, n)]


def spin(life, speed, d=None, start=0):
    """왼손 회전으로 천천히 돌리기: speed 도/틱. 20틱씩 나눠 이어 간다"""
    out, t, a = [], 1, start
    while t < life - 1:
        dur = min(20, life - t)
        a += speed * dur
        q = {"left": quat((a, Y))}
        if t == 1 and d:
            q["scale"] = sq(d)
        out.append((t, dur, q))
        t += dur
    return out


def circle(nm, art, d, life, y=0.08, speed=1.2):
    """바닥 마법진: 빙 둘러 그려지고 돌다가 흩어진다"""
    fr = [(1 + 2 * i, i) for i in range(1, 6)] + [(life - 9, 6), (life - 6, 7), (life - 3, 8)]
    return fx(nm, art, life, dict(scale=sq(d)), spin(life, speed), fr, f"~ ~{n_(y)} ~")


def warn(nm, pal, d, life, y=0.07, art=None, end=None):
    """경고 원: life 틱에 맞춰 안쪽부터 차오른다"""
    art = art or f"warn_{pal}"
    return fx(nm, art, life, dict(scale=sq(d * .6)), [(1, 3, dict(scale=sq(d / .97)))], [(max(1, round(life * i / 8)), i) for i in range(1, 8)], f"~ ~{n_(y)} ~", end=end)


def shock(nm, pal, d0, d1, life=9, y=0.35, art="shock"):
    a = f"{art}_{pal}"
    return fx(nm, a, life, dict(scale=sq(d0)), [(1, life - 1, dict(scale=sq(d1), left=quat((70, Y))))], even(a, 3, life - 1), f"~ ~{n_(y)} ~")


def crack(nm, pal, d, life=44, y=0.05):
    return fx(nm, f"crack_{pal}", life, dict(scale=sq(d)), (), [(i, i) for i in range(1, 6)] + [(life - 12, 6), (life - 8, 7), (life - 4, 8)], f"~ ~{n_(y)} ~")


def burst(nm, pal, d, pos="~ ~1.2 ~", life=7):
    a = f"burst_{pal}"
    return fx(nm, a, life, dict(scale=(d * .4, 1, d * .4), left=STAND), [(1, 3, dict(scale=sq(d)))], even(a, 1, life - 1), pos, "center")


def bolt(nm, i, pal, h, pos="~ ~ ~", life=9):
    """하늘에서 땅까지 번개. 두 번 번쩍인다"""
    a = f"bolt{i}_{pal}"
    return fx(nm, a, life, dict(scale=sq(h), left=STAND, move=(0, h / 2, 0)), (), [(1, 1), (3, 2), (4, 3), (6, 4), (8, 5)], pos, "vertical")


def pillar(nm, pal, h, w=1.0, life=16, pos="~ ~ ~"):
    """땅에서 솟는 빛기둥. 가늘어지며 사라진다"""
    a = f"pillar_{pal}"
    return fx(nm, a, life, dict(scale=(h * w, 1, h), left=STAND, move=(0, h / 2, 0)), [(life // 2, life - life // 2 - 1, dict(scale=(h * w * .3, 1, h)))],
              [(1, 1), (life - 7, 2), (life - 4, 3), (life - 2, 4)], pos, "vertical")


def storm(nm, d, life, y):
    """머리 위 먹구름 소용돌이. 사이사이 번개가 비친다"""
    fr = [(4, 1)] + [q for t in range(14, life - 12, 17) for q in ((t, 2), (t + 2, 1), (t + 4, 2), (t + 6, 1))] + [(life - 8, 3), (life - 4, 4)]
    return fx(nm, "storm", life, dict(scale=sq(d * .5)), spin(life, -1.6, d), sorted(fr), f"~ ~{n_(y)} ~")


def debris(nm, block, r, up, size, count=8, life=16):
    """땅 조각이 사방으로 튀어 올랐다 떨어진다"""
    h = life // 2
    k = lambda t: (0, up * 4 * t * (1 - t) + .1, r * (.25 + .75 * t))
    return [fx(nm, None, life, dict(scale=(size,) * 3, move=k(0)),
               [(1, h - 1, dict(move=k(.5), left=quat((150, X)))), (h, life - h - 1, dict(move=k(.98), left=quat((290, X)), scale=(size * .6,) * 3))],
               pos="~ ~ ~", rot=360 * i / count + 11, block=block) for i in range(count)]


def slash(nm, pal, d, pos, tilt=0, life=8, turn=24):
    """휘두르기 궤적: 몸을 중심으로 바깥을 쓸고 지나가는 큰 호. turn: 앞에서 좌우로 도는 각도, tilt: 기울기"""
    return fx(nm, f"arc_{pal}", life, dict(scale=sq(d), left=quat((tilt, Z)), move=(0, 0, .36 * d)), (), [(i, i) for i in range(1, 7)], pos, face=True, first=turn, yaw=-2 * turn / (life - 1))


def missile(nm, art, d, speed, life, end):
    """날아가는 것: 눕힌 판과 세운 판을 엇갈려 어디서 봐도 보이게"""
    return [fx(nm, art, life, dict(scale=sq(d)), fly=speed, end=end),
            fx(nm + "_v", art, life, dict(scale=sq(d), left=quat((90, Z))), fly=speed)]


def plates(nm, art, d, r, life, y, count=6, yaw=4):
    """몸 둘레를 도는 판 여섯 장"""
    n = FRAMES[art]
    return [fx(nm, art, life, dict(scale=(.1, 1, d), left=STAND, move=(0, 0, r)), [(1, 5, dict(scale=sq(d))), (life - 6, 5, dict(scale=sq(d * 1.3), move=(0, .6, r * 1.3)))],
               [(2, 1), (4, 2), (life - 6, n - 2), (life - 3, n - 1)], f"~ ~{n_(y)} ~", rot=360 * i / count + 1, yaw=yaw) for i in range(count)]


def portal(nm, pal, d, pos, life=16):
    a = f"portal_{pal}"
    return fx(nm, a, life, dict(scale=(.2, 1, d), left=STAND), [(1, 4, dict(scale=sq(d))), (life - 6, 5, dict(scale=(.1, 1, d * 1.2)))],
              [(1, 1), (2, 2), (life - 6, 3), (life - 4, 4), (life - 2, 5)], pos, "vertical")


def spiral(nm, pal, d, life, y=0.12, speed=-9):
    """빨아들이는 소용돌이: 크게 나타나 좁아지며 빠르게 돈다"""
    a = f"spiral_{pal}"
    mv, t, ang = [], 1, 0
    while t < life - 1:
        dur = min(8, life - t)
        ang += speed * dur
        mv.append((t, dur, dict(left=quat((ang, Y)), scale=sq(d * (1 - .55 * min(1, (t + dur) / life))))))
        t += dur
    return fx(nm, a, life, dict(scale=sq(d)), mv, [(3, 1), (life - 5, 2), (life - 2, 3)], f"~ ~{n_(y)} ~")


def fall(nm, art, d, h, life, pos="~ ~ ~", delay=0, stay=0, turn=0):
    """위에서 떨어져 꽂히는 것. 그림 아래쪽이 끝"""
    n = FRAMES[art]
    t = life - stay
    return fx(nm, art, life, dict(scale=sq(d), left=STAND, move=(0, h, 0)), [(max(1, delay), t - max(1, delay), dict(move=(0, d * .46, 0)))],
              [(t + 2 * i - 1, i) for i in range(1, n)] if stay else [], pos, "vertical")


def ringpos(r, n, a0=0, y=0):
    return [f"~{n_(r * math.cos(math.radians(a0 + 360 * i / n)))} ~{n_(y) if y else ''} ~{n_(r * math.sin(math.radians(a0 + 360 * i / n)))}" for i in range(n)]


# ---------------------------------------------------------------- 보스별 연출
def zeus():
    F = FUNCS
    F["zeus/appear"] = [circle("z_circle_in", "circle_zeus_gold", 13, 80), storm("z_storm_in", 22, 86, 15), pillar("z_pillar_in", "gold", 22, .8, 24)]
    F["zeus/thunder"] = [bolt("z_bolt1", 1, "gold", 18), shock("z_shock_s", "volt", 2, 9)]
    land = [bolt("z_bolt1", 1, "gold", 18), bolt("z_bolt2", 2, "volt", 18, "~1.6 ~ ~-1.2"), bolt("z_bolt3", 3, "gold", 18, "~-1.4 ~ ~1.3"),
            crack("z_crack_l", "gold", 10), shock("z_shock_l", "gold", 3, 17, 11), *debris("z_debris", "smooth_sandstone", 5, 2.6, .55)]
    F["zeus/land"] = land
    F["zeus/strike"] = [fx("z_thrust", "spear_gold", 6, dict(scale=sq(6), left=quat((90, Z)), move=(0, 0, 2)), [(1, 3, dict(move=(0, 0, 4.5)))], [(3, 1), (5, 2)], "~ ~2.4 ~", face=True),
                        burst("z_hit", "gold", 3.6, "^ ^1.8 ^4.5")]
    F["zeus/aim"] = [fx("z_aim", "circle_zeus_gold", 14, dict(scale=sq(3.4), left=STAND), [(1, 13, dict(right=quat((60, Y))))], [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (12, 7)], "~ ~4 ~", face=True)]
    F["zeus/throw"] = [("aim", "~ ~3.6 ~", "zeus/_spear")]
    F["zeus/_spear"] = missile("z_spear", "spear_gold", 4.2, 1.3, 36, "zeus/_spear_hit")
    F["zeus/_spear_hit"] = [burst("z_hit_l", "gold", 5, "~ ~ ~"), shock("z_shock_h", "volt", 1.5, 6, 8, 0)]
    F["zeus/judgment"] = [storm("z_storm_j", 30, 50, 15), circle("z_circle_s", "circle_zeus_gold", 8, 46, .08, 2), ("players", 28, "zeus/_mark")]
    F["zeus/judgment2"] = [("players", 28, "zeus/_mark24")]
    F["zeus/thunderfall"] = [("target", "zeus/_mark24")]
    F["zeus/_mark"] = [warn("z_mark", "gold", 4.8, 28, end="zeus/_bolt")]
    F["zeus/_mark24"] = [warn("z_mark24", "gold", 4.8, 24, end="zeus/_bolt")]
    F["zeus/_bolt"] = [bolt("z_bolt1", 1, "gold", 18), bolt("z_bolt2", 2, "volt", 18, "~.5 ~ ~.4"), crack("z_crack_s", "gold", 5, 30), shock("z_shock_b", "volt", 1.5, 7), burst("z_hit_b", "gold", 3.4, "~ ~.8 ~")]
    F["zeus/nova"] = [warn("z_warn_in", "gold", 12, 20)]
    F["zeus/nova_in"] = [bolt("z_bolt1", 1, "gold", 18), crack("z_crack_n", "gold", 12), shock("z_shock_n", "gold", 3, 13), *debris("z_debris", "smooth_sandstone", 5, 2.6, .55),
                         warn("z_warn_out", "volt", 28, 26, .1, "donut_volt")]
    F["zeus/nova_out"] = [shock("z_shock_o", "volt", 13, 31, 9), *[bolt(f"z_bolt{1 + i % 3}", 1 + i % 3, "gold" if i % 3 != 1 else "volt", 18, p) for i, p in enumerate(ringpos(10, 10))]]
    F["zeus/ascend"] = [circle("z_circle_a", "circle_zeus_gold", 6, 20, .08, 4), shock("z_shock_s", "volt", 2, 9)]
    F["zeus/rise"] = [pillar("z_pillar_r", "gold", 24, 1, 14), bolt("z_bolt3", 3, "gold", 18), shock("z_shock_l", "gold", 3, 17, 11)]
    F["zeus/descend"] = [("target", "zeus/_dive")]
    F["zeus/_dive"] = [warn("z_dive", "danger", 9, 31), pillar("z_dive_p", "gold", 20, .25, 30)]
    F["zeus/aegis"] = [*plates("z_aegis", "aegis_gold", 2.6, 3.4, 74, 2), circle("z_circle_g", "circle_zeus_gold", 14, 74, .08, -1)]
    F["zeus/spark"] = [shock("z_spark", "volt", 3, 14, 7, 1), burst("z_spark_b", "volt", 5, "~ ~2.4 ~")]
    F["zeus/eagles"] = [storm("z_storm_e", 13, 34, 9), circle("z_gate", "circle_zeus_gold", 9, 34, 8.4, -3), pillar("z_gate_p", "gold", 8, .5, 20)]
    F["zeus/storm"] = [storm("z_storm_p", 34, 76, 16), circle("z_circle_p", "circle_zeus_gold", 14, 62, .08, 3)]
    F["zeus/roar"] = [shock("z_shock_r", "volt", 4, 26, 12), crack("z_crack_n", "gold", 12), *[bolt(f"z_bolt{1 + i % 3}", 1 + i % 3, "gold" if i % 3 != 1 else "volt", 18, p) for i, p in enumerate(ringpos(6, 6))]]
    F["zeus/verdict"] = [storm("z_storm_v", 44, 96, 18), circle("z_safe", "circle_zeus_gold", 10.4, 86, .12, 1.5), pillar("z_beam_v", "gold", 26, .5, 84),
                         fx("z_close", "ripple_danger", 84, dict(scale=sq(82)), [(1, 80, dict(scale=sq(12)))], [(82, 3)], "~ ~.3 ~"),
                         fx("z_close2", "ripple_danger", 84, dict(scale=sq(82)), [(22, 60, dict(scale=sq(12)))], [(82, 3)], "~ ~.3 ~")]
    F["zeus/verdict_hit"] = [("players", 40, "zeus/_vbolt"), shock("z_shock_v", "gold", 10, 82, 14, .4), shock("z_shock_v2", "volt", 8, 60, 16, .6), pillar("z_pillar_v", "gold", 28, 1.6, 22),
                             *[bolt(f"z_bolt{1 + i % 3}", 1 + i % 3, "gold" if i % 3 != 1 else "volt", 18, p) for i, p in enumerate(ringpos(10, 8) + ringpos(18, 12, 9))]]
    F["zeus/_vbolt"] = [bolt("z_bolt2", 2, "volt", 18), burst("z_hit_l", "gold", 5, "~ ~ ~")]
    F["zeus/fall"] = [circle("z_circle_d", "circle_zeus_gold", 11, 70, .08, .8), storm("z_storm_d", 24, 78, 16)]
    F["zeus/fallen"] = [pillar("z_pillar_f", "gold", 30, 1.6, 26), shock("z_shock_f", "gold", 4, 26, 13), *land[:4]]


def void():
    F = FUNCS
    F["void/appear"] = [circle("v_circle_in", "circle_void_void", 11, 62, .08, 1.5), spiral("v_spiral_in", "void", 14, 44)]
    F["void/rise"] = [pillar("v_pillar", "void", 22, 1.2, 22), shock("v_shock_l", "void", 3, 19, 11), crack("v_crack_l", "void", 11), *debris("v_debris", "end_stone", 5, 2.8, .55)]
    F["void/slash"] = [slash("v_slash", "void", 10, "~ ~2 ~", -42)]
    F["void/slam"] = [warn("v_warn", "void", 12, 18)]
    F["void/slam_hit"] = [crack("v_crack_l", "void", 11), shock("v_shock_l", "void", 3, 19, 11), *debris("v_debris", "end_stone", 5, 2.8, .55), burst("v_hit_l", "void", 5)]
    F["void/blink"] = [portal("v_gate", "void", 6, "~ ~2.6 ~", 14), shock("v_shock_s", "void", 6, 2, 8), ("target", "void/_blinkto")]
    F["void/_blinkto"] = [warn("v_blink", "void", 5, 9)]
    F["void/blink_in"] = [portal("v_gate", "void", 6, "~ ~2.6 ~", 14), shock("v_shock_b", "void", 2, 9, 8)]
    F["void/rift"] = [circle("v_circle_s", "circle_void_void", 7, 36, .08, 3), ("players", 24, "void/_mark")]
    F["void/cataclysm"] = [("players", 32, "void/_mark")]
    F["void/_mark"] = [warn("v_mark", "void", 4.4, 30, end="void/_shard"), fall("v_shard", "shard_void", 5, 15, 30, delay=20)]
    F["void/_shard"] = [burst("v_hit_s", "void", 4, "~ ~1 ~"), crack("v_crack_s", "void", 5, 30), shock("v_shock_m", "void", 1.5, 7), *debris("v_debris_s", "end_stone", 2.4, 1.6, .35, 5, 12)]
    F["void/beam"] = [("aim", "~ ~2.5 ~", "void/_orb")]
    F["void/_orb"] = missile("v_orb", "orb_void", 3, .9, 32, "void/_orb_hit")
    F["void/_orb_hit"] = [burst("v_hit_o", "void", 3.6, "~ ~ ~")]
    F["void/vortex"] = [spiral("v_vortex", "void", 34, 42), circle("v_circle_v", "circle_void_void", 10, 42, .16, -5)]
    F["void/vortex_hit"] = [burst("v_hit_v", "void", 9, "~ ~2 ~", 8), shock("v_shock_l", "void", 3, 19, 11), crack("v_crack_l", "void", 11), pillar("v_pillar", "void", 22, 1.2, 22)]
    F["void/shades"] = [circle("v_circle_h", "circle_void_void", 13, 34, .08, 2), portal("v_gate_h", "void", 4, "~4 ~1.6 ~", 26), portal("v_gate_h", "void", 4, "~-4 ~1.6 ~", 26), portal("v_gate_h", "void", 4, "~ ~1.6 ~4", 26)]
    F["void/awaken"] = [circle("v_circle_a", "circle_void_void", 16, 64, .08, 3), spiral("v_spiral_a", "void", 24, 20)]
    F["void/awaken_hit"] = [pillar("v_pillar", "void", 22, 1.2, 22), shock("v_shock_a", "void", 4, 28, 12), crack("v_crack_a", "void", 14)]
    F["void/fall"] = [circle("v_circle_d", "circle_void_void", 12, 60, .08, -2), spiral("v_spiral_d", "void", 20, 50)]
    F["void/fallen"] = [pillar("v_pillar_f", "void", 28, 1.8, 26), shock("v_shock_a", "void", 4, 28, 12), burst("v_hit_v", "void", 9, "~ ~2 ~", 8)]


def plum():
    F = FUNCS
    flowers = lambda nm, r, n, y: [fx(nm, "flower_plum", 22, dict(scale=(.4, 1, .4), left=quat((20, X))), [(1, 8, dict(scale=sq(2), left=quat((120, Y)))), (9, 12, dict(move=(0, 1.2, 0), left=quat((230, Y))))],
                                       [(2, 1), (4, 2), (15, 3), (18, 4), (20, 5)], p) for p in ringpos(r, n, 20, y)]
    F["plum/appear"] = [circle("p_circle_in", "circle_plum_plum", 9, 54), *flowers("p_flower", 3.4, 5, .6)]
    F["plum/slash"] = [slash("p_slash", "plum", 6.5, "~ ~1.3 ~", -32)]
    F["plum/dash"] = [fx("p_dash", "arc_plum", 9, dict(scale=sq(5), left=quat((90, Z))), [(1, 7, dict(move=(0, 0, 7)))], [(i, i) for i in range(1, 7)], "~ ~1.2 ~", face=True),
                      shock("p_shock_s", "plum", 1, 5)]
    F["plum/dash_hit"] = [slash("p_cross1", "plum", 8, "~ ~1.2 ~", 38), slash("p_cross2", "plum", 8, "~ ~1.2 ~", -38), burst("p_hit", "plum", 3.6, "^ ^1.2 ^2")]
    F["plum/whirl"] = [circle("p_circle_w", "circle_plum_plum", 10, 30, .08, 5), slash("p_whirl1", "plum", 10, "~ ~1 ~", 0, 8, 100)]
    F["plum/whirl2"] = [slash("p_whirl1", "plum", 10, "~ ~1 ~", 0, 8, 100), slash("p_whirl2", "plum", 10.5, "~ ~1.4 ~", 6, 9, 170), shock("p_shock_w", "plum", 3, 12), *flowers("p_flower", 3.4, 5, .6)]
    F["plum/rain"] = [circle("p_circle_s", "circle_plum_plum", 6, 38, .08, 2), ("players", 20, "plum/_mark")]
    F["plum/_mark"] = [warn("p_mark", "plum", 4, 30, end="plum/_petals"),
                       *[fall(f"p_blade{i}", "blade_plum", 3.4, 13, 37, p, 18 + i, 7) for i, p in enumerate(["~ ~ ~", "~1.1 ~ ~.5", "~-1 ~ ~.8", "~.3 ~ ~-1.2"])]]
    F["plum/_petals"] = [burst("p_hit", "plum", 3.6, "~ ~.8 ~"), shock("p_shock_m", "plum", 1.5, 6)]
    F["plum/clone"] = [circle("p_circle_c", "circle_plum_plum", 8, 34, .08, -2), portal("p_gate", "plum", 3.4, "~3 ~1.4 ~", 28), portal("p_gate", "plum", 3.4, "~-3 ~1.4 ~", 28)]
    F["plum/enrage"] = [circle("p_circle_e", "circle_plum_plum", 12, 50, .08, 4), shock("p_shock_e", "plum", 2, 18, 11), *flowers("p_flower_e", 5, 7, 1)]
    F["plum/fall"] = [circle("p_circle_d", "circle_plum_plum", 10, 60, .08, .8), shock("p_shock_e", "plum", 2, 18, 11), *flowers("p_flower", 3.4, 5, .6), *flowers("p_flower_e", 5, 7, 1)]


def lava():
    F = FUNCS
    F["lava/appear"] = [circle("l_circle_in", "circle_lava_lava", 12, 62), crack("l_crack_l", "lava", 14, 60)]
    F["lava/erupt"] = [pillar("l_pillar", "lava", 16, 1.4, 26, "~ ~2.6 ~"), burst("l_vent", "lava", 6, "~ ~4 ~"), circle("l_circle_e", "circle_lava_lava", 11, 40, .08, 2), ("players", 20, "lava/_mark")]
    F["lava/erupt2"] = [burst("l_vent", "lava", 6, "~ ~4 ~"), ("players", 20, "lava/_mark")]
    F["lava/_mark"] = [warn("l_mark", "lava", 5, 20, end="lava/_boom"),
                       fx("l_rock", None, 20, dict(scale=(1.7,) * 3, move=(0, 19, 0)), [(5, 15, dict(move=(0, .6, 0), left=quat((160, X))))], block="magma_block"),
                       fx("l_tail", "orb_lava", 20, dict(scale=sq(5), left=quat((90, X)), move=(0, 21, 0)), [(5, 15, dict(move=(0, 2.6, 0)))], bill="vertical")]
    F["lava/_boom"] = [burst("l_hit", "lava", 5.4, "~ ~1 ~"), crack("l_crack_s", "lava", 5.5, 40), shock("l_shock_m", "lava", 1.5, 7), *debris("l_debris_s", "magma_block", 2.6, 2, .35, 5, 13)]
    F["lava/breath"] = [("aim", "^ ^1.4 ^2", "lava/_ball")]
    F["lava/_ball"] = missile("l_ball", "orb_lava", 3.2, .7, 24, "lava/_ball_hit")
    F["lava/_ball_hit"] = [burst("l_hit_b", "lava", 3.6, "~ ~ ~")]
    F["lava/slam"] = [warn("l_warn", "lava", 14, 18)]
    F["lava/slam_hit"] = [crack("l_crack_l", "lava", 14, 60), shock("l_shock_l", "lava", 3, 18, 11), *debris("l_debris", "magma_block", 5.6, 3, .6)]
    F["lava/shell"] = [*plates("l_shell", "shell_lava", 2.6, 3.8, 66, 1.4, 6, 3), circle("l_circle_h", "circle_lava_lava", 11, 66, .08, .8)]
    F["lava/shell_end"] = [shock("l_shock_l", "lava", 3, 18, 11), burst("l_vent", "lava", 6, "~ ~4 ~")]


def dust():
    F = FUNCS
    F["trex/appear"] = [circle("t_foot_in", "foot_dust", 9, 44, .08, 0), crack("t_crack_m", "dust", 8, 50)]
    F["trex/roar"] = [fx(f"t_roar{i}", "ripple_dust", 26, dict(scale=sq(3)), [(1 + i * 5, 14, dict(scale=sq(26), left=quat((60, Y))))], [(12 + i * 5, 1), (14 + i * 5, 2), (15 + i * 5, 4)], f"~ ~{n_(.3 + i * .5)} ~") for i in range(3)] + [
        fx(f"t_wave{i}", "ripple_dust", 18, dict(scale=sq(1), left=STAND, move=(0, 0, 2)), [(1 + i * 4, 9, dict(scale=sq(6), move=(0, 0, 8)))], [(7 + i * 4, 2), (9 + i * 4, 4)], "~ ~3.4 ~", face=True) for i in range(3)]
    F["trex/tail"] = [slash("t_tail", "dust", 14, "~ ~1 ~", 0, 8, 120), shock("t_shock_s", "dust", 3, 13)]
    F["trex/stomp"] = [warn("t_warn", "dust", 14, 17)]
    F["trex/stomp_hit"] = [circle("t_foot", "foot_dust", 6, 40, .1, 0), crack("t_crack_l", "dust", 14, 60), shock("t_shock_l", "dust", 3, 18, 11), *debris("t_debris", "coarse_dirt", 5.4, 2.6, .6)]
    F["trex/charge"] = [shock("t_shock_c", "dust", 2, 9), fx("t_dash", "arc_dust", 10, dict(scale=sq(7), left=quat((8, X))), [(1, 8, dict(move=(0, 0, 6)))], [(1, 1), (2, 2), (4, 3), (6, 4), (8, 5)], "~ ~1.2 ~", face=True)]


def ender():
    F = FUNCS
    F["levi/appear"] = [circle("e_circle_in", "circle_ender_ender", 12, 48, .08, 2), portal("e_gate_in", "ender", 8, "~ ~2 ~", 34), shock("e_shock_l", "ender", 3, 18, 11)]
    F["levi/breath"] = [("aim", "^ ^1.2 ^2", "levi/_orb")]
    F["levi/_orb"] = missile("e_orb", "orb_ender", 3, .8, 24, "levi/_orb_hit")
    F["levi/_orb_hit"] = [burst("e_hit_o", "ender", 3.6, "~ ~ ~")]
    F["levi/dive"] = [fx("e_dive", "arc_ender", 10, dict(scale=sq(7)), [(1, 8, dict(move=(0, 0, 10)))], [(1, 1), (2, 2), (4, 3), (6, 4), (8, 5)], "~ ~.8 ~", face=True),
                      fx("e_dive_v", "arc_ender", 10, dict(scale=sq(7), left=quat((90, Z))), [(1, 8, dict(move=(0, 0, 10)))], [(1, 1), (2, 2), (4, 3), (6, 4), (8, 5)], "~ ~.8 ~", face=True)]
    F["levi/dive_hit"] = [burst("e_hit", "ender", 6, "~ ~1 ~"), shock("e_shock_m", "ender", 2, 9)]
    F["levi/tail"] = [slash("e_tail1", "ender", 17, "~ ~.7 ~", 0, 9, 110), slash("e_tail2", "ender", 14, "~ ~1.1 ~", 8, 8, 150), shock("e_shock_l", "ender", 3, 18, 11)]
    F["levi/roar"] = [spiral("e_spiral", "ender", 32, 32), *[fx(f"e_roar{i}", "ripple_ender", 24, dict(scale=sq(3)), [(1 + i * 5, 14, dict(scale=sq(30), left=quat((-60, Y))))], [(12 + i * 5, 2), (14 + i * 5, 4)], f"~ ~{n_(.6 + i * .5)} ~") for i in range(2)]]
    F["levi/blink"] = [portal("e_gate", "ender", 7, "~ ~1.4 ~", 14)]
    F["levi/blink_in"] = [portal("e_gate", "ender", 7, "~ ~1.4 ~", 14), shock("e_shock_m", "ender", 2, 9)]


# ---------------------------------------------------------------- 스킬 파일에 부르는 줄 넣기
SKILLS = {"zeus": "zeus/MythicMobs/Skills/ZeusSkills.yml", "void": "voidsovereign/MythicMobs/Skills/VoidSovereignSkills.yml",
          "plum": "plumwraith/MythicMobs/Skills/PlumWraithSkills.yml", "lava": "volcanotortoise/MythicMobs/Skills/VolcanoTortoiseSkills.yml",
          "trex": "trex/MythicMobs/Skills/TRexSkills.yml", "levi": "enderleviathan/MythicMobs/Skills/EnderLeviathanSkills.yml"}
# 보스 -> 스킬 -> [(스킬이 시작하고 몇 틱째, 함수, 옵션)]
#   옵션 t: 노린 사람(@target)이 필요하다 / e: 그 틱의 맨 뒤에 넣는다 (순간이동한 다음)
HOOKS = {
    "zeus": {"Zeus_Appear": [(0, "appear"), (20, "thunder"), (60, "land")], "Zeus_Strike": [(8, "strike")], "Zeus_Throw": [(0, "aim"), (13, "throw", "t")],
             "Zeus_Judgment": [(8, "judgment")], "Zeus_Judgment-Again": [(0, "judgment2")], "Zeus_Thunderfall": [(0, "thunderfall", "t")],
             "Zeus_Nova": [(0, "nova"), (20, "nova_in"), (46, "nova_out")], "Zeus_Descend": [(0, "ascend"), (12, "rise"), (18, "descend", "t")],
             "Zeus_Descend-Land": [(7, "land")], "Zeus_Aegis": [(0, "aegis")], "Zeus_Aegis-Spark": [(0, "spark")], "Zeus_Eagles": [(0, "eagles")],
             "Zeus_Storm": [(0, "storm"), (20, "roar")], "Zeus_Wrath": [(0, "storm"), (20, "roar")], "Zeus_Verdict": [(0, "verdict"), (84, "verdict_hit")],
             "Zeus_Death": [(0, "fall"), (60, "fallen")]},
    "void": {"VoidSovereign_Appear": [(0, "appear"), (44, "rise")], "VoidSovereign_Slash": [(6, "slash")], "VoidSovereign_Slam": [(0, "slam"), (18, "slam_hit")],
             "VoidSovereign_Blink": [(0, "blink", "t"), (8, "blink_in", "e")], "VoidSovereign_Rift": [(12, "rift")], "VoidSovereign_Beam": [(8, "beam", "t")],
             "VoidSovereign_Vortex": [(0, "vortex"), (40, "vortex_hit")], "VoidSovereign_Shades": [(0, "shades")],
             "VoidSovereign_Awaken": [(0, "awaken"), (20, "awaken_hit")], "VoidSovereign_Doom": [(0, "awaken"), (20, "awaken_hit")],
             "VoidSovereign_Cataclysm": [(0, "cataclysm"), (20, "cataclysm"), (40, "cataclysm")], "VoidSovereign_Death": [(0, "fall"), (52, "fallen")]},
    "plum": {"PlumWraith_Appear": [(0, "appear")], "PlumWraith_Slash": [(7, "slash")], "PlumWraith_Dash": [(10, "dash"), (16, "dash_hit")],
             "PlumWraith_Whirl": [(8, "whirl"), (16, "whirl2")], "PlumWraith_Rain": [(0, "rain")], "PlumWraith_Clone": [(0, "clone")],
             "PlumWraith_Enrage": [(0, "enrage")], "PlumWraith_Death": [(0, "fall")]},
    "lava": {"VolcanoTortoise_Appear": [(0, "appear")], "VolcanoTortoise_Erupt": [(16, "erupt"), (28, "erupt2")],
             "VolcanoTortoise_Breath": [(t, "breath", "t") for t in (16, 22, 28, 34, 40)], "VolcanoTortoise_Slam": [(0, "slam"), (18, "slam_hit")],
             "VolcanoTortoise_Shell": [(0, "shell"), (64, "shell_end")]},
    "trex": {"TRex_Spawn": [(0, "appear")], "TRex_Roar": [(8, "roar")], "TRex_TailSwipe": [(12, "tail")], "TRex_Stomp": [(0, "stomp"), (17, "stomp_hit")],
             "TRex_Charge": [(0, "charge")]},
    "levi": {"EnderLeviathan_Appear": [(0, "appear")], "EnderLeviathan_Breath": [(t, "breath", "t") for t in (14, 22, 30, 38)],
             "EnderLeviathan_Dive": [(6, "dive"), (14, "dive_hit")], "EnderLeviathan_TailSweep": [(16, "tail")], "EnderLeviathan_Roar": [(16, "roar")],
             "EnderLeviathan_Blink": [(0, "blink"), (2, "blink_in")]},
}
MARK = "   # 이펙트"
# 죽은 몹은 선택자(@e)에 안 잡힌다. 그래서 죽을 때는 가까운 사람의 차원 + 몹이 죽은 자리로 부른다
DEAD = {f"{b}/{h[1]}" for b, sk in HOOKS.items() for s, hs in sk.items() if s.endswith("_Death") for h in hs}


def hook_lines(b, h):
    fn = f"{NS}:{b}/{h[1]}"
    if f"{b}/{h[1]}" in DEAD:
        return ["  - addtag{tag=bfx_d} @PlayersInRadius{r=64}" + MARK,
                f'  - command{{c="execute at @a[tag=bfx_d,limit=1] positioned <caster.l.x> <caster.l.y> <caster.l.z> run function {fn}"}} @self' + MARK]
    return (["  - addtag{tag=bfx_t} @target" + MARK] if "t" in h[2:] else []) + [
        "  - addtag{tag=bfx} @self" + MARK, f'  - command{{c="execute as @e[tag=bfx] at @s run function {fn}"}} @self' + MARK]


def wire():
    """몹 스킬 파일에 이펙트 줄을 (다시) 넣는다. 여러 번 돌려도 같은 결과"""
    count = 0
    for b, path in SKILLS.items():
        path = os.path.join(ROOT, "mythicmobs-" + path)
        with open(path, encoding="utf-8") as fh:
            lines = [q for q in fh.read().split("\n") if not q.endswith(MARK)]
        todo = {s: list(hs) for s, hs in HOOKS[b].items()}
        out, cur, t, on, tail = [], None, 0, False, []
        for q in lines + ["EOF:"]:
            m = re.match(r"([\w-]+):\s*(#.*)?$", q)
            body = q.strip()
            step = re.match(r"- delay (\d+)", body)
            if m or step or (on and not body):             # 이 틱이 끝난다: 맨 뒤에 넣을 것
                out += tail
                tail = []
            if m:
                assert not todo.get(cur), (path, cur, todo[cur])
                cur, t, on = m[1], 0, False
            elif body == "Skills:" and cur:
                on = True
                out.append(q)
                q = None
            elif step and on:
                t += int(step[1])
                out.append(q)
                q = None
            if on and cur in todo and (q is None):         # 새 틱이 시작됐다
                for h in [h for h in todo[cur] if h[0] == t]:
                    (tail if "e" in h[2:] else out).extend(hook_lines(b, h))
                    todo[cur].remove(h)
                    count += 1
            if q is not None:
                out.append(q)
        assert out.pop() == "EOF:" and not any(todo.values()), (path, todo)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out))
    called = {f"{b}/{h[1]}" for b, sk in HOOKS.items() for hs in sk.values() for h in hs}
    tops = {n for n in FUNCS if not n.split("/")[1].startswith("_")}
    assert called == tops, (called ^ tops)
    print(f"스킬 파일에 이펙트 {count}곳")


# ---------------------------------------------------------------- 저장
def make_art(name):
    imgs = A.FX[name]()
    d = os.path.join(RP, f"assets/{NS}/textures/item")
    for i, im in enumerate(imgs):
        im.save(os.path.join(d, f"{name}_{i}.png"), optimize=True)
    return name, len(imgs)


def model(tex, narrow):
    a, b = (6, 10) if narrow else (0, 16)
    fc = {"uv": [a, 0, b, 16], "texture": "#0"}
    return {"textures": {"0": f"{NS}:item/{tex}", "particle": f"{NS}:item/{tex}"},
            "elements": [{"from": [a, 8, 0], "to": [b, 8, 16], "shade": False, "light_emission": 15, "faces": {"up": fc, "down": fc}}]}


def mcmeta(desc, lo):
    return json.dumps({"pack": {"description": desc, "pack_format": lo, "supported_formats": {"min_inclusive": lo, "max_inclusive": 999}, "min_format": lo, "max_format": 999}}, ensure_ascii=False, indent=2)


def build():
    for p in (RP, DP):
        shutil.rmtree(p, ignore_errors=True)
    os.makedirs(os.path.join(RP, f"assets/{NS}/textures/item"))
    with ProcessPoolExecutor(4) as ex:
        FRAMES.update(ex.map(make_art, A.FX))
    for b in (zeus, void, plum, lava, dust, ender):
        b()
    used = {k["art"] for k in KINDS.values() if k["art"]}
    for name in sorted(set(A.FX) - used):                # 안 쓰는 그림은 넣지 않는다
        for i in range(FRAMES[name]):
            os.remove(os.path.join(RP, f"assets/{NS}/textures/item/{name}_{i}.png"))
    for name in used:
        for i in range(FRAMES[name]):
            t = f"{name}_{i}"
            sf.write(os.path.join(RP, f"assets/{NS}/models/item/{t}.json"), json.dumps(model(t, name in A.NARROW)))
            sf.write(os.path.join(RP, f"assets/{NS}/items/{t}.json"), json.dumps({"model": {"type": "minecraft:model", "model": f"{NS}:item/{t}"}}))
    sf.write(os.path.join(RP, "pack.mcmeta"), mcmeta("보스 스킬 이펙트 (bossfx:*)", 46))
    fd = os.path.join(DP, f"data/{NS}/function")
    w = lambda n, lines: sf.write(os.path.join(fd, n + ".mcfunction"), "\n".join(lines))
    w("load", [f"scoreboard objectives add {NS} dummy"])
    w("tick", [f"execute as @e[type=minecraft:item_display,tag={NS}] at @s run function {NS}:age"])
    w("age", [f"scoreboard players add @s {NS} 1", f'function {NS}:play with entity @s item.components."minecraft:custom_data"'])
    w("play", [f"$function {NS}:fx/$(k)"])
    w("clear", ["# 남은 이펙트를 모두 지운다 (오피용)", f"kill @e[type=minecraft:item_display,tag={NS}]"])
    for n in FUNCS:
        w(n, func_lines(n))
    for n in KINDS:
        w("fx/" + n, kind_lines(n))
    for t in ("load", "tick"):
        sf.write(os.path.join(DP, f"data/minecraft/tags/function/{t}.json"), json.dumps({"values": [f"{NS}:{t}"]}))
    sf.write(os.path.join(DP, "pack.mcmeta"), mcmeta("보스 스킬 이펙트 (bossfx)", 71))
    sf.zipdir(RP, os.path.join(OUT, "보스이펙트_리소스팩.zip"))
    sf.zipdir(DP, os.path.join(OUT, "보스이펙트_데이터팩.zip"))
    print(f"그림 {len(used)}가지, 이펙트 {len(KINDS)}종류, 함수 {len(FUNCS)}개 -> custom-items/boss-fx")


if __name__ == "__main__":
    build()
    wire()
