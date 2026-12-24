execute if entity @s[tag=relic.full] run return run tellraw @a[tag=relic.user,limit=1] [{"text": "고리 안에서 은하가 돈다. (빈손으로 우클릭하면 뺀다)", "color": "gray"}]
tellraw @a[tag=relic.user,limit=1] [{"text": "둥근 고리 한가운데가 비어 있다. 네 세계의 조각이 맞물릴 자리다.", "color": "gray"}]
function relic:galaxy/missing
