#!/bin/bash
LOG=/www/wwwlogs/lisungroup.com.log
echo "== top IPs 16:35-16:49 =="
grep -hE '10/Dec/2026:16:(3[5-9]|4[0-9])' "$LOG" | awk '{print $1}' | sort | uniq -c | sort -rn | head -8
echo "== top user agents =="
grep -hE '10/Dec/2026:16:(3[5-9]|4[0-9])' "$LOG" | sed -E 's/.*" "([^"]*)"$/\1/' | sort | uniq -c | sort -rn | head -6
echo "== status codes =="
grep -hE '10/Dec/2026:16:(3[5-9]|4[0-9])' "$LOG" | awk '{print $9}' | sort | uniq -c | sort -rn | head -6
