# 지팡이 세트 (커스텀 아이템)

![미리보기](preview.png)

등급마다 원소가 다른 마법 지팡이 네 개입니다. 검 세트와 같은 각진 복셀 스타일이고, 등급이 올라갈수록 마법이 하나씩 늘어납니다.
지팡이 머리의 수정·보석·구슬은 어두운 곳에서도 빛납니다.

| 등급 | 이름 (이름 색) | 모델 ID | 원소 | 모양 |
|---|---|---|---|---|
| 일반 | 견습 지팡이 (흰색) | `staffs:apprentice_staff` | 비전 (하늘빛) | 구불구불한 참나무 자루, 천을 감은 손잡이, 세 갈래 나뭇가지가 감싸 쥔 하늘빛 수정, 잎 하나 |
| 고급 | 화염 지팡이 (초록) | `staffs:fire_staff` | 불 | 불씨가 스민 검은 나무 자루와 쇠 띠, 쇠 송곳 자루 끝, 쇠 발톱 네 개가 움켜쥔 불꽃 모양 루비 |
| 희귀 | 서리 지팡이 (하늘색) | `staffs:frost_staff` | 얼음 | 은빛 나무 자루에 감은 푸른 은실, 은 받침 위의 큰 얼음 수정과 비스듬히 솟은 작은 수정들 |
| 영웅 | 뇌전 지팡이 (보라) | `staffs:thunder_staff` | 번개 | 검은 쇠 자루와 금 띠, 금 날개 장식 위 팔각 금 고리 안에 떠 있는 번개 구슬, 꼭대기의 번개 장식 |

- 바탕 아이템은 **막대기**입니다 (우클릭해도 아무 일이 없어서 마법만 나갑니다). 한 칸에 하나씩만 쌓입니다.
  이름이 붙은 아이템이라 조합법 책의 자동 채우기에는 안 쓰이지만, 조합대에 직접 넣으면 막대기로 쓰일 수 있으니 조심하세요.
- 근접 공격력은 막대기와 같습니다 (맨손과 같음). 마법으로 싸우는 무기입니다.
- 마인크래프트 조합법은 없습니다. 아래 명령어로 지급하거나 다른 방법(상점, 보상 등)으로 나눠 주세요.

## 마법

마법은 `skript/staffs.sk`, 이펙트는 `지팡이세트_이펙트_데이터팩.zip`이 맡습니다.

![스킬 미리보기](skills.gif)

(영상: `skills.mp4`, 사진: `skills.png`. 게임 화면이 아니라 이펙트 그림과 모델을 직접 렌더링해 만든 연출 미리보기입니다)

| 등급 | 지팡이 | 때릴 때 (패시브) | 우클릭 | 웅크리고 우클릭 |
|---|---|---|---|---|
| 일반 | 견습 지팡이 | 없음 | **마법탄**: 지팡이 끝에 마법진이 펼쳐지며 빛 구슬이 날아감 (24칸). 처음 맞은 적에게 피해 7 (쿨타임 1초) | 없음 |
| 고급 | 화염 지팡이 | 없음 | **화염구**: 소용돌이치는 불덩이가 날아가 적이나 벽에 닿으면 폭발. 주변 3칸 피해 11 + 3초 불, 밀어냄. 바닥에 불꽃 고리가 퍼짐 (쿨타임 3초) | 없음 |
| 희귀 | 서리 지팡이 | 없음 | **얼음 창**: 아주 빠른 얼음 창이 적을 꿰뚫고 날아감. 지나간 적 모두 피해 9 + 구속 2초 (쿨타임 4초) | **빙결**: 바라보는 곳(최대 16칸) 바닥에 눈꽃 결계가 펼쳐지고 둘레에서 얼음 가시가 솟음. 주변 3.5칸 피해 12 + 3초 동안 얼림(거의 못 움직임) (쿨타임 12초) |
| 영웅 | 뇌전 지팡이 | **감전**: 지팡이로 때린 적 주변 4칸의 다른 적(최대 2)에게 전기가 튀어 피해 4 | **연쇄 번개**: 앞의 적(18칸)에게 번개가 꽂히고, 0.15초마다 가장 가까운 다른 적(6칸 안)에게 3번 더 튐. 한 번에 피해 9 (쿨타임 5초) | **천둥벼락**: 바라보는 곳(최대 20칸) 바닥에 번개 마법진, 0.3초 뒤 하늘에서 벼락이 세 번 내리꽂힘. 한 번에 주변 3칸 피해 9 (쿨타임 15초) |

