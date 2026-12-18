# 상어 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `shark.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 9개 포함 |
| `MythicMobs/Mobs/Shark.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/SharkSkills.yml` | `plugins/MythicMobs/Skills/` | 물고 흔들기, 뛰어올라 덮치기 |
| `MythicMobs/RandomSpawns/SharkSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/SharkLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (상어 가죽, 상어 이빨). 모양은 `custom-items/mob-loot` 리소스팩 |
| `shark.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/shark.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build`(설정에 따라 `build.zip`)에 만들어진 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 **물속에서** `/mm mobs spawn Shark`로 소환합니다.

## 모델

- 바닐라 몹 스타일의 백상아리입니다. 잡티 없는 단색에 정해진 자리의 음영만 넣었습니다(윗줄은 밝게, 배 경계 위 한 줄은 어둡게). 등은 회청색, 배는 흰색이고 경계는 곧은 직선입니다. 아가미 세 줄, 하이라이트가 있는 2×2 눈, 입 앞쪽에만 있는 톱니 이빨은 텍스처에 그렸습니다.
- 지느러미는 바닐라처럼 계단식 큐브로 쌓았습니다.
- 크기: 길이 약 4.3블록, 높이 약 1.5블록(등지느러미 포함)
- 히트박스: 몸통, 머리, 꼬리 앞쪽 세 개. 각각 그 부위의 움직임을 따라갑니다.
- 뼈: `root`, `body`, `hi_head`, `jaw`, `fin_dorsal`, `fin_l/r`, `tail1`, `tail2`, `tail_fin`, 히트박스 `b_body`, `b_head`, `b_tail`
- 물고기처럼 꼬리를 **좌우**로 흔들며 헤엄칩니다.

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 제자리에서 천천히 꼬리 흔들기 | 자동 |
| `walk` | 반복 | 헤엄 | 자동 |
| `run` | 반복 | 지느러미를 붙이고 빠르게 질주 | (스킬용 예비) |
| `attack` | 한 번 | 주둥이를 들며 입을 벌렸다 0.4초에 덥석 | 물기 |
| `thrash` | 한 번 | 물고 몸을 비틀며 마구 흔들기 | 물고 흔들기 |
| `breach` | 한 번 | 입을 벌리고 솟구쳤다 입수 | 뛰어올라 덮치기 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 깊은 곳에서 떠오르기 | 소환될 때 |
| `death` | 자세 유지 | 배를 뒤집고 둥실 | 자동 |

## 몹 동작

- 물속에서 플레이어를 먼저 노리는 적대 몹입니다. 체력 80, 물기 공격력 9
- **물고 흔들기**: 상대가 3칸 안에 있을 때 세 번 물어뜯어 각각 피해 4를 주고, 출혈(시듦)을 3초 동안 겁니다.
- **뛰어올라 덮치기**: 상대가 4~14칸 거리에 있을 때 솟구쳐 달려들어 피해 7을 줍니다. 보트 위 플레이어도 노립니다.
- 바탕 몹은 돌고래입니다. 그래서 숨을 쉬러 가끔 수면으로 올라오고(등지느러미가 물 위로 보임), 물 밖에서는 말라서 죽습니다.

## 자연 스폰

- 바다, 깊은 바다, 따뜻한 바다의 물속 (확률 10%, 주변 64칸에 2마리 미만일 때)
- 자연 스폰을 원하지 않으면 `RandomSpawns` 파일을 넣지 않으면 됩니다.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요.
- 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 바탕 몹을 바꾸고 싶다면 `GUARDIAN`도 쓸 수 있습니다. 숨 쉴 필요가 없고 공격적입니다. 다만 레이저 공격을 없애려면 `AIGoalSelectors`를 직접 정리해야 합니다.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. BetterModel에서 `hi_`는 머리와 그 아래 뼈(턱, 코 등)가 함께 시선을 따라 돌게 합니다. `h_`로 두면 머리만 돌고 턱 같은 자식 뼈가 따라오지 않습니다.
- 등장 애니메이션 이름은 `appear`입니다. BetterModel은 `spawn`이라는 이름의 애니메이션을 모델이 생길 때마다 자동 재생하기 때문에, 청크를 불러올 때마다 다시 재생되지 않도록 이름을 바꿨습니다. 소환될 때만 스킬로 재생합니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
