# 때릴 때: 맞은 대상 앞에 세 줄 할퀸 자국
execute store result score #r swords_age run random value 0..2
execute rotated as @s rotated ~ 0 if score #r swords_age matches 0 run summon minecraft:item_display ^ ^1.1 ^-0.7 {Tags:["swords_fx","wfx_claw","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_claw_0"}},transformation:{left_rotation:{angle:0f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[2.1f,2.1f,1f]}}
execute rotated as @s rotated ~ 0 if score #r swords_age matches 1 run summon minecraft:item_display ^ ^1.1 ^-0.7 {Tags:["swords_fx","wfx_claw","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_claw_0"}},transformation:{left_rotation:{angle:0.5236f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[2.1f,2.1f,1f]}}
execute rotated as @s rotated ~ 0 if score #r swords_age matches 2 run summon minecraft:item_display ^ ^1.1 ^-0.7 {Tags:["swords_fx","wfx_claw","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_claw_0"}},transformation:{left_rotation:{angle:-0.5236f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[2.1f,2.1f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
playsound minecraft:entity.ravager.attack player @a ~ ~ ~ 0.35 1.7
particle minecraft:dust{color:[0.55f,0.02f,0.02f],scale:1.2f} ~ ~1 ~ 0.25 0.35 0.25 0 6
