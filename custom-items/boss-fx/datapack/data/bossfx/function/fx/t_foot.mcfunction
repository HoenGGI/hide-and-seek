execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:[0f,0f,0f,1f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:foot_dust_1"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:foot_dust_2"}}}
execute if score @s bossfx matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:foot_dust_3"}}}
execute if score @s bossfx matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:foot_dust_4"}}}
execute if score @s bossfx matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:foot_dust_5"}}}
execute if score @s bossfx matches 21 run data merge entity @s {start_interpolation:0,interpolation_duration:19,transformation:{left_rotation:[0f,0f,0f,1f]}}
execute if score @s bossfx matches 31 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:foot_dust_6"}}}
execute if score @s bossfx matches 34 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:foot_dust_7"}}}
execute if score @s bossfx matches 37 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:foot_dust_8"}}}
execute if score @s bossfx matches 40.. run kill @s
