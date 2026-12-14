#!/bin/bash
set -eu
cd "$1"
audio=()
if test -f voz.wav; then audio=(-i voz.wav -c:a aac -b:a 192k); fi
ffmpeg -v error -n -framerate 30 -start_number 1 -i f_%04d.png "${audio[@]}" -vf "subtitles=voz.srt:force_style='FontName=DejaVu Sans,Fontsize=16,Bold=1,Outline=1.3,MarginV=75,Alignment=2'" -c:v libx264 -pix_fmt yuv420p -crf 17 -movflags +faststart corto.mp4
