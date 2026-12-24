execute if score @s bossfx matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:bolt3_gold_1"}}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:bolt3_gold_2"}}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:bolt3_gold_3"}}}
execute if score @s bossfx matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:bolt3_gold_4"}}}
execute if score @s bossfx matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:bolt3_gold_5"}}}
execute if score @s bossfx matches 9.. run kill @s
