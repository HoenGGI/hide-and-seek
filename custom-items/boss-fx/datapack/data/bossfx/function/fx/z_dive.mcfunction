execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[9.2784f,1f,9.2784f]}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_danger_1"}}}
execute if score @s bossfx matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_danger_2"}}}
execute if score @s bossfx matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_danger_3"}}}
execute if score @s bossfx matches 16 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_danger_4"}}}
execute if score @s bossfx matches 19 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_danger_5"}}}
execute if score @s bossfx matches 23 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_danger_6"}}}
execute if score @s bossfx matches 27 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_danger_7"}}}
execute if score @s bossfx matches 31.. run kill @s
