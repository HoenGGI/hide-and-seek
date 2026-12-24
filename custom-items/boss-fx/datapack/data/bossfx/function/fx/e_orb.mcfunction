execute positioned ^ ^ ^0.8 unless block ~ ~ ~ #minecraft:air run scoreboard players set @s bossfx 24
execute positioned ~ ~-1 ~ if entity @a[distance=..1.7,gamemode=!spectator] run scoreboard players set @s bossfx 24
tp @s ^ ^ ^0.8
execute if score @s bossfx matches 24.. run function bossfx:levi/_orb_hit
execute if score @s bossfx matches 24.. run kill @s
