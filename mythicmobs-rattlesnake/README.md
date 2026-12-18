# 방울뱀 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `rattlesnake.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 8개 포함 |
| `MythicMobs/Mobs/Rattlesnake.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/RattlesnakeSkills.yml` | `plugins/MythicMobs/Skills/` | 방울 경고, 튀어나와 물기 |
| `MythicMobs/RandomSpawns/RattlesnakeSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/SnakeLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (방울뱀 허물, 방울뱀 독니). 모양은 `custom-items/mob-loot` 리소스팩 |
| `rattlesnake.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/rattlesnake.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Rattlesnake`으로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 모래색 몸에 등을 따라 이어진 짙은 마름모 무늬(다이아몬드백), 꼬리 끝 흑백 줄무늬와 방울, 세모난 머리, 눈 뒤 짙은 줄.
- 입을 벌리면 하얀 독니가 보이고, 가끔 갈라진 혀를 날름거립니다.
- 몸은 마디 8개입니다. 가운데 마디를 기준으로 앞뒤로 이어져서, 고개를 들거나 꼬리를 말아도 반대쪽은 땅에 붙어 있습니다.
- 크기: 길이 약 2.7블록, 높이 약 0.2블록 (똬리를 틀면 고개가 약 0.5블록 들림)
- 히트박스: 머리, 몸 가운데, 꼬리 세 개
- 뼈: `root`, `seg1~8`, `rattle`, `hi_head`, `jaw`, `tongue`, 히트박스 `b_head`, `b_body`, `b_tail`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 느슨한 S자로 쉬며 가끔 혀 날름 | 가만히 있을 때 (자동) |
| `walk` | 반복 | S자 물결로 스르륵 기어가기 | 움직일 때 (자동) |
| `run` | 반복 | 빠르게 기어가기 | (스킬용 예비) |
| `rattle` | 한 번 | 똬리를 틀고 고개를 든 채 방울을 떨기 | 방울 경고 |
| `attack` | 한 번 | 몸을 당겼다 0.25초에 앞으로 확 물기 | 근접 공격, 튀어나와 물기 |
| `hurt` | 한 번 | 몸을 움찔 비틀기 | 맞을 때 |
| `appear` | 한 번 | 모래 속에서 고개를 내밀고 나오기 | 소환될 때 |
| `death` | 자세 유지 | 몸을 비틀다 배를 뒤집고 축 늘어짐 | 자동 |

## 몹 동작

- 8칸 안에 들어온 플레이어를 노리는 적대 몹입니다. 체력 16, 물기 공격력 3 + 독 II 5초
- **방울 경고**: 상대가 3~7칸 안에 들어오면 제자리에서 똬리를 틀고 "차르르르" 방울 소리를 내며 경고합니다. 이때 물러나면 안전합니다.
- **튀어나와 물기**: 1.5~4칸 앞의 상대에게 몸을 튕겨 물어 피해 4와 독 II 5초
- 바탕 몹은 좀벌레입니다. 좀벌레가 돌 속에 숨거나 동료를 깨우는 행동은 지웠습니다. 멀어지면 바닐라 몹처럼 사라집니다(`Despawn: true`).
- 떨어뜨리는 것: 가죽(50%, 뱀 가죽), 거미 눈(30%, 독주머니)

## 자연 스폰

- 사막, 악지, 침식된 악지, 나무가 우거진 악지 땅 위 (확률 18%). 주변 48칸에 3마리 미만일 때만.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `RESISTANCE`를 `DAMAGE_RESISTANCE`로, `STRENGTH`를 `INCREASE_DAMAGE`로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔 등)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.

- 방울 소리는 바닐라 소리(`block.note_block.snare`)를 빠르게 이어 붙여 흉내 낸 것입니다. 마음에 안 들면 스킬 파일 `Snake_RattleSound`의 소리를 바꾸세요.
