execute if score @s staffs_age matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:2,transformation:{scale:[2.6f,2.6f,1f],left_rotation:{angle:0.7854f,axis:[0f,0f,1f]}}}
execute if score @s staffs_age matches 2 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_spark_1"}}}
execute if score @s staffs_age matches 4 run data merge entity @s {item:{components:{"minecraft:item_model":"staffs:fx_spark_2"}}}
execute if score @s staffs_age matches 6 run kill @s
