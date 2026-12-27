#!/bin/bash
LOG=/www/wwwlogs/lisungroup.com.log
echo "== requests per 5 minutes 16:00-17:00 =="
for h in 16; do
  for m in 00 05 10 15 20 25 30 35 40 45 50 55; do
    c=$(grep -c "10/Dec/2026:$h:$m:" "$LOG")
    echo "$h:$m  $c"
  done
done
echo "== UA mix 16:10-16:20 (before purge) =="
grep -hE '10/Dec/2026:16:(1[0-9])' "$LOG" | sed -E 's/.*" "([^"]*)"$/\1/' | sort | uniq -c | sort -rn | head -5
echo "== current load =="
cat /proc/loadavg
echo "== php-fpm active =="
ss -tn state established '( sport = :9000 )' 2>/dev/null | wc -l
