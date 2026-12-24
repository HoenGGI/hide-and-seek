# 0.5초마다. 불러와진 제단만 움직인다
execute as @e[type=minecraft:interaction,tag=relic.full] at @s run function relic:galaxy/spin
execute as @e[type=minecraft:interaction,tag=relic.fusing] at @s run function relic:galaxy/fusing
schedule function relic:galaxy/loop 10t replace
