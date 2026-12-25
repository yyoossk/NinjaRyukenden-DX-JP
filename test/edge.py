from lab import *
for s in (0,2,7,9,11,15,17):
    for d in 'LR':
        g=start('work/nrd.gbc','n',s,'cgb'); g.cmd('render 0'); x=[]
        for i in range(260):
            g.down(d if i%30 else d+'A'); g.wait(2); g.up('A'); o=g.peek(0xffc8,2); x.append(o[0]<<8|o[1]); g.poke(0xc09b,6)
            if g.peek(0xc001,2)!=[4,10]: break
        sg=1 if d=='R' else -1; back=[(i,(b-a)*sg) for i,(a,b) in enumerate(zip(x,x[1:])) if (b-a)*sg<0 and not g.peek(0xc094,1)[0]]
        print(s,d,'end X',hex(x[-1]),'backward moves',back[:6]); g.close()
