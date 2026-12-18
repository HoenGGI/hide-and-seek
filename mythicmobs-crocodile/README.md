# 악어 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `crocodile.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 12개 포함 |
| `MythicMobs/Mobs/Crocodile.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/CrocodileSkills.yml` | `plugins/MythicMobs/Skills/` | 물/땅 애니메이션 전환, 죽음의 회전, 매복 덮치기, 꼬리치기, 입 벌리고 쉬기 |
| `MythicMobs/RandomSpawns/CrocodileSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 자연 스폰 설정 |
| `MythicMobs/Skills/CrocLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (악어 비늘, 악어 골판). 모양은 `custom-items/mob-loot` 리소스팩 |
| `crocodile.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/crocodile.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Crocodile`로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 잡티 없이 2×2 비늘 체크무늬, 크림색 배의 가로 줄, 다물어도 보이는 이빨, 세로로 찢어진 노란 눈.
- 납작하고 긴 몸, 옆으로 벌어진 짧은 다리, 등과 꼬리 위의 돌기.
- 크기: 길이 약 4.4블록, 높이 약 0.6블록
- 히트박스: 몸통, 머리, 꼬리 앞쪽 세 개
- 뼈: `root`, `body`, `hi_head`, `jaw`, `leg_fl/fr/bl/br`, `tail1~3`, 히트박스 `b_body`, `b_head`, `b_tail`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 숨쉬기, 꼬리 천천히, 가끔 입을 살짝 벌림 | 땅에서 가만히 (자동) |
| `walk` | 반복 | 몸을 S자로 흔들며 기기 | 땅에서 움직일 때 (자동) |
| `float` | 반복 | 다리를 늘어뜨리고 둥둥 | 물속에서 가만히 (자동 전환) |
| `swim` | 반복 | 다리를 몸에 붙이고 꼬리로 헤엄 | 물속에서 움직일 때 (자동 전환) |
| `run` | 반복 | 빠르게 기기 | (스킬용 예비) |
| `attack` | 한 번 | 입을 쩍 벌렸다 0.35초에 콱 | 물기, 매복 덮치기 |
| `deathroll` | 한 번 | 물고 몸통을 두 바퀴 굴리기 | 죽음의 회전 |
| `tailwhip` | 한 번 | 몸을 틀어 0.4초에 꼬리로 후려치기 | 꼬리치기 |
| `bask` | 한 번 | 입을 크게 벌리고 볕 쬐기 | 평화로울 때 |
| `hurt` | 한 번 | 움찔하며 입을 벌림 | 맞을 때 |
| `appear` | 한 번 | 떠올라 꼬리를 한 번 치기 | 소환될 때 |
| `death` | 자세 유지 | 배를 뒤집고 다리를 버둥거리다 멈춤 | 자동 |

## 몹 동작

- 가까이(14칸) 온 플레이어를 노리는 적대 몹입니다. 체력 90, 물기 공격력 8
- **물/땅 전환**: 0.5초마다 물속인지 확인해서, 물속이면 `float`/`swim`, 땅이면 `idle`/`walk`를 기본 애니메이션으로 씁니다.
- **죽음의 회전**: 상대가 3칸 안에 있을 때 물고(피해 4) 몸을 굴리며 세 번 더 물어뜯습니다(각 피해 3). 물린 상대는 구속 V로 도망가기 어렵고, 악어 쪽으로 끌려옵니다.
- **매복 덮치기**: 물속에서 3~10칸 거리의 상대에게 튀어나가 물어 피해 7, 구속 II
- **꼬리치기**: 맞을 때 25% 확률로 반경 3.5칸에 피해 4와 넉백
- 바탕 몹은 드라운드입니다. 땅과 물속을 다 다니고, 낮에 타지 않게 해 두었습니다.

## 자연 스폰

- 늪, 맹그로브 늪 땅 위 (확률 15%)와 강, 늪 물속 (확률 8%). 주변 64칸에 3마리 미만일 때만 나옵니다.
- 확률(`Chance`), 바이옴(`Biomes`), 최대 마릿수(`mobsinradius`의 `a=`), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- 서버 버전에 따라 효과나 파티클 이름이 다를 수 있습니다.
  - 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로, `RESISTANCE`를 `DAMAGE_RESISTANCE`로 바꾸세요.
  - 파티클 `splash`, `block`이 안 되면 콘솔 오류를 보고 이름을 맞춰 주세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. BetterModel에서 `hi_`는 머리와 그 아래 뼈(턱, 코 등)가 함께 시선을 따라 돌게 합니다. `h_`로 두면 머리만 돌고 턱 같은 자식 뼈가 따라오지 않습니다.
- 등장 애니메이션 이름은 `appear`입니다. BetterModel은 `spawn`이라는 이름의 애니메이션을 모델이 생길 때마다 자동 재생하기 때문에, 청크를 불러올 때마다 다시 재생되지 않도록 이름을 바꿨습니다. 소환될 때만 스킬로 재생합니다.
- 모델만 따로 보고 싶으면 `/bettermodel spawn <모델이름>`을 쓰세요.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다. 히트박스는 회전하지 않는 상자라서 가로와 세로를 비슷하게 잡았습니다.
- 물/땅 전환은 `inblock`, `variableequals` 조건과 `defaultstate`(BetterModel) 기능을 씁니다. `/mm reload` 때 이 부분에서 오류가 나면 콘솔 메시지를 보내 주세요.
