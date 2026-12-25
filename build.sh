#!/bin/bash
# in/jp.gb と in/dx.gbc から、ROM（work/nrd.gbc）と IPS パッチを作る
set -e
cd "$(dirname "$0")"; mkdir -p work
python3 -c "import PIL, fontTools" 2>/dev/null || pip install pillow fonttools --break-system-packages -q
python3 - <<'P'
import zlib,sys
for f,c in(('in/jp.gb',0xD2BE3397),('in/dx.gbc',0x920421F3)):
    try: v=zlib.crc32(open(f,'rb').read())
    except OSError: sys.exit(f+' がありません（in/README.txt を見てください）')
    if v!=c: sys.exit('%s の CRC32 が違います：%08X（正しくは %08X）'%(f,v,c))
P
python3 tools/dmgscr.py
python3 tools/build.py work/nrd.gbc
python3 tools/ips.py "work/忍者龍剣伝 摩天楼決戦 DX.ips"
