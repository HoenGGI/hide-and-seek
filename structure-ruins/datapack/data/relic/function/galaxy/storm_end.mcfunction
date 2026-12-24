tag @s remove relic.storm
execute if entity @s[tag=relic.came] run return run function relic:galaxy/storm_done
# 제우스가 안 왔다: 은하의 조각은 그대로 두고 피뢰침을 돌려준다
summon minecraft:item ~ ~2.2 ~ {Item:{id:"minecraft:lightning_rod",count:1}}
weather clear
tellraw @a[distance=..96] [{"text": "하늘이 대답하지 않는다. 은하의 조각은 그대로 남았다.", "color": "gray"}]
tellraw @a[distance=..96] [{"text": "  (관리자: MythicMobs 의 Zeus 와 Skript 의 zeus.sk 가 들어 있는지, 난이도가 평화로움이 아닌지 확인)", "color": "dark_gray"}]
