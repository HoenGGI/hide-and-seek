"""은하 제단: 태양 대신전 돔 아래 둥근 고리. 차원의 조각 넷을 꽂으면 은하의 조각으로 합쳐지고, 은하의 조각을 꽂고 뺄 수 있다.

블록(altar), 보이지 않는 누르는 자리와 조각이 보이는 자리(entities), 움직이게 하는 데이터팩 함수(files)를 함께 만든다.
플러그인 없이 데이터팩만으로 돌아간다. 조각은 custom_data {fragment:{id:...}} 로 알아본다 (custom-items/tools/fragments.py).

  누르는 자리   interaction 엔티티, 꼬리표 relic.galaxy   (relic.full = 은하의 조각이 꽂힘, relic.fusing = 합쳐지는 중)
                (relic.temple = 신전 제단, relic.storm = 제우스를 부르는 중)
  보이는 자리   item_display 다섯, 꼬리표 relic.slot + relic.heaven / earth / nether / end / whole

은하의 조각이 꽂힌 고리에 피뢰침을 쓰면 신들의 왕 제우스를 부른다 (mythicmobs-zeus). 몹은 플러그인이 만들어야 하므로
표식(armor_stand, 꼬리표 relic_zeus)을 잠깐 세우고, 스크립트 zeus.sk 가 그것을 알아보고 부른다.
"""

import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
for p in ("custom-items/tools", "dimension-heaven"):
    sys.path.insert(0, os.path.join(ROOT, p))
import fragments as FR  # noqa: E402
from heaven_structures import Byte, Double, Float, Int, NList  # noqa: E402

NS, FN = "relic", "galaxy"
S = 2.0                                                  # 조각 하나의 크기(칸). 합친 원은 지름 4칸
GAP = 0.08                                               # 합쳐지기 전 조각 사이 틈
SPIN = 40                                                # 45도 도는 데 걸리는 틱
FAR = 96                                                 # 제우스를 부를 때 하늘 소리와 제목이 닿는 거리
TEMPLE_SPOT = (-14.5, 49)                                # 신전 제단: 진열대에서 앞마당 한가운데까지 (위아래, 앞)
PLAIN_SPOT = (-3.5, 8)                                   # 따로 세운 제단: 앞 8칸, 고리 밑과 같은 높이
SIDE = {it["id"]: (it["pos"][0] * 2 - 1, 1 - it["pos"][1] * 2) for it in FR.ITEMS}


