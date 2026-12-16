# 벚꽃 검 (커스텀 아이템 모델)

![미리보기](preview.png)

카타나 같은 동양 도입니다. 한쪽에만 날이 선 가늘고 살짝 휜 칼날에 분홍 물결 무늬(하몬),
칼날 밑동의 금빛 하바키, 벚꽃 문양을 새긴 검은 옻칠 원판 쓰바(코등이),
흰 상어가죽 위에 분홍 끈을 마름모로 감은 긴 손잡이와 양옆의 벚꽃 장식(메누키), 끝을 감싼 카시라.
바닐라 검 그림과 같은 자리에 놓인 입체 모델이라 손에 쥐는 모습은 바닐라 검과 똑같습니다.

## 들어 있는 것

| 파일 | 설명 |
|---|---|
| `벚꽃검_리소스팩.zip` | 리소스팩 (검 모델 + 스킬 이펙트). 플레이어가 적용해야 보입니다 |
| `resourcepack/` | 위 압축 파일의 내용 (`assets/sakura/...`) |
| `벚꽃검_데이터팩.zip` | 스킬 이펙트(검기, 마법진)를 띄우고 움직이는 데이터팩. 서버 월드에 넣습니다 |
| `datapack/` | 위 압축 파일의 내용 (`function sakura:*`) |
| `fx_preview/` | 이펙트 그림 미리보기 |
| `cherry_blossom_sword.json`, `.png` | Blockbench로 열어 보거나 고칠 수 있는 모델과 텍스처 |
| `preview.png` | 미리보기 |
| `skript/cherry_sword.sk` | 능력 스크립트 (Skript) |

모델은 `../tools/cherry_sword.py`, 스킬 이펙트와 데이터팩은 `../tools/sakura_fx.py`로 만듭니다.
색이나 모양을 바꾸려면 스크립트를 고치고 두 개를 차례로 다시 실행하세요.

## 적용 방법

BetterModel이 만드는 서버 리소스팩(`build.zip`)에는 다른 팩을 합치는 설정이 없습니다.
그래서 가장 쉬운 방법은 **각 플레이어가 이 팩을 직접 켜는 것**입니다. 서버 팩과 겹치는 파일이 없어서 둘 다 함께 작동합니다.

1. `벚꽃검_리소스팩.zip`을 마인크래프트 `resourcepacks` 폴더에 넣습니다. (게임 옵션 → 리소스 팩 → "팩 폴더 열기")
2. 리소스 팩 화면에서 켭니다. "다른 버전용"이라는 경고가 나와도 켜면 됩니다.
3. 서버에 접속하면 서버 팩(BetterModel)과 함께 적용됩니다.

> 이 팩이 없는 플레이어에게는 검이 보라·검정 체크무늬(모델 없음)로 보입니다.

## 능력 (Skript)

![스킬 미리보기](skills.gif)

(영상: `skills.mp4`, 사진: `skills.png`. 게임 화면이 아니라 이펙트 그림과 모델을 직접 렌더링해 만든 연출 미리보기입니다)

능력은 두 부분으로 나뉩니다.

