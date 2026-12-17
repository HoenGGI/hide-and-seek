# 시전 (n): 지팡이 끝에 마법진
execute anchored eyes positioned ^-0.25 ^-0.1 ^1.3 run summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_rune_n","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_rune_n"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.01f,0.01f,1f]}}
execute as @e[type=minecraft:item_display,tag=tfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:block.azalea_leaves.break player @a ~ ~ ~ 1 1.2
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 0.8 1.8
execute anchored eyes positioned ^-0.25 ^-0.1 ^1.3 run particle minecraft:dust{color:[0.45f,0.9f,0.5f],scale:1.2f} ~ ~ ~ 0.15 0.15 0.15 0 8
