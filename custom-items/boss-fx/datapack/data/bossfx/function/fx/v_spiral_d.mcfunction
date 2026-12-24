execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.5878f,0f,0.809f],scale:[18.02f,1f,18.02f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_1"}}}
execute if score @s bossfx matches 9 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.9511f,0f,0.309f],scale:[16.26f,1f,16.26f]}}
execute if score @s bossfx matches 17 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.9511f,0f,-0.309f],scale:[14.5f,1f,14.5f]}}
execute if score @s bossfx matches 25 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.5878f,0f,-0.809f],scale:[12.74f,1f,12.74f]}}
execute if score @s bossfx matches 33 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0f,0f,-1f],scale:[10.98f,1f,10.98f]}}
execute if score @s bossfx matches 41 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,0.5878f,0f,-0.809f],scale:[9.22f,1f,9.22f]}}
execute if score @s bossfx matches 45 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_2"}}}
execute if score @s bossfx matches 48 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_3"}}}
execute if score @s bossfx matches 50.. run kill @s
