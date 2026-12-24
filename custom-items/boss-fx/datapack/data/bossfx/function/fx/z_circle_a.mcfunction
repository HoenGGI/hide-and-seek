execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:19,transformation:{left_rotation:[0f,0.6157f,0f,0.788f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_1"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_2"}}}
execute if score @s bossfx matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_3"}}}
execute if score @s bossfx matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_4"}}}
execute if score @s bossfx matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_5"}},item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_6"}}}
execute if score @s bossfx matches 14 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_7"}}}
execute if score @s bossfx matches 17 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:circle_zeus_gold_8"}}}
execute if score @s bossfx matches 20.. run kill @s
