# 매화도 (커스텀 아이템 모델)

> 예전 이름은 "벚꽃 검"이었습니다. 파일 이름(`벚꽃검_*.zip`)과 내부 이름(`sakura:*`)은 그대로 둡니다.

![미리보기](preview.png)

카타나 같은 동양 도입니다 (고급판: 부품 76개, 256×256 텍스처).

- **칼날**: 모델이 허락하는 끝(높이 32)까지 길게 뻗은 휜 칼날. 칼등 쪽에 어두운 홈(보히)과 그 안에 새긴 벚꽃 조각,
  능선(시노기), 물결치는 분홍 하몬과 뿌연 경계(니오이), 흩날리는 꽃잎 여덟 장. 날과 칼끝은 어두운 곳에서 은은하게 빛납니다.
- **칼끝(키사키)**: 일곱 단으로 둥글게 깎이고, 가로 선(요코테)과 날을 따라 도는 분홍 빛.
- **하바키·쓰바**: 매끈한 금빛 하바키, 금 테두리를 두른 둥근 쓰바. 쓰바에는 벚꽃 다섯 송이를 금 고리로 잇고 꽃 사이를 뚫어 새겼습니다.
- **손잡이**: 검붉은 끈을 마름모로 감고 사이로 분홍빛 상어가죽이 보입니다. 양옆에 금 벚꽃 메누키, 대나무 못(메쿠기),
  바닥에 벚꽃을 새긴 금 카시라, 그 옆으로 늘어진 분홍 매듭 술(사게오).

손에 쥐는 자세는 바닐라 검과 같고, 손이 코등이 바로 아래 손잡이를 잡도록 검 전체를 칼끝 쪽으로 4칸 옮겼습니다.
손에 들면 날(분홍·흰 쪽)이 아래(앞)를 향하고 칼등이 위로 갑니다. 그래서 인벤토리 그림에서는 날이 왼쪽 위를 봅니다.
(손에 든 모습: `hold_preview.png`)

## 들어 있는 것

| 파일 | 설명 |
|---|---|
| `벚꽃검_리소스팩.zip` | 리소스팩 (검 모델 + 스킬 이펙트). 플레이어가 적용해야 보입니다 |
| `resourcepack/` | 위 압축 파일의 내용 (`assets/sakura/...`) |
| `벚꽃검_데이터팩.zip` | 스킬 이펙트(검기, 마법진)를 띄우고 움직이는 데이터팩. 서버 월드에 넣습니다 |
| `datapack/` | 위 압축 파일의 내용 (`function sakura:*`) |
| `fx_preview/` | 이펙트 프레임 미리보기 (왼쪽부터 순서대로) |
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
  띄웁니다. 플러그인이 필요 없습니다.
  이펙트 그림은 도트(픽셀 아트)이고, 매 틱 그림을 다음 프레임으로 바꿔 끼우는 방식으로 움직입니다.
  때릴 때 나오는 베기 자국은 길고 얇은 선(약 5칸)에 가운데 흰 심이 한 줄 들어 있습니다.
  검기·베기 자국은 한쪽 끝에서 휘둘러 나와 반대쪽으로 뻗고, 사라질 때는 꼬리 쪽부터 도트가 듬성듬성 빠지며 지워집니다.
  마법진은 위에서부터 한 바퀴 그려졌다가 도트가 흩어지며 사라지고, 벚꽃 문양은 가운데에서 피어났다가 흩어집니다.

