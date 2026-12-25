# test bench: builds blocks in the collision buffer ($d800) around Ryu
import sys; sys.path[:0]=['tools','test']
from jump import *
from geo2 import M
class Lab:
    def __init__(s,rom,st,m,stage=0):
        g=s.g=start(rom,st,stage,m); W=s.W=M[stage][0]
        g.wait(1); A=g.peek(0xde00,256); T=set(W[0xc00:0xe00])
        s.solid=[t for t in T if A[t]&3==3][0] if any(A[t]&3==3 for t in T) else [t for t in range(256) if A[t]&3==3][0]
        s.empty=[t for t in T if A[t]==0][0]
        s.o=g.peek(0xffc0,16); s.fy=s.o[10]+2      # floor row
        s.sync()
    def sync(s):   # stop on an even tick
        while s.g.peek(0xffe0,1)[0]&1: s.g.wait(1)
    def cell(s,x,y,t): s.g.poke(0xd800+((y&31)<<5)+(x&31),t)
    def box(s,x0,x1,y0,y1,t):
        for x in range(x0,x1+1):
            for y in range(y0,y1+1): s.cell(x,y,t)
    def clear(s,x0=0,x1=22,up=9):
        cx=s.g.peek(0xffec,1)[0]
        s.box(cx+x0,cx+x1,s.fy-up,s.fy-1,s.empty); s.box(cx+x0,cx+x1,s.fy,s.fy,s.solid)
    def put(s,X,Y=None):
        s.g.poke(0xffc8,X>>8); s.g.poke(0xffc9,X&255); Y=(s.fy-2)<<8 if Y is None else Y
        s.g.poke(0xffca,Y>>8); s.g.poke(0xffcb,Y&255)
    def nomon(s):
        for i in range(8): s.g.poke(0xc400+i*32,0)
        s.g.poke(0xfffd,8)      # no spawns
    def st(s):
        o=s.g.peek(0xffc8,8); return o[0]<<8|o[1],o[2]<<8|o[3],s.g.peek(0xc081,1)[0],o[4],o[6]
    def tick(s): s.g.wait(2); return s.st()
