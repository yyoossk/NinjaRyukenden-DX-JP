# sound test / stage select / game over menus: every entry, both ends, odd key combinations
import sys,random; sys.path[:0]=['tools','test']
from jump import *; from PIL import Image
im=[]
def shot(g): g.shot('/tmp/mn.png'); im.append(Image.open('/tmp/mn.png').convert('RGB'))
rom,m,t0=('in/jp.gb','dmg',4300)
g=GR(rom,model=m); g.cmd('render 0'); g.wait(t0); g.cmd('render 1')
g.down('AB'); g.wait(6); g.down('S'); g.wait(8); g.up('S'); g.wait(110); g.up('AB'); g.wait(120)
for i in range(60):
    g.press('R',4,12); g.press('A',4,20)
    if i%6==0: shot(g)
for i in range(70):
    g.press('L',4,12)
    if i%14==0: g.press('A',4,20); shot(g)
for k in 'UDUUUDDDBs': g.press(k,4,20); shot(g)
print('sound',g.peek(0xc001,3),g.pc()); g.close()
g=GR(rom,model=m); g.cmd('render 0'); g.wait(t0); g.cmd('render 1'); g.down('s'); g.wait(6)
for k in 'AAAABBBBABABABAB': g.down(k); g.wait(6); g.up(k); g.wait(6)
g.up('s'); g.wait(200)
for i in range(7): g.press('s',6,30); shot(g)
for k in 'UDLRAB': g.press(k,6,30); shot(g)
print('sel',g.peek(0xc001,3),g.pc()); g.close()
g=start(rom,'j',1,m); g.poke(0xc09c,0); g.poke(0xc09b,0); g.wait(900); shot(g)
for k in 'sDUDs': g.press(k,6,30); shot(g)
g.press('S',6,400); shot(g); print('over',g.peek(0xc001,3),g.peek(0xc070,2),g.peek(0xc09b,2),g.pc()); g.wait(600); shot(g); print(g.peek(0xc001,3)); g.close()
S=Image.new('RGB',(1620,146*((len(im)+9)//10))); [S.paste(x,(i%10*162,i//10*146)) for i,x in enumerate(im)]; S.save('work/q.png')
