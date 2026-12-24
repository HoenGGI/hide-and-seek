execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:7,transformation:{left_rotation:[0f,0.5736f,0f,0.8192f],scale:[2f,1f,2f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_void_1"}}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_void_2"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_void_3"}}}
execute if score @s bossfx matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_void_4"}}}
execute if score @s bossfx matches 8.. run kill @s
