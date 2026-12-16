# 얼음 창이 날아가는 중 (매 틱, 날아가는 방향으로 누운 창 두 장)
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_spear","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_spear"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.55f,1f,2.4f]}}
summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_spear","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_spear"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[0f,0f,1f]},translation:[0f,0f,0f],scale:[1f,0.55f,2.4f]}}
execute as @e[type=minecraft:item_display,tag=tfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
particle minecraft:snowflake ~ ~ ~ 0.1 0.1 0.1 0.01 3
particle minecraft:dust{color:[0.7f,0.92f,1.0f],scale:1.2f} ~ ~ ~ 0.1 0.1 0.1 0 2
