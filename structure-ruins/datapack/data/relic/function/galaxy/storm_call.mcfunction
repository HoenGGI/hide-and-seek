# 데이터팩은 플러그인 명령어를 못 쓴다. 표식을 세우면 zeus.sk 가 알아보고 그 자리에 제우스를 부른다
summon minecraft:armor_stand ~ ~ ~ {Invisible:1b,Marker:1b,NoGravity:1b,Silent:1b,Tags:["relic_zeus"]}
kill @e[type=minecraft:armor_stand,tag=relic_zeus]