- `skript/cherry_sword.sk`: 피해, 돌진, 밀치기, 쿨타임 같은 **능력**. 무료 플러그인 [Skript](https://hangar.papermc.io/SkriptLang/Skript) 2.17 이상이 필요합니다.
- `벚꽃검_데이터팩.zip`: 검기, 마법진 같은 **이펙트**. 파티클 대신 리소스팩의 빛나는 그림을 바닐라 `item_display` 엔티티로
  띄워서 커지고, 돌고, 흐려지며 사라지게 합니다. 플러그인이 필요 없습니다.

| 능력 | 쓰는 법 | 효과 |
|---|---|---|
| 벚꽃 베기 | 때리기 | 피해 +2. 상대 앞에 대각선 베기 자국 |
| 꽃보라 | 때릴 때 25% 확률 | 피해 +3 더, 상대 구속 II 2초. X자 두 줄 베기 + 벚꽃 문양 |
| 벚꽃 돌진 | 우클릭 (쿨타임 6초) | 앞으로 8칸 길이의 검기 빔을 뻗으며 돌진, 도착한 곳에 큰 베기 궤적. 주변 3.5칸 적에게 피해 6 |
| 벚꽃 난무 | F키 (양손 바꾸기, 쿨타임 10초) | 발밑에 작은 마법진을 펼치고 0.15초 간격으로 다섯 번 크게 휘두름. 휘두를 때마다 지름 약 11칸의 초승달 궤적이 생기고 앞쪽 반원 6칸 안의 적에게 한 번에 피해 2. 마지막에 X자 초승달 검기를 날려 약 17칸 안에서 지나가는 적 모두에게 피해 8. 검기는 벽에 닿으면 벚꽃 문양으로 흩어짐 |
| 꽃보라 회오리 | 웅크리고 우클릭 (쿨타임 12초) | 바닥(지름 9칸)과 등 뒤에 벚꽃 마법진이 돌며 나타나고, 세 갈래 원형 베기로 주변 4.5칸 적을 세 번 베고(피해 4씩) 밀어냄 |
| 봄바람 | 손에 들고 있기 | 이동 속도 +15% (아이템 능력치라 스크립트 없이도 적용) |

- 기본 능력치: 공격력 7(다이아몬드 검과 같음), 공격 속도 1.8(다이아몬드 검 1.6보다 조금 빠름)
- 벚꽃 검을 든 채 F키를 누르면 검이 왼손으로 넘어가지 않고 벚꽃 난무가 나갑니다. 다른 아이템은 F키가 원래대로 됩니다.
- 벚꽃 난무는 연속으로 맞히려고 맞은 직후의 무적 시간(0.5초)을 없애고 피해를 넣습니다.
- 돌진, 회오리, 난무는 기본으로 다른 플레이어를 때리지 않습니다. 맞게 하려면 스크립트 맨 위 `pvp: false`를 `true`로 바꾸세요.
- 쿨타임과 피해량도 스크립트 맨 위 `options`와 각 줄의 숫자로 바꿀 수 있습니다. Skript의 `damage`는 하트 단위라서 1 = 피해 2입니다.

설치:
1. 서버에 Skript를 설치합니다.
2. `cherry_sword.sk`를 `plugins/Skript/scripts/`에 넣습니다.
3. `벚꽃검_데이터팩.zip`을 서버의 `world/datapacks/` 폴더에 넣습니다. (압축을 풀지 않아도 됩니다)
4. 서버에서 `/reload`(또는 서버 재시작) 후 `/sk reload cherry_sword`를 실행합니다. (오류가 나면 채팅에 빨간 글씨로 줄 번호가 나옵니다)
5. 플레이어는 새 `벚꽃검_리소스팩.zip`을 다시 받아 켜야 이펙트 그림이 보입니다. 옛 팩이면 이펙트가 보라·검정 체크무늬로 보입니다.

스킬을 추가하거나 바꾼 뒤에는 **스크립트, 데이터팩, 리소스팩을 모두 새 파일로** 바꿔 주세요. (`/reload`, `/sk reload cherry_sword`, 플레이어 팩 다시 받기)
이미 가지고 있는 벚꽃 검도 새 스킬을 그대로 쓸 수 있습니다. 설명 줄에 F키 안내만 없을 뿐입니다.

이펙트가 혹시 사라지지 않고 남으면 `/function sakura:clear`로 모두 지울 수 있습니다.
데이터팩만 있으면 `/function sakura:storm`처럼 이펙트만 따로 시험해 볼 수도 있습니다. (`hit`, `proc`, `dash`, `dash_hit`, `storm`, `storm_pulse`, `flurry_start`, `flurry_1`~`flurry_5`, `wave`, `wave_end`)

## 아이템 받기

Skript를 넣었으면 이 명령어가 가장 쉽습니다. (오피만)

```
/벚꽃검 <플레이어>
```

Skript 없이 바닐라 명령어로 받으려면 (1.21.5 이상, 26.x 포함):

```
/give @s minecraft:diamond_sword[minecraft:item_model="sakura:cherry_blossom_sword",minecraft:custom_name={text:"벚꽃 검",color:"gold",italic:false},minecraft:lore=[{text:"전설 등급",color:"gold",italic:false},{text:"봄바람에 흩날리는 꽃잎처럼 가볍다",color:"gray",italic:false},{text:"",italic:false},{text:"때리기: 벚꽃 베기, 25% 확률로 꽃보라",color:"light_purple",italic:false},{text:"우클릭: 벚꽃 돌진 (쿨타임 6초)",color:"light_purple",italic:false},{text:"웅크리고 우클릭: 꽃보라 회오리 (쿨타임 12초)",color:"light_purple",italic:false},{text:"F키: 벚꽃 난무 (쿨타임 10초)",color:"light_purple",italic:false}],minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:6.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"},{type:"minecraft:attack_speed",amount:-2.2,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_speed"},{type:"minecraft:movement_speed",amount:0.15,operation:"add_multiplied_base",slot:"mainhand",id:"sakura:spring_breeze"}]]
```

- 스크립트는 아이템 이름 "벚꽃 검"과 첫 줄 설명 "봄바람에 흩날리는 꽃잎처럼 가볍다"로 벚꽃 검을 알아봅니다. 둘 중 하나라도 바꾸면 능력이 안 나옵니다.
- 모양은 `item_model="sakura:cherry_blossom_sword"`가 정합니다. 바탕 아이템(`diamond_sword`)은 바꿔도 됩니다.

## 참고

- 실제 게임에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 스크립트도 서버에서 돌려 보지 못했습니다. `/sk reload` 때 오류가 나면 그 메시지를 보내 주세요.
- 이펙트와 소리는 바닐라 명령어로 내기 때문에, 능력을 쓸 때마다 서버 콘솔에 명령어 기록이 한 줄씩 찍힙니다.
- 이펙트는 납작한 판 모양이라 보는 방향에 따라 다르게 보입니다. 베기 자국과 검기는 스킬을 쓴 사람이 보는 방향을 향하게 놓여서
  본인 화면에서 가장 잘 보이고, 옆에서 보면 얇게 보입니다. 마법진과 원형 베기는 바닥과 나란해서 어디서든 잘 보입니다.
- 데이터팩 형식 번호(`pack_format`)는 26.x 버전 번호를 확실히 몰라서 넓은 범위로 적어 두었습니다. 서버가 데이터팩을 안 읽으면 알려 주세요.
- 바닐라 검보다 길어서 인벤토리에서만 조금 작게(약 80%) 보이게 했습니다. 손에 든 모습은 원래 길이입니다.
- 손잡이는 바닐라 검의 손잡이 자리에 맞춰 두었습니다. 그래서 손에 쥐면 칼날이 바닐라 검보다 길게 뻗어 나갑니다.
- 리소스팩은 1.21.4 이상용 형식(`assets/sakura/items/...` 아이템 정의)입니다.
