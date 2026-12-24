execute if score @s bossfx matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_void_1"}}}
execute if score @s bossfx matches 11 run data merge entity @s {start_interpolation:0,interpolation_duration:10,transformation:{scale:[7.92f,1f,22f]}}
execute if score @s bossfx matches 15 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_void_2"}}}
execute if score @s bossfx matches 18 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_void_3"}}}
execute if score @s bossfx matches 20 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:pillar_void_4"}}}
execute if score @s bossfx matches 22.. run kill @s
