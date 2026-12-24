tag @s remove bfx
summon minecraft:item_display ~ ~15 ~ {Tags:["bossfx"],brightness:{sky:15,block:15},view_range:3f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:storm_0","minecraft:custom_data":{k:"z_storm_j"}}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[15f,1f,15f],right_rotation:[0f,0f,0f,1f]}}
summon minecraft:item_display ~ ~0.08 ~ {Tags:["bossfx"],brightness:{sky:15,block:15},view_range:3f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:circle_zeus_gold_0","minecraft:custom_data":{k:"z_circle_s"}}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[8f,1f,8f],right_rotation:[0f,0f,0f,1f]}}
execute at @a[distance=..28,gamemode=!spectator] run function bossfx:zeus/_mark