| 능력 | 쓰는 법 | 효과 |
|---|---|---|
| 매화 베기 | 때리기 / 좌클릭 | 피해 +4. 상대 앞에 대각선 베기 자국. 허공이나 블록에 좌클릭해도 앞 약 2칸에 베기 자국이 나감 (그림과 휘두르는 소리만, 0.35초에 한 번) |
| 낙매 | 때릴 때 25% 확률 | 피해 +6 더, 상대 구속 II 2초. X자 두 줄 베기 + 꽃 문양 |
| 암향 섬보 | 우클릭 (쿨타임 6초) | 앞으로 8칸 길이의 검기 빔을 뻗으며 돌진, 도착한 곳에 큰 베기 궤적. 주변 3.5칸 적에게 피해 12 |
| 매화난무 | F키 (양손 바꾸기, 쿨타임 10초) | 발밑에 작은 마법진을 펼치고 0.15초 간격으로 다섯 번 크게 휘두름. 휘두를 때마다 지름 약 11칸의 초승달 궤적이 생기고 앞쪽 반원 6칸 안의 적에게 한 번에 피해 4. 마지막에 X자 초승달 검기를 날려 약 17칸 안에서 지나가는 적 모두에게 피해 16. 검기는 벽에 닿으면 꽃 문양으로 흩어짐 |
| 설중매 회오리 | 웅크리고 우클릭 (쿨타임 12초) | 바닥(지름 13칸)과 등 뒤에 꽃 마법진이 돌며 나타나고, 세 갈래 원형 베기로 주변 6.5칸 적을 세 번 베고(피해 8씩) 밀어냄. 범위는 스크립트의 `storm_radius`로 바꿀 수 있음 |
| 매향 | 손에 들고 있기 | 이동 속도 +15% (아이템 능력치라 스크립트 없이도 적용) |

- 기본 능력치: 공격력 10(네더라이트 검 8보다 높음), 공격 속도 1.8(다이아몬드 검 1.6보다 조금 빠름)
- 평타 한 방: 10 + 매화 베기 4 = 피해 14, 낙매가 터지면 20 (방어구가 없을 때)
- 매화도를 든 채 F키를 누르면 검이 왼손으로 넘어가지 않고 매화난무가 나갑니다. 다른 아이템은 F키가 원래대로 됩니다.
- 매화난무는 연속으로 맞히려고 맞은 직후의 무적 시간(0.5초)을 없애고 피해를 넣습니다.
- 돌진, 회오리, 난무는 기본으로 다른 플레이어를 때리지 않습니다. 맞게 하려면 스크립트 맨 위 `pvp: false`를 `true`로 바꾸세요.
- 쿨타임과 피해량은 스크립트 맨 위 `options`에서 바꿀 수 있습니다 (`hit_bonus`, `proc_bonus`, `dash_damage`, `storm_damage`, `flurry_damage`, `wave_damage`).
  하트 단위라서 1 = 피해 2입니다. 바꾸면 아이템 설명(give 줄)의 숫자도 같이 고쳐 주세요.

설치:
1. 서버에 Skript를 설치합니다.
2. `cherry_sword.sk`를 `plugins/Skript/scripts/`에 넣습니다.
3. `벚꽃검_데이터팩.zip`을 서버의 `world/datapacks/` 폴더에 넣습니다. (압축을 풀지 않아도 됩니다)
4. 서버에서 `/reload`(또는 서버 재시작) 후 `/sk reload cherry_sword`를 실행합니다. (오류가 나면 채팅에 빨간 글씨로 줄 번호가 나옵니다)
5. 플레이어는 새 `벚꽃검_리소스팩.zip`을 다시 받아 켜야 이펙트 그림이 보입니다. 옛 팩이면 이펙트가 보라·검정 체크무늬로 보입니다.

스킬을 추가하거나 바꾼 뒤에는 **스크립트, 데이터팩, 리소스팩을 모두 새 파일로** 바꿔 주세요. (`/reload`, `/sk reload cherry_sword`, 플레이어 팩 다시 받기)
이미 가지고 있는 벚꽃 검(이름 바꾸기 전 아이템)도 능력을 그대로 쓸 수 있습니다. 이름과 설명만 예전 그대로입니다.
새 이름과 새 설명으로 바꾸려면 `/매화도 <플레이어>`로 새로 받으세요.

이펙트가 혹시 사라지지 않고 남으면 `/function sakura:clear`로 모두 지울 수 있습니다.
데이터팩만 있으면 `/function sakura:storm`처럼 이펙트만 따로 시험해 볼 수도 있습니다. (`hit`, `proc`, `dash`, `dash_hit`, `storm`, `storm_pulse`, `flurry_start`, `flurry_1`~`flurry_5`, `wave`, `wave_end`)

## 쿨타임 표시

