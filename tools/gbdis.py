import sys
R=['b','c','d','e','h','l','[hl]','a'];RP=['bc','de','hl','sp'];RA=['bc','de','hl','af'];CC=['nz','z','nc','c']
AL=['add','adc','sub','sbc','and','xor','or','cp'];RO=['rlc','rrc','rl','rr','sla','sra','swap','srl']
def dis(d,o,pc):
    b=d[o];n=d[o+1] if o+1<len(d) else 0;w=n|((d[o+2] if o+2<len(d) else 0)<<8)
    x,y,z=b>>6,(b>>3)&7,b&7
    rel=(pc+2+(n-256 if n>127 else n))&0xffff
    if b==0xcb:
        x,y,z=n>>6,(n>>3)&7,n&7
        return 2,(RO[y] if x==0 else ['','bit','res','set'][x]+' %d,'%y)+' '+R[z]
    if x==1: return (1,'halt') if b==0x76 else (1,'ld %s,%s'%(R[y],R[z]))
    if x==2: return 1,'%s %s'%(AL[y],R[z])
    if x==0:
        if z==0:
            if y==0:return 1,'nop'
            if y==1:return 3,'ld [%04x],sp'%w
            if y==2:return 2,'stop'
            if y==3:return 2,'jr %04x'%rel
            return 2,'jr %s,%04x'%(CC[y-4],rel)
        if z==1:return (1,'add hl,'+RP[y>>1]) if y&1 else (3,'ld %s,%04x'%(RP[y>>1],w))
        if z==2:
            t=['[bc]','[de]','[hl+]','[hl-]'][y>>1];return 1,('ld a,'+t if y&1 else 'ld '+t+',a')
        if z==3:return 1,('dec ' if y&1 else 'inc ')+RP[y>>1]
        if z==4:return 1,'inc '+R[y]
        if z==5:return 1,'dec '+R[y]
        if z==6:return 2,'ld %s,%02x'%(R[y],n)
        return 1,['rlca','rrca','rla','rra','daa','cpl','scf','ccf'][y]
    if z==0:
        if y<4:return 1,'ret '+CC[y]
        return [(2,'ldh [ff%02x],a'%n),(2,'add sp,%02x'%n),(2,'ldh a,[ff%02x]'%n),(2,'ld hl,sp+%02x'%n)][y-4]
    if z==1:return (1,['ret','reti','jp hl','ld sp,hl'][y>>1]) if y&1 else (1,'pop '+RA[y>>1])
    if z==2:
        if y<4:return 3,'jp %s,%04x'%(CC[y],w)
        return [(1,'ld [ff00+c],a'),(3,'ld [%04x],a'%w),(1,'ld a,[ff00+c]'),(3,'ld a,[%04x]'%w)][y-4]
    if z==3:return {0:(3,'jp %04x'%w),6:(1,'di'),7:(1,'ei')}.get(y,(1,'db %02x'%b))
    if z==4:return (3,'call %s,%04x'%(CC[y],w)) if y<4 else (1,'db %02x'%b)
    if z==5:return (1,'push '+RA[y>>1]) if not y&1 else ((3,'call %04x'%w) if y==1 else (1,'db %02x'%b))
    if z==6:return 2,'%s %02x'%(AL[y],n)
    return 1,'rst %02x'%(y*8)
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read();bk=int(sys.argv[2],16);a=int(sys.argv[3],16);e=int(sys.argv[4],16)
    while a<e:
        o=a if a<0x4000 else bk*0x4000+a-0x4000
        n,t=dis(d,o,a);print('%02x:%04x %-7s %s'%(bk if a>=0x4000 else 0,a,d[o:o+n].hex(),t));a+=n
