execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[4.9485f,1f,4.9485f]}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_gold_1"}}}
execute if score @s bossfx matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_gold_2"}}}
execute if score @s bossfx matches 9 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_gold_3"}}}
execute if score @s bossfx matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_gold_4"}}}
execute if score @s bossfx matches 15 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_gold_5"}}}
execute if score @s bossfx matches 18 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_gold_6"}}}
execute if score @s bossfx matches 21 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:warn_gold_7"}}}
execute if score @s bossfx matches 24.. run function bossfx:zeus/_bolt
execute if score @s bossfx matches 24.. run kill @s
