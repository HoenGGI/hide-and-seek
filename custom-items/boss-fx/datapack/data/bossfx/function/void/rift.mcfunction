tag @s remove bfx
summon minecraft:item_display ~ ~0.08 ~ {Tags:["bossfx"],brightness:{sky:15,block:15},view_range:3f,item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"bossfx:circle_void_void_0","minecraft:custom_data":{k:"v_circle_s"}}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[7f,1f,7f],right_rotation:[0f,0f,0f,1f]}}
execute at @a[distance=..24,gamemode=!spectator] run function bossfx:void/_mark
