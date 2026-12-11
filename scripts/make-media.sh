#!/usr/bin/env bash
# Makes the README GIF, the 1200x800 thumbnail and the gallery images from the finished
# demo video and the real app screenshots. Needs ffmpeg.
#   bash scripts/make-media.sh
set -euo pipefail
cd "$(dirname "$0")/.."
VIDEO=docs/video/kabbu-katavu-demo.mp4
IMG=docs/img
START=${GIF_START:-66}
LENGTH=${GIF_LENGTH:-14}

ffmpeg -y -loglevel error -ss "$START" -t "$LENGTH" -i "$VIDEO" \
  -vf "fps=10,scale=760:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" \
  "$IMG/plan.gif"

ffmpeg -y -loglevel error -i "$IMG/video-poster.png" \
  -vf "scale=1200:800:force_original_aspect_ratio=decrease,pad=1200:800:(ow-iw)/2:(oh-ih)/2:color=0x06180E" "$IMG/thumbnail.png"

for name in cards chart day1 farm; do
  ffmpeg -y -loglevel error -i "$IMG/kabbu-$name.png" \
    -vf "scale=1200:800:force_original_aspect_ratio=decrease,pad=1200:800:(ow-iw)/2:(oh-ih)/2:color=0x06180E" \
    "$IMG/gallery-$name.png"
done
ls -la "$IMG"
