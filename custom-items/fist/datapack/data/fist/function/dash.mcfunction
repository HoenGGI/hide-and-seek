# 돌진 정권 출발: 오라 + 앞으로 속도선
function fist:aura
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^1.5 {Tags:["fist_fx","ffx_streak","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_streak"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.5f,1f,1.5f]}}
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^1.5 {Tags:["fist_fx","ffx_streak","ffx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"fist:fx_streak"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[0f,0f,1f]},translation:[0f,0f,0f],scale:[0.5f,1f,1.5f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=ffx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=ffx_new] remove ffx_new
playsound minecraft:entity.breeze.wind_burst player @a ~ ~ ~ 0.8 1.4
