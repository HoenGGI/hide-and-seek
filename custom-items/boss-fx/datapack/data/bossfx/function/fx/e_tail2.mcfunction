execute if score @s bossfx matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_ender_1"}}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_ender_2"}}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_ender_3"}}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_ender_4"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_ender_5"}}}
execute if score @s bossfx matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_ender_6"}}}
execute if score @s bossfx matches 1 run rotate @s ~150 ~
execute if score @s bossfx matches 2.. run rotate @s ~-42.8571 ~
execute if score @s bossfx matches 8.. run kill @s
