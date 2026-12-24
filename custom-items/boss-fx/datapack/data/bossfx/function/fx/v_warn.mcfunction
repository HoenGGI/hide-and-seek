execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[12.3711f,1f,12.3711f]}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_void_1"}}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_void_2"}}}
execute if score @s bossfx matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_void_3"}}}
execute if score @s bossfx matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_void_4"}}}
execute if score @s bossfx matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_void_5"}}}
execute if score @s bossfx matches 14 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_void_6"}}}
execute if score @s bossfx matches 16 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_void_7"}}}
execute if score @s bossfx matches 18.. run kill @s
