# 백열권 마지막 한 방: 큰 충격 별 + 속도선
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^1.6 {Tags:["fist_fx","ffx_impact_big","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_impact"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.8f,0.8f,1f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^3 {Tags:["fist_fx","ffx_streak","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_streak"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.7f,1f,2.5f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^3 {Tags:["fist_fx","ffx_streak","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_streak"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[0f,0f,1f]},translation:[0f,0f,0f],scale:[0.7f,1f,2.5f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=ffx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=ffx_new] remove ffx_new
playsound minecraft:entity.generic.explode player @a ~ ~ ~ 0.8 1.2
playsound minecraft:entity.player.attack.knockback player @a ~ ~ ~ 1.2 0.5
execute rotated ~ 0 run particle minecraft:sonic_boom ^ ^1.2 ^1.8 0 0 0 0 1
execute rotated ~ 0 run particle minecraft:dust{color:[0.62f,0.22f,1.0f],scale:1.4f} ^ ^1.2 ^2.2 0.7 0.6 0.7 0 40
