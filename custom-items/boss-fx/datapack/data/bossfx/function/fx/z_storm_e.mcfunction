execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:[0f,-0.2756f,0f,0.9613f],scale:[13f,1f,13f]}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:storm_1"}}}
execute if score @s bossfx matches 14 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:storm_2"}}}
execute if score @s bossfx matches 16 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:storm_1"}}}
execute if score @s bossfx matches 18 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:storm_2"}}}
execute if score @s bossfx matches 20 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:storm_1"}}}
execute if score @s bossfx matches 21 run data merge entity @s {start_interpolation:0,interpolation_duration:13,transformation:{left_rotation:[0f,-0.4446f,0f,0.8957f]}}
execute if score @s bossfx matches 26 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:storm_3"}}}
execute if score @s bossfx matches 30 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:storm_4"}}}
execute if score @s bossfx matches 34.. run kill @s