# ---------------------------------------------------------------- 블록
def altar(t, cx, y, z, S_):
    """고리 (7 x 7, 앞뒤가 뚫린 둥근 구멍). y 는 고리의 맨 아래 칸. S_ 는 sun_temple 모듈(블록 이름)"""
    mc = S_.mc
    cy = y + 3
    corner = {(-1, 1): "blue_ice", (1, 1): "moss_block", (-1, -1): "red_nether_bricks", (1, -1): "amethyst_block"}
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            d = math.hypot(dx, dy)
            if d < 2.6:
                t.set(cx + dx, cy + dy, z, S_.AIR)
            elif d < 3.3:
                k = (dx // 2 if abs(dx) == 2 else 0, dy // 2 if abs(dy) == 2 else 0)
                t.set(cx + dx, cy + dy, z, mc(corner[k]) if abs(dx) == abs(dy) == 2 else S_.CHC if dx == 0 or dy == 0 else S_.CUB)
    for sx, f in ((-1, "east"), (1, "west")):           # 바깥 모서리를 계단으로 둥글게
        for dy in (-3, -2, 2, 3):
            t.set(cx + (2 if abs(dy) == 3 else 3) * sx, cy + dy, z, S_.stair(S_.CUS, f, "top" if dy < 0 else "bottom"))
    t.set(cx, y, z, S_.GOLD)
    for s in (-1, 1):                                    # 받침
        t.set(cx + 3 * s, y, z, S_.CHQ)
    t.set(cx, y + 7, z, mc("lightning_rod", facing="up", powered=False, waterlogged=False))


def _pose(x, y, k, rot=0.0):
    a = math.radians(rot) / 2
    f = lambda *v: "[" + ",".join(f"{round(q, 4)}f" for q in v) + "]"
    return f"transformation:{{translation:{f(x, y, 0)},left_rotation:{f(0, 0, math.sin(a), math.cos(a))},scale:{f(k, k, k)},right_rotation:{f(0, 0, 0, 1)}}}"


def entities(cx, y, z, temple=False):
    """구조물에 넣는 엔티티. (cx, y, z) 는 altar() 와 같은 칸. temple: 신전에 붙은 제단 (제우스가 신전 앞마당에 내려온다)"""
    fl = lambda *v: NList(5, [Float(q) for q in v])
    cy = y + 3
    def ent(py, nbt):
        return {"pos": NList(6, [Double(cx + 0.5), Double(py), Double(z + 0.5)]),
                "blockPos": NList(3, [Int(cx), Int(int(py)), Int(z)]), "nbt": nbt}
    out = [ent(cy + 0.5 - 2.2, {"id": "minecraft:interaction", "width": Float(3.4), "height": Float(4.4), "response": Byte(1),
                                "Tags": NList(8, ["relic.galaxy"] + ["relic.temple"] * temple)})]
    for k in [i["id"] for i in FR.ITEMS] + ["whole"]:
        out.append(ent(cy + 0.5, {
            "id": "minecraft:item_display", "item_display": "fixed", "Rotation": fl(0, 0), "view_range": Float(2.0),
            "brightness": {"sky": Int(15), "block": Int(15)}, "Tags": NList(8, ["relic.slot", f"relic.{k}"]),
            "transformation": {"left_rotation": fl(0, 0, 0, 1), "right_rotation": fl(0, 0, 0, 1),
                               "translation": fl(0, 0, 0), "scale": fl(0.01, 0.01, 0.01)}}))
    return out


# ---------------------------------------------------------------- 함수 (마인크래프트 26.3)
def functions():
    P = "@a[tag=relic.user,limit=1]"                     # 방금 누른 사람
    slot = lambda k: f"@n[type=minecraft:item_display,tag=relic.{k},distance=..4]"
    pred = lambda k: f'minecraft:debug_stick[minecraft:custom_data~{{fragment:{{id:"{k}"}}}}]'
    fn = lambda n: f"function {NS}:{FN}/{n}"
    say = lambda who, *parts: f"tellraw {who} " + json.dumps(list(parts), ensure_ascii=False)
    tx = lambda t, c="gray": {"text": t, "color": c}
    snd = lambda n, vol=1, pit=1: f"playsound minecraft:{n} block @a[distance=..48] ~ ~2.2 ~ {vol} {pit}"
    par = lambda n, sp, v, c: f"particle minecraft:{n} ~ ~2.2 ~ {sp} {sp} {sp} {v} {c}"
    pose = lambda k, dur, *a: f"data merge entity {slot(k)} {{start_interpolation:0,interpolation_duration:{dur},{_pose(*a)}}}"
    has = lambda k: f"items entity {slot(k)} contents *"
    ROD = "#minecraft:lightning_rods"
    HINT = tx("  피뢰침을 들고 우클릭하면 신들의 왕을 부른다.", "yellow")
    ids = [i["id"] for i in FR.ITEMS]
    out = {}

    out["load"] = [f"scoreboard objectives add {NS}.{FN} dummy", "scoreboard objectives add relic.click dummy", f"schedule {fn('loop')} 10t replace"]
    out["load"].insert(2, "scoreboard objectives add relic.storm dummy")
    out["loop"] = ["# 0.5초마다. 불러와진 제단만 움직인다",
                   f"execute as @e[type=minecraft:interaction,tag=relic.full] at @s run {fn('spin')}",
                   f"execute as @e[type=minecraft:interaction,tag=relic.fusing] at @s run {fn('fusing')}",
                   f"execute as @e[type=minecraft:interaction,tag=relic.storm] at @s run {fn('storm')}",
                   f"schedule {fn('loop')} 10t replace"]

    # 누르기: 발전 과제 보상으로 불린다 (누른 사람이 누른 자리에서)
    out["use"] = [f"advancement revoke @s only {NS}:{FN}", "tag @a remove relic.user", "tag @s add relic.user",
                  f"execute as @e[type=minecraft:interaction,tag=relic.galaxy,distance=..10] if data entity @s interaction at @s run {fn('click')}",
                  "tag @s remove relic.user"]
    out["click"] = ["data remove entity @s interaction",
                    "# 우클릭을 누르고 있으면 4틱마다 다시 불린다. 앞 클릭과 6틱 안이면 무시 (꽂자마자 빠지지 않게)",
                    "execute store result score #now relic.click run time query gametime",
                    "scoreboard players operation #gap relic.click = #now relic.click",
                    "scoreboard players operation #gap relic.click -= @s relic.click",
                    "scoreboard players operation @s relic.click = #now relic.click",
                    "execute if score #gap relic.click matches 0..6 run return 0",
                    "execute if entity @s[tag=relic.fusing] run return 0",
                    "execute if entity @s[tag=relic.storm] run return 0",
                    f"execute if items entity {P} weapon.mainhand {ROD} run return run {fn('put_rod')}"]
    for k in ids + ["galaxy"]:
        out["click"].append(f"execute if items entity {P} weapon.mainhand {pred(k)} run return run {fn('put_' + k)}")
    out["click"] += [f"execute unless items entity {P} weapon.mainhand * run return run {fn('take')}", fn("look")]

    # 조각 꽂기
    busy = f"execute if entity @s[tag=relic.full] run return run " + say(P, tx("이미 "), tx("은하의 조각", "aqua"), tx("이 꽂혀 있다. (빈손으로 우클릭하면 뺀다)"))
    for it in FR.ITEMS:
        k, (sx, sy) = it["id"], SIDE[it["id"]]
        out["put_" + k] = [
            busy,
            f"execute if {has(k)} run return run " + say(P, tx(it["name"], it["color"]), tx("은 이미 꽂혀 있다.")),
            f"clear {P} {pred(k)} 1",
            f"item replace entity {slot(k)} contents with {FR.item_text(it)}",
            pose(k, 8, sx * (S / 2 + GAP), sy * (S / 2 + GAP), S),
            snd("block.end_portal_frame.fill", 1, 0.9), snd("block.amethyst_block.chime", 1, 1.2), par("end_rod", 0.8, 0.03, 12),
            say(P, tx(it["name"], it["color"]), tx("이 고리에 맞물렸다.")),
            "execute " + " ".join(f"if {has(q)}" for q in ids) + f" run return run {fn('fuse')}",
            fn("missing")]
    out["missing"] = [f"execute unless {has(i['id'])} run " + say(P, tx("  빈 자리: ", "dark_gray"), tx(i["name"], i["color"]), tx(f" · {i['realm']}", "dark_gray"))
                      for i in FR.ITEMS]

    # 넷이 다 모이면 합쳐진다
    out["fuse"] = ["tag @s add relic.fusing", f"scoreboard players set @s {NS}.{FN} 0", snd("block.beacon.power_select", 1, 0.6)]
    T = f"execute if score @s {NS}.{FN} matches"
    out["fusing"] = [f"scoreboard players add @s {NS}.{FN} 1",
                     f"{T} 2 run {fn('fuse_close')}",
                     f"{T} 2..5 run " + par("reverse_portal", 1.2, 0.08, 60),
                     f"{T} 4 run " + snd("block.beacon.activate", 1, 1.3),
                     f"{T} 6.. run {fn('fuse_end')}"]
    out["fuse_close"] = [pose(k, 16, SIDE[k][0] * S / 2, SIDE[k][1] * S / 2, S) for k in ids]
    out["fuse_end"] = ["tag @s remove relic.fusing", fn("clear_quarters"), fn("show_whole"),
                       "execute as @a[distance=..48] run " + fn("fuse_title"), say("@a[distance=..48]", HINT),
                       par("end_rod", 0.4, 0.25, 120), par("reverse_portal", 1.5, 0.3, 200), snd("ui.toast.challenge_complete", 1, 1)]
    out["fuse_title"] = ["title @s times 10 60 20",
                         "title @s subtitle " + json.dumps(tx("네 세계의 조각이 하나가 되었다", "white"), ensure_ascii=False),
                         "title @s title " + json.dumps({"text": "은하의 조각", "color": "aqua", "bold": True}, ensure_ascii=False)]
    out["clear_quarters"] = [c for k in ids for c in (f"item replace entity {slot(k)} contents with minecraft:air", pose(k, 0, 0, 0, 0.01))]
    out["show_whole"] = ["tag @s add relic.full", f"scoreboard players set @s {NS}.{FN} -1",
                         f"item replace entity {slot('whole')} contents with {FR.item_text(FR.GALAXY)}", pose("whole", 6, 0, 0, 2 * S)]

    # 은하의 조각 꽂기
    out["put_galaxy"] = [busy] + [
        f"execute if {has(k)} run return run " + say(P, tx("고리에 다른 조각이 꽂혀 있다. (빈손으로 우클릭하면 뺀다)")) for k in ids] + [
        f"clear {P} {pred('galaxy')} 1", fn("show_whole"),
        snd("block.end_portal_frame.fill", 1, 0.7), snd("block.beacon.activate", 1, 1.3), par("end_rod", 0.8, 0.08, 50),
        say("@a[distance=..48]", tx("은하의 조각", "aqua"), tx("이 고리에 꽂혔다. 고리 안에서 은하가 돌고, 하늘이 낮게 운다.")),
        say("@a[distance=..48]", HINT)]

    # 돌기: 2초마다 45도
    n = SPIN // 10
    out["spin"] = [f"scoreboard players add @s {NS}.{FN} 1", f"execute if score @s {NS}.{FN} matches {8 * n}.. run scoreboard players set @s {NS}.{FN} 0"]
    for i in range(8):
        out["spin"].append(f"{T} {i * n} run " + pose("whole", SPIN, 0, 0, 2 * S, (i + 1) * 45 % 360))
    out["spin"].append(par("end_rod", 1.1, 0.01, 1))

    # 빈손: 빼기
    out["take"] = [f"execute if entity @s[tag=relic.full] run return run {fn('take_whole')}",
                   "execute " + " ".join(f"unless {has(k)}" for k in ids) + f" run return run {fn('look')}"]
    out["take"] += [f"execute if {has(i['id'])} run give {P} {FR.item_text(i)}" for i in FR.ITEMS]
    out["take"] += [fn("clear_quarters"), snd("block.beacon.deactivate", 0.6, 1.4), say(P, tx("꽂혀 있던 조각을 뺐다."))]
    out["take_whole"] = ["tag @s remove relic.full", f"give {P} {FR.item_text(FR.GALAXY)}",
                         f"item replace entity {slot('whole')} contents with minecraft:air", pose("whole", 0, 0, 0, 0.01),
                         snd("block.beacon.deactivate", 1, 1.2), par("reverse_portal", 0.8, 0.05, 40),
                         say(P, tx("은하의 조각", "aqua"), tx("을 뺐다."))]
    out["look"] = [f"execute if entity @s[tag=relic.full] run return run " + fn("look_full"),
                   say(P, tx("둥근 고리 한가운데가 비어 있다. 네 세계의 조각이 맞물릴 자리다.")),
                   fn("missing")]
    out["look_full"] = [say(P, tx("고리 안에서 은하가 돌고, 하늘이 낮게 운다. (빈손으로 우클릭하면 뺀다)")), say(P, HINT)]

    # ------------------------------------------------ 신들의 왕 부르기: 은하의 조각이 꽂힌 고리에 피뢰침
    all_ = f"@a[distance=..{FAR}]"
    zeus = "@e[tag=zeus_boss]"
    ZS = f"execute if score @s relic.storm matches"
    sky = lambda n, vol, pit: f"execute as {all_} at @s run playsound minecraft:{n} hostile @s ~ ~ ~ {vol} {pit}"
    out["put_rod"] = [
        "execute unless entity @s[tag=relic.full] run return run " + say(P, tx("피뢰침에 정전기만 튄다. 고리에 "), tx("은하의 조각", "aqua"), tx("이 꽂혀 있어야 한다.")),
        f"execute if entity {zeus} run return run " + say(P, tx("신들의 왕이 이미 땅에 내려와 있다!", "yellow")),
        f"clear {P} {ROD} 1", "tag @s add relic.storm", "scoreboard players set @s relic.storm 0", "weather rain 600s",
        snd("block.end_portal_frame.fill", 1, 0.6), sky("entity.lightning_bolt.thunder", 1, 0.6),
        f"execute as {all_} run {fn('storm_title')}"]
    out["storm_title"] = ["title @s times 10 70 20",
                          "title @s subtitle " + json.dumps(tx("신들의 왕이 앞마당으로 내려온다", "white"), ensure_ascii=False),
                          "title @s title " + json.dumps({"text": "하늘이 갈라진다", "color": "yellow", "bold": True}, ensure_ascii=False)]
    # 내려올 자리: 신전 제단은 앞마당, 따로 세운 제단은 앞 8칸. 구조물이 돌아가도 진열대의 방향을 따라간다
    spots = lambda f: [f"execute if entity @s[tag=relic.temple] at {slot('whole')} positioned ^ ^{TEMPLE_SPOT[0]} ^{TEMPLE_SPOT[1]} run {fn(f)}",
                       f"execute unless entity @s[tag=relic.temple] at {slot('whole')} positioned ^ ^{PLAIN_SPOT[0]} ^{PLAIN_SPOT[1]} run {fn(f)}"]
    out["storm"] = ["# 0.5초마다 한 걸음. 12걸음(6초) 뒤 강림, 그 1.5초 뒤 확인",
                    "scoreboard players add @s relic.storm 1",
                    f"{ZS} 1..12 run particle minecraft:end_rod ~ ~12 ~ 0.15 5 0.15 0.01 40 force",
                    f"{ZS} 1..12 run " + par("electric_spark", 1.2, 0.3, 30),
                    *[f"{ZS} {k} run " + sky("entity.lightning_bolt.thunder", v, pt) for k, v, pt in ((4, 0.6, 0.7), (7, 0.8, 0.8), (10, 1, 0.9))],
                    f"{ZS} 1..12 run " + sky("block.beacon.ambient", 1, 1.6)] + spots("storm_spot") + [
                    f"{ZS} 15.. run {fn('storm_end')}"]
    out["storm_spot"] = ["# 내려올 자리에서: 좁아지는 빛 고리와 하늘까지 뻗는 빛줄기"]
    for k in range(1, 13):
        rad = 7 - (k - 1) * 5 / 11
        for a in range(12):
            t = math.radians(a * 30 + k * 10)
            out["storm_spot"].append(f"{ZS} {k} run particle minecraft:end_rod ~{rad * math.cos(t):.2f} ~0.2 ~{rad * math.sin(t):.2f} 0 0 0 0 1 force")
    out["storm_spot"] += [f"{ZS} 6..12 run particle minecraft:electric_spark ~ ~0.5 ~ 1.5 0.3 1.5 0.2 25 force",
                          f"{ZS} 9..12 run particle minecraft:end_rod ~ ~10 ~ 0.2 6 0.2 0.01 60 force",
                          f"{ZS} 12 run {fn('storm_call')}",
                          f"{ZS} 15 if entity @e[tag=zeus_boss,distance=..32] run tag @s add relic.came"]
    out["storm_call"] = ["# 데이터팩은 플러그인 명령어를 못 쓴다. 표식을 세우면 zeus.sk 가 알아보고 그 자리에 제우스를 부른다",
                         'summon minecraft:armor_stand ~ ~ ~ {Invisible:1b,Marker:1b,NoGravity:1b,Silent:1b,Tags:["relic_zeus"]}',
                         "kill @e[type=minecraft:armor_stand,tag=relic_zeus]"]
    out["storm_end"] = ["tag @s remove relic.storm",
                        f"execute if entity @s[tag=relic.came] run return run {fn('storm_done')}",
                        "# 제우스가 안 왔다: 은하의 조각은 그대로 두고 피뢰침을 돌려준다",
                        'summon minecraft:item ~ ~2.2 ~ {Item:{id:"minecraft:lightning_rod",count:1}}', "weather clear",
                        say(all_, tx("하늘이 대답하지 않는다. 은하의 조각은 그대로 남았다.")),
                        say(all_, tx("  (관리자: MythicMobs 의 Zeus 와 Skript 의 zeus.sk 가 들어 있는지, 난이도가 평화로움이 아닌지 확인)", "dark_gray"))]
    out["storm_done"] = ["# 은하의 조각은 부르는 값으로 사라진다", "tag @s remove relic.came", "tag @s remove relic.full",
                         f"item replace entity {slot('whole')} contents with minecraft:air", pose("whole", 0, 0, 0, 0.01),
                         snd("block.glass.break", 1, 0.6), par("end_rod", 0.6, 0.2, 80), par("reverse_portal", 1, 0.2, 100),
                         say("@a[distance=..48]", tx("은하의 조각", "aqua"), tx("이 빛으로 흩어졌다."))]
    return out


def files():
    out = {f"data/{NS}/function/{FN}/{n}.mcfunction": ("\n".join(c) + "\n").encode("utf-8") for n, c in functions().items()}
    out["data/minecraft/tags/function/load.json"] = {"values": [f"{NS}:{FN}/load"]}
    out[f"data/{NS}/advancement/{FN}.json"] = {
        "criteria": {"use": {"trigger": "minecraft:player_interacted_with_entity", "conditions": {"entity": {
            "type": "minecraft:entity_properties", "entity": "this", "predicate": {"minecraft:entity_type": "minecraft:interaction"}}}}},
        "rewards": {"function": f"{NS}:{FN}/use"}}
    return out
