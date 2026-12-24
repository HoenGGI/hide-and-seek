execute if score @s bossfx matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_dust_1"}}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_dust_2"}}}
execute if score @s bossfx matches 3 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_dust_3"}}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_dust_4"}}}
execute if score @s bossfx matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_dust_5"}}}
execute if score @s bossfx matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:arc_dust_6"}}}
execute if score @s bossfx matches 1 run rotate @s ~120 ~
execute if score @s bossfx matches 2.. run rotate @s ~-34.2857 ~
execute if score @s bossfx matches 8.. run kill @s
