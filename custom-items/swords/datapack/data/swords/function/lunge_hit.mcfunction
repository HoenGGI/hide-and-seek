# 수정 찌르기 도착: 앞에 수정 조각이 터진다
execute rotated ~ 0 run summon minecraft:item_display ^ ^1.2 ^1 {Tags:["swords_fx","wfx_shard","wfx_new"],brightness:{sky:15,block:15},view_range:2f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"swords:fx_shard"}},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:{angle:1.5708f,axis:[1f,0f,0f]},translation:[0f,0f,0f],scale:[0.5f,0.5f,1f]}}
execute rotated as @s rotated ~ 0 as @e[type=minecraft:item_display,tag=wfx_new] positioned as @s run tp @s ~ ~ ~ facing ^ ^ ^1
tag @e[type=minecraft:item_display,tag=wfx_new] remove wfx_new
playsound minecraft:block.amethyst_block.break player @a ~ ~ ~ 1.2 1.2
playsound minecraft:entity.player.attack.strong player @a ~ ~ ~ 0.8 1.6
execute rotated ~ 0 run particle minecraft:end_rod ^ ^1.2 ^1 0.4 0.4 0.4 0.08 12
