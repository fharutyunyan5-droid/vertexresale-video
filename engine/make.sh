#!/bin/bash
# ./make.sh EPISODE OUTPUT_NAME  -> ../videos/OUTPUT_NAME.mp4 and check_EPISODE.png
set -e
cd "$(dirname "$0")"; e=$1; export OPENCV_FOR_THREADS_NUM=1; mkdir -p scenes ../videos
python3 mix.py $e; ffmpeg -v error -y -i mix_$e.wav -af "loudnorm=I=-14:TP=-1.2:LRA=9" -ar 44100 mixn_$e.wav
N=$(python3 render.py $e n); H=$((N/2))
python3 render.py $e r 0 $H scenes/${e}a & p=$!; python3 render.py $e r $H $N scenes/${e}b; wait $p
printf "file scenes/${e}a.mp4\nfile scenes/${e}b.mp4\n" > l_$e.txt
ffmpeg -v error -y -f concat -safe 0 -i l_$e.txt -i mixn_$e.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart ../videos/$2.mp4
ffmpeg -v error -y -i ../videos/$2.mp4 -vf "fps=1/1.5,scale=200:-1,tile=8x4" -frames:v 1 check_$e.png
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv ../videos/$2.mp4
