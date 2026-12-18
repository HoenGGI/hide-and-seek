# 공허 해파리 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `voidjelly.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 8개 포함 |
| `MythicMobs/Mobs/VoidJelly.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/VoidJellySkills.yml` | `plugins/MythicMobs/Skills/` | 공허 구슬, 밀쳐내기 |
| `MythicMobs/RandomSpawns/VoidJellySpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 (엔드) |
| `MythicMobs/Skills/VoidJellyLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (공허 해파리 갓, 해파리 결정). 모양은 `custom-items/mob-loot` 리소스팩 |
| `voidjelly.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/voidjelly.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn VoidJelly`로 소환합니다.

## 모델

- 엔드 섬 사이 허공을 떠다니는 커다란 해파리입니다. 바닐라 몹 스타일로 만들었고, 무늬는 점 대신 줄과 판 모양만 씁니다.
- 갓: 네 층으로 쌓은 둥근 지붕. 위에서 보면 가운데에서 바깥으로 뻗는 여덟 줄의 결과 테두리 고리, 옆면에는 세로 결. 꼭대기에 작은 결정 셋
- 갓 아래: 짙은 보라색 속살과 사방으로 늘어진 갓 자락 네 장 (끝이 물결 모양으로 파임). 자락이 오므렸다 벌어지며 헤엄
- 입 팔 네 개 (세 마디, 주름 결), 가는 촉수 여덟 개 (세 마디)
- 눈은 없습니다.
- 크기: 갓 폭 약 1.3블록, 촉수까지 길이 약 3블록
- 히트박스: 갓, 촉수 위쪽
- 뼈: `root`, `bell`, `skirt_n/s/w/e`, `arm0_0`~`arm3_2`, `ten0_0`~`ten7_2`, 히트박스 `b_bell`, `b_tent`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 천천히 오므렸다 벌리며 둥실, 촉수가 하늘거림 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 힘차게 오므렸다 펴며 헤엄, 촉수가 뒤로 끌림 | 움직일 때 (자동) |
| `attack` | 한 번 | 촉수를 앞으로 내뻗어 쏘기 | 근접 공격 |
| `zap` | 한 번 | 촉수를 펼쳐 힘을 모았다가 구슬 쏘기 (0.6초에 쏨) | 공허 구슬 |
| `pulse` | 한 번 | 확 오므렸다가 한꺼번에 펼치기 (0.4초) | 밀쳐내기 |
| `hurt` | 한 번 | 움찔 오므림 | 맞을 때 |
| `appear` | 한 번 | 위에서 내려오며 촉수를 늘어뜨림 | 소환될 때 |
| `death` | 자세 유지 | 기울며 가라앉고 촉수가 늘어짐 | 자동 |

## 몹 동작

- 팬텀 AI를 써서 공중에서 빙빙 돌다가 내려와 쏩니다. 낮에도 타지 않습니다.
- 플레이어를 보면 먼저 덤비는 적대 몹입니다. 체력 40, 공격력 5, 방어 2
- **촉수 쏘기** (근접 공격): 맞으면 독 3초
- **공허 구슬**: 24칸 안의 상대에게 천천히 따라오는 보라색 구슬을 쏩니다. 달려서 피할 수 있고, 맞으면 피해 4에 2초 동안 붕 뜸
- **밀쳐내기**: 맞을 때 30% 확률. 주변 5칸의 상대를 밀어내고 피해 3, 어둠 2초
- 떨어뜨리는 것: 슬라임 볼 1~3(70%), 엔더 진주(30%)

## 자연 스폰

- 엔드(`world_the_end`)의 바깥 섬들(엔드 고지대, 엔드 중지대, 작은 엔드 섬, 엔드 황무지) 땅 위에서 생겨 떠오릅니다 (확률 10%). 드래곤 싸움에 끼어들지 않게 가운데 섬에는 나오지 않습니다.
- 주변 64칸에 4마리 미만일 때만 나옵니다. 쿨타임 60초.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 엔드 월드 이름이 `world_the_end`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 공허 구슬은 MythicMobs의 `missile`(따라오는 투사체)을 씁니다. 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 갓 자락 끝의 물결 모양 파임은 투명 픽셀입니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
