# 장갑 장비

![미리보기](preview.png)

주먹에 끼는 장갑 5가지입니다. **주 손에 끼면 맨손으로 치는 것과 같아서** 무술(`../fist/`) 기술이 그대로 나가고,
수련치도 오르고, 장갑마다 공격력과 고유 능력이 붙습니다.
무술 기술은 인간만 쓸 수 있으니(`race/`), 다른 종족이 끼면 공격력과 고유 능력만 받습니다.

공격 속도는 맨손 그대로(빠름)이고, 피해 숫자는 체력 칸 기준입니다 (피해 2 = 하트 1개).

| 등급 | 장갑 | 능력치 | 고유 능력 | 재료 |
|---|---|---|---|---|
| 일반 | **수련 붕대** | 공격력 +1 | 무술 수련치가 50% 확률로 1 더 오른다 | 실 4, 흰색 양털 2, 가죽 1 |
| 고급 | **강철 건틀릿** | 공격력 +2, 밀쳐내기 저항 +10% | 무술 연타의 강타(3번째 주먹) 피해 +6 | 철 주괴 6, 금 주괴 2, 가죽 2, 레드스톤 가루 1 |
| 희귀 | **맹수 발톱 장갑** | 공격력 +3 | 때릴 때 30% 확률로 할퀴기: 0.5초마다 피해 2씩 3번 (출혈) | 회색곰 털가죽 3, 회색곰 발톱 2, 눈표범 송곳니 1 |
| 영웅 | **화산 건틀릿** | 공격력 +4, 불에 타는 시간 -50% | 때린 적에게 3초 동안 불을 붙인다<br>이미 불붙은 적은 피해 +2<br>무술 기술 피해 +25% | 화산 등껍질 조각 3, 불꽃 분비샘 2, 불도롱뇽 점액 4 |
| 전설 | **천상의 권갑** | 공격력 +5, 이동 속도 +5% | 무술 기술 쿨타임 -20%<br>무술 기술 피해 +20%<br>오의 · 백열권 난타 +5번<br>강타(3번째 주먹)할 때 체력 2 회복 | 수호자의 깃털 4, 후광 조각 1, 금빛 사자 심장 1, 구름 결정 2 |

- 맨손 공격력은 1이라서 공격력 +3 장갑이면 한 대에 4입니다. 여기에 인간 맨손 +2, 무술 수련 단계마다 +2가 더해집니다.
- 강타 = 무술의 연타에서 3번째 주먹. 기술 = 돌진 정권, 어퍼컷, 진각, 백열권.
- 모양: 수련 붕대는 사선으로 감은 흰 천과 붉은 손목 띠, 강철 건틀릿은 금테 판과 붉은 보석, 맹수 발톱 장갑은 털가죽과 뼈 발톱 세 개,
  화산 건틀릿은 판 사이로 용암이 비치는 현무암 판과 앞으로 솟은 돌기, 천상의 권갑은 흰 판과 금 띠, 손목 양옆의 작은 날개.
- 왼손에도 끼면 양손에 다 보입니다 (능력은 주 손 장갑만).

## 만들기: `/장갑`

`skript/gloves.sk`를 `plugins/Skript/scripts/`에 넣고 `/sk reload gloves`.

| 명령어 | 하는 일 |
|---|---|
| `/장갑` | 장갑 목록 (이름을 누르면 재료와 능력) |
| `/장갑 <이름>` | 재료와 능력. 아래 [만들기]를 눌러도 됩니다 |
| `/장갑 <이름> 만들기` | 대장장이 작업대 5칸 안에서 만들기 (재료가 인벤토리에서 빠짐) |
| `/장갑 <이름> 줘 [플레이어]` | 오피: 재료 없이 주기 |

이름은 띄어쓰기 없이 써도 됩니다 (`/장갑 맹수발톱장갑`). `/무기 <이름>`으로도 받을 수 있습니다.
몹 재료는 몹 전리품(`../mob-loot/`)입니다: 회색곰, 눈표범, 화산 거북, 불도롱뇽, 천상의 수호자, 하늘사자, 하늘가오리.

## 무술과 같이 쓰기

- `fist.sk`는 주 손에 장갑(설명 첫 줄이 `… 등급 · 장갑`)이 있으면 맨손으로 봅니다. 그래서 장갑을 끼고 F키를 누르면 백열권이 나갑니다.
- 장갑 능력 중 무술에 붙는 것(수련치, 강타, 기술 피해, 쿨타임, 백열권 횟수, 회복)은 `gloves.sk`가 정한 값을 `fist.sk`가 읽습니다.
  `gloves.sk`가 없어도 `fist.sk`는 그대로 돌아갑니다 (그 능력만 빠짐).
- `race.sk`의 인간 맨손 피해 +2도 장갑에 붙습니다.

## 아이템 받기 (바닐라 명령어)

바탕 아이템은 `debug_stick`입니다 (몹 전리품과 같음: 조합법에 안 쓰이고 서바이벌에서 써도 아무 일이 없음).
공격력·능력치는 `attribute_modifiers`로 붙고, 설명에 적었기 때문에 바닐라 능력치 줄은 숨겼습니다.

