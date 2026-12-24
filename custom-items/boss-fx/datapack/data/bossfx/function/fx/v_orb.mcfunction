execute positioned ^ ^ ^0.9 unless block ~ ~ ~ #minecraft:air run scoreboard players set @s bossfx 32
execute positioned ~ ~-1 ~ if entity @a[distance=..1.7,gamemode=!spectator] run scoreboard players set @s bossfx 32
tp @s ^ ^ ^0.9
execute if score @s bossfx matches 32.. run function bossfx:void/_orb_hit
execute if score @s bossfx matches 32.. run kill @s
