#!/bin/bash
# Turn rendered frames into AVIF, a WebP fallback and a still for people who turned motion off.
# Run in the render folder after hero.py, keys.py and desktops.py. Writes to the folder in $1.
set -euo pipefail
out=$1
encode() { # frames name crf still-frame [w:h:x:y]
  local crop=${5:+crop=$5,}
  ffmpeg -loglevel error -y -framerate 24 -i "$1/%04d.png" -vf "${crop}format=yuv420p10le" -c:v libsvtav1 -preset 4 -crf "$3" -color_range pc -loop 0 "$out/$2.avif"
  ffmpeg -loglevel error -y -framerate 24 -i "$1/%04d.png" -vf "${crop}fps=12,scale=iw*0.6:-2:flags=lanczos" -c:v libwebp -quality 60 -compression_level 5 -loop 0 -pix_fmt yuv420p "$out/$2.webp"
  ffmpeg -loglevel error -y -i "$1/$(printf %04d "$4").png" -vf "${crop}null" -frames:v 1 -c:v libwebp -quality 86 "$out/$2-still.webp"
}
python hero_labels.py rb pb 240
encode pb hero 26 80
encode rs desktops 32 0
while IFS=: read -r names w h y; do
  n=0
  for name in $names; do encode rk "$name" 29 40 "$w:$h:$((n * w)):$y"; n=$((n + 1)); done
done <<'KEYS'
ryoku glazepkg ryostore:500:414:0
ryotunes ryoni prowl:500:400:414
link-site link-docs link-discord link-youtube link-x:300:338:814
install:1500:398:1152
KEYS
