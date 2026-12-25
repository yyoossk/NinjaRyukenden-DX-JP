import sys; sys.path[:0]=['tools','test']
from jump import *; from PIL import Image
S=Image.new('RGB',(8*162,3*146),'red')
for r,(rom,st,m) in enumerate((('work/nrd.gbc','n','cgb'),('in/dx.gbc','d','cgb'),('in/jp.gb','j','dmg'))):
    g=start(rom,st,4,m); g.down('R'); g.wait(200); g.up('R'); g.press('S',6,60); g.shot('/tmp/sf.png'); S.paste(Image.open('/tmp/sf.png'),(0,r*146))
    g.press('ABSs',8,40)
    for k in range(1,8):
        g.shot('/tmp/sf.png'); S.paste(Image.open('/tmp/sf.png'),(k*162,r*146)); g.wait(110)
    print(g.pc(),g.peek(0xc001,2)); g.close()
S.save('work/q.png')
