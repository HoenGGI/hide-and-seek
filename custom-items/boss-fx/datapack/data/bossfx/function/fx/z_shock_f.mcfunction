execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:12,transformation:{left_rotation:[0f,0.5736f,0f,0.8192f],scale:[26f,1f,26f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_gold_1"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_gold_2"}}}
execute if score @s bossfx matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_gold_3"}}}
execute if score @s bossfx matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:shock_gold_4"}}}
execute if score @s bossfx matches 13.. run kill @s
