# 시전 (a): 지팡이 끝에 마법진
execute anchored eyes positioned ^-0.25 ^-0.1 ^1.3 run summon minecraft:item_display ~ ~ ~ {Tags:["staffs_fx","tfx_rune_a","tfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"staffs:fx_rune_a"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.01f,0.01f,1f]}}
execute as @e[type=minecraft:item_display,tag=tfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=tfx_new] remove tfx_new
playsound minecraft:entity.illusioner.cast_spell player @a ~ ~ ~ 0.6 1.6
playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 1 1.4
execute anchored eyes positioned ^-0.25 ^-0.1 ^1.3 run particle minecraft:dust{color:[0.5f,0.78f,1.0f],scale:1.2f} ~ ~ ~ 0.15 0.15 0.15 0 8
