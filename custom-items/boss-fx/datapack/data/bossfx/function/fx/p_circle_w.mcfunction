execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:[0f,0.766f,0f,0.6428f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_1"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_2"}}}
execute if score @s bossfx matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_3"}}}
execute if score @s bossfx matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_4"}}}
execute if score @s bossfx matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_5"}}}
execute if score @s bossfx matches 21 run data merge entity @s {start_interpolation:0,interpolation_duration:9,transformation:{left_rotation:[0f,0.9537f,0f,0.3007f]},item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_6"}}}
execute if score @s bossfx matches 24 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_7"}}}
execute if score @s bossfx matches 27 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_8"}}}
execute if score @s bossfx matches 30.. run kill @s
