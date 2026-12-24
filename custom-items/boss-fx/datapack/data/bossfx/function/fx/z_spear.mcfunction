execute positioned ^ ^ ^1.3 unless block ~ ~ ~ #minecraft:air run scoreboard players set @s bossfx 36
execute positioned ~ ~-1 ~ if entity @a[distance=..1.7,gamemode=!spectator] run scoreboard players set @s bossfx 36
tp @s ^ ^ ^1.3
execute if score @s bossfx matches 36.. run function bossfx:zeus/_spear_hit
execute if score @s bossfx matches 36.. run kill @s
