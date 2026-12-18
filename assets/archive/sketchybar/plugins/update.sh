#!/bin/bash
export PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
case "$NAME" in
  current)
    [[ "$SENDER" = front_app_switched && -n "$INFO" ]] && sketchybar --set "$NAME" label="$INFO"
    ;;
  clock)
    sketchybar --set "$NAME" label="$(date '+%m/%d  %H:%M')"
    ;;
  battery)
    batt=$(pmset -g batt)
    pct=$(echo "$batt" | grep -Eo '[0-9]+%' | head -1)
    [[ -n "$pct" ]] || { sketchybar --set battery drawing=off; exit; }
    n=${pct%%%}
    color=0xff9ccfd8
    if [[ "$batt" == *"AC Power"* ]]; then icon=""
    elif ((n<=20)); then icon=""; color=0xffeb6f92
    elif ((n<40)); then icon=""
    elif ((n<65)); then icon=""
    elif ((n<85)); then icon=""
    else icon=""; fi
    sketchybar --set battery drawing=on icon="$icon" icon.color="$color" label="$pct"
    ;;
  sound)
    [[ "$SENDER" == volume_change && "$INFO" =~ ^[0-9]+$ ]] || exit 0
    if ((INFO==0)); then icon="󰖁"; elif ((INFO<45)); then icon="󰖀"; else icon="󰕾"; fi
    sketchybar --set sound icon="$icon" label="$INFO%"
    ;;
esac
exit 0
