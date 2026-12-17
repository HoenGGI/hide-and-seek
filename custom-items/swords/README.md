# 검 세트 (커스텀 아이템)

![미리보기](preview.png)

등급마다 종류가 다른 검 네 자루입니다. 벚꽃 검 고급판과 같은 방식(텍스처 밀도 3배, 256×256 텍스처, 자루마다 부품 45~66개)으로 만들었습니다.
나뭇결, 강철 연마 자국, 다이아몬드 결정면, 뼈의 붉은 문양이 면과 면 사이로 자연스럽게 이어집니다.
전설 등급은 벚꽃 검 하나이고, 그 아래 네 등급이 이 세트입니다.

| 등급 | 이름 (이름 색) | 모델 ID | 바탕 검 | 모양 |
|---|---|---|---|---|
| 일반 | 목도 (흰색) | `swords:wooden_katana` | 나무 검 | 두툼한 한 덩어리 나무 칼. 결이 살아 있는 살짝 휜 날과 능선, 둥글게 깎은 끝, 검게 옻칠한 둥근 쓰바, 낙인을 찍은 손잡이에 비스듬히 감은 삼끈 두 줄, 나이테가 보이는 자루 끝 |
| 고급 | 철 롱소드 (초록) | `swords:iron_longsword` | 철 검 | 곧은 양날에 끝이 둥글게 닫히는 가운데 홈과 날 쪽 경사면, 밑동의 십자 각인. 가운데 붉은 보석을 박고 끝이 벌어진 십자 가드, 비스듬히 감은 가죽 손잡이와 두 줄 마디, 붉은 보석을 박은 둥근 바퀴 폼멜 |
| 희귀 | 다이아 레이피어 (하늘색) | `swords:diamond_rapier` | 다이아몬드 검 | 가늘고 긴 다이아몬드 날 (능선 양쪽 결정면, 반짝이, 은은하게 빛남), 세공 결이 들어간 S자 금 가드와 구슬 장식, 손등을 감싸는 고리, 날 밑동의 고리 가드, 꼬아 감은 철사 손잡이, 깎은 다이아몬드를 얹은 금 폼멜 |
| 영웅 | 폭군 쌍검 (보라) | `swords:tyrant_twinblade` | 네더라이트 검 | 양손에 하나씩 드는 짧은 뼈 칼. 송곳니처럼 앞으로 휜 날이 두꺼운 등에서 얇은 날까지 세 단으로 깎여 있고, 등에는 톱니, 양면에는 뼈 마디. 앞뒤로 돋은 등뼈 가드와 갈고리, 도톰하게 감은 끈, 발톱 모양 자루 끝. 매끈한 뼈 위에 등 쪽 붉은 V자 문양, 칼 곡선을 따라 파인 홈, 날을 따라 흐르는 붉은 띠. 가드 돌기에 박힌 호박색 폭군의 눈 (빛나지 않음), 날 밑동의 끈 띠와 붉은 매듭, 비스듬히 감은 짙은 녹색 가죽 손잡이, 자루 끝에 매단 송곳니 장식 |
| 전설 | 벚꽃 검 (금색) | `sakura:cherry_blossom_sword` | 다이아몬드 검 | `../cherry-blossom-sword/` |

