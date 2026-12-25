#!/bin/bash
# One-time preparation of a fresh workspace
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q pycairo sherpa-onnx soundfile opencv-python-headless pillow numpy piper-tts 2>&1 | grep -v WARN || true
R=https://github.com/k2-fsa/sherpa-onnx/releases/download
for v in dmitri denis; do [ -f voices/$v/MODEL_CARD ] || { mkdir -p voices/$v; curl -sfL -m 300 $R/tts-models/vits-piper-ru_RU-$v-medium.tar.bz2 | tar xj -C voices/$v --strip-components=1; }; done
[ -f asr/tokens.txt ] || { mkdir -p asr; curl -sfL -m 300 $R/asr-models/sherpa-onnx-small-zipformer-ru-2024-09-18.tar.bz2 | tar xj -C asr --strip-components=1; }
python3 -W ignore -c "import cairo,cv2,sherpa_onnx,piper;print('ready')"; which ffmpeg
