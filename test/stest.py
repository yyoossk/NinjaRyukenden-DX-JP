import sys; sys.path[:0]=['tools','test']
from jump import *; from PIL import Image
from concurrent.futures import ThreadPoolExecutor
def run(a):
    rom,m,t0,combo=a; g=GR(rom,model=m); g.cmd('render 0'); g.wait(t0); g.cmd('render 1'); im=[]; f='/tmp/q%d.png'%abs(hash(a))
    def shot(): g.shot(f); im.append(Image.open(f).copy())
    g.down('AB'); g.wait(6); g.down('S'); g.wait(8); g.up('S'); g.wait(110); g.up('AB'); g.wait(120); s0=g.peek(0xc001,2); shot()
    g.press('A',6,40); g.press('U',6,20); shot()
    g.down(combo); g.wait(8); g.up(combo); g.wait(300); s1=g.peek(0xc001,2); shot()
    g.press('S',8,700); s2=g.peek(0xc001,2); shot()
    g.wait(500); s3=g.peek(0xc001,2); shot(); g.close(); return rom.split('/')[-1],combo,'sound test',s0,'after combo',s1,'after START',s2,'later',s3,im
def stage(rom,m,t0):
    g=GR(rom,model=m); g.cmd('render 0'); g.wait(t0); g.cmd('render 1'); g.down('s'); g.wait(6)
    for k in 'AAAABBBBABABABAB': g.down(k); g.wait(6); g.up(k); g.wait(6)
    g.up('s'); g.wait(200); a=g.peek(0xc001,2); g.press('s',6,30); g.press('s',6,30); g.shot('/tmp/stg.png'); im=Image.open('/tmp/stg.png').copy(); g.press('S',8,500); b=g.peek(0xc001,2)+g.peek(0xc070,1); g.close(); print(rom,'stage select',a,'started',b); return im
J=[('in/jp.gb','dmg',4300,'Ss'),('work/nrd.gbc','cgb',4400,'Ss'),('work/nrd.gbc','cgb',4400,'S')]
with ThreadPoolExecutor(2) as e: R=list(e.map(run,J))
S=Image.new('RGB',(5*162,4*146),'red')
for y,r in enumerate(R):
    print(*r[:-1]); [S.paste(i,(k*162,y*146)) for k,i in enumerate(r[-1])]
S.save('work/q.png') # S.save('work/q.png')
