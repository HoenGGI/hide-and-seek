# 은하의 조각은 부르는 값으로 사라진다
tag @s remove relic.came
tag @s remove relic.full
item replace entity @n[type=minecraft:item_display,tag=relic.whole,distance=..4] contents with minecraft:air
data merge entity @n[type=minecraft:item_display,tag=relic.whole,distance=..4] {start_interpolation:0,interpolation_duration:0,transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0.0f,1.0f],scale:[0.01f,0.01f,0.01f],right_rotation:[0f,0f,0f,1f]}}
playsound minecraft:block.glass.break block @a[distance=..48] ~ ~2.2 ~ 1 0.6
particle minecraft:end_rod ~ ~2.2 ~ 0.6 0.6 0.6 0.2 80
particle minecraft:reverse_portal ~ ~2.2 ~ 1 1 1 0.2 100
tellraw @a[distance=..48] [{"text": "은하의 조각", "color": "aqua"}, {"text": "이 빛으로 흩어졌다.", "color": "gray"}]
