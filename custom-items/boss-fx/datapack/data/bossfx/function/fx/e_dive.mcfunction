execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{translation:[0f,0f,10f]},item:{components:{"minecraft:item_model":"bossfx:arc_ender_1"}}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_ender_2"}}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_ender_3"}}}
execute if score @s bossfx matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_ender_4"}}}
execute if score @s bossfx matches 8 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_ender_5"}}}
execute if score @s bossfx matches 10.. run kill @s
