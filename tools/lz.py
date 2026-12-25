j=open('in/jp.gb','rb').read(); x=open('in/dx.gbc','rb').read()
def off(b,a): return a if a<0x4000 else b*0x4000+a-0x4000
def dec(d,b,a):
    o=off(b,a); tbl=[v for v in d[o:o+7]]; n=d[o+7]<<8|d[o+8]; ln=d[o+9]<<8|d[o+10]
    # hl points at bytes after size; literals start at hl(after), bits at hl+bc
    lit=o+11; bits=lit+ln; out=bytearray(16)  # base window zeros
    st={'h':0,'e':0,'d':0}
    p=bits
    for _ in range(n):
        c=0
        while True:
            if st['e']&7==0: st['d']=d[p]; p+=1
            c+=1; st['e']=(st['e']+1)&255
            cy=st['d']>>7; st['d']=st['d']<<1&255
            if not cy: break
        c-=1  # ld bc,00ff; inc c per bit -> count of ones
        if c==0: v=d[lit]; lit+=1
        else: v=out[len(out)-1-(tbl[c-1])] if tbl[c-1]<len(out) else 0
        out.append(v)
    return bytes(out[16:]),p-o
def tab(d,i):
    o=0x1ed7+2*i; b=d[o]; k=d[o+1]; q=off(b,0x4000+2*k); return b,d[q]|d[q+1]<<8
def dxt(i):
    q=off(0x13,0x4000+2*i); a=x[q]|x[q+1]<<8; r=off(0x13,a); return x[r],x[r+1]|x[r+2]<<8
