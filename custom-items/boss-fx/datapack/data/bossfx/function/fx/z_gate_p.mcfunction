execute if score @s bossfx matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_1"}}}
execute if score @s bossfx matches 10 run data merge entity @s {start_interpolation:0,interpolation_duration:9,transformation:{scale:[1.2f,1f,8f]}}
execute if score @s bossfx matches 13 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_2"}}}
execute if score @s bossfx matches 16 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_3"}}}
execute if score @s bossfx matches 18 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_gold_4"}}}
execute if score @s bossfx matches 20.. run kill @s
