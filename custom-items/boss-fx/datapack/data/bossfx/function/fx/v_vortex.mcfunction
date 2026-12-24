execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.5878f,0f,0.809f],scale:[29.9929f,1f,29.9929f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_1"}}}
execute if score @s bossfx matches 9 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.9511f,0f,0.309f],scale:[26.431f,1f,26.431f]}}
execute if score @s bossfx matches 17 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.9511f,0f,-0.309f],scale:[22.869f,1f,22.869f]}}
execute if score @s bossfx matches 25 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0.5878f,0f,-0.809f],scale:[19.3071f,1f,19.3071f]}}
execute if score @s bossfx matches 33 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,-0f,0f,-1f],scale:[15.7452f,1f,15.7452f]}}
execute if score @s bossfx matches 37 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_2"}}}
execute if score @s bossfx matches 40 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:spiral_void_3"}}}
execute if score @s bossfx matches 42.. run kill @s
