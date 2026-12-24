execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:13,transformation:{right_rotation:[0f,0.5f,0f,0.866f]},item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_1"}}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_2"}}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_3"}}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_4"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_5"}}}
execute if score @s bossfx matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_7"}}}
execute if score @s bossfx matches 14.. run kill @s
