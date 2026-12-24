execute if score @s bossfx matches 1 run data merge entity @s {start_interpolation:0,interpolation_duration:7,transformation:{translation:[0f,2.7f,3.375f],left_rotation:[0.9659f,0f,0f,0.2588f]}}
execute if score @s bossfx matches 8 run data merge entity @s {start_interpolation:0,interpolation_duration:7,transformation:{translation:[0f,0.3038f,5.319f],left_rotation:[0.5736f,0f,0f,-0.8192f],scale:[0.36f,0.36f,0.36f]}}
execute if score @s bossfx matches 16.. run kill @s
