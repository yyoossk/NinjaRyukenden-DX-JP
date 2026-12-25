import sys; sys.path[:0]=['tools','test']
from jump import *; from PIL import Image
for rom,st,m in(('in/jp.gb','j','dmg'),('work/nrd.gbc','n','cgb')):
    for slot in (0xff,5):
        g=start(rom,st,9,m); o=g.peek(0xffc0,16); g.poke(0xd7f8,1); g.poke(0xd728,1)
        f=[0x41,6,1,0xff,0xff,0,0,0,o[8]+4,o[9],o[10]-8,0,0x14,0,0x10,0,slot,0,0,0,0,0,0,0]
        for i,v in enumerate(f): g.poke(0xc400+i,v)
        g.poke(0xfffd,g.peek(0xfffd)[0]+1); g.wait(6)
        print(rom,'slot',hex(slot),'slot31 flags 01 ->',g.peek(0xd7f8,1),' slot5 01 ->',g.peek(0xd728,1),'obj',g.peek(0xc400,1)); g.close()
S=Image.new('RGB',(6*162,146))
g=start('work/nrd.gbc','n',4,'cgb'); g.press('S',6,0)
for i in range(6): g.wait(9); g.shot('/tmp/p.png'); S.paste(Image.open('/tmp/p.png'),(i*162,0))
S.save('work/q.png'); g.close()
