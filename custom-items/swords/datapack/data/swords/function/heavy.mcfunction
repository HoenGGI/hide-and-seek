# 내려베기 (철 롱소드 20%): 맞은 대상 앞에 세로로 굵은 베기 자국
execute store result score #r swords_age run random value 0..2
execute rotated as @s rotated ~ 0 if score #r swords_age matches 0 run summon minecraft:item_display ^ ^1.1 ^-0.7 {Tags:["swords_fx","wfx_heavy","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_heavy_0"}},transformation:{left_rotation:{angle:1.309f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[3.1f,3.1f,1f]}}
execute rotated as @s rotated ~ 0 if score #r swords_age matches 1 run summon minecraft:item_display ^ ^1.1 ^-0.7 {Tags:["swords_fx","wfx_heavy","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_heavy_0"}},transformation:{left_rotation:{angle:1.4835f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[3.1f,3.1f,1f]}}
execute rotated as @s rotated ~ 0 if score #r swords_age matches 2 run summon minecraft:item_display ^ ^1.1 ^-0.7 {Tags:["swords_fx","wfx_heavy","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_heavy_0"}},transformation:{left_rotation:{angle:1.7453f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[3.1f,3.1f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
playsound minecraft:entity.player.attack.crit player @a ~ ~ ~ 1 0.8
playsound minecraft:block.anvil.land player @a ~ ~ ~ 0.35 1.7
particle minecraft:crit ~ ~1 ~ 0.3 0.5 0.3 0.25 14
