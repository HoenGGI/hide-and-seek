execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[4.1237f,1f,4.1237f]}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_plum_1"}}}
execute if score @s bossfx matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_plum_2"}}}
execute if score @s bossfx matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_plum_3"}}}
execute if score @s bossfx matches 15 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_plum_4"}}}
execute if score @s bossfx matches 19 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_plum_5"}}}
execute if score @s bossfx matches 22 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_plum_6"}}}
execute if score @s bossfx matches 26 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_plum_7"}}}
execute if score @s bossfx matches 30.. run function bossfx:plum/_petals
execute if score @s bossfx matches 30.. run kill @s
