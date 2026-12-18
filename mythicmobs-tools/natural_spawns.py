"""커스텀 몹 자연 스폰 (Skript 스포너) 만들기: python3 mythicmobs-tools/natural_spawns.py

MythicMobs 의 RandomSpawns 는 바닐라 몹이 '자연스럽게' 생길 때만 그 확률로 끼어든다. 그런데 동물은
청크가 처음 생길 때 말고는 거의 새로 생기지 않아서 (특히 낮), 확률을 올려도 커스텀 몹이 잘 안 보인다.
그래서 Skript 가 직접 몇 초마다 플레이어 둘레(24~48칸)에 자리를 골라 몹을 부르게 한다.

  - 몹마다 규칙은 mythicmobs-*/MythicMobs/RandomSpawns/*.yml 을 그대로 읽는다
    (MobType, Biomes, PositionType, Chance, Cooldown, mobsinradius 마릿수 제한, outside/height/lightlevel)
  - 바이옴 검사는 바닐라 명령어가 한다: 데이터팩의 바이옴 태그 #cmspawn:<규칙> 와
    `execute ... if biome ~ ~ ~ #cmspawn:<규칙> run mm mobs spawn ...`
    (그래서 Skript 의 바이옴 이름이나 월드 이름에 기대지 않는다)
  - 마릿수 제한: 몹이 생길 때 붙는 표시(scoreboard tag) cmob, cmobk_<우두머리 이름> 를 센다.
    이 표시를 붙이는 줄을 각 몹 Mobs/*.yml 의 Skills 에 넣는다 (없을 때만)
  - MythicMobs RandomSpawns 는 그대로 둔다 (둘 다 같은 표시로 세므로 마릿수 제한은 함께 지켜진다)

만드는 것 (natural-spawns/)
  skript/natural_spawns.sk      plugins/Skript/scripts/
  datapack/, 자연스폰_데이터팩.zip  world/datapacks/  (바이옴 태그)
"""

import glob
import io
import json
import os
import re
import sys
import zipfile

import yaml

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "natural-spawns")
NS = "cmspawn"

# 월드 이름 -> 종류 (Skript 가 플레이어 월드 이름 끝으로 고른다)
KIND = {"world": "overworld", "world_nether": "nether", "world_the_end": "end", "world_heaven_heaven": "heaven"}
HEAVEN_BIOMES = ["heaven:meadow"]

# 한 번에 너무 많이 나오지 않게: 플레이어 둘레 64칸 안 커스텀 몹이 이만큼이면 더 안 부른다
AREA_CAP = 10
INTERVAL = 4          # 초마다 한 번 시도
MIN_DIST, MAX_DIST = 24, 48


def read_rules():
    rules = []
    for f in sorted(glob.glob(os.path.join(ROOT, "mythicmobs-*/MythicMobs/RandomSpawns/*.yml"))):
        d = yaml.safe_load(open(f, encoding="utf-8"))
        for name, v in d.items():
            conds = v.get("Conditions", [])
            types, cap, radius = [v["MobType"]], 4, 64
            outside = None
            ymax = dark = None
            for c in conds:
                m = re.match(r"mobsinradius\{types=([^;]+);a=<(\d+);r=(\d+)\}", c)
                if m:
                    types = m.group(1).split(",")
                    cap, radius = int(m.group(2)), int(m.group(3))
                if c.startswith("outside"):
                    outside = c.endswith("true")
                m = re.match(r"height\{h=(-?\d+)to(-?\d+)\}", c)
                if m:
                    ymax = int(m.group(2))
                m = re.match(r"lightlevel\{l=(\d+)to(\d+)\}", c)
                if m:
                    dark = int(m.group(2))
            world = v["Worlds"] if isinstance(v["Worlds"], str) else v["Worlds"][0]
            kind = KIND[world]
            pt = v.get("PositionType")
            if pt == "SEA":
                pos = "water"
            elif outside is False or pt is None:
                pos = "deepcave" if (ymax is not None or dark is not None) else "cave"
            elif kind == "nether":
                pos = "ground"
            else:
                pos = "surface"
            if v.get("Biomes"):
                biomes = [b if ":" in b else "minecraft:" + b for b in v["Biomes"]]
            elif kind == "heaven":
                biomes = HEAVEN_BIOMES
            else:
                biomes = ["#minecraft:is_" + kind]
            rules.append({
                "rule": name.lower(), "mob": v["MobType"], "kind": kind, "pos": pos,
                "chance": float(v["Chance"]), "cool": int(v.get("Cooldown", 30)),
                "types": types, "key": types[0], "cap": cap, "radius": radius,
                "ymax": ymax, "dark": dark, "biomes": biomes,
            })
    return rules


