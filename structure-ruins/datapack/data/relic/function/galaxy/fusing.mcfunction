scoreboard players add @s relic.galaxy 1
execute if score @s relic.galaxy matches 2 run function relic:galaxy/fuse_close
execute if score @s relic.galaxy matches 2..5 run particle minecraft:reverse_portal ~ ~2.2 ~ 1.2 1.2 1.2 0.08 60
execute if score @s relic.galaxy matches 4 run playsound minecraft:block.beacon.activate block @a[distance=..48] ~ ~2.2 ~ 1 1.3
execute if score @s relic.galaxy matches 6.. run function relic:galaxy/fuse_end
