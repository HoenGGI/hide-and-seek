execute if score @s bossfx matches 11 run data merge entity @s {start_interpolation:0,interpolation_duration:14,transformation:{left_rotation:[0f,0.5f,0f,0.866f],scale:[26f,1f,26f]}}
execute if score @s bossfx matches 22 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:ripple_dust_1"}}}
execute if score @s bossfx matches 24 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:ripple_dust_2"}}}
execute if score @s bossfx matches 25 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:ripple_dust_4"}}}
execute if score @s bossfx matches 26.. run kill @s
