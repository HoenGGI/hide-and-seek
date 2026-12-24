execute if score @s bossfx matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_lava_1"}}}
execute if score @s bossfx matches 13 run data merge entity @s {start_interpolation:0,interpolation_duration:12,transformation:{scale:[6.72f,1f,16f]}}
execute if score @s bossfx matches 19 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_lava_2"}}}
execute if score @s bossfx matches 22 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_lava_3"}}}
execute if score @s bossfx matches 24 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_lava_4"}}}
execute if score @s bossfx matches 26.. run kill @s
