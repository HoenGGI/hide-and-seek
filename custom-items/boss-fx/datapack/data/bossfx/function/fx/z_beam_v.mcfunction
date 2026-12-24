execute if score @s bossfx matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_1"}}}
execute if score @s bossfx matches 42 run data merge entity @s {start_interpolation:0,interpolation_duration:41,transformation:{scale:[3.9f,1f,26f]}}
execute if score @s bossfx matches 77 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_2"}}}
execute if score @s bossfx matches 80 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_3"}}}
execute if score @s bossfx matches 82 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_4"}}}
execute if score @s bossfx matches 84.. run kill @s
