execute if score @s bossfx matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_1"}}}
execute if score @s bossfx matches 7 run data merge entity @s {start_interpolation:0,interpolation_duration:6,transformation:{scale:[7.2f,1f,24f]},item:{components:{"minecraft:item_model":"bossfx:pillar_gold_2"}}}
execute if score @s bossfx matches 10 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_3"}}}
execute if score @s bossfx matches 12 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_4"}}}
execute if score @s bossfx matches 14.. run kill @s