- 피해 숫자는 체력 칸 기준입니다 (피해 6 = 하트 3개). 지팡이로 직접 때리면 맨손과 같은 피해 1입니다.
- 아이템 설명의 숫자는 받을 때 정해집니다. 예전에 받은 지팡이도 새 피해로 나가지만 설명은 옛 숫자이니, `/무기 <이름>`으로 새로 받으면 맞춰집니다.
- 날아가는 마법(마법탄, 화염구, 얼음 창)은 실제로 매 틱 앞으로 나아가며 블록에 막히고, 지나가는 길의 적을 맞힙니다.
- 마법은 기본적으로 다른 플레이어에게는 맞지 않습니다. 맞게 하려면 `staffs.sk` 맨 위 `pvp: false`를 `true`로 바꿉니다. 쿨타임과 연쇄 번개 횟수도 같은 곳에서 바꿀 수 있습니다.
- 지팡이는 이름과 설명 첫 줄(`희귀 등급` 같은 것)로 알아봅니다.
- 진짜 번개를 부르지 않습니다 (불이 번지거나 몹이 변하지 않음). 벼락은 이펙트이고 피해는 스크립트가 넣습니다.
- 다른 이펙트(벚꽃 검 `sakura_fx`, 검 세트 `swords_fx`, 무술 `fist_fx`)와는 태그와 점수판이 따로라서 서로 건드리지 않습니다.

## 쿨타임 표시

스킬 이름이나 "N초 뒤에 다시 쓸 수 있어요" 같은 글자는 핫바 위에 띄우지 않습니다.
대신 지팡이를 들면 **핫바 바로 오른쪽에 스킬 칸**이 뜹니다: 견습은 마법탄, 화염은 화염구, 서리는 얼음 창과 빙결(`⇧R`), 뇌전은 연쇄 번개와 천둥벼락(`⇧R`).
쓸 수 있으면 밝은 칸, 쿨타임 중이면 남은 초가 크게 뜨고 남은 만큼 어둡게 덮입니다. 칸 오른쪽 아래 작은 글씨는 키입니다.
플러그인은 필요 없고 리소스팩의 글꼴(`staffs:hud`)로 그립니다. 칸 그림은 `../hud_preview_all.png`에 모아 두었습니다.
칸 대신 `<font:...>` 글자가 그대로 보였다면 예전 스크립트입니다. 새 `.sk`로 바꾸고 `/sk reload all` 하세요 (Skript 2.15부터 글꼴 태그는 `formatted`를 붙여 보내야 해서 그렇게 고쳤습니다). 네모(□)나 이상한 글자만 보이면 리소스팩이 안 받아진 것입니다.

- 새 리소스팩이 꼭 필요합니다. 옛 팩이면 핫바 위에 네모 글자가 보입니다.
- 리소스팩 없이 쓰는 사람이 많으면 `staffs.sk` 맨 위 `hud: true`를 `false`로, `cooldown_message: false`를 `true`로 바꾸세요 (예전처럼 글자로 남은 시간 표시).
- 위치·크기는 `../tools/hud.py` 맨 위 `SHIFT`(가로), `ASCENT`(세로), `HEIGHT`(크기)로 바꿉니다 (모든 무기 공통).

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `지팡이세트_리소스팩.zip` | 플레이어 `resourcepacks` 폴더 | 지팡이 네 개와 마법 이펙트의 모양 |
| `resourcepack/` | | 위 압축 파일의 내용 |
| `지팡이세트_이펙트_데이터팩.zip` | 서버 `world/datapacks/` | 마법 이펙트를 띄우고 움직이는 함수 (`function staffs:*`) |
| `datapack/` | | 위 압축 파일의 내용 |
| `skript/staffs.sk` | 서버 `plugins/Skript/scripts/` | 마법 |
| `fx_preview/` | (서버에 넣지 않음) | 이펙트 그림 미리보기 |
| `skills.mp4`, `skills.gif`, `skills.png` | (서버에 넣지 않음) | 마법 연출 미리보기 |
| `<id>.json`, `<id>.png` | (서버에 넣지 않음) | Blockbench로 열어 볼 수 있는 모델과 텍스처 |
| `give_commands.txt` | (서버에 넣지 않음) | 아래 명령어 모음 |

