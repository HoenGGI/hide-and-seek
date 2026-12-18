# 트로오돈 커스텀 몹 (MythicMobs + BetterModel)

![애니메이션](animations.gif)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `troodon.bbmodel` | `plugins/BetterModel/models/` | Blockbench 모델. 텍스처와 애니메이션 10개 포함 |
| `MythicMobs/Mobs/Troodon.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/TroodonSkills.yml` | `plugins/MythicMobs/Skills/` | 무리, 무리 부르기, 덮치기, 어둠/빛 효과, 귀 기울이기 |
| `MythicMobs/RandomSpawns/TroodonSpawns.yml` | `plugins/MythicMobs/RandomSpawns/` | 동굴 자연 스폰 설정 |
| `MythicMobs/Skills/TroodonLoot.yml` | `plugins/MythicMobs/Skills/` | 갑옷 재료 전리품 (트로오돈 깃털, 트로오돈 낫발톱). 모양은 `custom-items/mob-loot` 리소스팩 |
| `troodon.png`, `animations.gif`, `preview.png` | (서버에 넣지 않음) | 텍스처, 미리보기 |

모델은 `../mythicmobs-tools/troodon.py`로 만듭니다.

## 설치

1. 서버에 MythicMobs와 BetterModel을 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/bettermodel reload`를 실행한 뒤, `plugins/BetterModel/build.zip` 리소스팩을 플레이어에게 적용합니다.
4. `/mm reload`를 실행한 뒤 `/mm mobs spawn Troodon`으로 소환합니다.

## 모델

- 바닐라 몹 스타일입니다. 갈색 깃털 몸에 등 줄무늬, 밝은 배, 큰 노란 눈(빛나지 않음), 머리 볏 깃털, 꼬리 끝 깃털 부채.
- 몸을 앞으로 숙인 두 발 공룡. 깃털 달린 작은 팔, 발에는 들어 올린 낫 발톱.
- 크기: 길이 약 3블록(꼬리 포함), 높이 약 1.2블록 (사람보다 작음)
- 히트박스: 몸통(다리 포함), 머리 두 개
- 뼈: `root`, `body`, `neck`, `hi_head`, `jaw`, 팔, `thigh/shin/foot_l·r`, `tail1~3`, 히트박스 `b_body`, `b_head`

## 애니메이션

| 이름 | 방식 | 내용 | 언제 |
|---|---|---|---|
| `idle` | 반복 | 새처럼 고개를 까딱까딱, 꼬리 흔들기 | 가만히 있을 때 (자동) |
| `walk` | 반복 | 종종걸음, 고개를 앞뒤로 까딱 | 움직일 때 (자동) |
| `run` | 반복 | 몸을 숙이고 목과 꼬리를 쭉 편 채 질주 | (스킬용 예비) |
| `attack` | 한 번 | 목을 뻗어 0.3초에 콱 물기 | 물기 |
| `pounce` | 한 번 | 웅크렸다 뛰어올라 0.6초에 낫 발톱으로 덮치기 | 덮치기 |
| `call` | 한 번 | 고개를 쳐들고 날카롭게 울기 | 무리 부르기 |
| `listen` | 한 번 | 고개를 이리저리 갸웃거리기 | 노리는 상대가 없을 때 |
| `hurt` | 한 번 | 움찔하며 깃털을 세움 | 맞을 때 |
| `appear` | 한 번 | 웅크렸다 일어서서 몸 털기 | 소환될 때 |
| `death` | 자세 유지 | 비틀거리다 옆으로 쓰러짐 | 자동 |

## 몹 동작

- 24칸 안의 플레이어를 노리는 적대 몹입니다. 체력 30, 물기 공격력 5. 좀비보다 훨씬 빠릅니다.
- **무리**: 소환되면 따라다니는 트로오돈 2마리(`TroodonFollower`)를 한 번만 데려와 3마리 무리로 다닙니다. 따라온 몹은 아무도 데려오지 않아서 무리가 끝없이 불어나지 않습니다.
- **덮치기**: 4~9칸 떨어진 상대에게 뛰어올라 덮쳐 피해 6, 구속 I
- **무리 부르기**: 맞을 때 30% 확률로 울어서, 주변 16칸의 동료들이 4초 동안 빨라집니다 (새 트로오돈은 부르지 않음, 쿨타임 20초).
- **어둠/빛**: 어두운 곳(밝기 0~4)에서는 신속 I, 밝은 곳(밝기 12 이상)에서는 구속 I. 횃불을 많이 두면 상대하기 쉬워집니다.
- **귀 기울이기**: 노리는 상대가 없으면 가끔 고개를 갸웃거리며 소리를 듣습니다.
- 바탕 몹은 좀비입니다. 낮에 타지 않고, 드라운드로 변하지 않고, 지원군을 부르지 않게 해 두었습니다.
- 떨어뜨리는 것: 깃털 1~3개, 뼈(40%)

## 자연 스폰

- 땅속 동굴(높이 -64~40, 하늘이 안 보이고 밝기 7 이하)에서 바닐라 몹이 자연 스폰될 때 15% 확률로 트로오돈으로 바뀝니다. 무리를 데려오므로 3마리씩 나옵니다.
- 주변 48칸에 4마리 미만일 때만 나오고, 멀어지면 바닐라 몹처럼 사라집니다(`Despawn: true`).
- 확률(`Chance`), 높이(`height`), 최대 마릿수(`mobsinradius`의 `a=`, 따라온 몹 포함), 쿨타임(`Cooldown`, 초)을 바꿔 조절하세요. 월드 이름이 `world`가 아니면 `Worlds:`를 바꾸세요.
- 땅 위 몹들과 달리 `Action: REPLACE`를 씁니다. 동굴 안에서는 바닐라 몹이 생기는 자리를 쓰는 편이 확실하기 때문입니다. 너무 많거나 적으면 `Chance`를 바꾸세요.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기는 모델 파일을 직접 렌더링한 것입니다.
- `PreventConversion`, `ReinforcementsChance`, `Reason`, `height`, `lightlevel`, `targetwithin`은 MythicMobs 버전에 따라 이름이 다를 수 있습니다. `/mm reload` 때 오류가 나면 콘솔 메시지를 보내 주세요.
- 1.20.4 이하에서는 `SLOWNESS`를 `SLOW`로 바꾸세요.
- BetterModel 기준입니다. `idle`, `walk`, `death`는 BetterModel이 자동으로 재생하고, 청크를 다시 불러오거나 서버를 재시작해도 모델을 알아서 되살립니다.
- 머리 뼈는 `hi_head`입니다. 턱과 볏도 머리와 함께 시선을 따라 돕니다.
- 등장 애니메이션 이름은 `appear`입니다. `spawn`이라고 하면 BetterModel이 모델이 생길 때마다 자동 재생합니다.
- 히트박스(`b_`로 시작하는 뼈)는 숨김 처리돼 있어서 화면에 안 보입니다.
