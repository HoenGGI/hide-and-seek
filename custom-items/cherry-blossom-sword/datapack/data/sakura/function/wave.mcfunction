# 벚꽃 난무 마무리: 앞 1칸, 가슴 높이에 초승달 검기 세 장 (가로 + X자로 엇갈린 세로 두 장).
# 위치 이동이 부드럽게 teleport_duration:1
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^1 {Tags:["sakura_fx","sfx_wave","sfx_new"],brightness:{sky:15,block:15},view_range:2f,teleport_duration:1,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_wave_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[5f,1f,3.4f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^1 {Tags:["sakura_fx","sfx_wave_v","sfx_new"],brightness:{sky:15,block:15},view_range:2f,teleport_duration:1,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_wave_0"}},transformation:{left_rotation:{angle:0.5236f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[4.7f,2.6f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^1 {Tags:["sakura_fx","sfx_wave_v","sfx_new"],brightness:{sky:15,block:15},view_range:2f,teleport_duration:1,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_wave_0"}},transformation:{left_rotation:{angle:-0.5236f,axis:[0f,0f,1f]},right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[4.7f,2.6f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^1.2 {Tags:["sakura_fx","sfx_flower","sfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"sakura:fx_flower_0"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[1.8f,1.8f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=sfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=sfx_new] remove sfx_new
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1.2 0.6
playsound minecraft:entity.breeze.shoot player @a ~ ~ ~ 1 1.2
playsound minecraft:item.trident.thunder player @a ~ ~ ~ 0.4 2
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 1.2 0.8
execute rotated ~ 0 run particle minecraft:cherry_leaves ^ ^1.1 ^2 1.2 0.6 1.2 0 40
