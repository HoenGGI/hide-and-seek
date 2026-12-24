execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:[0f,0.5f,0f,0.866f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_void_void_1"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_void_void_2"}}}
execute if score @s bossfx matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_void_void_3"}}}
execute if score @s bossfx matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_void_void_4"}}}
execute if score @s bossfx matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_void_void_5"}}}
execute if score @s bossfx matches 21 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:[0f,0.866f,0f,0.5f]}}
execute if score @s bossfx matches 41 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:[0f,1f,0f,0f]}}
execute if score @s bossfx matches 55 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_void_void_6"}}}
execute if score @s bossfx matches 58 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_void_void_7"}}}
execute if score @s bossfx matches 61 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{left_rotation:[0f,0.9969f,0f,-0.0785f]},item:{components:{"minecraft:item_model":"bossfx:circle_void_void_8"}}}
execute if score @s bossfx matches 64.. run kill @s
