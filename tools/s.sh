#!/bin/bash
# build + shoot: tools/s.sh <dir> '<json>' [WxH] [query]
cd "$(dirname "$0")/.."; node tools/build.mjs --dev >/dev/null || exit 1; curl -s -o /dev/null localhost:8123/ || (nohup node tools/serve.mjs dist 8123 >/dev/null 2>&1 &); sleep .3
NODE_PATH=$(npm root -g) timeout ${TMO:-110} node tools/shot.mjs /tmp/claude-0/s/517447042431/scratchpad/$1 "$2" ${3:-1280x640} "${4:-q=test&keep}"