모델은 `../tools/staff_set.py`, 이펙트와 데이터팩은 `../tools/staffs_fx.py`로 만듭니다.
`python3 custom-items/tools/staffs_fx.py` 하나만 실행하면 모델, 이펙트, 데이터팩, 압축 파일이 모두 다시 만들어집니다.

## 적용 방법

1. `지팡이세트_리소스팩.zip`을 플레이어의 `resourcepacks` 폴더에 넣고 켭니다. 다른 팩(벚꽃 검, 검 세트, 무술, 건틀릿, BetterModel)과 겹치는 파일이 없어서 함께 켜도 됩니다.
2. `지팡이세트_이펙트_데이터팩.zip`을 서버 `world/datapacks/`에 넣고 `/reload` 합니다.
3. `skript/staffs.sk`를 서버 `plugins/Skript/scripts/`에 넣고 `/sk reload staffs` 합니다.

이펙트가 남아 있으면 `/function staffs:clear`로 지울 수 있습니다.

## 아이템 받기 (바닐라 명령어)

```
/give @s minecraft:stick[minecraft:item_model="staffs:apprentice_staff",minecraft:custom_name={text:"견습 지팡이",color:"white",italic:false},minecraft:lore=[{text:"일반 등급",color:"white",italic:false},{text:"",italic:false},{text:"우클릭: 마법탄 (빛 구슬 한 발, 피해 7, 쿨타임 1초)",color:"gray",italic:false}],minecraft:max_stack_size=1]
/give @s minecraft:stick[minecraft:item_model="staffs:fire_staff",minecraft:custom_name={text:"화염 지팡이",color:"green",italic:false},minecraft:lore=[{text:"고급 등급",color:"green",italic:false},{text:"",italic:false},{text:"우클릭: 화염구 (맞은 자리 3칸 폭발, 피해 11, 불 붙음, 쿨타임 3초)",color:"gray",italic:false}],minecraft:max_stack_size=1]
/give @s minecraft:stick[minecraft:item_model="staffs:frost_staff",minecraft:custom_name={text:"서리 지팡이",color:"aqua",italic:false},minecraft:lore=[{text:"희귀 등급",color:"aqua",italic:false},{text:"",italic:false},{text:"우클릭: 얼음 창 (꿰뚫고 날아가 지나간 적 모두 피해 9, 구속 2초, 쿨타임 4초)",color:"gray",italic:false},{text:"웅크리고 우클릭: 빙결 (바라보는 곳에 얼음 가시, 주변 3.5칸 피해 12, 3초 얼림, 쿨타임 12초)",color:"gray",italic:false}],minecraft:max_stack_size=1]
/give @s minecraft:stick[minecraft:item_model="staffs:thunder_staff",minecraft:custom_name={text:"뇌전 지팡이",color:"light_purple",italic:false},minecraft:lore=[{text:"영웅 등급",color:"light_purple",italic:false},{text:"",italic:false},{text:"때리기: 감전 (맞은 적 주변 4칸의 다른 적에게 전기가 튀어 피해 4)",color:"gray",italic:false},{text:"우클릭: 연쇄 번개 (앞의 적을 치고 가까운 적에게 3번 튄다, 한 번에 피해 9, 쿨타임 5초)",color:"gray",italic:false},{text:"웅크리고 우클릭: 천둥벼락 (바라보는 곳에 벼락 세 번, 한 번에 주변 3칸 피해 9, 쿨타임 15초)",color:"gray",italic:false}],minecraft:max_stack_size=1]
```

## 참고

- 아직 게임 안에서 테스트하지 않았습니다. 특히 Skript 문법(`block at ... is solid`, 위치 계산), 데이터팩 매크로 함수(`function staffs:zap {...}`), 이펙트 판이 서는 방향은 실제 서버에서 확인이 필요합니다.
- 스킬 피해에는 때린 사람이 기록되지 않아서, 마법으로 잡은 몹은 플레이어가 잡은 것으로 치지 않습니다 (경험치 구슬·일부 드롭 차이).
- 문, 상자 같은 블록을 지팡이를 든 채 우클릭하면 마법도 같이 나갑니다.
