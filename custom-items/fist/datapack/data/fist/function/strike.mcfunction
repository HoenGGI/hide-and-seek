# 연타 강타 (3번째 주먹): 맞은 대상 앞, 가슴 높이에 섬광 + 충격 별 + 퍼지는 고리
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^-0.65 {Tags:["fist_fx","ffx_flash","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_flash"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.3f,0.3f,1f]}}
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^-0.6 {Tags:["fist_fx","ffx_impact","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_impact"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.4f,0.4f,1f]}}
execute rotated as @s rotated ~ 0 run summon minecraft:item_display ^ ^1.1 ^-0.55 {Tags:["fist_fx","ffx_shock","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_shock"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.01f,0.01f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=ffx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=ffx_new] remove ffx_new
playsound minecraft:entity.player.attack.knockback player @a ~ ~ ~ 1 0.8
playsound minecraft:entity.generic.explode player @a ~ ~ ~ 0.25 1.8
particle minecraft:dust{color:[0.94f,0.96f,1.0f],scale:1.4f} ~ ~1.1 ~ 0.3 0.4 0.3 0 14
particle minecraft:firework ~ ~1.1 ~ 0.3 0.4 0.3 0.2 8
