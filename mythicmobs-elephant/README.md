# 코끼리 커스텀 몹 (MythicMobs + ModelEngine)

![미리보기](preview.png)

## 들어 있는 것

| 파일 | 넣을 곳 | 설명 |
|---|---|---|
| `elephant.bbmodel` | `plugins/ModelEngine/blueprints/` | Blockbench 모델. 텍스처와 애니메이션 포함 |
| `elephant.png` | (서버에 넣지 않음) | 텍스처만 따로 뽑은 파일. 그림판 등으로 고칠 때 참고용 |
| `MythicMobs/Mobs/Elephant.yml` | `plugins/MythicMobs/Mobs/` | 몹 설정 |
| `MythicMobs/Skills/ElephantSkills.yml` | `plugins/MythicMobs/Skills/` | 내려찍기, 돌진 스킬 |
| `tools/generate_elephant.py` | (서버에 넣지 않음) | 모델을 다시 만드는 스크립트 |

## 설치

1. 서버에 MythicMobs와 ModelEngine 4를 설치합니다.
2. 위 표대로 파일을 넣습니다.
3. `/meg reload`를 실행합니다. 리소스팩이 `plugins/ModelEngine/resource pack.zip`으로 만들어집니다.
4. 이 리소스팩을 플레이어에게 적용합니다. `server.properties`의 `resource-pack`을 쓰거나 리소스팩 배포 플러그인을 쓰면 됩니다.
5. `/mm reload`를 실행한 뒤 `/mm mobs spawn Elephant`로 소환합니다.

## 모델 구성

- 스타일: 바닐라 몹과 같은 방식입니다. 큐브 크기가 모두 정수이고, 모델 1픽셀이 텍스처 1픽셀이며, 텍스처는 박스 UV 배치입니다. 눈과 발톱은 텍스처에 직접 그렸습니다.
- 크기: 높이 약 2.2블록, 길이 약 3블록 (라바저보다 조금 큼)
- 뼈: `root`, `body`, `h_head`(머리가 바라보는 방향을 따라 돎), `ear_l/r`, `tusk_l/r`, `trunk1~3`(코 세 마디), `tail`, `leg_fl/fr/bl/br`, `hitbox`
- 히트박스: 2 × 2.4블록. 크기를 바꾸려면 `hitbox` 뼈의 큐브를 고치면 됩니다.
- 애니메이션

| 이름 | 재생 방식 | 내용 |
|---|---|---|
| `idle` | 반복 | 숨쉬기, 귀 펄럭, 코와 꼬리 흔들기 |
| `walk` | 반복 | 대각선 다리 걸음, 몸 흔들림 |
| `attack` | 한 번 | 앞발과 코를 들고 0.75초에 내려찍기 |
| `death` | 마지막 자세 유지 | 휘청이다가 옆으로 쓰러짐 |

`idle`, `walk`, `death`는 ModelEngine이 자동으로 재생합니다. `attack`은 스킬의 `state{...;s=attack}`으로 재생합니다.

## 몹 동작

- 평소에는 얌전히 돌아다니고, 플레이어가 때리면 반격하는 중립 몹입니다.
- 체력 150, 근접 공격력 10.
- 내려찍기: 상대가 5칸 안에 있을 때 반경 5칸에 피해 8을 주고 날려 보냅니다.
- 돌진: 상대가 6~16칸 거리에 있을 때 달려들어 피해 6을 줍니다.
- 소리는 바닐라에 코끼리 소리가 없어서 라바저 소리를 낮게 바꿔 씁니다.

## 수정하기

- Blockbench에서 `elephant.bbmodel`을 열어 바로 고쳐도 됩니다.
- 스크립트로 다시 만들려면 `python3 tools/generate_elephant.py`를 실행합니다. Pillow가 필요합니다. 스크립트로 다시 만들면 Blockbench에서 고친 내용은 덮어써집니다.

## 참고

- 실제 서버에서는 아직 테스트하지 않았습니다. 미리보기 그림은 모델 파일을 직접 렌더링한 것입니다.
- 인게임에서 코끼리가 뒤로 걷는다면 Blockbench에서 `root`와 `hitbox`를 Y축으로 180도 돌리세요.
- BetterModel(무료)을 쓸 때는 `plugins/BetterModel/models/`에 넣습니다. MythicMobs의 모델 메커닉 이름은 BetterModel 문서에서 확인하세요.
