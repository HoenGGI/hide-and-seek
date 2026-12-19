# 장갑 (무술용 주먹 장비)

![미리보기](preview.png)

장갑은 **주 손에 끼어도 맨손으로 봅니다.** 그래서 무술(`../fist/`) 기술이 그대로 나가고 수련치도 오릅니다.
한 번 만들면 **한 쌍(2개)**이 나와서, 하나는 주 손, 하나는 보조 손(왼손)에 끼면 양손에 다 보입니다.
왼손에 낄 때는 좌우를 뒤집은 모델을 써서 엄지가 몸 쪽에 옵니다 (아이템 정의의 `display_context`로 고름).

| 장갑 | 등급 | 능력 | 재료 |
|---|---|---|---|
| **검은 가죽 장갑** | 일반 | 없음 (평범한 장갑) | 가죽 3, 실 1, 검은색 염료 1 |
| **백열 권갑** | 영웅 | 공격력 +4, 무술 기술 피해 +25%, 무술 기술 쿨타임 -15%, 강타(3번째 주먹) 피해 +3 | 철 블록 2, 금 주괴 4, 매머드 엄니 2, 회색곰 발톱 2, 폭군의 심장 1 |

- **검은 가죽 장갑**: 손에 꼭 맞는 검은 가죽, 손등의 회색 박음질 세 줄, 손목의 어두운 띠와 작은 은색 버클.
- **백열 권갑**: 무술가용 주먹 무기. 흰 강철 너클 판(손가락 사이 홈 세 줄) 위로 금 띠 한 줄, 금 테두리 손등 판과 가운데 솟은 등줄, 금 띠 두 줄 두른 손목 보호대. 밑에는 검은 천 장갑.
  - 공격력 +4는 맨손 공격력(1)과 무술 수련 보너스(최대 +8)에 더해집니다.
  - 무술 기술 피해 +25%는 돌진 정권, 어퍼컷, 진각, 백열권에 붙습니다 (극복의 힘 3배와도 곱해짐).
  - 쿨타임 -15%는 경지(`realm/`)의 쿨타임 감소와 곱해집니다.
  - 무술 능력은 `fist.sk`가 손에 든 장갑의 **이름**으로 찾습니다. 모루 등으로 이름을 바꾸면 능력이 사라집니다.

## 만들기: `/장갑`

`skript/gloves.sk`를 `plugins/Skript/scripts/`에 넣고 `/sk reload gloves`. 무술 능력을 쓰려면 `fist.sk`도 새 것으로 바꿔야 합니다.

| 명령어 | 하는 일 |
|---|---|
| `/장갑` | 장갑 목록 |
| `/장갑 백열권갑` | 재료와 능력 보기. 아래 [만들기]를 눌러도 됩니다 |
| `/장갑 백열권갑 만들기` | 작업대 5칸 안에서 한 쌍 만들기 (재료가 인벤토리에서 빠짐) |
| `/장갑 백열권갑 줘 [플레이어]` | 오피: 재료 없이 한 쌍 주기 (`/무기 백열 권갑`도 됨) |

이름은 띄어쓰기 없이 써도 됩니다. 백열 권갑은 `/장갑 권갑`, 검은 가죽 장갑은 `/장갑 가죽장갑`으로도 찾습니다.
몹 재료(매머드 엄니, 회색곰 발톱, 폭군의 심장)는 몹 전리품 아이템을 그대로 씁니다.

## 아이템 받기 (바닐라 명령어)

바탕 아이템은 `debug_stick`입니다 (조합법에 안 쓰이고 서바이벌에서 써도 아무 일이 없음).

```
/give @s minecraft:debug_stick[minecraft:item_model="gloves:leather_glove",minecraft:custom_name={text:"검은 가죽 장갑",color:"white",italic:false},minecraft:lore=[{text:"일반 등급 · 장갑",color:"white",italic:false},{text:"",color:"gray",italic:false},{text:"주 손에 끼어도 맨손과 같다 (무술 기술도 그대로)",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"손에 꼭 맞는 검은 가죽 장갑. 양손에 하나씩 낀다",color:"gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=1,minecraft:custom_data={glove:{id:"leather_glove"}}] 2
/give @s minecraft:debug_stick[minecraft:item_model="gloves:white_gauntlet",minecraft:custom_name={text:"백열 권갑",color:"light_purple",italic:false},minecraft:lore=[{text:"영웅 등급 · 장갑",color:"light_purple",italic:false},{text:"",color:"gray",italic:false},{text:"주 손에 끼어도 맨손과 같다 (무술 기술도 그대로)",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"능력치",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"공격력 +4",color:"white",italic:false}]},{text:"",color:"gray",italic:false},{text:"고유 능력",color:"gold",italic:false,bold:true},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무술 기술 피해 +25%",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"무술 기술 쿨타임 -15%",color:"aqua",italic:false}]},{text:"",italic:false,extra:[{text:"  · ",color:"dark_gray",italic:false},{text:"강타(3번째 주먹) 피해 +3",color:"aqua",italic:false}]},{text:"",color:"gray",italic:false},{text:"흰 강철 판에 금 띠를 두른 무술가의 권갑. 하얀 기를 실어 친다",color:"gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=1,minecraft:attribute_modifiers=[{type:"minecraft:attack_damage",amount:4.0,operation:"add_value",slot:"mainhand",id:"minecraft:base_attack_damage"}],minecraft:tooltip_display={hidden_components:["minecraft:attribute_modifiers"]},minecraft:custom_data={glove:{id:"white_gauntlet"}}] 2
```

## 파일

| 파일 | 설명 |
|---|---|
| `장갑_리소스팩.zip` | 리소스팩 (`assets/gloves/...`). 통합 리소스팩에도 들어 있습니다 |
| `skript/gloves.sk` | `/장갑`, 무술 능력 값 |
| `models/*.json`, `.png` | Blockbench로 열어 볼 수 있는 모델과 텍스처 |
| `preview.png` | 미리보기 (인벤토리, 3인칭, 1인칭, 가까이) |

모두 `../tools/gloves.py`가 만듭니다. 색, 능력, 재료를 바꾸려면 그 파일의 `GLOVES`와 팔레트를 고치고 다시 실행하세요.

> 게임 안에서 직접 테스트하지 않았습니다. 미리보기는 모델 파일을 바닐라 방식대로 렌더링한 것입니다.
