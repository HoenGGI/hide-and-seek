execute unless entity @s[tag=relic.full] run return run tellraw @a[tag=relic.user,limit=1] [{"text": "피뢰침에 정전기만 튄다. 고리에 ", "color": "gray"}, {"text": "은하의 조각", "color": "aqua"}, {"text": "이 꽂혀 있어야 한다.", "color": "gray"}]
execute if entity @e[tag=zeus_boss] run return run tellraw @a[tag=relic.user,limit=1] [{"text": "신들의 왕이 이미 땅에 내려와 있다!", "color": "yellow"}]
clear @a[tag=relic.user,limit=1] #minecraft:lightning_rods 1
tag @s add relic.storm
scoreboard players set @s relic.storm 0
weather rain 600s
playsound minecraft:block.end_portal_frame.fill block @a[distance=..48] ~ ~2.2 ~ 1 0.6
execute as @a[distance=..96] at @s run playsound minecraft:entity.lightning_bolt.thunder hostile @s ~ ~ ~ 1 0.6
execute as @a[distance=..96] run function relic:galaxy/storm_title
