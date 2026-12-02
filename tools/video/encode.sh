#!/usr/bin/env bash
# Склейка кадров и звука сквозного прогона в MP4 (NG-20, Р-13) — то же, что encode.ps1, для macOS/Linux.
# tools/video/encode.sh Temp/video Builds/rubezh-gameplay.mp4
set -euo pipefail
frames="${1:?каталог кадров}"
out="${2:-Builds/rubezh-gameplay.mp4}"
audio=()
[ -f "$frames/audio.wav" ] && audio=(-i "$frames/audio.wav" -c:a aac -b:a 192k -shortest)
ffmpeg -y -loglevel error -framerate 30 -i "$frames/frame_%05d.png" "${audio[@]}" \
    -c:v libx264 -pix_fmt yuv420p -crf 20 -preset slow -movflags +faststart "$out"
echo "готово: $out"
