# 사슴 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `deer.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 10개 포함 |
| `MythicMobs/Mobs/Deer.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/DeerSkills.yml` | `plugins/MythicMobs/Skills/` | 무리, 뛰어 달아나기, 뿔 받기, 경계, 풀 뜯기 |
| `MythicMobs/RandomSpawns/DeerSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/DeerLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (사슴 가죽, 사슴 뿔). 모양은 `custom-items/mob-loot` 리소스팩 |
| `deer.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/deer.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Deer`으로 소환합니다.

## 모델

- 바닐라 몹 스타일의 꽃사슴입니다. 적갈색 몸에 흰 점, 흰 엉덩이와 짧은 꼬리, 가지 친 뿔, 가는 다리.
- 크기: 길이 약 1.9블록, 높이 약 2.2블록(뿔 포함)
- 히트박스: 몸통, 머리 두 개
- 뼈: `root`, `body`, `neck`, `hi_head`, `antler_l/r`, `tail`, `leg_fl/fr/bl/br`, 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 귀 쫑긋, 꼬리 까딱, 두리번 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 사뿐사뿐 걷기 | 움직일 때 (자동) |
| `run` | 반복 | 껑충껑충 달리기 | - |
| `graze` | 한 번 | 고개를 숙여 풀 뜯기 | 평화로울 때 |
| `alert` | 한 번 | 고개를 번쩍 들고 귀를 세움 | 경계 |
| `leap` | 한 번 | 다리를 모으고 크게 뛰기 | 뛰어 달아나기 |
| `attack` | 한 번 | 고개를 숙여 뿔로 받기 (0.45초) | 뿔 받기 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 고개를 들고 몸 털기 | 소환될 때 |
| `death` | 자세 유지 | 옆으로 쓰러짐 | 자동 |

## 몹 동작

- 소 AI를 그대로 쓰는 순한 몹입니다. 체력 22. 맞으면 소처럼 놀라 도망갑니다.
- **무리**: 소환되면 따라다니는 사슴 2마리(`DeerFollower`)를 한 번만 데려와 3마리 무리로 다닙니다. 따라온 몹은 아무도 데려오지 않아서 무리가 끝없이 불어나지 않습니다.
- **경계**: 플레이어가 10칸 안에 오면 고개를 들고 멈췄다가 걸음이 빨라집니다.
- **뛰어 달아나기**: 맞을 때 60% 확률로 크게 뛰어오르고 4초 동안 신속 II
- **뿔 받기**: 맞을 때 20% 확률로 3칸 안 플레이어를 뿔로 밀어냄 (피해 3)
- **풀 뜯기**: 주변 8칸에 플레이어가 없으면 가끔 풀을 뜯습니다.
- 밀을 줘도 새끼를 낳지 않고, 양동이로 우유도 안 나옵니다.
- 떨어뜨리는 것: 가죽 1~2, 소고기 1~3

## 자연 스폰

- 벚꽃 숲, 자작나무 숲(2종), 꽃 숲, 숲, 초원의 하늘이 보이는 땅 위 (확률 18%). 주변 64칸에 4마리 미만일 때만.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`, 따라온 몹 포함), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `NAUSEA`를 `CONFUSION`으로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔 등)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
