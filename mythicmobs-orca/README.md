# 범고래 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `orca.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 11개 포함 |
| `MythicMobs/Mobs/Orca.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/OrcaSkills.yml` | `plugins/MythicMobs/Skills/` | 무리, 동료 부르기, 들이받기, 꼬리치기, 뛰어오르기, 머리 내밀기 |
| `MythicMobs/RandomSpawns/OrcaSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/OrcaLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (범고래 가죽, 범고래 등지느러미). 모양은 `custom-items/mob-loot` 리소스팩 |
| `orca.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/orca.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Orca`으로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 검은 몸, 흰 턱과 배, 옆구리 흰 무늬, 눈 위 흰 반점, 등지느러미 뒤 회색 안장 무늬, 높이 솟은 등지느러미.
- 꼬리는 두 마디 + 꼬리지느러미라서 위아래로 물결치며 헤엄칩니다.
- 크기: 길이 약 4.3블록, 높이 약 2.2블록(등지느러미 포함)
- 히트박스: 몸통, 머리, 꼬리 앞쪽 세 개
- 뼈: `root`, `body`, `hi_head`, `jaw`, `fin_dorsal`, `fin_l/r`, `tail1`, `tail2`, `flukes`, 히트박스 `b_body`, `b_head`, `b_tail`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 천천히 떠 있기 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 꼬리를 위아래로 헤엄 | 움직일 때 (자동) |
| `run` | 반복 | 빠르게 헤엄 | - |
| `attack` | 한 번 | 입을 크게 벌려 물기 | 근접 공격 |
| `ram` | 한 번 | 고개를 숙이고 머리로 들이받기 (0.5초) | 들이받기 |
| `tailslap` | 한 번 | 몸을 틀어 꼬리로 후려치기 (0.6초) | 꼬리치기 |
| `breach` | 한 번 | 몸을 휘며 솟구쳤다 떨어지기 | 평화로울 때 |
| `spyhop` | 한 번 | 몸을 세워 머리를 내밀고 둘러보기 | 평화로울 때 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 아래에서 떠오르기 | 소환될 때 |
| `death` | 자세 유지 | 배를 위로 뒤집힘 | 자동 |

## 몹 동작

- 돌고래 AI를 그대로 써서 물속을 헤엄치고, 숨쉬러 떠오르고, 물 위로 점프합니다. 물 밖에서는 오래 못 버팁니다.
- 때린 상대만 노리는 중립 몹입니다. 체력 160, 공격력 12, 방어 6
- **무리**: 소환되면 따라다니는 범고래 2마리(`OrcaFollower`)를 한 번만 데려와 3마리 무리로 다닙니다. 따라온 몹은 아무도 데려오지 않아서 무리가 끝없이 불어나지 않습니다.
- **동료 부르기**: 맞을 때 25% 확률로 길게 울어, 주변 32칸의 범고래들이 5초 동안 빨라짐 (새 범고래는 부르지 않음, 쿨타임 30초)
- **들이받기**: 3~10칸 떨어진 상대를 들이받아 피해 10, 멀리 날려 보냄
- **꼬리치기**: 5칸 안의 상대를 꼬리로 후려쳐 피해 8, 띄워 보냄
- **뛰어오르기, 머리 내밀기**: 주변 20칸에 상대가 없으면 가끔 합니다.
- 떨어뜨리는 것: 대구 2~4, 연어 1~3, 프리즈머린 수정(30%)

## 자연 스폰

- 차가운 바다, 깊고 차가운 바다, 얼어붙은 바다, 깊고 얼어붙은 바다의 물속 (확률 0.6%). 주변 96칸에 3마리 미만일 때만.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`, 따라온 몹 포함), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `NAUSEA`를 `CONFUSION`으로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔 등)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
