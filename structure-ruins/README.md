# 차원의 조각 유적 넷

> 오버월드의 **태양 대신전과 신전 마을**도 같은 데이터팩(`차원유적_데이터팩.zip`)에 들어 있습니다. 설명은 [`structure-sun-temple/README.md`](../structure-sun-temple/README.md).

세계마다 하나씩, **차원의 조각**이 나오는 유적입니다. 큰 상자에서 그 세계의 조각이 반드시 하나 나오고, 작은 상자에는 잡동사니가 있습니다.
조각 설명은 `custom-items/fragments/README.md`.

| 유적 | 세계 | 크기 | 조각 | 찾기 (오피) | 간격 |
|---|---|---|---|---|---|
| 거목 성소 | 오버월드 (평원·숲·초원·사바나·타이가) | 35 x 37 x 35 | 대지의 조각 | `/minecraft:locate structure relic:elder_tree` | 32청크 (최소 12)마다 태양 대신전과 한 자리에 하나 |
| 업화의 용광로 | 네더 | 31 x 35 x 31 | 업화의 조각 | `/minecraft:locate structure hell:furnace` | 20청크마다 지옥 신전과 반반 |
| 별의 천문대 | 천국 섬 | 27 x 36 x 27 | 천상의 조각 | `/minecraft:locate structure heaven:observatory` | 30청크마다 천상 신전과 반반 |
| 공허의 고리 | 엔드 바깥 섬 (고지대) | 37 x 37 x 25 | 공허의 조각 | `/minecraft:locate structure relic:void_ring` | 22청크 (최소 9) |

그림마다 왼쪽은 전체, 오른쪽은 반으로 자른 속입니다.

## 거목 성소

![거목 성소](preview_elder_tree.png)

선돌 여덟 짝이 둘러선 돌마당을 거대한 나무 뿌리가 타고 넘습니다. 네 방향 길 끝의 아치문으로 나무 속에 들어가면 제단 위에 큰 상자가 있고, 뿌리 밑에 작은 상자가 있습니다.

## 업화의 용광로

![업화의 용광로](preview_furnace.png)

팔각 기단 위의 굴뚝 달린 거대한 용광로입니다. 앞에는 쇳물이 고인 화구와 모루, 둘레에는 용암 도랑과 사슬에 매달린 도가니가 있습니다. **큰 상자는 화구 반대쪽(뒤)** 금고 굴에 있습니다. 블레이즈·마그마 큐브·위더 스켈레톤이 나옵니다.

## 별의 천문대

![별의 천문대](preview_observatory.png)

천국 블록으로 지은 둥근 탑입니다. 갈라진 구름 지붕 사이로 금 망원경이 나와 있고 금 고리와 행성이 탑을 감쌉니다. 안의 사다리로 2층에 올라가면 망원경 옆에 큰 상자가 있습니다.

## 공허의 고리

![공허의 고리](preview_void_ring.png)

한쪽이 끊어진 거대한 고리와, 그 안에 사슬로 묶인 자수정 핵입니다. 떨어져 나간 고리 조각이 공중에 떠 있습니다. 큰 상자는 고리 앞 계단 위에 있습니다.

## 넣는 방법

- 거목 성소, 공허의 고리: `차원유적_데이터팩.zip` 을 `world/datapacks/` 에.
- 업화의 용광로: `structure-nether-temple/지옥신전_데이터팩.zip`, 별의 천문대: `dimension-heaven/천국_데이터팩.zip` 에 들어 있습니다 (예전 파일을 새 것으로 바꿔야 함).
- 서버를 껐다 켜야 하고, **새로 만들어지는 청크에만** 생깁니다.
- 조각 모양은 통합 리소스팩에 있습니다.

## 다시 만들기

`ruins.py` 가 모양과 상자 보물, `make_ruins.py` 가 데이터팩과 그림입니다.

```bash
python3 structure-ruins/make_ruins.py
python3 structure-nether-temple/make_hell_temple.py
python3 dimension-heaven/make_heaven.py
python3 downloads/make_downloads.py
```

> 게임 안에서 테스트하지 않았습니다.