```
/give @s minecraft:debug_stick[minecraft:item_model="gloves:training_wraps",minecraft:custom_name={text:"수련 붕대",color:"white",italic:false},minecraft:lore=[{text:"일반 등급 · 장갑",color:"white",italic:false},{text:"",color:"gray",italic:false},{text:"주 손에 끼면 맨손처럼 무술 기술이 나간다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"능력치",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"공격력 +1",color:"white",italic:false}]},{text:"",color:"gray",italic:false},{text:"고유 능력",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무술 수련치가 50% 확률로 1 더 오른다",color:"aqua",italic:false}]},{text:"",color:"gray",italic:false},{text:"주먹을 처음 단련할 때 손에 감는 천",color:"gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=1,minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:1.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"}],minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers"]},minecraft:custom_data={glove:{id:"training_wraps"}}]
/give @s minecraft:debug_stick[minecraft:item_model="gloves:steel_gauntlet",minecraft:custom_name={text:"강철 건틀릿",color:"green",italic:false},minecraft:lore=[{text:"고급 등급 · 장갑",color:"green",italic:false},{text:"",color:"gray",italic:false},{text:"주 손에 끼면 맨손처럼 무술 기술이 나간다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"능력치",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"공격력 +2",color:"white",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"밀쳐내기 저항 +10%",color:"white",italic:false}]},{text:"",color:"gray",italic:false},{text:"고유 능력",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무술 연타의 강타(3번째 주먹) 피해 +6",color:"aqua",italic:false}]},{text:"",color:"gray",italic:false},{text:"금테 두른 손등 판과 금 돌기가 박힌 너클",color:"gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=1,minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:2.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"},{type:"minecraft:knockback_resistance",amount:0.1,operation:"add_value",slot:"mainhand",id:"gloves:knockback_resistance"}],minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers"]},minecraft:custom_data={glove:{id:"steel_gauntlet"}}]
/give @s minecraft:debug_stick[minecraft:item_model="gloves:beast_claw",minecraft:custom_name={text:"맹수 발톱 장갑",color:"aqua",italic:false},minecraft:lore=[{text:"희귀 등급 · 장갑",color:"aqua",italic:false},{text:"",color:"gray",italic:false},{text:"주 손에 끼면 맨손처럼 무술 기술이 나간다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"능력치",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"공격력 +3",color:"white",italic:false}]},{text:"",color:"gray",italic:false},{text:"고유 능력",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"때릴 때 30% 확률로 할퀴기: 0.5초마다 피해 2씩 3번 (출혈)",color:"aqua",italic:false}]},{text:"",color:"gray",italic:false},{text:"회색곰 털가죽에 발톱 세 개를 박았다. 손목엔 눈표범 송곳니",color:"gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=1,minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:3.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"}],minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers"]},minecraft:custom_data={glove:{id:"beast_claw"}}]
/give @s minecraft:debug_stick[minecraft:item_model="gloves:volcano_gauntlet",minecraft:custom_name={text:"화산 건틀릿",color:"light_purple",italic:false},minecraft:lore=[{text:"영웅 등급 · 장갑",color:"light_purple",italic:false},{text:"",color:"gray",italic:false},{text:"주 손에 끼면 맨손처럼 무술 기술이 나간다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"능력치",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"공격력 +4",color:"white",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"불에 타는 시간 -50%",color:"white",italic:false}]},{text:"",color:"gray",italic:false},{text:"고유 능력",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"때린 적에게 3초 동안 불을 붙인다",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"이미 불붙은 적은 피해 +2",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무술 기술 피해 +25%",color:"aqua",italic:false}]},{text:"",color:"gray",italic:false},{text:"판 사이 틈으로 용암이 비친다",color:"gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=1,minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:4.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"},{type:"minecraft:burning_time",amount:-0.5,operation:"add_value",slot:"mainhand",id:"gloves:burning_time"}],minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers"]},minecraft:custom_data={glove:{id:"volcano_gauntlet"}}]
/give @s minecraft:debug_stick[minecraft:item_model="gloves:celestial_gauntlet",minecraft:custom_name={text:"천상의 권갑",color:"gold",italic:false},minecraft:lore=[{text:"전설 등급 · 장갑",color:"gold",italic:false},{text:"",color:"gray",italic:false},{text:"주 손에 끼면 맨손처럼 무술 기술이 나간다",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"능력치",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"공격력 +5",color:"white",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"이동 속도 +5%",color:"white",italic:false}]},{text:"",color:"gray",italic:false},{text:"고유 능력",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무술 기술 쿨타임 -20%",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무술 기술 피해 +20%",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"오의 · 백열권 난타 +5번",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"강타(3번째 주먹)할 때 체력 2 회복",color:"aqua",italic:false}]},{text:"",color:"gray",italic:false},{text:"천국의 수호자가 끼던 권갑. 손목에 작은 날개가 달렸다",color:"gray",italic:true}],minecraft:enchantment_glint_override=true,minecraft:max_stack_size=1,minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:5.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"},{type:"minecraft:movement_speed",amount:0.05,operation:"add_multiplied_base",slot:"mainhand",id:"gloves:movement_speed"}],minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers"]},minecraft:custom_data={glove:{id:"celestial_gauntlet"}}]
```

## 파일

| 파일 | 설명 |
|---|---|
| `장갑_리소스팩.zip` | 리소스팩 (`assets/gloves/...`). 통합 리소스팩에도 들어 있습니다 |
| `skript/gloves.sk` | `/장갑`, 고유 능력 |
| `models/*.json`, `.png` | Blockbench로 열어 볼 수 있는 모델과 텍스처 |
| `preview.png` | 미리보기 (인벤토리, 3인칭, 1인칭, 가까이) |

모두 `../tools/gloves.py`가 만듭니다. 능력·재료·모양을 바꾸려면 그 파일 위쪽 `GLOVES`를 고치고 다시 실행하세요.
예전 `custom-items/gauntlet/`(모양만 있던 강철 건틀릿)은 여기 강철 건틀릿으로 합쳤습니다. 예전 아이템(`gauntlet:steel_gauntlet`)은 모양이 사라지니 `/장갑 강철건틀릿 줘`로 새로 주세요.

> 게임 안에서 직접 테스트하지 않았습니다. 미리보기는 모델 파일을 바닐라 방식대로 렌더링한 것입니다.
