# 코끼리 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `elephant.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 10개 포함 |
| `MythicMobs/Mobs/Elephant.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/ElephantSkills.yml` | `plugins/MythicMobs/Skills/` | 내려찍기, 돌진, 물 뿜기, 울부짖기, 풀 뜯기 |
| `MythicMobs/RandomSpawns/ElephantSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/ElephantLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (코끼리 가죽, 코끼리 상아). 모양은 `custom-items/mob-loot` 리소스팩 |
| `elephant.png` | (서버에 넣지 않음) | 텍스처만 따로 뽑은 파일 |
| `animations.gif`, `preview.png` | (서버에 넣지 않음) | 미리보기 |

모델은 `../mythicmobs-tools/elephant.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행합니다. 리소스팩이 `plugins/BetterModel/build`(설정에 따라 `build.zip`)로 만들어집니다.
4. 이 리소스팩을 플레이어에게 적용합니다.
5. `/mm reload`를 실행한 뒤 `/mm mobs spawn Elephant`로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 큐브 크기가 모두 정수이고, 모델 1픽셀이 텍스처 1픽셀이며, 박스 UV를 씁니다. 윗면은 밝게, 아랫면은 어둡게 칠했습니다.
- 눈, 발톱, 주름, 귀 안쪽은 텍스처에 직접 그렸습니다.
- 크기: 높이 약 2.6블록, 길이 약 3.8블록 (모델은 기본 크기로 만들고 몹 설정에서 1.25배로 키움)
- 히트박스: 몸통(다리 포함), 머리(코 포함) 두 개. 각각 그 부위의 움직임을 따라갑니다.
- 뼈: `root`, `body`, `hi_head`(바라보는 방향을 따라 돎), `ear_l/r`, `tusk_l/r`, `trunk1~3`, `tail`, `leg_fl/fr/bl/br`, 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 숨쉬기, 귀 펄럭, 코와 꼬리 흔들기 | 자동 |
| `walk` | 반복 | 대각선 다리 걸음 | 자동 |
| `run` | 반복 | 귀를 뒤로 붙이고 코를 치켜든 채 달리기 | 돌진 |
| `attack` | 한 번 | 앞발 들고 0.75초에 내려찍기 | 근접 공격, 내려찍기 |
| `trumpet` | 한 번 | 뒷발로 일어서서 코를 하늘로 들고 울부짖기 | 맞을 때 가끔 |
| `spray` | 한 번 | 코를 땅에 댔다가 0.8초에 앞으로 물 뿜기 | 물 뿜기 |
| `graze` | 한 번 | 코로 풀을 집어 입으로 가져가기 | 평화로울 때 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 몸을 부르르 털기 | 소환될 때 |
| `death` | 자세 유지 | 휘청이다 옆으로 쓰러짐 | 자동 |

## 몹 동작

- 평소에는 돌아다니며 가끔 풀을 뜯는 중립 몹입니다. 맞으면 반격합니다.
- 체력 150, 근접 공격력 10
- **내려찍기**: 상대가 5칸 안에 있을 때 반경 5칸에 피해 8을 주고 띄웁니다.
- **돌진**: 상대가 6~16칸 거리에 있을 때 달려들어 피해 6을 줍니다.
- **물 뿜기**: 상대가 3~10칸 거리에 있을 때 물줄기 세 번을 쏩니다. 한 번에 피해 3을 주고 밀치며 구속을 겁니다.
- **울부짖기**: 맞을 때 12% 확률로 일어서서 울부짖습니다. 근처 플레이어를 밀치고 저항 II를 5초 동안 얻습니다.

## 자연 스폰

- 사바나 바이옴 땅 위, 가끔 (확률 15%, 주변 96칸에 3마리 미만일 때)
- 자연 스폰을 원하지 않으면 `RandomSpawns` 파일을 넣지 않으면 됩니다.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요.
- 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다.
  - 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `RESISTANCE`를 `DAMAGE_RESISTANCE`로 바꾸세요.
  - 파티클 `splash`, `block`이 안 되면 콘솔 오류를 보고 이름을 맞춰 주세요.
- 인게임에서 뒤로 걷는다면 Blockbench에서 `root`를 Y축으로 180도 돌리세요. 히트박스도 따라 돕니다.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. BetterModel에서 `hi_`는 머리와 그 아래 뼈(턱, 코 등)가 함께 시선을 따라 돌게 합니다. `h_`로 두면 머리만 돌고 턱 같은 자식 뼈가 따라오지 않습니다.
- 등장 애니메이션 이름은 `appear`입니다. BetterModel은 `spawn`이라는 이름의 애니메이션을 모델이 생길 때마다 자동 재생하기 때문에, 청크를 불러올 때마다 다시 재생되지 않도록 이름을 바꿨습니다. 소환될 때만 스킬로 재생합니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
