tag @s remove bfx
summon minecraft:item_display ~ ~4 ~ {Tags:["bossfx"],brightness:{sky:15,block:15},view_range:3f,billboard:"center",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:burst_lava_0","minecraft:custom_data":{k:"l_vent"}}},transformation:{translation:[0f,0f,0f],left_rotation:[-0.7071f,0f,0f,0.7071f],scale:[2.4f,1f,2.4f],right_rotation:[0f,0f,0f,1f]}}
execute at @a[distance=..20,gamemode=!spectator] run function bossfx:lava/_mark
