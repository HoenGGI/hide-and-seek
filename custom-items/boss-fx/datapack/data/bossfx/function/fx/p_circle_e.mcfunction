execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:[0f,0.6428f,0f,0.766f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_1"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_2"}}}
execute if score @s bossfx matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_3"}}}
execute if score @s bossfx matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_4"}}}
execute if score @s bossfx matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_5"}}}
execute if score @s bossfx matches 21 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:[0f,0.9848f,0f,0.1736f]}}
execute if score @s bossfx matches 41 run data merge entity @s {start_interpolation:0,interpolation_duration:9,transformation:{left_rotation:[0f,0.9903f,0f,-0.1392f]},item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_6"}}}
execute if score @s bossfx matches 44 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_7"}}}
execute if score @s bossfx matches 47 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_plum_plum_8"}}}
execute if score @s bossfx matches 50.. run kill @s
