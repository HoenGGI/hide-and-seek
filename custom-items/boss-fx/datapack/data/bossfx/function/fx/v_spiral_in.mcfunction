execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.5878f,0f,0.809f],scale:[12.425f,1f,12.425f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_1"}}}
execute if score @s bossfx matches 9 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.9511f,0f,0.309f],scale:[11.025f,1f,11.025f]}}
execute if score @s bossfx matches 17 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.9511f,0f,-0.309f],scale:[9.625f,1f,9.625f]}}
execute if score @s bossfx matches 25 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.5878f,0f,-0.809f],scale:[8.225f,1f,8.225f]}}
execute if score @s bossfx matches 33 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0f,0f,-1f],scale:[6.825f,1f,6.825f]}}
execute if score @s bossfx matches 39 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_2"}}}
execute if score @s bossfx matches 41 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{left_rotation:[0f,0.2334f,0f,-0.9724f],scale:[6.3f,1f,6.3f]}}
execute if score @s bossfx matches 42 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_3"}}}
execute if score @s bossfx matches 44.. run kill @s
