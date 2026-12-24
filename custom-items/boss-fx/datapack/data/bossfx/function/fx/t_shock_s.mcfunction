execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{left_rotation:[0f,0.5736f,0f,0.8192f],scale:[13f,1f,13f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_dust_1"}}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_dust_2"}}}
execute if score @s bossfx matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_dust_3"}}}
execute if score @s bossfx matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_dust_4"}}}
execute if score @s bossfx matches 9.. run kill @s
