execute if entity @s[tag=relic.full] run return run tellraw @a[tag=relic.user,limit=1] [{"text": "이미 ", "color": "gray"}, {"text": "은하의 조각", "color": "aqua"}, {"text": "이 꽂혀 있다. (빈손으로 우클릭하면 뺀다)", "color": "gray"}]
execute if items entity @n[type=minecraft:item_display,tag=relic.heaven,distance=..4] contents * run return run tellraw @a[tag=relic.user,limit=1] [{"text": "고리에 다른 조각이 꽂혀 있다. (빈손으로 우클릭하면 뺀다)", "color": "gray"}]
execute if items entity @n[type=minecraft:item_display,tag=relic.earth,distance=..4] contents * run return run tellraw @a[tag=relic.user,limit=1] [{"text": "고리에 다른 조각이 꽂혀 있다. (빈손으로 우클릭하면 뺀다)", "color": "gray"}]
execute if items entity @n[type=minecraft:item_display,tag=relic.nether,distance=..4] contents * run return run tellraw @a[tag=relic.user,limit=1] [{"text": "고리에 다른 조각이 꽂혀 있다. (빈손으로 우클릭하면 뺀다)", "color": "gray"}]
execute if items entity @n[type=minecraft:item_display,tag=relic.end,distance=..4] contents * run return run tellraw @a[tag=relic.user,limit=1] [{"text": "고리에 다른 조각이 꽂혀 있다. (빈손으로 우클릭하면 뺀다)", "color": "gray"}]
clear @a[tag=relic.user,limit=1] minecraft:debug_stick[minecraft:custom_data~{fragment:{id:"galaxy"}}] 1
function relic:galaxy/show_whole
playsound minecraft:block.end_portal_frame.fill block @a[distance=..48] ~ ~2.2 ~ 1 0.7
playsound minecraft:block.beacon.activate block @a[distance=..48] ~ ~2.2 ~ 1 1.3
particle minecraft:end_rod ~ ~2.2 ~ 0.8 0.8 0.8 0.08 50
tellraw @a[distance=..48] [{"text": "은하의 조각", "color": "aqua"}, {"text": "이 고리에 꽂혔다. 고리 안에서 은하가 돌고, 하늘이 낮게 운다.", "color": "gray"}]
tellraw @a[distance=..48] [{"text": "  피뢰침을 들고 우클릭하면 신들의 왕을 부른다.", "color": "yellow"}]
