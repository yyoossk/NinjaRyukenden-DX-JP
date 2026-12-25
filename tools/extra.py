# --- JP specific parts, exec'd by build.py (r, O, x, j available)
from lz import tab,dec
def put(b,a,bs): o=O(b,a); r[o:o+len(bs)]=bytes(bs)
# 1) title logo : JP art recoloured with the DX logo palettes
G=bytearray(dec(j,*tab(j,1))[0])
def getp(X,Y): t=((Y>>3)*16+(X>>3))*16+2*(Y&7); k=7-(X&7); return (G[t]>>k&1)|((G[t+1]>>k&1)<<1)
art=[[getp(X,Y) for X in range(128)] for Y in range(48)]
new=[[0]*128 for _ in range(48)]
def ramp(y,y0,y1,X):      # 1..3 with a checker dither between steps
    f=1+2.0*(y-y0)/max(1,(y1-y0)); i=int(f); d=f-i
    if d>0.66: i+=1
    elif d>0.33: i+=(X+y)&1
    return min(3,max(1,i))
for Y in range(32):
    for X in range(128):
        if art[Y][X] in(1,2): new[Y][X]=3 if X<48 else (ramp(Y,1,15,X) if Y<16 else ramp(Y,16,29,X))
for Y in range(32,48):
    for X in range(128):
        c=art[Y][X]
        if c==3 and Y>=34 and X<112: 
            new[Y][X]=(2 if Y<37 or (Y==37 and (X&1)) else 3) if Y<40 else (2 if Y<42 or (Y==42 and (X&1)) else 3)
        elif c in(1,2) and Y>=34: new[Y][X]=1
        elif c==3 and Y>=34: new[Y][X]=3           # TM
        elif c==3 and Y<34: new[Y][X]=0
DX=["1111...11..11","11.11..11..11","11..11..1111.","11..11...11..","11..11..1111.","11.11..11..11","1111...11..11"]
for Y in range(8,15):
    if art[Y][47] in (1,2):
        for X in (48,49): new[Y][X]=0
for a_,l in enumerate(DX):
    for b_,c in enumerate(l):
        if c=='1': new[32+a_][113+b_]=3
for Y in range(48):
    for X in range(128):
        t=((Y>>3)*16+(X>>3))*16+2*(Y&7); k=7-(X&7)
        for p in (0,1): G[t+p]=G[t+p]&~(1<<k)|((new[Y][X]>>p&1)<<k)
put(0x13,0x5926,G)
def fill(hl,a,h,w): return [0x21,hl&255,hl>>8,0x3e,a,1,w,h,0xcd,0xe8,0x78]
c=[0x21,0x26,0x59,1,0,8,0xcd,0xb8,0x78,0x3e,0x17,0xcd,0xbe,0x78,0xcd,0,0x79]
c+=fill(0x9842,0,4,6)+fill(0x9848,1,2,10)+fill(0x9888,2,2,10)+fill(0x98c2,4,1,14)+fill(0x98e2,5,1,14)+fill(0x98d0,6,2,2)+fill(0x9960,7,7,20)
c+=[0xc3,0xfb,0x78]; assert len(c)<=0x5926-0x58ba,len(c)
put(0x13,0x58ba,c)
# skyline colour (index 1 of palettes 4,5) for every fade level
for b in range(0xb,0x12):
    base=0x17; q=O(b,0x421a+2*base); o=O(b,r[q]|r[q+1]<<8)
    if o//0x4000!=b: continue
    ref=r[o+3*8+6]|r[o+3*8+7]<<8    # brightness guide: green text (10b030 at full)
    f=(ref>>5&31)/22.0
    col=[min(31,round(v*f)) for v in (4,9,16)]
    for p in (4,5): w=col[0]|col[1]<<5|col[2]<<10; r[o+p*8+2]=w&255; r[o+p*8+3]=w>>8
    print('fade %02x'%b,round(f,2))
# 2) set 1f = JP opening font : the overseas version loads set 00 here, whose hook also resets the attributes
#   same three-step shading as the overseas DX font
c=[0x21,0,0xc8,6,0x80, 0xaf,0x23,0x22,0x23,0x22,0x23,0x22,0x77,0x11,10,0,0x19,5,0x20,0xf2, 0x3e,0x14,0xcd,0xbe,0x78,0xcd,0,0x79,0x21,0,0x98,0x3e,7,1,0x14,0x12,0xcd,0xe8,0x78,0xc3,0xfb,0x78]
put(0x13,0x7a10,[0x13,0x13,0x7a]+c)
put(0x13,0x4000+2*0x1f,[0x10,0x7a])
# 3) DX bug : ending sky attributes were written without waiting for VRAM (black band above Ryu)
c=[0x21,0x20,0x9a,6,0x30, 0xf3,0x3e,1,0xe0,0x4f,0xcd,0xf9,0x1f,0x3e,7,0x22,0x22,0x22,0x22,0xaf,0xe0,0x4f,0xfb,5,0x20,0xeb,0xc3,0xe5,0x19]
put(0,0x2e94,c+[0]*(0x2f32-0x2e94-len(c)))
# 4) "Game Boy Color only" screen in Japanese (tools/dmgscr.py)
put(9,0x7140,open('work/dmg_tiles.bin','rb').read()[:0x8000-0x7140]); put(9,0x6f00,open('work/dmg_map.bin','rb').read())
# ---- fixes for bugs of the original game ----
def sect(a,old,new):
    assert bytes(r[O(a>>16,a&0xffff):O(a>>16,a&0xffff)+len(old)])==bytes(old),hex(a); put(a>>16,a&0xffff,new)
FR=0x2f80
def add(code):
    global FR
    a=FR; assert all(v==0xff for v in r[a:a+len(code)]); put(0,a,code); FR+=len(code); return a
