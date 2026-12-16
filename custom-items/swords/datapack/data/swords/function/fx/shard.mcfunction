execute if score @s swords_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:4,transformation:{scale:[3f,3f,1f],left_rotation:{angle:0.7854f,axis:[0f,0f,1f]}}}
execute if score @s swords_age matches 1 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_shard_1"}}}
execute if score @s swords_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_shard_2"}}}
execute if score @s swords_age matches 5 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_shard_3"}}}
execute if score @s swords_age matches 6 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_shard_4"}}}
execute if score @s swords_age matches 7 run data merge entity @s {item:{components:{"minecraft:item_model":"swords:fx_shard_5"}}}
execute if score @s swords_age matches 9 run kill @s
