execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.5878f,0f,0.809f],scale:[27.05f,1f,27.05f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_ender_1"}}}
execute if score @s bossfx matches 9 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.9511f,0f,0.309f],scale:[22.65f,1f,22.65f]}}
execute if score @s bossfx matches 17 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.9511f,0f,-0.309f],scale:[18.25f,1f,18.25f]}}
execute if score @s bossfx matches 25 run data merge entity @s {start_interpolation:0,interpolation_duration:7,transformation:{left_rotation:[0f,-0.6494f,0f,-0.7604f],scale:[14.4f,1f,14.4f]}}
execute if score @s bossfx matches 27 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_ender_2"}}}
execute if score @s bossfx matches 30 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_ender_3"}}}
execute if score @s bossfx matches 32.. run kill @s