스킬 이름이나 "N초 뒤에 다시 쓸 수 있어요" 같은 글자는 핫바 위에 띄우지 않습니다.
대신 매화도를 손에 들면 **핫바 바로 오른쪽에 스킬 칸 세 개**가 뜹니다 (왼쪽부터 암향 섬보, 설중매 회오리, 매화난무).
플러그인은 필요 없고, 리소스팩의 글꼴(`sakura:hud`)로 그립니다.

![쿨타임 표시 미리보기](hud_preview.png)

(브라우저로 흉내 낸 그림입니다)

![스킬 칸 그림](hud_icons.png)

- 쓸 수 있으면 분홍 테두리의 밝은 칸, 쿨타임 중이면 남은 초가 크게 뜨고 남은 만큼 어둡게 덮입니다 (시계 방향으로 걷힘).
- 칸 오른쪽 아래 작은 글씨는 키입니다: `R` 우클릭, `⇧R` 웅크리고 우클릭, `F` 양손 바꾸기.
- 매화도를 내려놓으면 바로 사라집니다. 다른 사람 화면에는 안 보입니다.
- 사실은 액션바(핫바 위 글자 자리)에 아이콘 글자를 보내고, 글꼴 설정으로 핫바 높이·오른쪽으로 옮긴 것입니다.
  그래서 다른 플러그인이 액션바에 글자를 띄우면 잠깐 서로 덮어씁니다.
- **새 리소스팩이 꼭 필요합니다.** 옛 팩이면 핫바 위에 네모 글자가 보입니다. 리소스팩 없이 쓰는 사람이 많으면
  `cherry_sword.sk` 맨 위 `hud: true`를 `false`로, `cooldown_message: false`를 `true`로 바꾸세요 (예전처럼 글자로 남은 시간 표시).
- 위치·크기는 `../tools/sakura_hud.py` 맨 위 `SHIFT`(가로), `ASCENT`(세로), `HEIGHT`(크기)로 바꿀 수 있습니다.
  게임에서 칸이 핫바보다 위나 아래로 어긋나 보이면 알려 주세요 (직접 게임에서 맞춰 보지 못했습니다).

## 아이템 설명 (툴팁) 구조

![툴팁 미리보기](tooltip_preview.png)

(미리보기는 브라우저로 흉내 낸 그림이라 실제 게임 글꼴·아이콘 모양과 조금 다릅니다)

```
매화도                                   (분홍, 굵게)
✦ 전설의 유물                            (등급)
⚔ 한손 검                                (종류)

➹ 공격력    10                           (능력치)
⌛ 공격속도  1.8
➤ 이동속도  +15%

▌ 고유 능력
❀ 매화 베기
  때릴 때 피해 +4, 허공에 휘둘러도 베기 자국
❀ 낙매  25% 확률
  피해 +6 더, 상대 구속 II 2초
❀ 매향
  손에 들면 이동 속도 +15%

▌ 스킬
❀ 암향 섬보 [우클릭]  쿨타임 6초
  앞으로 돌진해 도착한 곳 3.5칸에 피해 12
❀ 설중매 회오리 [웅크리고 우클릭]  쿨타임 12초
  주변 6.5칸 적을 세 번 베고(피해 8씩) 밀어낸다
❀ 매화난무 [F키]  쿨타임 10초
  다섯 번 휘둘러 앞 6칸에 피해 4씩,
  마지막 X자 검기로 지나가는 적에게 피해 16

눈 속에서 가장 먼저 피어 꺾이지 않는 꽃    (기울임, 어두운 회색)
```

- 다른 아이템도 같은 틀(등급 → 종류 → 능력치 → 고유 능력 → 스킬 → 한 줄 소개)로 맞추면 됩니다.
- 착용 레벨, 귀속, 내구도 같은 줄은 그 기능이 실제로 있어야 의미가 있어서 지금은 넣지 않았습니다.
  레벨 제한이나 귀속(죽어도 안 떨어짐, 버리기 막기) 기능을 Skript로 만들면 그때 같은 자리에 줄을 더하면 됩니다.

## 아이템 받기

Skript를 넣었으면 이 명령어가 가장 쉽습니다. (오피만)

```
/매화도 <플레이어>
```

예전 명령어 `/벚꽃검`, `/sakurasword`도 같은 아이템을 줍니다.

