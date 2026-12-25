# difficulty: title screen choice, damage per hit, life gauge, reset of the half point
import sys; sys.path[:0]=['tools','test']
from jump import *; from PIL import Image
from multiprocessing import Pool
im=[]
def shot(g,n=[0]): g.shot('/tmp/df%d.png'%0); im.append(Image.open('/tmp/df0.png').convert('RGB'))
g=GR('work/nrd.gbc'); g.cmd('render 0'); g.wait(4400); g.cmd('render 1'); g.wait(3); shot(g)
seq=[]
for k in 'RRRLLL': g.press(k,6,20); seq.append(g.peek(0xc0a4)[0]); shot(g)
print('choice R R R L L L ->',seq,'mode',g.peek(0xc001,2))
g.close()
for name,keys,want in(('normal','',[5,4,3]),('hard','R',[4,2,0]),('easy','L',[(6,1),(5,0),(5,1),(4,0)])):
    g=GR('work/nrd.gbc'); g.cmd('render 0'); g.wait(4400)
    for k in keys: g.press(k,6,20)
    g.press('S',8,60); g.wait(300)
    while g.peek(0xc001,2)!=[4,10]: g.wait(10)
    out=[]
    for i in range(6):
        h=g.peek(0xffc0)[0]; g.poke(0xffc0,h|0x40); g.wait(4); 
        for _ in range(60):
            g.wait(2)
            if g.peek(0xc094)[0]==0 or g.peek(0xc001,2)!=[4,10]: break
        out.append((g.peek(0xc09b)[0],g.peek(0xc0a4)[0]>>7,g.peek(0xc001,2)[1])); g.cmd('render 1'); g.wait(3); shot(g); g.poke(0xc095,0)
        if g.peek(0xc001,2)!=[4,10]: break
    for _ in range(80):
        g.wait(20)
        if g.peek(0xc001,2)==[4,10] and g.peek(0xc09b)[0]==6: break
    print(name,'life,half,state',out,'| later life',g.peek(0xc09b)[0],'lives',g.peek(0xc09c)[0],'c0a4',g.peek(0xc0a4)[0]); g.close()
S=Image.new('RGB',(8*162,((len(im)+7)//8)*146)); [S.paste(x,(i%8*162,i//8*146)) for i,x in enumerate(im)]; S.save('work/q.png')
