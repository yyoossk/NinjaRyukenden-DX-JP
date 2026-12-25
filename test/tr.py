import sys,os; sys.path.insert(0,'sameboy-harness/python')
from gr import GR; from gbtools import frames; import numpy as np; from PIL import Image,ImageDraw
def sheet(rgb,out,skip,cols=12,maxn=84):
    fr=frames(rgb); u=[0]
    for i in range(1,len(fr)):
        if np.abs(fr[i].astype(int)-fr[u[-1]]).sum()>skip: u.append(i)
    u=u[:maxn]; S=Image.new('RGB',(cols*110,((len(u)+cols-1)//cols)*108),'white'); d=ImageDraw.Draw(S)
    for k,i in enumerate(u):
        S.paste(Image.fromarray(fr[i]).resize((107,96),0),(k%cols*110,k//cols*108+11)); d.text((k%cols*110,k//cols*108),str(i),fill='black')
    S.save(out); return len(u)
def intro(rom,tag,t0,n):
    g=GR(rom); g.wait(t0); p='/dev/shm/tr'+tag; g.rec(p); g.wait(n); g.stop(); g.close(); return p+'.rgb'
def end(rom,tag,st,t0,n):
    g=GR(rom,state='work/%s.st'%st)
    for a,v in ((0xc070,17),(0xc071,17),(0xc09c,2),(0xc093,1),(0xc09b,6),(0xc001,4),(0xc003,0),(0xc002,3)): g.poke(a,v)
    g.wait(500); g.poke(0xc003,0); g.poke(0xc002,0); g.poke(0xc001,6); g.wait(t0); p='/dev/shm/tr'+tag; g.rec(p); g.wait(n); g.stop(); g.close(); return p+'.rgb'
if __name__=='__main__':
    print(sheet(end('in/dx.gbc','e','d',1440,260),'work/t_end.png',60000))
