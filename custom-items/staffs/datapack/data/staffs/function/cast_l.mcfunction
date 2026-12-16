# 시전 (l): 지팡이 끝에 마법진
execute anchored eyes positioned ^-0.25 ^-0.1 ^1.3 run summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_rune_l","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_rune_l"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.01f,0.01f,1f]}}
execute as @e[type=minecraft:item_display,tag=tfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.respawn_anchor.charge player @a ~ ~ ~ 0.6 1.8
playsound minecraft:entity.lightning_bolt.impact player @a ~ ~ ~ 0.4 1.8
execute anchored eyes positioned ^-0.25 ^-0.1 ^1.3 run particle minecraft:electric_spark ~ ~ ~ 0.2 0.2 0.2 0.1 12
