#!/bin/bash
# several shot lists at once: tools/par.sh dir WxH query json1 json2 ...
cd "$(dirname "$0")/.."; D=$1; WH=$2; Q=$3; shift 3; node tools/build.mjs --dev >/dev/null || exit 1; curl -s -o /dev/null localhost:8123/ || { (setsid nohup node tools/serve.mjs dist 8123 >/dev/null 2>&1 </dev/null &); sleep .6; }
for j in "$@"; do NODE_PATH=$(npm root -g) timeout ${TMO:-110} node tools/shot.mjs /tmp/claude-0/s/517447042431/scratchpad/$D "$j" $WH "$Q" 2>&1 | grep -v "GPU stall" | cut -c1-900 & done; wait
