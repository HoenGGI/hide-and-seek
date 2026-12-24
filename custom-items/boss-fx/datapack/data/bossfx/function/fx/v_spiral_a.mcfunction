execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.5878f,0f,0.809f],scale:[18.06f,1f,18.06f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_1"}}}
execute if score @s bossfx matches 9 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.9511f,0f,0.309f],scale:[12.78f,1f,12.78f]}}
execute if score @s bossfx matches 15 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_2"}}}
execute if score @s bossfx matches 17 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{left_rotation:[0f,-0.9969f,0f,0.0785f],scale:[10.8f,1f,10.8f]}}
execute if score @s bossfx matches 18 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_3"}}}
execute if score @s bossfx matches 20.. run kill @s