- 공격력과 내구도는 바탕 검을 그대로 따릅니다. 능력은 아래 [능력](#능력) 표에 있습니다.
- 마인크래프트 조합법은 없습니다. 아래 명령어로 지급하거나 다른 방법(상점, 보상 등)으로 나눠 주세요.
- 손잡이는 네 자루 모두 같은 자리에 있어서, 손에 쥐는 위치는 같고 길이와 모양만 다릅니다.

## 능력

등급이 올라갈수록 능력이 하나씩 늘어납니다. 능력은 `skript/swords.sk`, 이펙트는 `검세트_이펙트_데이터팩.zip`이 맡습니다.

![스킬 미리보기](skills.gif)

(영상: `skills.mp4`, 사진: `skills.png`. 게임 화면이 아니라 이펙트 그림과 모델을 직접 렌더링해 만든 연출 미리보기입니다)

이펙트는 벚꽃 검과 같은 도트(픽셀 아트) 그림이고, 매 틱 그림을 다음 프레임으로 바꿔 움직입니다.
베기·찌르기·할퀴기·회전베기는 한쪽 끝에서 그어져 나왔다가 꼬리 쪽부터 도트가 빠지며 지워지고,
수정 마법진은 한 바퀴 그려진 뒤 흩어지며, 수정 조각과 포효 고리는 가운데에서 바깥으로 퍼지며 안쪽부터 사라집니다.

| 등급 | 검 | 때릴 때 (패시브) | 우클릭 | 웅크리고 우클릭 |
|---|---|---|---|---|
| 일반 | 목도 (공격력 6) | 없음 | 없음 | 없음 |
| 고급 | 철 롱소드 (공격력 8) | **내려베기**: 20% 확률로 피해 +5, 상대를 1초 묶음. 위에서 내려치는 강철 참격 | 없음 | 없음 |
| 희귀 | 다이아 레이피어 (공격력 9) | **연속 찌르기**: 2초 안에 이어 찌르면 최대 3단계. 단계마다 피해 +2, 공격 속도 증가. 3단계는 수정 조각이 터짐 | **수정 찌르기**: 수정 마법진을 펼치며 앞으로 돌진(지나간 자리에 보석이 남음)하고, 도착하면 바닥 마법진과 함께 주변에서 수정 가시가 솟으며 3칸 안에 피해 12 (쿨타임 7초) | 없음 |
| 영웅 | 폭군 쌍검 (공격력 11) | **출혈**: 때릴 때마다 1중첩 (최대 5). 3초 동안 1초마다 중첩당 피해 1, 붉은 할퀸 자국 | **X자 베기**: 앞에 티렉스 이빨이 나타나 콱 다물고, 그 순간 앞쪽 4.5칸에 피해 12 + 출혈 2중첩. 이어서 베기 두 획이 차례로 그어져 X 가 남음. 왼손에도 쌍검을 들면 피해 16 + 출혈 3중첩 (쿨타임 8초) | **폭군의 포효**: 주변 7칸에 구속 II, 나약함 4초. 음파가 세 번 퍼짐. 0.4초 뒤 이어서 **회전베기**: 쌍검으로 한 바퀴 돌며 주변 5칸에 피해 12 + 출혈 2중첩, 바깥으로 밀어냄 (쿨타임 15초) |
| 전설 | 매화도 (공격력 12) | `../cherry-blossom-sword/` | | |

- 피해 숫자는 체력 칸 기준입니다 (피해 6 = 하트 3개).
- 공격력은 아이템에 들어 있어서, 바꾸기 전에 받은 검은 공격력이 예전(바닐라 검과 같음)대로입니다. `/무기 <이름>`으로 새로 받으세요. 스킬 피해는 예전 검도 새 숫자로 들어갑니다.
- 스킬(수정 찌르기, X자 베기, 포효)은 기본적으로 다른 플레이어에게는 맞지 않습니다. 맞게 하려면 `swords.sk` 맨 위 `pvp: false`를 `true`로 바꿉니다. 확률, 쿨타임, 출혈 시간, 회전베기 범위·피해도 같은 곳에서 바꿀 수 있습니다.
- 검은 이름과 설명 첫 줄(`고급 등급` 같은 것)로 알아봅니다. 예전에 받은 검도 능력은 그대로 되지만, 설명에 능력 줄이 보이게 하려면 아래 명령어로 다시 받으세요.
- 벚꽃 검 이펙트(`sakura_fx`)와는 태그와 점수판이 따로라서 서로 건드리지 않습니다.

## 폭군 쌍검

- 지급 명령어가 **두 자루**를 줍니다. 하나는 오른손(주 손), 하나는 왼손(F키로 보조 손 칸에 옮기기)에 들면 양손에 하나씩 든 모습이 됩니다.
- 왼손에 든 칼은 바닐라 검을 왼손에 든 것처럼 좌우가 뒤집혀 보입니다.
- 마인크래프트는 왼손 무기로 공격하지 않습니다. 왼손 칼은 모양만 보이고, 공격과 스킬은 오른손 칼로 합니다. 대신 왼손에도 쌍검을 들고 있으면 X자 베기가 강해집니다.
- 벚꽃 검과 달리 F키를 막지 않습니다.
- 재료 아이템 **티렉스 이빨**은 티라노사우루스(`mythicmobs-trex`)가 죽을 때 1개, 30% 확률로 1개를 더 떨굽니다. 쌍검을 이빨과 바꿔 주는 식으로 쓰면 됩니다.

## 쿨타임 표시

스킬 이름이나 "N초 뒤에 다시 쓸 수 있어요" 같은 글자는 핫바 위에 띄우지 않습니다.
대신 다이아 레이피어나 폭군 쌍검을 들면 **핫바 바로 오른쪽에 스킬 칸**이 뜹니다: 레이피어는 수정 찌르기(`R`) 한 칸, 쌍검은 X자 베기(`R`)와 폭군의 포효(`⇧R`) 두 칸.
쓸 수 있으면 밝은 칸, 쿨타임 중이면 남은 초가 크게 뜨고 남은 만큼 어둡게 덮입니다. 칸 오른쪽 아래 작은 글씨는 키입니다.
플러그인은 필요 없고 리소스팩의 글꼴(`swords:hud`)로 그립니다. 칸 그림은 `../hud_preview_all.png`에 모아 두었습니다.
칸 대신 `<font:...>` 글자가 그대로 보였다면 예전 스크립트입니다. 새 `.sk`로 바꾸고 `/sk reload all` 하세요 (Skript 2.15부터 글꼴 태그는 `formatted`를 붙여 보내야 해서 그렇게 고쳤습니다). 네모(□)나 이상한 글자만 보이면 리소스팩이 안 받아진 것입니다.

- 새 리소스팩이 꼭 필요합니다. 옛 팩이면 핫바 위에 네모 글자가 보입니다.
- 리소스팩 없이 쓰는 사람이 많으면 `swords.sk` 맨 위 `hud: true`를 `false`로, `cooldown_message: false`를 `true`로 바꾸세요 (예전처럼 글자로 남은 시간 표시).
- 위치·크기는 `../tools/hud.py` 맨 위 `SHIFT`(가로), `ASCENT`(세로), `HEIGHT`(크기)로 바꿉니다 (모든 무기 공통).

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `검세트_리소스팩.zip` | 플레이어 `resourcepacks` 폴더 | 검 네 자루, 티렉스 이빨, 스킬 이펙트의 모양 |
| `resourcepack/` | | 위 압축 파일의 내용 |
| `검세트_이펙트_데이터팩.zip` | 서버 `world/datapacks/` | 스킬 이펙트를 띄우고 움직이는 함수 (`function swords:*`) |
| `datapack/` | | 위 압축 파일의 내용 |
| `skript/swords.sk` | 서버 `plugins/Skript/scripts/` | 능력 |
| `fx_preview/` | (서버에 넣지 않음) | 이펙트 프레임 미리보기 (왼쪽부터 순서대로) |
| `skills.mp4`, `skills.gif`, `skills.png` | (서버에 넣지 않음) | 스킬 연출 미리보기 |
| `<id>.json`, `<id>.png` | (서버에 넣지 않음) | Blockbench로 열어 볼 수 있는 모델과 텍스처 |
| `trex_fang.png` | (서버에 넣지 않음) | 티렉스 이빨 그림 |
| `give_commands.txt` | (서버에 넣지 않음) | 아래 명령어 모음 |

모델은 `../tools/sword_set.py`, 이펙트와 데이터팩은 `../tools/swords_fx.py`로 만듭니다. 모양, 색, 등급을 바꾸려면 스크립트를 고치고 `sword_set.py`, `swords_fx.py` 순서로 다시 실행하세요 (`sword_set.py`가 리소스팩 폴더를 새로 만들기 때문).

## 적용 방법

1. `검세트_리소스팩.zip`을 플레이어의 `resourcepacks` 폴더에 넣고 켭니다 (예전 것은 지우고 새 것으로). 벚꽃 검·건틀릿 팩, 서버 팩(BetterModel)과 겹치는 파일이 없어서 함께 켜도 됩니다.
2. `검세트_이펙트_데이터팩.zip`을 서버 `world/datapacks/`에 넣고 `/reload` 합니다. 예전에 넣은 `동양도_데이터팩.zip`이나 `검세트_데이터팩.zip`이 있다면 지웁니다.
3. `skript/swords.sk`를 서버 `plugins/Skript/scripts/`에 넣고 `/sk reload swords` 합니다.
4. 티렉스 이빨이 떨어지게 하려면 `mythicmobs-trex/MythicMobs/Mobs/TRex.yml`을 서버에 다시 넣고 `/mm reload` 합니다.

## 아이템 받기 (바닐라 명령어)

```
/give @s minecraft:wooden_sword[minecraft:item_model="swords:wooden_katana",minecraft:custom_name={text:"목도",color:"white",italic:false},minecraft:lore=[{text:"일반 등급",color:"white",italic:false}],minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:5.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"},{type:"minecraft:attack_speed",amount:-2.4,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_speed"}]]
/give @s minecraft:iron_sword[minecraft:item_model="swords:iron_longsword",minecraft:custom_name={text:"철 롱소드",color:"green",italic:false},minecraft:lore=[{text:"고급 등급",color:"green",italic:false},{text:"",italic:false},{text:"때리기: 20% 확률로 내려베기 (피해 +5, 상대를 1초 묶음)",color:"gray",italic:false}],minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:7.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"},{type:"minecraft:attack_speed",amount:-2.4,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_speed"}]]
/give @s minecraft:diamond_sword[minecraft:item_model="swords:diamond_rapier",minecraft:custom_name={text:"다이아 레이피어",color:"aqua",italic:false},minecraft:lore=[{text:"희귀 등급",color:"aqua",italic:false},{text:"",italic:false},{text:"때리기: 연속 찌르기 (2초 안에 이어 찌르면 최대 3단계, 단계마다 피해 +2, 공격 속도 증가)",color:"gray",italic:false},{text:"우클릭: 수정 찌르기 (앞으로 돌진하며 찌르기, 피해 12, 쿨타임 7초)",color:"gray",italic:false}],minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:8.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"},{type:"minecraft:attack_speed",amount:-2.4,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_speed"}]]
/give @s minecraft:netherite_sword[minecraft:item_model="swords:tyrant_twinblade",minecraft:custom_name={text:"폭군 쌍검",color:"light_purple",italic:false},minecraft:lore=[{text:"영웅 등급",color:"light_purple",italic:false},{text:"",italic:false},{text:"때리기: 출혈 (최대 5중첩, 3초 동안 1초마다 중첩당 피해 1)",color:"gray",italic:false},{text:"우클릭: X자 베기 (앞쪽 피해 12, 출혈 2중첩, 쿨타임 8초)",color:"gray",italic:false},{text:"웅크리고 우클릭: 폭군의 포효 (주변 7칸 구속 II, 나약함 4초, 쿨타임 15초)",color:"gray",italic:false},{text:"  이어서 회전베기 (주변 5칸 피해 12, 출혈 2중첩, 밀어냄)",color:"gray",italic:false},{text:"왼손에도 쌍검을 들면 X자 베기가 더 강해진다",color:"gray",italic:false}],minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:10.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"},{type:"minecraft:attack_speed",amount:-2.4,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_speed"}]] 2
/give @s minecraft:debug_stick[minecraft:item_model="swords:trex_fang",minecraft:custom_name={text:"티렉스 이빨",color:"light_purple",italic:false},minecraft:lore=[{text:"티라노사우루스에게서 얻은 거대한 이빨",color:"gray",italic:false},{text:"폭군 쌍검의 재료",color:"gray",italic:false}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=64]
```

폭군 쌍검 줄 끝의 `2`가 두 자루를 줍니다. 마지막 줄은 티렉스 이빨입니다.

## 참고

- 실제 게임에서는 아직 테스트하지 않았습니다. 특히 Skript 문법(`offhand tool of`, `while` 등)은 Skript 버전에 따라 다를 수 있어서, `/sk reload swords`에서 오류가 나면 그 줄을 알려 주세요.
- 티렉스 이빨의 바탕 아이템은 `debug_stick`입니다. 서바이벌에서는 구할 수 없는 아이템이라 다른 아이템과 헷갈리지 않습니다. 서바이벌에서 들고 우클릭해도 아무 일이 일어나지 않습니다.
- 레이피어는 날이 가늘고 길어서 인벤토리 칸 안에서 다른 검보다 가늘게 보입니다.
