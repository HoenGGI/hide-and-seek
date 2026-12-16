execute if score @s sakura_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:3,transformation:{scale:[5f,1f,3.5f]}}
execute if score @s sakura_age matches 1..14 run execute at @s run tp @s ^ ^ ^1.2
execute if score @s sakura_age matches 1..14 run execute at @s run particle minecraft:cherry_leaves ~ ~ ~ 1.2 0.3 0.6 0 3
execute if score @s sakura_age matches 11 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_wave_1"}}}
execute if score @s sakura_age matches 13 run data merge entity @s {item:{components:{"minecraft:item_model":"sakura:fx_wave_2"}}}
execute if score @s sakura_age matches 15 run kill @s
