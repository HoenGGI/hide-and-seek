execute if score @s bossfx matches 9 run data merge entity @s {start_interpolation:0,interpolation_duration:9,transformation:{translation:[0f,0f,8f],scale:[6f,1f,6f]}}
execute if score @s bossfx matches 15 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:ripple_dust_2"}}}
execute if score @s bossfx matches 17 run data merge entity @s {item:{components:{"minecraft:item_model":"bossfx:ripple_dust_4"}}}
execute if score @s bossfx matches 18.. run kill @s
