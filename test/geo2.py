import pickle
M=pickle.load(open('work/geo.pkl','rb'))
def tile(W,x,y):      # tile coordinates (8px)
    d,e=x&255,y&255
    # 200d: a=(swap d &0f | e&f0)>>1 -> df00
    v=((d>>4)|(e&0xf0))
    a=W[0xf00+(v>>1)]; carry=v&1
    a=(a-1)&255
    if a==0xff: return 0xff
    bc=(a<<7); 
    m=(((e>>4|e<<4)&0xe0)|(d&0x1e))>>1
    r=W[(bc+m)&0xfff]
    return W[0xc00+r*4+((d&1)|((e*2)&2))]
def attr(W,x,y): return W[0xe00+tile(W,x,y)]
if __name__=='__main__':
    for s,(W,c,l) in M.items():
        n=[]
        for y in range(3,0x90):
            for x in range(1,255):
                f=attr(W,x,y+2); 
                if tile(W,x,y+2)==255 or tile(W,x,y-2)==255: continue
                if f&1 and not any(attr(W,x,y+k)&2 for k in(-1,0,1)) and not attr(W,x,y-1)&3 and attr(W,x,y-2)&3: n.append((x,y,f,attr(W,x,y-2)))
        en=[i for i in range(32) if W[0x700+i*8+1:0x700+i*8+3]!=[0,0]]
        print(s,'cam',[hex(v) for v in c],'low spots',len(n),[(hex(a),hex(b),hex(f),t) for a,b,f,t in n][:14],'spawn entries',len(en))
