execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{scale:[2.6f,1f,2.6f]}}
execute if score @s bossfx matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:aegis_gold_1"}}}
execute if score @s bossfx matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:aegis_gold_2"}}}
execute if score @s bossfx matches 68 run data merge entity @s {start_interpolation:0,interpolation_duration:5,transformation:{translation:[0f,0.6f,4.42f],scale:[3.38f,1f,3.38f]},item:{components:{"minecraft:item_model":"bossfx:aegis_gold_3"}}}
execute if score @s bossfx matches 71 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:aegis_gold_4"}}}
rotate @s ~4 ~
execute if score @s bossfx matches 74.. run kill @s
