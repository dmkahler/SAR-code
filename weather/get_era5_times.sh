#!/usr/bin/env bash

# Usage: ./get_era5_times.sh /path/to/hyp3_products
TARGET_DIR="${1:-.}"

printf "%-18s | %-6s | %-5s | %-5s | %-9s\n" "Filename Timestamp" "Year" "Month" "Day" "Hour (UTC)"
printf -- "-------------------+--------+-------+-------+-----------\n"

for item in "$TARGET_DIR"/S1*; do
    [ -e "$item" ] || continue
    basename "$item"
done \
  | grep -oE '[0-9]{8}T[0-9]{6}' \
  | sort -u \
  | while read -r ts; do
      date_part="${ts:0:8}"
      hh="${ts:9:2}"
      mm="${ts:11:2}"
      ss="${ts:13:2}"

      # Convert time to total seconds and round to nearest hour (1800s = 30 min)
      total_sec=$((10#$hh * 3600 + 10#$mm * 60 + 10#$ss))
      rounded_hr=$(( (total_sec + 1800) / 3600 ))

      era5_date="$date_part"
      # Handle rollover if time rounds up to 24:00 (next calendar day at 00:00)
      if [ "$rounded_hr" -eq 24 ]; then
          rounded_hr=0
          era5_date=$(date -u -j -v+1d -f "%Y%m%d" "$date_part" +"%Y%m%d" 2>/dev/null || \
                      date -u -d "${date_part} +1 day" +"%Y%m%d")
      fi

      yyyy="${era5_date:0:4}"
      mo="${era5_date:4:2}"
      dd="${era5_date:6:2}"

      printf "%-18s | %-6s | %-5s | %-5s | %02d:00\n" \
             "$ts" "$yyyy" "$mo" "$dd" "$rounded_hr"
  done

