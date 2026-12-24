# 0.5초마다 한 걸음. 12걸음(6초) 뒤 강림, 그 1.5초 뒤 확인
scoreboard players add @s relic.storm 1
execute if score @s relic.storm matches 1..12 run particle minecraft:end_rod ~ ~12 ~ 0.15 5 0.15 0.01 40 force
execute if score @s relic.storm matches 1..12 run particle minecraft:electric_spark ~ ~2.2 ~ 1.2 1.2 1.2 0.3 30
execute if score @s relic.storm matches 4 run execute as @a[distance=..96] at @s run playsound minecraft:entity.lightning_bolt.thunder hostile @s ~ ~ ~ 0.6 0.7
execute if score @s relic.storm matches 7 run execute as @a[distance=..96] at @s run playsound minecraft:entity.lightning_bolt.thunder hostile @s ~ ~ ~ 0.8 0.8
execute if score @s relic.storm matches 10 run execute as @a[distance=..96] at @s run playsound minecraft:entity.lightning_bolt.thunder hostile @s ~ ~ ~ 1 0.9
execute if score @s relic.storm matches 1..12 run execute as @a[distance=..96] at @s run playsound minecraft:block.beacon.ambient hostile @s ~ ~ ~ 1 1.6
execute if entity @s[tag=relic.temple] at @n[type=minecraft:item_display,tag=relic.whole,distance=..4] positioned ^ ^-14.5 ^49 run function relic:galaxy/storm_spot
execute unless entity @s[tag=relic.temple] at @n[type=minecraft:item_display,tag=relic.whole,distance=..4] positioned ^ ^-3.5 ^8 run function relic:galaxy/storm_spot
execute if score @s relic.storm matches 15.. run function relic:galaxy/storm_end
