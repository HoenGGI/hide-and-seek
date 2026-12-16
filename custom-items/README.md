# 커스텀 아이템

| 아이템 | 폴더 | 아이템 모델 ID |
|---|---|---|
| 벚꽃 검 | `cherry-blossom-sword/` | `sakura:cherry_blossom_sword` |
| 강철 건틀릿 | `gauntlet/` | `gauntlet:steel_gauntlet` |
| 동양도 세트 (목도·철도·다이아몬드도·네더라이트도) | `katanas/` | `katana:wooden_katana` 등 |

모델 생성 스크립트는 `tools/`에 있습니다. Python 3과 Pillow가 필요합니다.

```bash
python3 custom-items/tools/cherry_sword.py   # 검 모델 -> custom-items/cherry-blossom-sword/
python3 custom-items/tools/sakura_fx.py      # 스킬 이펙트 + 데이터팩 (꼭 cherry_sword.py 다음에 실행)
python3 custom-items/tools/gauntlet.py       # 강철 건틀릿 -> custom-items/gauntlet/
python3 custom-items/tools/katana_set.py     # 동양도 세트 -> custom-items/katanas/
```