if os.environ.get('NOFIX')!='1':
    # 5) one-tick stop on every landing: X was moved after Y, while the feet were already inside the floor
    sect(0x2282,[0xcd,0x74,0x28,0xcd,0x1c,0x28],[0xcd,0x1c,0x28,0xcd,0x74,0x28])
    # 6) picking an item up while being knocked back cancelled the damage
    a=add([0xfa,0x94,0xc0,0xb7,0xc0,0x3e,0x18,0xea,0x95,0xc0,0xc9])
    sect(0x141c3,[0x3e,0x18,0xea,0x95,0xc0],[0xcd,a&255,a>>8,0,0])
    # 7) objects without a spawn slot ($ff) overwrote the flags of spawn slot 31 when they vanished
    a=add([0xf0,0xb8,0xfe,0xff,0xc8,0x87,0x87,0x87,0x6f,0x26,0xd7,0x7e,0xcb,0x87,0xcb,0xcf,0x77,0xc9])
    sect(0x1693,[0xf0,0xb8,0x87,0x87,0x87,0x6f,0x26,0xd7,0x7e,0xcb,0x87,0xcb,0xcf,0x77],[0xcd,a&255,a>>8]+[0]*11)
def asm(items):
    """bytes + ('L',name) labels + ('jr'|'z'|'nz'|'c'|'nc',name) relative jumps"""
    op={'jr':0x18,'nz':0x20,'z':0x28,'nc':0x30,'c':0x38}; pos=0; lab={}
    for i in items:
        if isinstance(i,tuple):
            if i[0]=='L': lab[i[1]]=pos
            else: pos+=2
        else: pos+=1
    out=[]
    for i in items:
        if isinstance(i,tuple):
            if i[0]!='L': d=lab[i[1]]-(len(out)+2); assert -128<=d<128; out+=[op[i[0]],d&255]
        else: out.append(i)
    return out
def C(a): return [0xcd,a&255,a>>8]
if os.environ.get('NOFIX')!='1' and os.environ.get('NOFIX')!='2':
    # 8) speed $80 (= minus zero) counted as "moving left" and restarted the animation:
    #    the flip up onto a platform with LEFT held lasted longer and went higher
    a=add([0xf0,0xcc,0xfe,0x80,0x20,1,0xaf,0xe6,0x80,0xb0,0xc9])
    sect(0x28be,[0xf0,0xcc,0xe6,0x80,0xb0],C(a)+[0,0])
    # 9) standing up while the body is still half under a low ceiling
    a=add(asm(C(0x29ed)+[0xe6,3,0xc0, 1,0,0xff,0x11,0x80,0xff]+C(0x2a7e)+[0xe6,2,0xc0, 1,0xe0,0,0x11,0x80,0xff]+C(0x2a7e)+[0xe6,2,0xc9]))
    sect(0x24ab,[0xcd,0xed,0x29,0xe6,3],C(a)+[0,0])
    # 10) sinking into walls / corners : stop exactly at the wall
    sr=add([0xf0,0xc9,0xfe,0x20,0xd8,0xfe,0x91,0xd0,0xaf,0xe0,0xc9,0xc9])                      # pushed out to the left
    sl=add([0xf0,0xc9,0xfe,0x90,0xd8,0xaf,0xe0,0xc9,0xf0,0xc8,0x3c,0xe0,0xc8,0xc9])            # pushed out to the right
    J=lambda a:[0xc3,a&255,a>>8]
    R_=add(asm(C(0x2a31)+[0xcb,0x4f,0xc8]+J(sr))); L_=add(asm(C(0x2a04)+[0xcb,0x4f,0xc8]+J(sl)))
    wx=add(asm([0xf0,0xc9,0xf5]+C(0x281c)+[0xc1,0xf0,0xc9,0xb8,0xc8,0xf0,0xcc,0xcb,0x7f,('nz','l')]+J(R_)+[('L','l')]+J(L_)))
    wy=add(asm(C(0x2874)+[0xfa,0x81,0xc0,0x3d,0xc0]+C(0x2987)+[0xcb,0x47,0xc0]+C(0x29ba)+[0xe6,2,0xc0]+C(R_)+J(L_)))
    sect(0x2282,C(0x281c)+C(0x2874),C(wx)+C(wy))
print('free bank0 from %04x'%FR)
if os.environ.get('NOFIX') not in('1','2'):
    # 11) aim table: wrong values for targets one row below / straight below (mirrored half of the table is right)
    for i,old,new in((0x12,0x28,0x18),(0x13,0x28,0x10),(0x14,0x28,0x10),(0x20,0x28,0x38)): sect(0x1bf9+i,[old],[new])
    #     stage 4 boss: a dive aimed level or upwards never reached the floor, so he never came back
    a=add(asm([0xcb,0x7f,('nz','f'),0xfe,0x10,('nc','k'),('L','f'),0x3e,0x10,('L','k'),0xe0,0xb6,0x7a,0xe0,0xb5,0xc9]))
    sect(0x15b6e,[0xe0,0xb6,0x7a,0xe0,0xb5],C(a)+[0,0])
    # 12) being pushed while knocked back ignored walls
    a=add(asm([0xf0,0xcd,0xb7,('z','e'),0xfa,0x81,0xc0,0x3d,('z','e')]+C(R_)+C(L_)+[('L','e'),0xf0,0xca,0x67,0xc9]))
    sect(0x2300,[0xf0,0xca,0x67],C(a))
    print('free bank0 from %04x'%FR)
if os.environ.get('NOFIX')!='1' and os.environ.get('NOFIX')!='2':
    # 13) sound test : START+SELECT jumped to an unfinished sprite viewer without any way back (freeze, see TCRF)
    sect(0x26cb9,[0x20,0x05],[0x18,0x05])
