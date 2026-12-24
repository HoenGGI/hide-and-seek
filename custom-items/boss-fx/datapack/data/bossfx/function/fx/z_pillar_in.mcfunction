execute if score @s bossfx matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_1"}}}
execute if score @s bossfx matches 12 run data merge entity @s {start_interpolation:0,interpolation_duration:11,transformation:{scale:[5.28f,1f,22f]}}
execute if score @s bossfx matches 17 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_2"}}}
execute if score @s bossfx matches 20 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_3"}}}
execute if score @s bossfx matches 22 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_4"}}}
execute if score @s bossfx matches 24.. run kill @s
