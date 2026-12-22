"""대장장이의 모루 제작 메뉴 만들기: python3 custom-items/tools/smithing.py

만드는 것
  smithing/skript/smith_anvil.sk  설치형 모루(MythicMobs SmithAnvil) 설치·회수·우클릭 + 갑옷·검·지팡이 제작 메뉴
  smithing/README.md

갑옷 7세트(28부위)는 몹 갑옷(custom-items/tools/mob_armor.py)의 재료와 mob_armor.sk 의 함수
(mobArmorCanMake, mobArmorTake, mobArmorGive, mobArmorCount)를 그대로 쓴다.
검 4자루는 아래 SWORDS 의 재료로 만들고, 아이템은 custom-items/swords/README.md 의 /give 줄을 그대로 준다.
지팡이 5개는 아래 STAFFS 의 재료로 만들고(엘프만, race.sk 의 {race::<uuid>} 가 "elf"),
아이템은 custom-items/staffs/README.md 의 /give 줄을 그대로 준다.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import mob_armor as MA  # noqa: E402

OUT = os.path.join(ROOT, "smithing")
SK = os.path.join(OUT, "skript", "smith_anvil.sk")

# 바닐라 재료: 아이디 -> (Skript 이름, 한글 이름). 이름을 붙인 아이템은 재료로 치지 않는다
VAN = {
    "wooden_sword": ("wooden sword", "나무 검"), "iron_sword": ("iron sword", "철 검"),
    "diamond_sword": ("diamond sword", "다이아몬드 검"), "stick": ("stick", "막대기"),
    "string": ("string", "실"), "iron_ingot": ("iron ingot", "철 주괴"), "leather": ("leather", "가죽"),
    "redstone": ("redstone", "레드스톤"), "diamond": ("diamond", "다이아몬드"),
    "gold_ingot": ("gold ingot", "금 주괴"), "amethyst": ("amethyst shard", "자수정 조각"),
    "netherite_ingot": ("netherite ingot", "네더라이트 주괴"), "bone": ("bone", "뼈"),
    "blaze_rod": ("blaze rod", "블레이즈 막대기"), "blue_ice": ("blue ice", "푸른 얼음"),
    "lightning_rod": ("lightning rod", "피뢰침"), "nether_star": ("nether star", "네더의 별"),
}

# 검: README 의 이름, 재료 [(바닐라 아이디 또는 "@몹 재료 이름", 개수)], 만드는 시간(초)
SWORDS = [
    dict(name="목도", need=[("wooden_sword", 1), ("stick", 8), ("string", 4), ("@방울뱀 허물", 2)], time=4),
    dict(name="철 롱소드", need=[("iron_sword", 1), ("iron_ingot", 16), ("leather", 6), ("redstone", 8),
                             ("@트로오돈 낫발톱", 2)], time=6),
    dict(name="다이아 레이피어", need=[("diamond_sword", 1), ("diamond", 10), ("gold_ingot", 10), ("amethyst", 12),
                                ("@눈표범 송곳니", 3)], time=8),
    dict(name="폭군 쌍검", need=[("@티렉스 이빨", 8), ("@티렉스 비늘가죽", 3), ("netherite_ingot", 2), ("bone", 16),
                             ("leather", 8)], time=12),
]
# 지팡이 (엘프만 만들 수 있다): README 의 이름, 재료, 만드는 시간(초)
STAFFS = [
    dict(name="견습 지팡이", need=[("stick", 6), ("amethyst", 6), ("string", 4), ("@트로오돈 깃털", 3), ("@방울뱀 허물", 2)], time=4),
    dict(name="화염 지팡이", need=[("blaze_rod", 6), ("@불꽃 분비샘", 4), ("@불도롱뇽 점액", 8), ("iron_ingot", 8)], time=6),
    dict(name="서리 지팡이", need=[("blue_ice", 12), ("@눈표범 송곳니", 4), ("@눈표범 모피", 4), ("diamond", 6)], time=8),
    dict(name="뇌전 지팡이", need=[("lightning_rod", 6), ("gold_ingot", 16), ("@독수리 칼깃", 8), ("@독수리 발톱", 2),
                               ("@구름 결정", 3)], time=10),
    # 전설: 천국(수호자)과 엔드(공허 추적자, 코러스 골렘, 공허 해파리) 전리품
    dict(name="성좌 지팡이", need=[("nether_star", 2), ("@후광 조각", 2), ("@수호자의 깃털", 4), ("@위상 송곳니", 3),
                               ("@코러스 심장", 2), ("@해파리 결정", 4), ("amethyst", 16)], time=15),
]
ARMOR_TIME = {2: 4, 3: 6, 4: 8, 5: 10}     # 갑옷 등급 -> 만드는 시간(초)
TIER_COLOR = {"white": "&f", "green": "&a", "aqua": "&b", "light_purple": "&d", "gold": "&6"}
SWORD_COL = 8                               # 메뉴에서 검이 놓이는 세로줄 (0~8)
STAFF_COL = 7                               # 지팡이가 놓이는 세로줄 (맨 위 이름표, 아래로 다섯 개)
EXTRA_COLS = (5, 6)                         # 7번째부터의 갑옷 세트가 세로로 놓이는 줄 (위: 이름표, 아래: 네 부위)


def sk_text(s):
    return s.replace('"', '""').replace("%", "%%")


def sword_gives(folder="swords"):
    """swords/README.md (또는 staffs/README.md) 의 /give 줄 -> {이름: (아이템, 개수, 등급, 색 코드, 모델, 바탕)}"""
    out = {}
    with open(os.path.join(ROOT, "custom-items", folder, "README.md"), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("/give @s "):
                continue
            body = line[len("/give @s "):]
            name = re.search(r'custom_name=\{text:"([^"]+)",color:"([a-z_]+)"', body)
            tier = re.search(r'lore=\[\{text:"(\S+) 등급"', body)
            count = 1
            m = re.search(r"\]\s+(\d+)$", body)
            if m:
                count = int(m.group(1))
                body = body[:m.start() + 1]
            if name and tier:
                out[name.group(1)] = (body, count, tier.group(1), TIER_COLOR[name.group(2)],
                                      re.search(r'item_model="([^"]+)"', body).group(1),
                                      re.match(r"minecraft:([a-z_]+)\[", body).group(1))
    return out


def weapons():
    """(세로줄 안 순서, 검/지팡이 정보, 종류, 세로줄)"""
    out = [(i, sw, "검", SWORD_COL) for i, sw in enumerate(SWORDS)]
    out += [(i, st, "지팡이", STAFF_COL) for i, st in enumerate(STAFFS)]
    return out


def need_label(ing, n):
    if ing.startswith("@"):
        return f"{ing[1:]} {n}"
    return f"{VAN[ing][1]} {n}"


def write_skript(sets, gives):
    L = []
    w = L.append
    w("# 대장장이의 모루 (Skript 2.17 이상, Paper 26.3). custom-items/tools/smithing.py 가 만든다. 직접 고치지 말고 그쪽을 고치세요.")
    w("# 넣을 곳: plugins/Skript/scripts/smith_anvil.sk  ->  /sk reload smith_anvil")
    w("# 함께 필요한 것")
    w("#   - MythicMobs 몹 SmithAnvil + BetterModel 모델 smithanvil (mythicmobs-smithanvil 폴더)")
    w("#   - mob_armor.sk (갑옷 재료·지급 함수), 몹 갑옷·몹 전리품·검 세트·지팡이 세트 리소스팩")
    w("#   - race.sk (지팡이는 종족이 엘프인 사람만 만든다. race.sk 가 없으면 아무도 못 만든다)")
    w("#")
    w("#   /대장간 [플레이어]   (오피) 설치 아이템 '대장장이의 모루' 받기")
    w("#   설치 아이템을 바닥에 놓으면 모루(MythicMobs 몹)가 놓인다. 놓는 사람을 바라본다.")
    w("#   모루 우클릭           -> 제작 메뉴 (왼쪽: 갑옷 6세트, 그 오른쪽 세로줄: 나머지 갑옷 세트, 맨 오른쪽 두 줄: 지팡이 5개(엘프만), 검 4자루)")
    w("#   웅크리고 빈손 우클릭, 또는 2초 안에 세 번 때리기  -> 회수 (만드는 중에는 안 됨)")
    w("#   메뉴에서 누르면 재료를 빼고 망치질 애니메이션 -> 시간이 다 되면 완성 애니메이션과 함께 아이템을 준다.")
    w("")
    w("options:")
    w("\tanvil_mob: SmithAnvil")
    w("")
    w("# ---------------------------------------------------------------- 메뉴 정보")
    w("on load:")
    w("\tdelete {-smith::*}")
    for r, s in enumerate(sets):
        k, key = s["cmd"], s["key"]
        c = TIER_COLOR[s["color"]]
        if r < 6:      # 왼쪽: 한 줄에 한 세트 (이름표 + 네 부위)
            label, pieces = r * 9, [r * 9 + 1 + i for i in range(4)]
        else:          # 오른쪽: 세로줄 하나에 한 세트 (위 이름표, 아래 네 부위)
            col = EXTRA_COLS[r - 6]
            label, pieces = col, [(i + 1) * 9 + col for i in range(4)]
        w(f'\tset {{-smith::slot::{label}}} to "label:{k}"')
        w(f'\tset {{-smith::setkey::{k}}} to "{key}"')
        w(f'\tset {{-smith::settime::{k}}} to {ARMOR_TIME[s["tier"]]}')
        w(f'\tset {{-smith::setcolor::{k}}} to "{c}"')
        for i, (pid, pname, *_rest) in enumerate(MA.PIECES):
            w(f'\tset {{-smith::slot::{pieces[i]}}} to "a:{k}:{pname}"')
    for pid, pname, base, *_rest in MA.PIECES:
        w(f'\tset {{-smith::pieceid::{pname}}} to "{pid}"')
        w(f'\tset {{-smith::piecebase::{pname}}} to {base.replace("_", " ")}')
    for i, sw, kind, col_x in weapons():
        body, count, tier, col, model, base = gives[sw["name"]]
        sid = model.split(":")[1]
        slot = (i + 1) * 9 + col_x
        w(f'\tset {{-smith::skind::{sid}}} to "{kind}"')
        if kind == "지팡이":
            w(f'\tset {{-smith::selfonly::{sid}}} to true')
        w(f'\tset {{-smith::slot::{slot}}} to "s:{sid}"')
        w(f'\tset {{-smith::sname::{sid}}} to "{sk_text(sw["name"])}"')
        w(f'\tset {{-smith::scolor::{sid}}} to "{col}"')
        w(f'\tset {{-smith::stier::{sid}}} to "{tier}"')
        w(f'\tset {{-smith::smodel::{sid}}} to "{model}"')
        w(f'\tset {{-smith::sbase::{sid}}} to {base.replace("_", " ")}')
        w(f'\tset {{-smith::scount::{sid}}} to {count}')
        w(f'\tset {{-smith::stime::{sid}}} to {sw["time"]}')
        for k, (ing, n) in enumerate(sw["need"], 1):
            if ing.startswith("@"):
                w(f'\tset {{-smith::needkind::{sid}::{k}}} to "custom"')
                w(f'\tset {{-smith::needcustom::{sid}::{k}}} to "{sk_text(ing[1:])}"')
            else:
                w(f'\tset {{-smith::needkind::{sid}::{k}}} to "vanilla"')
                w(f'\tset {{-smith::needitem::{sid}::{k}}} to {VAN[ing][0]}')
            w(f'\tset {{-smith::needcount::{sid}::{k}}} to {n}')
            w(f'\tset {{-smith::needname::{sid}::{k}}} to "{sk_text(need_label(ing, n).rsplit(" ", 1)[0])}"')
    w(f'\tset {{-smith::slot::{SWORD_COL}}} to "label:검"')
    w(f'\tset {{-smith::slot::{STAFF_COL}}} to "label:지팡이"')
    w("")
    w(SKRIPT_BODY.strip("\n"))
    w("")
    w("# ---------------------------------------------------------------- 검·지팡이 주기 (swords/README.md, staffs/README.md 의 /give 와 같다)")
    w("function smithSwordGive(p: player, id: text):")
    for _i, sw, _k, _c in weapons():
        body, count, *_rest, model, base = gives[sw["name"]]
        w(f'\tif {{_id}} is "{model.split(":")[1]}":')
        w(f'\t\texecute console command "give %{{_p}}% {sk_text(body)} {count}"')
    os.makedirs(os.path.dirname(SK), exist_ok=True)
    with open(SK, "w", encoding="utf-8") as fp:
        fp.write("\n".join(L) + "\n")


SKRIPT_BODY = r'''
# ---------------------------------------------------------------- 애니메이션 신호
function smithSignal(station: entity, sig: text):
	execute console command "mm signal %uuid of {_station}% %{_sig}%"

function smithStart(station: entity):
	set {-smithstation::busy::%uuid of {_station}%} to true
	smithSignal({_station}, "WORK_START")

function smithDone(station: entity):
	delete {-smithstation::busy::%uuid of {_station}%}
	smithSignal({_station}, "WORK_DONE")

function smithStop(station: entity):
	delete {-smithstation::busy::%uuid of {_station}%}
	smithSignal({_station}, "WORK_STOP")

function smithBusy(station: entity) :: boolean:
	if {-smithstation::busy::%uuid of {_station}%} is set:
		return true
	return false

function smithIsStation(e: entity) :: boolean:
	set {_tags::*} to scoreboard tags of {_e}
	loop {_tags::*}:
		if loop-value is "smithstation":
			return true
	return false

# 플레이어가 바라보는 4.5칸 안의 모루 (벽 너머는 안 됨). 없으면 아무것도 돌려주지 않는다
function smithAimed(p: player) :: entity:
	loop entities in radius 6 of location of {_p}:
		if smithIsStation(loop-entity) is true:
			add loop-entity to {_st::*}
	if size of {_st::*} is 0:
		stop
	set {_e} to eye location of {_p}
	set {_ex} to x-coordinate of {_e}
	set {_ey} to y-coordinate of {_e}
	set {_ez} to z-coordinate of {_e}
	set {_yaw} to yaw of {_p}
	set {_pitch} to pitch of {_p}
	set {_vx} to -1 * sin({_yaw}) * cos({_pitch})
	set {_vy} to -1 * sin({_pitch})
	set {_vz} to cos({_yaw}) * cos({_pitch})
	set {_d} to 0.3
	while {_d} <= 4.5:
		set {_px} to {_ex} + {_vx} * {_d}
		set {_py} to {_ey} + {_vy} * {_d}
		set {_pz} to {_ez} + {_vz} * {_d}
		if block at location({_px}, {_py}, {_pz}, world of {_p}) is solid:
			stop
		loop {_st::*}:
			set {_l} to location of loop-value
			set {_dy} to {_py} - y-coordinate of {_l}
			if {_dy} >= -0.1:
				if {_dy} <= 1.3:
					set {_dx} to {_px} - x-coordinate of {_l}
					set {_dz} to {_pz} - z-coordinate of {_l}
					if sqrt({_dx} * {_dx} + {_dz} * {_dz}) <= 0.65:
						return loop-value
		add 0.15 to {_d}


# ---------------------------------------------------------------- 설치 아이템
function smithStationGive(p: player):
	execute console command "give %{_p}% minecraft:anvil[minecraft:custom_name={text:""대장장이의 모루"",color:""gold"",italic:false},minecraft:lore=[{text:""대장간 기구 · 설치형"",color:""gray"",italic:false},{text:""바닥에 놓으면 모루가 설치됩니다"",color:""dark_gray"",italic:false},{text:""우클릭: 갑옷·검·지팡이 만들기"",color:""dark_gray"",italic:false},{text:""웅크리고 빈손 우클릭 또는 세 번 때리기: 회수"",color:""dark_gray"",italic:false}]]"

function smithStationItem(i: item) :: boolean:
	loop lore of {_i}:
		if uncolored loop-value is "대장간 기구 · 설치형":
			if uncolored (name of {_i}) is "대장장이의 모루":
				return true
	return false

command /대장간 [<player>]:
	aliases: /대장장이모루, /모루
	permission: op
	trigger:
		if arg-1 is set:
			set {_p} to arg-1
		else if sender is a player:
			set {_p} to player
		else:
			send "&c콘솔에서는 /대장간 <플레이어>"
			stop
		smithStationGive({_p})
		send "&a%{_p}%에게 대장장이의 모루를 줬어요"


# ---------------------------------------------------------------- 설치
on place of anvil:
	smithStationItem(player's tool) is true
	cancel event
	set {_x} to floor(x-coordinate of event-block) + 0.5
	set {_y} to floor(y-coordinate of event-block)
	set {_z} to floor(z-coordinate of event-block) + 0.5
	set {_w} to world of event-block
	loop entities in radius 0.9 of location({_x}, {_y} + 0.5, {_z}, {_w}):
		if smithIsStation(loop-entity) is true:
			send action bar "&c여기에는 이미 모루가 있어요" to player
			set {-goldhold::%uuid of player%} to (unix timestamp of now) + 2.5
			stop
	# 놓는 사람을 바라보게 (90도 단위)
	set {_yaw} to round((yaw of player + 180) / 90) * 90
	while {_yaw} >= 360:
		subtract 360 from {_yaw}
	while {_yaw} < 0:
		add 360 to {_yaw}
	execute console command "mm mobs spawn {@anvil_mob} 1 %{_w}%,%{_x}%,%{_y}%,%{_z}%,%{_yaw}%,0"
	if player's gamemode is not creative:
		remove 1 of player's tool from player
	# 몹 소환 명령의 방향 값이 무시되거나(갑옷 거치대는 머리 방향이 0으로 남음) 칸이 어긋날 수 있어서
	# 1틱 뒤 방금 놓인 기구를 칸 한가운데, 놓는 사람 쪽 방향으로 다시 맞춘다 (tp 는 머리·몸 방향을 함께 바꾼다)
	wait 1 tick
	loop entities in radius 0.95 of location({_x}, {_y} + 0.5, {_z}, {_w}):
		if smithIsStation(loop-entity) is true:
			execute console command "minecraft:tp %uuid of loop-entity% %{_x}% %{_y}% %{_z}% %{_yaw}% 0"


# ---------------------------------------------------------------- 부수기 (세 번 때리기)
# 바탕 갑옷 거치대가 투명이라 때려도 피해 이벤트가 오지 않는다. 그래서 팔을 휘두를 때마다
# 바라보는 곳에 모루가 있는지 직접 찾고, 2초 안에 세 번 맞으면 부서지며 설치 아이템을 돌려준다.
# (크리에이티브는 아이템을 주지 않음. 만드는 중에는 안 부서짐)
on arm swing:
	set {_s} to smithAimed(player)
	{_s} is set
	set {_id} to uuid of {_s}
	{-smithhit::%{_id}%::gone} is not set
	if smithBusy({_s}) is true:
		send action bar "&c만드는 중에는 부술 수 없어요" to player
		set {-goldhold::%uuid of player%} to (unix timestamp of now) + 2.5
		stop
	if {-smithhit::%{_id}%::t} is set:
		if difference between {-smithhit::%{_id}%::t} and now > 2 seconds:
			delete {-smithhit::%{_id}%::n}
	set {-smithhit::%{_id}%::t} to now
	add 1 to {-smithhit::%{_id}%::n}
	if {-smithhit::%{_id}%::n} < 3:
		execute console command "execute at %{_id}% run playsound minecraft:block.anvil.hit block @a ~ ~0.5 ~ 0.7 1.3"
		execute console command "execute at %{_id}% run particle minecraft:block{block_state:""minecraft:oak_log""} ~ ~0.6 ~ 0.3 0.3 0.3 0 12"
		send action bar "&7모루 부수는 중 &f%{-smithhit::%{_id}%::n}%&7/3" to player
		set {-goldhold::%uuid of player%} to (unix timestamp of now) + 2.5
		stop
	set {-smithhit::%{_id}%::gone} to true
	delete {-smithhit::%{_id}%::t}
	delete {-smithhit::%{_id}%::n}
	smithSignal({_s}, "PICKUP")
	if player's gamemode is not creative:
		smithStationGive(player)
	send action bar "&a모루를 부숴서 돌려받았어요" to player
	set {-goldhold::%uuid of player%} to (unix timestamp of now) + 2.5


# ---------------------------------------------------------------- 우클릭 / 회수
# 모델(BetterModel 히트박스)을 눌러도 바탕 갑옷 거치대를 누른 것으로 넘어온다.
on right click on armor stand:
	smithIsStation(event-entity) is true
	cancel event
	if player is sneaking:
		if player's tool is not air:
			stop
		if smithBusy(event-entity) is true:
			send action bar "&c만드는 중에는 회수할 수 없어요" to player
			set {-goldhold::%uuid of player%} to (unix timestamp of now) + 2.5
			stop
		smithSignal(event-entity, "PICKUP")
		smithStationGive(player)
		stop
	smithMenuOpen(player, event-entity)


# ---------------------------------------------------------------- 재료 (검)
# 바닐라 재료는 이름을 붙이지 않은 것만, 몹 재료는 바탕이 debug_stick 이고 이름이 같은 것만 센다
function smithHas(p: player, id: text, k: number) :: number:
	set {_n} to 0
	if {-smith::needkind::%{_id}%::%{_k}%} is "custom":
		return mobArmorCount({_p}, {-smith::needcustom::%{_id}%::%{_k}%})
	set {_t} to {-smith::needitem::%{_id}%::%{_k}%}
	loop items in {_p}'s inventory:
		if loop-item is {_t}:
			if name of loop-item is not set:
				add item amount of loop-item to {_n}
	return {_n}

# 지팡이는 엘프만 (race.sk 의 종족). 검은 누구나
function smithElfOk(p: player, id: text) :: boolean:
	if {-smith::selfonly::%{_id}%} is not set:
		return true
	if {race::%uuid of {_p}%} is "elf":
		return true
	return false

function smithSwordCanMake(p: player, id: text) :: boolean:
	if smithElfOk({_p}, {_id}) is false:
		return false
	loop {-smith::needcount::%{_id}%::*}:
		if smithHas({_p}, {_id}, loop-index parsed as number) < loop-value:
			return false
	return true

function smithSwordTake(p: player, id: text):
	loop {-smith::needcount::%{_id}%::*}:
		set {_k} to loop-index
		if {-smith::needkind::%{_id}%::%{_k}%} is "custom":
			mobArmorTake({_p}, {-smith::needcustom::%{_id}%::%{_k}%}, loop-value)
		else:
			smithTakeVanilla({_p}, {-smith::needitem::%{_id}%::%{_k}%}, loop-value)

# 이름 없는 바닐라 아이템만 n 개 빼기
function smithTakeVanilla(p: player, t: item type, n: number):
	set {_left} to {_n}
	loop items in {_p}'s inventory:
		if {_left} > 0:
			if loop-item is {_t}:
				if name of loop-item is not set:
					set {_a} to min(item amount of loop-item, {_left})
					set {_one} to 1 of loop-item
					remove {_a} of {_one} from {_p}'s inventory
					remove {_a} from {_left}


# ---------------------------------------------------------------- 메뉴
function smithArmorIcon(p: player, k: text, piece: text) :: item:
	set {_i} to {-smith::piecebase::%{_piece}%} with item model "mobarmor:%{-smith::setkey::%{_k}%}%_%{-smith::pieceid::%{_piece}%}%"
	set {_c} to {-smith::setcolor::%{_k}%}
	add "&7%{-mobarmor::tier::%{_k}%}% 등급 · 갑옷" to {_lore::*}
	add "" to {_lore::*}
	add "&e재료" to {_lore::*}
	loop {-mobarmor::needname::%{_k}%::%{_piece}%::*}:
		set {_n} to {-mobarmor::needcount::%{_k}%::%{_piece}%::%loop-index%}
		set {_h} to mobArmorCount({_p}, loop-value)
		if {_h} >= {_n}:
			add "&a  ✔ %loop-value% %{_h}%/%{_n}%" to {_lore::*}
		else:
			add "&c  ✘ %loop-value% %{_h}%/%{_n}%" to {_lore::*}
	add "" to {_lore::*}
	add "&7만드는 시간 %{-smith::settime::%{_k}%}%초" to {_lore::*}
	if mobArmorCanMake({_p}, {_k}, {_piece}) is true:
		add "&a▶ 눌러서 만들기" to {_lore::*}
		set name of {_i} to "%{_c}%%{-mobarmor::title::%{_k}%}% %{_piece}%"
	else:
		add "&c재료가 모자라요" to {_lore::*}
		set name of {_i} to "&7%{-mobarmor::title::%{_k}%}% %{_piece}%"
	set lore of {_i} to {_lore::*}
	return {_i}

function smithSetLabel(k: text) :: item:
	set {_i} to leather chestplate with item model "mobarmor:%{-smith::setkey::%{_k}%}%_chestplate"
	set name of {_i} to "%{-smith::setcolor::%{_k}%}%&l%{-mobarmor::title::%{_k}%}% 갑옷"
	add "&7%{-mobarmor::tier::%{_k}%}% 등급" to {_lore::*}
	add "&7재료를 주는 몹: &f%{-mobarmor::mobs::%{_k}%}%" to {_lore::*}
	add "&6세트 효과: &b%{-mobarmor::bonustext::%{_k}%}%" to {_lore::*}
	set lore of {_i} to {_lore::*}
	return {_i}

function smithSwordIcon(p: player, id: text) :: item:
	set {_i} to {-smith::sbase::%{_id}%} with item model {-smith::smodel::%{_id}%}
	set {_c} to {-smith::scolor::%{_id}%}
	add "&7%{-smith::stier::%{_id}%}% 등급 · %{-smith::skind::%{_id}%}%" to {_lore::*}
	if {-smith::selfonly::%{_id}%} is set:
		add "&d엘프만 만들 수 있다" to {_lore::*}
	if {-smith::scount::%{_id}%} > 1:
		add "&7%{-smith::scount::%{_id}%}%자루 (양손에 하나씩)" to {_lore::*}
	add "" to {_lore::*}
	add "&e재료" to {_lore::*}
	loop {-smith::needcount::%{_id}%::*}:
		set {_h} to smithHas({_p}, {_id}, loop-index parsed as number)
		set {_nm} to {-smith::needname::%{_id}%::%loop-index%}
		if {_h} >= loop-value:
			add "&a  ✔ %{_nm}% %{_h}%/%loop-value%" to {_lore::*}
		else:
			add "&c  ✘ %{_nm}% %{_h}%/%loop-value%" to {_lore::*}
	add "" to {_lore::*}
	add "&7만드는 시간 %{-smith::stime::%{_id}%}%초" to {_lore::*}
	if smithSwordCanMake({_p}, {_id}) is true:
		add "&a▶ 눌러서 만들기" to {_lore::*}
		set name of {_i} to "%{_c}%%{-smith::sname::%{_id}%}%"
	else if smithElfOk({_p}, {_id}) is false:
		add "&c엘프만 만들 수 있어요" to {_lore::*}
		set name of {_i} to "&7%{-smith::sname::%{_id}%}%"
	else:
		add "&c재료가 모자라요" to {_lore::*}
		set name of {_i} to "&7%{-smith::sname::%{_id}%}%"
	set lore of {_i} to {_lore::*}
	return {_i}

function smithMenuOpen(p: player, station: entity):
	set {_inv} to chest inventory with 6 rows named "대장장이의 모루"
	set {_pane} to black stained glass pane named " "
	loop 54 times:
		set {_s} to loop-value - 1
		set {_v} to {-smith::slot::%{_s}%}
		if {_v} is not set:
			set slot {_s} of {_inv} to {_pane}
		else if {_v} is "label:검":
			set {_l} to iron sword named "&6&l검"
			set lore of {_l} to "&7아래 검을 눌러 만든다" and "&7바닐라 검과 재료를 모루에서 벼린다"
			set slot {_s} of {_inv} to {_l}
		else if {_v} is "label:지팡이":
			set {_l} to stick with item model "staffs:apprentice_staff"
			set name of {_l} to "&d&l지팡이"
			set lore of {_l} to "&7아래 지팡이를 눌러 만든다" and "&d엘프만 만들 수 있다" and "&7마법은 지팡이 세트 설명 참고"
			set slot {_s} of {_inv} to {_l}
		else if {_v} starts with "label:":
			set {_k} to subtext of {_v} from characters 7 to (length of {_v})
			set slot {_s} of {_inv} to smithSetLabel({_k})
		else if {_v} starts with "a:":
			set {_parts::*} to {_v} split at ":"
			set slot {_s} of {_inv} to smithArmorIcon({_p}, {_parts::2}, {_parts::3})
		else if {_v} starts with "s:":
			set {_parts::*} to {_v} split at ":"
			set slot {_s} of {_inv} to smithSwordIcon({_p}, {_parts::2})
	open {_inv} to {_p}
	set {-smithmenu::%uuid of {_p}%} to {_station}

on inventory close:
	delete {-smithmenu::%uuid of player%}

on inventory click:
	{-smithmenu::%uuid of player%} is set
	cancel event
	event-inventory is not player's inventory
	set {_v} to {-smith::slot::%index of event-slot%}
	{_v} is set
	{_v} does not start with "label:"
	set {_station} to {-smithmenu::%uuid of player%}
	close player's inventory
	smithMake(player, {_station}, {_v})


# ---------------------------------------------------------------- 만들기
function smithMake(p: player, station: entity, v: text):
	if {_station} is not valid:
		stop
	if smithBusy({_station}) is true:
		send action bar "&e아직 망치질 중이에요" to {_p}
		set {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5
		stop
	set {_parts::*} to {_v} split at ":"
	if {_parts::1} is "a":
		set {_k} to {_parts::2}
		set {_piece} to {_parts::3}
		if mobArmorCanMake({_p}, {_k}, {_piece}) is false:
			send action bar "&c재료가 모자라요" to {_p}
			set {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5
			play sound "block.note_block.bass" to {_p}
			stop
		loop {-mobarmor::needname::%{_k}%::%{_piece}%::*}:
			mobArmorTake({_p}, loop-value, {-mobarmor::needcount::%{_k}%::%{_piece}%::%loop-index%})
		set {_name} to "%{-smith::setcolor::%{_k}%}%%{-mobarmor::title::%{_k}%}% %{_piece}%"
		set {_secs} to {-smith::settime::%{_k}%}
	else:
		set {_id} to {_parts::2}
		if smithElfOk({_p}, {_id}) is false:
			send action bar "&c지팡이는 엘프만 만들 수 있어요" to {_p}
			set {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5
			play sound "block.note_block.bass" to {_p}
			stop
		if smithSwordCanMake({_p}, {_id}) is false:
			send action bar "&c재료가 모자라요" to {_p}
			set {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5
			play sound "block.note_block.bass" to {_p}
			stop
		smithSwordTake({_p}, {_id})
		set {_name} to "%{-smith::scolor::%{_id}%}%%{-smith::sname::%{_id}%}%"
		set {_secs} to {-smith::stime::%{_id}%}
	smithStart({_station})
	send action bar "&6%{_name}%&6 벼리는 중... (%{_secs}%초)" to {_p}
	set {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5
	# 숫자 변수를 바로 "초"로 못 읽어서 글자로 만들어 시간으로 바꾼다
	set {_wait} to "%{_secs}% seconds" parsed as timespan
	wait {_wait}
	# 그사이 회수되었거나 smithStop 으로 멈췄으면 끝 (재료는 이미 빠졌다)
	smithBusy({_station}) is true
	smithDone({_station})
	wait 1 second
	if {_parts::1} is "a":
		mobArmorGive({_p}, {_k}, {_piece})
	else:
		smithSwordGive({_p}, {_id})
	send action bar "&a%{_name}%&a 완성!" to {_p}
	set {-goldhold::%uuid of {_p}%} to (unix timestamp of now) + 2.5
	send "&6[대장간] %{_name}%&f을(를) 만들었어요!" to {_p}
'''


def write_docs(sets, gives):
    a = []
    w = a.append
    w("# 대장장이의 모루 (갑옷·검·지팡이 제작)")
    w("")
    w("![모루](../mythicmobs-smithanvil/animations.gif)")
    w("")
    w(f"바닥에 놓는 **대장장이의 모루**를 우클릭하면 제작 메뉴가 열려, 몹 갑옷 {len(sets)}세트, 검 {len(SWORDS)}자루, "
      f"지팡이 {len(STAFFS)}개(**엘프만**)를 만듭니다.")
    w("누르면 재료가 빠지고, 모루 위에 달군 쇠막대가 올라와 망치가 내리치며 불티가 튑니다. 시간이 다 되면 완성 애니메이션과 함께 아이템이 들어옵니다.")
    w("")
    w("## 설치")
    w("")
    w("| 파일 | 넣을 곳 |")
    w("|---|---|")
    w("| `skript/smith_anvil.sk` | `plugins/Skript/scripts/` |")
    w("| `../mythicmobs-smithanvil/smithanvil.bbmodel` | `plugins/BetterModel/models/` |")
    w("| `../mythicmobs-smithanvil/MythicMobs/Mobs/SmithAnvil.yml` | `plugins/MythicMobs/Mobs/` |")
    w("| `../mythicmobs-smithanvil/MythicMobs/Skills/SmithAnvilSkills.yml` | `plugins/MythicMobs/Skills/` |")
    w("")
    w("- `mob_armor.sk`(몹 갑옷)도 들어 있어야 합니다. 갑옷 재료와 지급은 그 스크립트의 함수를 씁니다.")
    w("- 메뉴 그림은 몹 갑옷·몹 전리품·검 세트·지팡이 세트 리소스팩이 입힙니다 (`downloads/플레이어용_통합_리소스팩.zip`에 다 들어 있음).")
    w("- 지팡이는 종족이 엘프인지 `race.sk`(종족)로 봅니다. `race.sk`가 없으면 아무도 지팡이를 만들 수 없습니다.")
    w("- 넣은 뒤 `/mm reload`, `/bm reload`, `/sk reload all`.")
    w("")
    w("## 쓰는 법")
    w("")
    w("| 하는 것 | 방법 |")
    w("|---|---|")
    w("| 설치 아이템 받기 (오피) | `/대장간 [플레이어]` (`/모루`, `/대장장이모루`도 됨) |")
    w("| 설치 | 받은 아이템(이름이 붙은 모루)을 바닥에 놓기. 블록 대신 대장장이의 모루가 놓이고 놓은 사람을 바라봄 |")
    w("| 만들기 | 모루 우클릭 → 메뉴에서 아이템 누르기 (재료가 있으면 초록 ✔, 모자라면 빨강 ✘와 가진 개수/필요 개수) |")
    w("| 회수 | 웅크리고 빈손으로 우클릭, 또는 2초 안에 세 번 때려서 부수기 (만드는 중에는 안 됨). 설치 아이템이 돌아옴 (크리에이티브로 부수면 안 돌아옴) |")
    w("")
    w("메뉴는 6줄 상자 화면입니다. 왼쪽은 한 줄에 갑옷 한 세트(세트 이름표 + 투구·흉갑·각반·부츠)로 여섯 세트, "
      f"그 오른쪽 세로줄은 {', '.join(x['name'] for x in sets[6:])} 세트(맨 위 이름표, 아래로 네 부위)입니다. "
      f"맨 오른쪽 두 세로줄은 지팡이 {len(STAFFS)}개와 검 {len(SWORDS)}자루입니다 (맨 위 이름표, 아래로 하나씩).")
    w("")
    w(f"## 갑옷 (몹 갑옷 {len(sets)}세트)")
    w("")
    w("재료는 `/갑옷` 명령어와 똑같습니다 (`../custom-items/mob-armor/README.md`). 대장장이 작업대 근처가 아니어도 모루에서 만들 수 있습니다.")
    w("")
    w("| 세트 | 등급 | 한 부위 만드는 시간 | 재료를 주는 몹 |")
    w("|---|---|---|---|")
    for s in sets:
        w(f"| {s['name']} | {s['tier_name']} | {ARMOR_TIME[s['tier']]}초 | {', '.join(s['mobs'])} |")
    w("")
    w("## 검")
    w("")
    w("바닐라 검을 재료와 함께 모루에서 벼려 커스텀 검으로 만듭니다. 능력은 `../custom-items/swords/README.md`.")
    w("이름을 붙인 아이템(예: 이미 가진 목도)은 재료로 치지 않아서, 커스텀 검이 재료로 빠져나가지 않습니다.")
    w("")
    w("| 검 | 등급 | 재료 | 시간 |")
    w("|---|---|---|---|")
    for sw in SWORDS:
        body, count, tier, *_rest = gives[sw["name"]]
        extra = f" (두 자루)" if count > 1 else ""
        w(f"| {sw['name']}{extra} | {tier} | {', '.join(need_label(i, n) for i, n in sw['need'])} | {sw['time']}초 |")
    w("")
    w("- 티렉스 이빨·티렉스 비늘가죽은 티라노사우루스, 방울뱀 허물은 방울뱀, 트로오돈 낫발톱은 트로오돈, 눈표범 송곳니는 눈표범이 떨굽니다.")
    w("")
    w("## 지팡이 (엘프만)")
    w("")
    w("종족이 **엘프**인 사람만 만들 수 있습니다. 다른 종족에게는 메뉴에 지팡이가 회색으로 보이고 `엘프만 만들 수 있어요`라고 나옵니다. "
      "마법은 `../custom-items/staffs/README.md`. 이름을 붙인 막대기(이미 가진 지팡이)는 재료 막대기로 치지 않습니다.")
    w("")
    w("| 지팡이 | 등급 | 재료 | 시간 |")
    w("|---|---|---|---|")
    for st in STAFFS:
        body, count, tier, *_rest = gives[st["name"]]
        w(f"| {st['name']} | {tier} | {', '.join(need_label(i, n) for i, n in st['need'])} | {st['time']}초 |")
    w("")
    w("- 몹 재료: 트로오돈 깃털(트로오돈), 방울뱀 허물(방울뱀), 불꽃 분비샘·불도롱뇽 점액(불도롱뇽), 눈표범 송곳니·눈표범 모피(눈표범), "
      "독수리 칼깃·독수리 발톱(독수리), 구름 결정(하늘가오리), 후광 조각·수호자의 깃털(천국의 천상의 수호자), "
      "위상 송곳니(엔드의 공허 추적자), 코러스 심장(엔드의 코러스 골렘), 해파리 결정(엔드의 공허 해파리)")
    w("- 성좌 지팡이는 천국과 엔드를 모두 다녀와야 만들 수 있습니다. 네더의 별은 위더를 잡아야 나옵니다.")
    w("- 전설 검 매화도는 여기서 만들지 않습니다 (보상용).")
    w("- 재료와 시간은 `custom-items/tools/smithing.py`의 `SWORDS`, `STAFFS`, `ARMOR_TIME`을 고치고 다시 실행하면 바뀝니다.")
    w("")
    w("## 참고")
    w("")
    w("- 모루는 보이지 않는 갑옷 거치대 + BetterModel 모델입니다 (`smithstation` 태그). 맞아도 부서지지 않고, 서버를 껐다 켜도 남습니다.")
    w("- 만드는 중에 회수하거나 서버가 꺼지면 재료는 이미 빠진 상태라 돌려받지 못합니다.")
    w("- 애니메이션 신호: `WORK_START`, `WORK_DONE`, `WORK_STOP`, `PICKUP` (`/mm signal <UUID> <신호>`).")
    w("")
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as fp:
        fp.write("\n".join(a))


def main():
    sets = MA.all_sets()
    assert len(sets) <= 6 + len(EXTRA_COLS)
    gives = sword_gives()
    gives.update(sword_gives("staffs"))
    for sw in SWORDS + STAFFS:
        assert sw["name"] in gives, sw["name"]
        for ing, _ in sw["need"]:
            assert ing.startswith("@") or ing in VAN, ing
    write_skript(sets, gives)
    write_docs(sets, gives)
    print(f"{len(sets)} armor sets, {len(SWORDS)} swords, {len(STAFFS)} staffs -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
