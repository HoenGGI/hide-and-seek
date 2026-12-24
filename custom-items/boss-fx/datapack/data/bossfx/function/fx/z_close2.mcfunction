execute if score @s bossfx matches 22 run data merge entity @s {start_interpolation:0,interpolation_duration:60,transformation:{scale:[12f,1f,12f]}}
execute if score @s bossfx matches 82 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:ripple_danger_3"}}}
execute if score @s bossfx matches 84.. run kill @s
