#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ffmpeg -v error -threads 4 -i v18/roller_grade/0000.png -vf "nlmeans=s=5:p=7:r=13" -frames:v 1 -y v18/roller_denoise.png
ffmpeg -v error -i v18/roller_denoise.png -vf "scale=3840:2160:flags=lanczos,zoompan=z='1.00+0.001*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=48:s=1920x1080:fps=24,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='Reconstitution 3D - rendu Cycles':fontsize=36:fontcolor=white:box=1:boxcolor=0x101a24@0.85:boxborderw=11:x=(w-tw)/2:y=h-106,format=yuv420p" -frames:v 48 -an -c:v libx264 -threads 3 -preset veryfast -crf 19 -bf 0 -video_track_timescale 12288 -y work/roller18_cycles.mp4