# ---------------------------------------------------------------- 몹 파일에 표시 붙이는 줄 넣기
def tag_mobs(rules):
    want = {}                                    # 몹 이름 -> 우두머리 이름
    for r in rules:
        for t in r["types"]:
            want[t] = r["key"]
    files = glob.glob(os.path.join(ROOT, "mythicmobs-*/MythicMobs/Mobs/*.yml"))
    done = set()
    for f in files:
        lines = open(f, encoding="utf-8").read().split("\n")
        changed = False
        i = 0
        cur = None
        while i < len(lines):
            ln = lines[i]
            m = re.match(r"^([A-Za-z0-9_]+):\s*$", ln)
            if m:
                cur = m.group(1)
            if cur in want and ln.rstrip() == "  Skills:":
                # 이 몹 블록에 이미 있으면 건너뛴다
                j = i + 1
                has = False
                while j < len(lines) and not re.match(r"^[A-Za-z0-9_]+:\s*$", lines[j]):
                    if "cmobk_" in lines[j]:
                        has = True
                    j += 1
                if not has:
                    lines[i + 1:i + 1] = [
                        "  - addtag{tag=cmob} @self ~onSpawn              # 자연 스폰 마릿수 세기 (natural_spawns.sk)",
                        f"  - addtag{{tag=cmobk_{want[cur]}}} @self ~onSpawn",
                    ]
                    changed = True
                done.add(cur)
            i += 1
        if changed:
            open(f, "w", encoding="utf-8").write("\n".join(lines))
            print("tagged:", os.path.relpath(f, ROOT))
    missing = set(want) - done
    assert not missing, missing


