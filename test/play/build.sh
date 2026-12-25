#!/bin/bash
# 通しプレイの道具を組み立てる（先に ./sameboy-harness/setup.sh build と python3 test/geo.py）
cd "$(dirname "$0")/../.."; mkdir -p run; SB=sameboy-harness/deps/SameBoy
S="$(ls $SB/Core/*.c | grep -v 'debugger\|sm83_disassembler\|symbol_hash\|cheats\|cheat_search\|rewind')"
F="-std=gnu11 -DGB_INTERNAL -D_GNU_SOURCE -DGB_VERSION=\"x\" -DGB_COPYRIGHT_YEAR=\"2026\" -DNDEBUG -DGB_DISABLE_DEBUGGER -DGB_DISABLE_CHEATS -DGB_DISABLE_TIMEKEEPING -DGB_DISABLE_REWIND -w -I$SB"
for x in play replay; do gcc -O3 -march=native -flto $F test/play/$x.c $S -lm -lpthread -o run/$x; done
python3 test/play/field.py
