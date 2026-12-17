# 가죽 장갑

![미리보기](preview.png)

손에 끼는 평범한 가죽 장갑입니다. 공격력이나 특수 능력은 없습니다.
주 손에 끼어도 맨손으로 보기 때문에 무술(`../fist/`) 기술이 그대로 나가고 수련치도 오릅니다.
왼손에도 끼면 양손에 다 보입니다.

모양: 갈색 가죽, 손등의 박음질 세 줄, 주먹 쥔 손가락 사이 홈, 엄지, 손목의 어두운 띠와 작은 쇠 버클.

| 장갑 | 재료 |
|---|---|
| **가죽 장갑** | 가죽 3, 실 1 |

## 만들기: `/장갑`

`skript/gloves.sk`를 `plugins/Skript/scripts/`에 넣고 `/sk reload gloves`.

| 명령어 | 하는 일 |
|---|---|
| `/장갑` | 장갑 목록 |
| `/장갑 가죽장갑` | 재료 보기. 아래 [만들기]를 눌러도 됩니다 |
| `/장갑 가죽장갑 만들기` | 작업대 5칸 안에서 만들기 (재료가 인벤토리에서 빠짐) |
| `/장갑 가죽장갑 줘 [플레이어]` | 오피: 재료 없이 주기 (`/무기 가죽장갑`도 됨) |

## 아이템 받기 (바닐라 명령어)

바탕 아이템은 `debug_stick`입니다 (조합법에 안 쓰이고 서바이벌에서 써도 아무 일이 없음).

```
/give @s minecraft:debug_stick[minecraft:item_model="gloves:leather_glove",minecraft:custom_name={text:"가죽 장갑",color:"white",italic:false},minecraft:lore=[{text:"일반 등급 · 장갑",color:"white",italic:false},{text:"",color:"gray",italic:false},{text:"주 손에 끼어도 맨손과 같다 (무술 기술도 그대로)",color:"gray",italic:false},{text:"",color:"gray",italic:false},{text:"손에 꼭 맞는 평범한 가죽 장갑",color:"gray",italic:true}],minecraft:enchantment_glint_override=false,minecraft:max_stack_size=1,minecraft:custom_data={glove:{id:"leather_glove"}}]
```

## 파일

| 파일 | 설명 |
|---|---|
| `장갑_리소스팩.zip` | 리소스팩 (`assets/gloves/...`). 통합 리소스팩에도 들어 있습니다 |
| `skript/gloves.sk` | `/장갑` |
| `models/*.json`, `.png` | Blockbench로 열어 볼 수 있는 모델과 텍스처 |
| `preview.png` | 미리보기 (인벤토리, 3인칭, 1인칭, 가까이) |

모두 `../tools/gloves.py`가 만듭니다. 색이나 재료를 바꾸려면 그 파일의 `LEATHER_PAL`, `GLOVES`를 고치고 다시 실행하세요.

> 게임 안에서 직접 테스트하지 않았습니다. 미리보기는 모델 파일을 바닐라 방식대로 렌더링한 것입니다.
