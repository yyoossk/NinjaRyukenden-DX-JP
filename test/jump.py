import sys; sys.path.insert(0,'sameboy-harness/python')
from gr import GR
def start(rom='in/jp.gb',st='j',stage=0,model='dmg'):
    g=GR(rom,state='work/%s.st'%st,model=model)
    for a,v in ((0xc070,stage),(0xc071,stage),(0xc09c,2),(0xc093,1),(0xc09b,6),(0xc001,4),(0xc003,0),(0xc002,3)): g.poke(a,v)
    g.wait(500); return g
def snap(g):
    h=g.peek(0xffc0,16); e=g.peek(0xffe8,4)
    X=(h[8]<<8|h[9])+(e[0]<<8|e[1])&0xffff; Y=(h[10]<<8|h[11])+(e[2]<<8|e[3])&0xffff
    return h[8]<<8|h[9],h[10]<<8|h[11],h[12],h[14],g.peek(0xc081,2)
if __name__=='__main__':
    for k in ('A','RA','LA'):
        for d in (0,2,6):
            g=start(); g.down('R'); g.wait(40+d); g.up('R'); g.wait(20)
            g.down(k); out=[]
            for i in range(45): g.wait(2); out.append(snap(g))
            g.up('RLA'); g.close()
            ys=[o[1] for o in out]; print(k,d,'apex',hex(min(ys)),'start',hex(ys[0]),'dx',[(b[0]-a[0]) for a,b in zip(out,out[1:])], 'st',''.join(str(o[4][0]) for o in out))
