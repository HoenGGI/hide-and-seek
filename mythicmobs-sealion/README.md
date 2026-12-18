# 바다사자 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `sealion.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 12개 포함 |
| `MythicMobs/Mobs/SeaLion.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/SeaLionSkills.yml` | `plugins/MythicMobs/Skills/` | 무리, 물/땅 전환, 생선 받아먹기, 박수, 짖기, 일광욕 |
| `MythicMobs/RandomSpawns/SeaLionSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/SeaLionLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (바다사자 가죽, 바다사자 수염). 모양은 `custom-items/mob-loot` 리소스팩 |
| `sealion.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/sealion.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn SeaLion`으로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 매끈한 갈색 몸, 밝은 배, 곧게 세운 가슴과 목, 짧은 주둥이, 큰 앞지느러미.
- 땅에서는 앞지느러미로 몸을 세우고, 물속에서는 몸을 길게 펴서 헤엄칩니다.
- 크기: 길이 약 2.4블록, 높이 약 1.5블록(앉은 자세)
- 히트박스: 몸통, 머리 두 개
- 뼈: `root`, `body`, `chest`, `neck`, `hi_head`, `jaw`, `flip_l/r`(앞지느러미), `hflip_l/r`(뒷지느러미), 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 고개를 들고 두리번 | 땅 위에서 가만히 (자동) |
| `walk` | 반복 | 뒤뚱뒤뚱 걷기 | 땅 위에서 움직일 때 (자동) |
| `run` | 반복 | 빠르게 뒤뚱 | - |
| `float` | 반복 | 몸을 펴고 물에 둥둥 | 물속에서 가만히 |
| `swim` | 반복 | 앞지느러미로 헤엄 | 물속에서 움직일 때 |
| `attack` | 한 번 | 고개를 내밀어 물기 | 근접 공격 |
| `bark` | 한 번 | 고개를 쳐들고 짖기 | 평화로울 때 |
| `clap` | 한 번 | 몸을 세우고 앞지느러미로 박수 | 생선을 줄 때, 평화로울 때 |
| `bask` | 한 번 | 옆으로 누워 일광욕 | 평화로울 때 |
| `hurt` | 한 번 | 움찔 | 맞을 때 |
| `appear` | 한 번 | 몸을 부르르 털기 | 소환될 때 |
| `death` | 자세 유지 | 옆으로 쓰러짐 | 자동 |

## 몹 동작

- 때린 상대만 무는 순한 몹입니다. 체력 40, 공격력 5
- 드라운드 AI라서 낮에는 주로 물에 있고, 밤에는 해변으로 올라옵니다. 해에 타지 않고 무기를 들고 나오지 않습니다.
- **무리**: 소환되면 따라다니는 바다사자 2마리(`SeaLionFollower`)를 한 번만 데려와 3마리 무리로 다닙니다. 따라온 몹은 아무도 데려오지 않아서 무리가 끝없이 불어나지 않습니다.
- 물속에서는 `float`/`swim`, 땅에서는 `idle`/`walk` 애니메이션으로 저절로 바뀝니다.
- **생선 받아먹기**: 대구를 들고 우클릭하면 박수를 치고 하트를 띄웁니다. (대구는 없어지지 않습니다)
- **짖기, 박수, 일광욕**: 평화로울 때 가끔 합니다.
- 떨어뜨리는 것: 대구 1~2, 가죽(60%)

## 자연 스폰

- 모래 해변, 돌 해안, 눈 덮인 해변의 하늘이 보이는 땅 위 (확률 15%). 주변 64칸에 4마리 미만일 때만.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`, 따라온 몹 포함), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다. 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `NAUSEA`를 `CONFUSION`으로 바꾸세요. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 머리에 붙은 부분(턱, 뿔 등)도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
