# 커스텀 아이템

| 아이템 | 폴더 | 아이템 모델 ID |
|---|---|---|
| 매화도 (전설, 예전 이름 벚꽃 검) | `cherry-blossom-sword/` | `sakura:cherry_blossom_sword` |
| 강철 건틀릿 | `gauntlet/` | `gauntlet:steel_gauntlet` |
| 검 세트 (일반 목도 · 고급 철 롱소드 · 희귀 다이아 레이피어 · 영웅 폭군 쌍검) | `swords/` | `swords:wooden_katana` 등 |
| 무술 (맨손 주먹 기술, 보라 오라) | `fist/` | (아이템 없음, 몸에 익히는 기술) |
| 지팡이 세트 (일반 견습 · 고급 화염 · 희귀 서리 · 영웅 뇌전) | `staffs/` | `staffs:apprentice_staff` 등 |
| 천사의 날개 (천국 느낌 겉날개) | `angel-wings/` | `heaven:angel_wings` |

모델 생성 스크립트는 `tools/`에 있습니다. Python 3과 Pillow가 필요합니다.

```bash
python3 custom-items/tools/cherry_sword.py   # 검 모델 -> custom-items/cherry-blossom-sword/
python3 custom-items/tools/sakura_fx.py      # 스킬 이펙트 + 데이터팩 (꼭 cherry_sword.py 다음에 실행)
python3 custom-items/tools/gauntlet.py       # 강철 건틀릿 -> custom-items/gauntlet/
python3 custom-items/tools/sword_set.py      # 검 세트 -> custom-items/swords/
python3 custom-items/tools/swords_fx.py      # 검 세트 스킬 이펙트 + 데이터팩 (꼭 sword_set.py 다음에 실행)
python3 custom-items/tools/fist_fx.py        # 무술(주먹) 기술 이펙트 + 리소스팩 + 데이터팩 -> custom-items/fist/
python3 custom-items/tools/staffs_fx.py      # 지팡이 세트 모델 + 마법 이펙트 + 데이터팩 -> custom-items/staffs/ (staff_set.py 도 같이 실행됨)
python3 custom-items/tools/angel_wings.py    # 천사의 날개 (겉날개 텍스처 + 아이콘 + 리소스팩) -> custom-items/angel-wings/
```
