execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[9f,1f,9f]},item:{components:{"minecraft:item_model":"bossfx:burst_void_1"}}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:burst_void_2"}}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:burst_void_3"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:burst_void_4"}}}
execute if score @s bossfx matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:burst_void_5"}}}
execute if score @s bossfx matches 8.. run kill @s