Skript 없이 바닐라 명령어로 받으려면 (1.21.5 이상, 26.x 포함). 채팅 글자 수 제한(256자)보다 길어서 **명령 블록**에 넣어 실행해야 합니다:

```
/give @s minecraft:diamond_sword[minecraft:item_model="sakura:cherry_blossom_sword",minecraft:custom_name={text:"매화도",color:"light_purple",bold:true,italic:false},minecraft:lore=[{text:"",italic:false,extra:[{text:"✦ ",color:"gold"},{text:"전설의 유물",color:"gold",bold:true}]},{text:"⚔ 한손 검",color:"gray",italic:false},{text:"",italic:false},{text:"",italic:false,extra:[{text:"➹ 공격력    ",color:"gray"},{text:"10",color:"white"}]},{text:"",italic:false,extra:[{text:"⌛ 공격속도  ",color:"gray"},{text:"1.8",color:"white"}]},{text:"",italic:false,extra:[{text:"➤ 이동속도  ",color:"gray"},{text:"+15%",color:"white"}]},{text:"",italic:false},{text:"▌ 고유 능력",color:"light_purple",bold:true,italic:false},{text:"❀ 매화 베기",color:"light_purple",italic:false},{text:"  때릴 때 피해 +4, 허공에 휘둘러도 베기 자국",color:"gray",italic:false},{text:"",italic:false,extra:[{text:"❀ 낙매",color:"light_purple"},{text:"  25% 확률",color:"dark_gray"}]},{text:"  피해 +6 더, 상대 구속 II 2초",color:"gray",italic:false},{text:"❀ 매향",color:"light_purple",italic:false},{text:"  손에 들면 이동 속도 +15%",color:"gray",italic:false},{text:"",italic:false},{text:"▌ 스킬",color:"light_purple",bold:true,italic:false},{text:"",italic:false,extra:[{text:"❀ 암향 섬보 ",color:"light_purple"},{text:"[우클릭]",color:"gold"},{text:"  쿨타임 6초",color:"dark_gray"}]},{text:"  앞으로 돌진해 도착한 곳 3.5칸에 피해 12",color:"gray",italic:false},{text:"",italic:false,extra:[{text:"❀ 설중매 회오리 ",color:"light_purple"},{text:"[웅크리고 우클릭]",color:"gold"},{text:"  쿨타임 12초",color:"dark_gray"}]},{text:"  주변 6.5칸 적을 세 번 베고(피해 8씩) 밀어낸다",color:"gray",italic:false},{text:"",italic:false,extra:[{text:"❀ 매화난무 ",color:"light_purple"},{text:"[F키]",color:"gold"},{text:"  쿨타임 10초",color:"dark_gray"}]},{text:"  다섯 번 휘둘러 앞 6칸에 피해 4씩,",color:"gray",italic:false},{text:"  마지막 X자 검기로 지나가는 적에게 피해 16",color:"gray",italic:false},{text:"",italic:false},{text:"눈 속에서 가장 먼저 피어 꺾이지 않는 꽃",color:"dark_gray",italic:true}],minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:9.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"},{type:"minecraft:attack_speed",amount:-2.2,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_speed"},{type:"minecraft:movement_speed",amount:0.15,operation:"add_multiplied_base",slot:"mainhand",id:"sakura:spring_breeze"}],minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers"]}]
```

- 스크립트는 아이템 이름 "매화도"와 마지막 줄 설명 "눈 속에서 가장 먼저 피어 꺾이지 않는 꽃"으로 매화도를 알아봅니다. 둘 중 하나라도 바꾸면 능력이 안 나옵니다.
  (예전 아이템은 이름 "벚꽃 검" + 설명 "봄바람에 흩날리는 꽃잎처럼 가볍다"로 알아봅니다)
- 바닐라 능력치 줄("주로 사용하는 손에 있을 때: ...")은 `tooltip_display`로 숨기고, 설명에 직접 쓴 공격력·공격속도·이동속도 줄로 대신 보여 줍니다.
  그래서 `attribute_modifiers`의 숫자를 바꾸면 설명의 숫자도 같이 고쳐야 합니다.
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
