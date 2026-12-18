# 독수리 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `eagle.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 9개 포함 |
| `MythicMobs/Mobs/Eagle.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/EagleSkills.yml` | `plugins/MythicMobs/Skills/` | 급강하, 낚아채기, 울음 |
| `MythicMobs/RandomSpawns/EagleSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/EagleLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (독수리 칼깃, 독수리 발톱). 모양은 `custom-items/mob-loot` 리소스팩 |
| `eagle.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/eagle.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Eagle`으로 소환합니다.

## 모델

- 바닐라 몹 스타일의 검독수리입니다. 짙은 갈색 몸과 날개, 금빛 뒷머리, 노란 부리와 발, 끝이 짙은 꼬리.
- 날개는 두 마디(안쪽 `wing_l/r`, 바깥쪽 `wing_l2/r2`)라서 접었다 펼쳤다 하며 끝이 휘어집니다.
- 크기: 날개 편 너비 약 3블록, 길이 약 1.7블록
- 히트박스: 몸통 하나 (날개는 히트박스 밖)
- 뼈: `root`, `body`, `hi_head`, `beak_lo`, `wing_l/l2`, `wing_r/r2`, `tail`, `legs`, 히트박스 `b_body`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 날개를 펴고 천천히 활공 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 크게 날갯짓 | 움직일 때 (자동). 팬텀은 늘 날고 있어서 주로 이것 |
| `run` | 반복 | 빠른 날갯짓 | - |
| `dive` | 한 번 | 날개를 접고 발톱을 내밀어 내리꽂기 | 급강하 |
| `attack` | 한 번 | 발톱 내밀고 부리로 쪼기 | 근접 공격, 낚아채기 |
| `screech` | 한 번 | 고개를 젖히고 부리를 벌려 울기 | 울음 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 날개를 크게 펼쳐 흔들기 | 소환될 때 |
| `death` | 자세 유지 | 날개가 축 처지며 추락 | 자동 |

## 몹 동작

- 팬텀을 바탕으로 해서 하늘을 빙빙 돌며 날아다닙니다. 해에 타지 않습니다.
- 때린 상대만 노리는 중립 몹입니다. 체력 40, 공격력 6
- **급강하**: 4~24칸 떨어진 상대에게 날개를 접고 내리꽂아 피해 7
- **낚아채기**: 바로 옆 상대를 움켜쥐어 피해 4, 공중으로 던져 올림 (떨어질 때 낙하 피해)
- **울음**: 맞을 때 30% 확률로 날카롭게 울어 6칸 안 플레이어에게 나약함 3초
- 떨어뜨리는 것: 깃털 2~5, 생닭(40%)

## 자연 스폰

- 바람 부는 언덕(windswept 3종), 바위 산꼭대기, 들쭉날쭉한 산꼭대기, 초원의 하늘이 보이는 땅 위 (확률 8%). 주변 128칸에 2마리 미만일 때만.
- 땅에서 생긴 뒤 바로 날아오릅니다.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `NAUSEA`를 `CONFUSION`으로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔 등)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
- 바탕 몹이 팬텀이라 높이 날다가 공격할 때만 내려옵니다. 너무 높이 날면 `Options`에 `MovementSpeed`를 낮추세요.
