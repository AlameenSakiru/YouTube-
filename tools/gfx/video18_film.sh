#!/bin/bash
# name start length : real film of 1917, cleaned and enlarged to 1920x1440, 30 fps
# first: curl -L -o u35.mp4 https://dn601205.us.archive.org/0/items/fc-fc-4219/fc-fc-4219.mp4 (195 MB, National Archives FC-FC-4219)
SRC=${1:-u35.mp4}; OUT=$(cd "$(dirname "$0")/../.." && pwd)/video-18/film; mkdir -p "$OUT"
cut(){ ffmpeg -v error -y -ss $2 -t $3 -i $SRC -an -vf "fps=30,crop=692:464:14:8,hqdn3d=2.5:2:5:5,deflicker=size=7:mode=pm,scale=1920:1440:flags=lanczos,unsharp=7:7:0.7:3:3:0,format=yuv420p" -c:v libx264 -preset veryfast -crf 17 -g 15 $OUT/$1.mp4; }
export -f cut; export SRC OUT
printf '%s\n' "crew 92 20" "harbour 126 14" "lookout 188 11.5" "tower 205 24" "rowers 253 40" "sink1 302 53" "sink2 372 70" "gun 450 61" "flags 517 17" "men 562 24" "sink3 612 40" "sink4 661 43" | xargs -P 4 -L 1 bash -c 'cut $0 $1 $2'