# ---------------------------------------------------------------- 데이터팩 (바이옴 태그)
def datapack(rules):
    files = {"pack.mcmeta": json.dumps({"pack": {
        "description": "커스텀 몹 자연 스폰용 바이옴 태그 (cmspawn:*)",
        "pack_format": 121, "supported_formats": {"min_inclusive": 121, "max_inclusive": 999},
        "min_format": 121, "max_format": 999}}, ensure_ascii=False, indent=2)}
    for r in rules:
        files[f"data/{NS}/tags/worldgen/biome/{r['rule']}.json"] = json.dumps(
            {"values": [{"id": b, "required": False} for b in r["biomes"]]}, indent=2)
    base = os.path.join(OUT, "datapack")
    for p, t in files.items():
        full = os.path.join(base, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(t + "\n")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(files):
            zi = zipfile.ZipInfo(p, (2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, files[p] + "\n")
    with open(os.path.join(OUT, "자연스폰_데이터팩.zip"), "wb") as f:
        f.write(buf.getvalue())


# ---------------------------------------------------------------- Skript
SK_BODY = r'''
# 월드 이름 끝으로 종류를 고른다 (기본 월드 이름이 world 가 아니어도 된다)
function cmsKind(w: world) :: text:
	set {_n} to "%{_w}%"
	if {_n} contains "heaven":
		return "heaven"
	if {_n} ends with "_nether":
		return "nether"
	if {_n} ends with "_the_end":
		return "end"
	return "overworld"

# 몹을 놓을 자리 찾기. 못 찾으면 아무것도 돌려주지 않는다.
#   surface  하늘이 보이는 땅 위 (물, 용암, 나뭇잎 위는 안 됨)
#   water    바다·강 물속 (물 3칸 이상)
#   ground   플레이어 높이 근처의 땅 (네더)
#   cave     하늘이 안 보이는 굴 바닥 / deepcave: 거기에 높이·어두움 조건
function cmsSpot(p: player, pos: text, ymax: number, dark: number) :: location:
	set {_w} to world of {_p}
	set {_a} to random number between 0 and 360
	set {_d} to random number between {@min_dist} and {@max_dist}
	set {_x} to floor(x-coordinate of {_p} + {_d} * cos({_a})) + 0.5
	set {_z} to floor(z-coordinate of {_p} + {_d} * sin({_a})) + 0.5
	if {_pos} is "surface":
		set {_b} to highest solid block at location({_x}, 64, {_z}, {_w})
		set {_by} to floor(y-coordinate of {_b})
		block at location({_x}, {_by}, {_z}, {_w}) is not passable
		block at location({_x}, {_by}, {_z}, {_w}) is not water
		block at location({_x}, {_by}, {_z}, {_w}) is not lava
		"%type of block at location({_x}, {_by}, {_z}, {_w})%" does not contain "leaves"
		block at location({_x}, {_by} + 1, {_z}, {_w}) is passable
		block at location({_x}, {_by} + 1, {_z}, {_w}) is not water
		block at location({_x}, {_by} + 1, {_z}, {_w}) is not lava
		return location({_x}, {_by} + 1, {_z}, {_w})
	if {_pos} is "water":
		set {_y} to 66
		loop 26 times:
			set {_b} to block at location({_x}, {_y}, {_z}, {_w})
			if {_b} is water:
				if block at location({_x}, {_y} - 3, {_z}, {_w}) is water:
					set {_res} to location({_x}, {_y} - 2, {_z}, {_w})
				exit loop
			if {_b} is not passable:
				if {_b} is not ice:
					exit loop
			subtract 1 from {_y}
		return {_res}
	# ground / cave / deepcave: 플레이어 높이 위 10칸부터 아래로 훑어 바닥을 찾는다
	set {_y} to floor(y-coordinate of {_p}) + 10
	loop 30 times:
		if block at location({_x}, {_y}, {_z}, {_w}) is not passable:
			if block at location({_x}, {_y} + 1, {_z}, {_w}) is passable:
				if block at location({_x}, {_y} + 2, {_z}, {_w}) is passable:
					if block at location({_x}, {_y} + 1, {_z}, {_w}) is not lava:
						if block at location({_x}, {_y} + 1, {_z}, {_w}) is not water:
							set {_res} to location({_x}, {_y} + 1, {_z}, {_w})
							exit loop
		subtract 1 from {_y}
	{_res} is set
	if {_pos} is not "ground":
		# 굴: 머리 위가 막혀 있어야 한다
		set {_top} to highest solid block at {_res}
		floor(y-coordinate of {_top}) > y-coordinate of {_res} + 3
	if {_pos} is "deepcave":
		y-coordinate of {_res} <= {_ymax}
		light level at {_res} <= {_dark}
	return {_res}

# 규칙의 몹이 둘레에 몇 마리 있나 (우두머리·따라오는 몹 모두)
function cmsCount(l: location, r: text) :: number:
	set {_c} to 0
	set {_tag} to "cmobk_%{-cms::key::%{_r}%}%"
	loop entities in radius {-cms::radius::%{_r}%} around {_l}:
		if scoreboard tags of loop-entity contain {_tag}:
			add 1 to {_c}
	return {_c}

# 몹 부르기: 그 자리 바이옴이 규칙의 바이옴 태그에 들 때만 바닐라 execute 가 mm 명령을 실행한다
function cmsSpawn(p: player, l: location, r: text):
	set {_x} to x-coordinate of {_l}
	set {_y} to y-coordinate of {_l}
	set {_z} to z-coordinate of {_l}
	set {_yaw} to random integer between 0 and 359
	execute console command "execute at %uuid of {_p}% positioned %{_x}% %{_y}% %{_z}% if biome ~ ~ ~ #cmspawn:%{_r}% run mm mobs spawn %{-cms::mob::%{_r}%}% 1 %world of {_l}%,%{_x}%,%{_y}%,%{_z}%,%{_yaw}%,0"

function cmsTry(p: player):
	set {_kind} to cmsKind(world of {_p})
	set {_near} to 0
	loop entities in radius 64 around {_p}:
		if scoreboard tags of loop-entity contain "cmob":
			add 1 to {_near}
	{_near} < {@area_cap}
	set {_now} to unix timestamp of now
	set {_n} to 0
	loop {-cms::rules::%{_kind}%::*}:
		set {_r} to loop-value
		set {_ok} to true
		if {-cms::next::%{_r}%} is set:
			if {-cms::next::%{_r}%} > {_now}:
				set {_ok} to false
		if {_ok} is true:
			if chance of ({-cms::chance::%{_r}%} * {@mult}):
				set {_pos} to {-cms::pos::%{_r}%}
				if {_tried::%{_pos}%} is not set:
					set {_tried::%{_pos}%} to true
					set {_spot::%{_pos}%} to cmsSpot({_p}, {_pos}, {-cms::ymax::%{_r}%}, {-cms::dark::%{_r}%})
				set {_l} to {_spot::%{_pos}%}
				if {_l} is set:
					set {_far} to true
					loop all players in radius 16 around {_l}:
						set {_far} to false
					if {_far} is true:
						if cmsCount({_l}, {_r}) < {-cms::cap::%{_r}%}:
							cmsSpawn({_p}, {_l}, {_r})
							add 1 to {_n}
							set {_sent::%{_n}%} to {_r}
							set {_at::%{_n}%} to {_l}
	{_n} > 0
	# 정말 나왔으면 (바이옴이 맞았으면) 그 규칙의 쿨타임을 건다
	wait 3 ticks
	loop {_n} times:
		set {_k} to loop-number
		set {_r} to {_sent::%{_k}%}
		set {_tag} to "cmobk_%{-cms::key::%{_r}%}%"
		loop entities in radius 4 around {_at::%{_k}%}:
			if scoreboard tags of loop-entity contain {_tag}:
				set {-cms::next::%{_r}%} to (unix timestamp of now) + {-cms::cool::%{_r}%}

every {@interval}:
	{-cms::off} is not set
	loop all players:
		if loop-player's gamemode is not spectator:
			cmsTry(loop-player)

command /자연스폰 [<text>]:
	permission: op
	trigger:
		if arg-1 is "끄기":
			set {-cms::off} to true
			send "&e[자연스폰] 커스텀 몹 자연 스폰을 껐어요 (/자연스폰 켜기)"
		else if arg-1 is "켜기":
			delete {-cms::off}
			send "&a[자연스폰] 커스텀 몹 자연 스폰을 켰어요"
		else:
			set {_k} to cmsKind(world of player)
			set {_st} to "켜짐"
			if {-cms::off} is set:
				set {_st} to "꺼짐"
			send "&6[자연스폰] &f%{_st}% &7· 지금 월드 종류: &e%{_k}% &7(규칙 %size of {-cms::rules::%{_k}%::*}%개)"
			set {_c} to 0
			loop entities in radius 64 around player:
				if scoreboard tags of loop-entity contain "cmob":
					add 1 to {_c}
			send "&7주변 64칸 커스텀 몹 %{_c}%마리 (최대 {@area_cap}마리까지 더 부름)"
'''


def skript(rules):
    out = [
        "# 커스텀 몹 자연 스폰 (Skript 2.17 이상, Paper 26.3, MythicMobs)",
        "# 넣을 곳: plugins/Skript/scripts/natural_spawns.sk  ->  /sk reload natural_spawns",
        "# 함께 넣을 것: world/datapacks/자연스폰_데이터팩.zip (바이옴 태그), 몹 파일(Mobs/*.yml 의 cmob 표시)",
        "# 이 파일은 mythicmobs-tools/natural_spawns.py 가 RandomSpawns/*.yml 을 읽어 만든다. 직접 고치지 말고 그쪽을 고치세요.",
        "#",
        f"# {INTERVAL}초마다 플레이어마다 둘레 {MIN_DIST}~{MAX_DIST}칸에 자리를 하나 골라, 그 월드의 규칙마다 확률(Chance)을 굴려",
        "# 바이옴이 맞으면 몹을 부른다. 규칙마다 마릿수 제한(mobsinradius)과 쿨타임(Cooldown)을 지킨다.",
        "# 많이/적게 나오게 하려면 아래 mult 를 바꾼다 (2 = 두 배). /자연스폰 끄기 · 켜기 · (상태 보기)",
        "",
        "options:",
        f"\tinterval: {INTERVAL} seconds",
        f"\tmin_dist: {MIN_DIST}",
        f"\tmax_dist: {MAX_DIST}",
        f"\tarea_cap: {AREA_CAP}",
        "\tmult: 1",
        "",
        "on load:",
        "\tdelete {-cms::rules::*}",
    ]
    for r in rules:
        k = r["rule"]
        out += [f"\t# {r['mob']}: {r['kind']} {r['pos']}, {', '.join(r['biomes'])}",
                f'\tset {{-cms::mob::{k}}} to "{r["mob"]}"',
                f'\tset {{-cms::key::{k}}} to "{r["key"]}"',
                f'\tset {{-cms::pos::{k}}} to "{r["pos"]}"',
                f"\tset {{-cms::chance::{k}}} to {r['chance']}",
                f"\tset {{-cms::cool::{k}}} to {r['cool']}",
                f"\tset {{-cms::cap::{k}}} to {r['cap']}",
                f"\tset {{-cms::radius::{k}}} to {r['radius']}",
                f"\tset {{-cms::ymax::{k}}} to {r['ymax'] if r['ymax'] is not None else 320}",
                f"\tset {{-cms::dark::{k}}} to {r['dark'] if r['dark'] is not None else 15}",
                f'\tadd "{k}" to {{-cms::rules::{r["kind"]}::*}}']
    sk = "\n".join(out) + "\n" + SK_BODY
    p = os.path.join(OUT, "skript", "natural_spawns.sk")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(sk)


def readme(rules):
    rows = "\n".join(f"| {r['mob']} | {r['kind']} | {r['pos']} | {', '.join(b.replace('minecraft:', '') for b in r['biomes'])} "
                     f"| {r['chance'] * 100:g}% | {r['cool']}초 | {r['radius']}칸에 {r['cap']}마리 미만 |" for r in rules)
    text = f"""# 커스텀 몹 자연 스폰 (Skript 스포너)

MythicMobs 의 자연 스폰(RandomSpawns)은 **바닐라 몹이 자연스럽게 생길 때만** 그 확률로 끼어듭니다.
동물은 청크가 처음 생길 때 말고는 거의 새로 생기지 않아서, 확률을 올려도 커스텀 몹이 잘 안 보였습니다.
그래서 Skript 가 직접 **{INTERVAL}초마다 플레이어 둘레 {MIN_DIST}~{MAX_DIST}칸**에 자리를 골라 몹을 부릅니다.

- 규칙(바이옴, 확률, 쿨타임, 마릿수 제한)은 각 몹 폴더의 `MythicMobs/RandomSpawns/*.yml` 을 그대로 씁니다.
  확률은 이제 "{INTERVAL}초마다, 플레이어마다" 굴립니다.
- 바이옴 검사는 데이터팩의 바이옴 태그(`#cmspawn:<규칙>`)로 바닐라 명령어가 합니다. 월드 이름이 `world` 가 아니어도 됩니다.
- 플레이어 둘레 64칸에 커스텀 몹이 {AREA_CAP}마리 이상이면 더 부르지 않고, 다른 플레이어 16칸 안에는 부르지 않습니다.
- 몹이 생기면 몹 파일의 `addtag` 줄이 `cmob`, `cmobk_<이름>` 표시를 붙여서 마릿수를 셉니다.
- MythicMobs RandomSpawns 도 그대로 둡니다 (같은 표시로 세므로 마릿수 제한은 함께 지켜집니다).

## 설치

1. `자연스폰_데이터팩.zip` -> `world/datapacks/` (서버를 다시 켜거나 `/reload`)
2. `skript/natural_spawns.sk` -> `plugins/Skript/scripts/` -> `/sk reload natural_spawns`
3. 몹 파일(`plugins/MythicMobs/Mobs/*.yml`)도 새 것으로 바꾸고 `/mm reload` (표시 붙이는 줄이 들어 있음)

`서버용_전체.zip` 에 모두 들어 있습니다.

## 명령어 (오피)

- `/자연스폰`: 지금 월드 종류, 규칙 수, 주변 커스텀 몹 수
- `/자연스폰 끄기`, `/자연스폰 켜기`

많이 / 적게 나오게 하려면 `natural_spawns.sk` 맨 위 `options` 의 `mult` (2 = 두 배), `interval`, `area_cap` 을 바꿉니다.

## 규칙

| 몹 | 월드 | 자리 | 바이옴 | {INTERVAL}초마다 확률 | 쿨타임 | 마릿수 제한 |
|---|---|---|---|---|---|---|
{rows}

자리: surface 하늘이 보이는 땅 위, water 물속, ground 네더 땅, cave 굴(하늘이 안 보이는 곳), deepcave 굴 + 높이·어두움 조건

## 다시 만들기

`python3 mythicmobs-tools/natural_spawns.py` (RandomSpawns 를 고친 뒤) -> `python3 downloads/make_downloads.py`
"""
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write(text)


def main():
    rules = read_rules()
    tag_mobs(rules)
    datapack(rules)
    skript(rules)
    readme(rules)
    print(f"{len(rules)} rules -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
