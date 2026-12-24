execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[5.1546f,1f,5.1546f]}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_lava_1"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_lava_2"}}}
execute if score @s bossfx matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_lava_3"}}}
execute if score @s bossfx matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_lava_4"}}}
execute if score @s bossfx matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_lava_5"}}}
execute if score @s bossfx matches 15 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_lava_6"}}}
execute if score @s bossfx matches 18 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_lava_7"}}}
execute if score @s bossfx matches 20.. run function bossfx:lava/_boom
execute if score @s bossfx matches 20.. run kill @s
