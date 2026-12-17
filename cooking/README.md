# 조리 기구 (요리 시스템용)

요리 시스템을 만들 때 쓰는 **설치형 조리 기구 두 개**와, 설치·회수·우클릭을 처리하는 스크립트입니다.

| 조리 기구 | 용도 | 모델·몹 설정 |
|---|---|---|
| 가마솥 | 끓이기 (국, 스튜, 죽) | `../mythicmobs-cookpot/` |
| 철판 화덕 | 볶기, 굽기, 튀기기 | `../mythicmobs-cookgriddle/` |

![가마솥](../mythicmobs-cookpot/preview.png)
![철판 화덕](../mythicmobs-cookgriddle/preview.png)

## 설치

1. 서버에 MythicMobs, BetterModel, Skript(2.10 이상)가 있어야 합니다.
2. 두 몹 폴더의 `.bbmodel`은 `plugins/BetterModel/models/`, `MythicMobs/` 안의 yml은 `plugins/MythicMobs/Mobs/`, `Skills/`에 넣습니다.
3. `skript/cooking_stations.sk`를 `plugins/Skript/scripts/`에 넣습니다.
4. `/bettermodel reload` → `/mm reload` → `/sk reload cooking_stations`
5. 플레이어는 BetterModel 리소스팩(`build.zip`)을 새로 받아야 조리 기구 모양이 보입니다.

`downloads/서버용_전체.zip`에는 위 파일이 모두 들어 있습니다.

## 쓰는 법

| 하는 것 | 방법 |
|---|---|
| 설치 아이템 받기 (오피) | `/조리기구 가마솥 [플레이어]`, `/조리기구 철판 [플레이어]` |
| 설치 | 받은 아이템(이름이 붙은 가마솥/훈연기)을 바닥에 놓기. 블록 대신 조리 기구가 놓이고 놓은 사람을 바라봄 |
| 요리 | 조리 기구 우클릭 |
| 회수 | 웅크리고 빈손으로 우클릭 (요리 중에는 안 됨). 설치 아이템이 돌아옴 |

## 요리 시스템 붙이기

`cooking_stations.sk` 위쪽의 `cookStationUse` 함수가 조리 기구를 우클릭할 때마다 불립니다. 이 함수 안을 요리 시스템으로 바꾸면 됩니다.

```
function cookStationUse(p: player, kind: text, station: entity):
	# kind: "pot" (가마솥) 또는 "griddle" (철판 화덕)
	# 재료 확인, 요리 GUI 열기 등을 하고
	cookStart({_station})        # 끓이기/볶기 애니메이션 시작 (계속 되풀이)
	wait 5 seconds
	cookDone({_station})         # 완성 애니메이션
	# 결과물 주기
```

| 함수 | 하는 일 |
|---|---|
| `cookStart(station)` | 요리 애니메이션 시작. `cookDone`/`cookStop`까지 2초마다 되풀이, 요리 중 표시 |
| `cookDone(station)` | 완성 애니메이션 + 소리, 요리 중 표시 해제 |
| `cookStop(station)` | 그냥 멈춤 (취소, 실패), 요리 중 표시 해제 |
| `cookStationBusy(station)` | 요리 중이면 `true` (요리 중에는 회수 안 됨) |
| `cookStationKind(entity)` | `"pot"` / `"griddle"` / `""` |
| `cookStationGive(player, kind)` | 설치 아이템 주기 |

지금 들어 있는 시험용 요리:

- 가마솥: 그릇 + 빨간 버섯 + 갈색 버섯을 들고 우클릭 → 6초 → 버섯 스튜
- 철판 화덕: 날소고기를 들고 우클릭 → 4초 → 스테이크

## 참고

- 모델(BetterModel 히트박스)을 눌러도 BetterModel이 바탕 갑옷 거치대를 누른 것으로 넘겨 주므로, 스크립트의 `on right click on armor stand`가 받습니다.
- 갑옷 거치대에 손에 든 물건이 걸리는 바닐라 동작은 스크립트가 막습니다.
- 요리 중 표시는 메모리에만 있어서 서버를 다시 켜면 풀립니다 (애니메이션도 멈춥니다).
- WorldGuard 보호 구역에서는 WorldGuard 설정에 따라 설치나 우클릭이 막힐 수 있습니다.
