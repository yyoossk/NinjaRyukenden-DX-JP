// Automatic play-through from power-on: beam search over random key presses with save states (invincible, no warp).
// play ROM BOOT OUT.inp seed maxframes  ->  OUT.inp = one byte of keys per frame
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <Core/gb.h>
#define SEG 32
#define P 14
#define CH 4
#define T 2
static size_t SZ;
typedef struct { uint8_t *st; int parent; uint8_t keys[SEG]; double sc; int cell; int alive; } Node;
static GB_gameboy_t *gb[T]; static uint32_t px[T][256*224]; static int vb[T];
static void v0(GB_gameboy_t*g,GB_vblank_type_t t){vb[0]=1;} static void v1(GB_gameboy_t*g,GB_vblank_type_t t){vb[1]=1;}
static uint32_t enc(GB_gameboy_t*g,uint8_t r,uint8_t gg,uint8_t b){return r<<16|gg<<8|b;}
static void lg(GB_gameboy_t*g,const char*s,GB_log_attributes_t a){} static char*ni(GB_gameboy_t*g){return 0;}
#define W(g,a) ((g)->ram[(a)-0xc000])
#define H(g,a) ((g)->hram[(a)-0xff80])
static void frame(int t,uint8_t k){ GB_gameboy_t*g=gb[t];
  if(W(g,0xc001)==4&&W(g,0xc002)==10){ if(W(g,0xc095)<3) W(g,0xc095)=3; if(W(g,0xc09b)) W(g,0xc09b)=6; }
  for(int i=0;i<8;i++) GB_set_key_state(g,i,(k>>i)&1); vb[t]=0; while(!vb[t]) GB_run(g); }
enum{R=1<<GB_KEY_RIGHT,L=1<<GB_KEY_LEFT,U=1<<GB_KEY_UP,D=1<<GB_KEY_DOWN,A=1<<GB_KEY_A,B=1<<GB_KEY_B,ST=1<<GB_KEY_START};
static int isb(int t){return t==0x17||t==0x32||t==0x2f||t==0x3d;}
static int bosshp(GB_gameboy_t*g,int*n,int*dist){ int s=0;*n=0;*dist=0; int rx=H(g,0xffc8); for(int i=0;i<256;i+=32){uint8_t*o=&W(g,0xc400+i); if(!o[0]||!isb(o[1]))continue; if((o[0]&2)&&W(g,0xc095)>0x20){*n=-1;return 0;} if(o[17]<200){s+=o[17]+1;++*n;*dist=abs(o[8]-rx);} } return s; }
static int bossroom(int a){return a==2||a==7||a==11||a==15;}
static uint16_t F[19][256][256];
static double score(GB_gameboy_t*g,int*cell,int*alive){
  int m=W(g,0xc001),s=W(g,0xc002),a=W(g,0xc070); *alive=1; *cell=-1;
  if(m==6||m>=20) return 1e9;
  if(m==4&&(s==14||s==3||s==15)) {*alive=0; return -1e9;}
  if(m==1||m==0) return 0;
  int stg=a>>2; double b=a*1e5;
  if(m!=4||s!=10) return b-500;          // between areas
  int x=H(g,0xffc8)<<8|H(g,0xffc9), y=H(g,0xffca)<<8|H(g,0xffcb); if(!W(g,0xc09b)) {*alive=0; return -1e9;}
  int n,ds,hp=bosshp(g,&n,&ds); int air=!(W(g,0xc081)==0||W(g,0xc081)==2||W(g,0xc081)==3); *cell=(x>>8)<<8|(y>>8)|air<<16;
  int ph=0;
  if(a==18){ int cy=H(g,0xffee); uint8_t bs=0; int seen=0; for(int i=0;i<256;i+=32){uint8_t*o=&W(g,0xc400+i); if(o[0]&&o[1]==0x45){seen=1;bs=o[2]; hp=o[17]<200?o[17]:0; ds=abs(o[8]-(x>>8)); ph=bs>=8?2:o[22]==0xff?1:0;}}
    double r=b+ (256-cy)*20; if(!seen) return r - abs((x>>5)-0x152)*4; if(bs>=16) return b+90000; return b+20000+ph*20000-hp*200-ds*2; }
  if(a==15&&!W(g,0xc1c0)&&n>=0){ int bs=0; for(int i=0;i<256;i+=32){uint8_t*o=&W(g,0xc400+i); if(o[0]&&o[1]==0x3d) bs=o[2];} int e=bs>=4&&bs<=10; return b+20000-hp*200+(e?3000-ds*20:-abs((x>>8)-0xa8)*3); }
  if(bossroom(a)){ if(W(g,0xc1c0)) return b+90000; if(n<0) return b+60000+W(g,0xffff&0xc001)*0; return b+20000-(n?hp:128)*200-ds*3; }
  int d=65535; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ int q=F[a][((y>>8)+j)&255][((x>>8)+i)&255]; if(q<65535&&q+abs(i)+abs(j)<d) d=q+abs(i)+abs(j);} return d<65535? b+40000-d*16-(air?20:0) : b+20000; }
static Node cur[P],nx[P*CH]; static double fps; static int job; static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER;
static int NC; static unsigned seedb;
static void genkeys(uint8_t*k,unsigned*rs,uint8_t last){ static const uint8_t M[]={R,R,R,R,R|A,R|A,R|A,R|A,L,L|A,A,U|A,D,D|A,R|U,L|U,R|D,0,L,L|A,U,R|A|U};
  int w=rand_r(rs)%10; if(w<3){ int ja=rand_r(rs)%SEG, jl=w==0?4+rand_r(rs)%16:0; for(int j=0;j<SEG;j++) k[j]=R|((jl&&j>=ja&&j<ja+jl)?A:0); return; }
  int i=0; uint8_t c=last; if(rand_r(rs)%3) c=M[rand_r(rs)%22]; int atk=rand_r(rs)%3;
  while(i<SEG){ int d=4+rand_r(rs)%22; d&=~1; for(int j=0;j<d&&i<SEG;j++,i++){ uint8_t q=c; if(atk&&((i>>2)&1)) q|=B; k[i]=q; } c=M[rand_r(rs)%22]; } }
static void*wk(void*pv){ int t=(long)pv; for(;;){ pthread_mutex_lock(&mu); int j=job++; pthread_mutex_unlock(&mu); if(j>=NC) return 0; Node*n=&nx[j]; 
  GB_load_state_from_buffer(gb[t],cur[n->parent].st,SZ); int ok=1; for(int i=0;i<SEG;i++){ frame(t,n->keys[i]); if(W(gb[t],0xc001)==4&&(W(gb[t],0xc002)==14||(W(gb[t],0xc002)==10&&!W(gb[t],0xc09b)))){ok=0;break;} }
  n->sc=score(gb[t],&n->cell,&n->alive); if(!ok){n->alive=0;n->sc=-1e9;} else GB_save_state_to_buffer(gb[t],n->st); } }
#define RN 24
static uint8_t*ring[RN][P]; static int rh[RN][P],rn[RN],rtop,fails;
typedef struct{int par;uint8_t k[SEG];}Hist; static Hist*hist; 
static void dump(const char*fn,uint8_t*pre,int np,int h0){ int len=0; for(int h=h0;h>=0;h=hist[h].par) len++; int*ch=malloc(4*(len+1)); int q=len; for(int h=h0;h>=0;h=hist[h].par) ch[--q]=h; FILE*f=fopen(fn,"wb"); fwrite(pre,1,np,f); for(int i=0;i<len;i++) fwrite(hist[ch[i]].k,1,SEG,f); fclose(f); free(ch);}
int main(int c,char**v){ int maxf=atoi(v[5]); seedb=atoi(v[4]); unsigned rs=seedb; {FILE*z=fopen("run/field.bin","rb"); fread(F,1,sizeof F,z); fclose(z);}
  for(int t=0;t<T;t++){ GB_random_set_enabled(false); gb[t]=GB_alloc(); GB_init(gb[t],GB_MODEL_CGB_E); GB_load_boot_rom(gb[t],v[2]); GB_load_rom(gb[t],v[1]); GB_set_vblank_callback(gb[t],t?v1:v0); GB_set_rgb_encode_callback(gb[t],enc); GB_set_pixels_output(gb[t],px[t]); GB_set_log_callback(gb[t],lg); GB_set_async_input_callback(gb[t],ni); GB_set_input_callback(gb[t],ni); GB_set_turbo_mode(gb[t],true,true); GB_set_rendering_disabled(gb[t],true); }
  uint8_t *pre=calloc(1,20000); int np=0; while(np<4400){ frame(0,0); pre[np++]=0; } for(int i=0;i<8;i++){frame(0,ST);pre[np++]=ST;} while(!(W(gb[0],0xc001)==4&&W(gb[0],0xc002)==10)&&np<9000){frame(0,0);pre[np++]=0;}
  if(c>6){ np=0; free(pre); pre=calloc(1,300000); GB_reset(gb[0]); } if(c>6){ GB_free(gb[0]); GB_init(gb[0],GB_MODEL_CGB_E); GB_load_boot_rom(gb[0],v[2]); GB_load_rom(gb[0],v[1]); GB_set_vblank_callback(gb[0],v0); GB_set_rgb_encode_callback(gb[0],enc); GB_set_pixels_output(gb[0],px[0]); GB_set_log_callback(gb[0],lg); GB_set_async_input_callback(gb[0],ni); GB_set_input_callback(gb[0],ni); GB_set_turbo_mode(gb[0],true,true); GB_set_rendering_disabled(gb[0],true); FILE*z=fopen(v[6],"rb"); int k; while((k=fgetc(z))>=0){frame(0,k);pre[np++]=k;} fclose(z);}
  fprintf(stderr,"start %d mode %d %d area %d\n",np,W(gb[0],0xc001),W(gb[0],0xc002),W(gb[0],0xc070));
  SZ=GB_get_save_state_size(gb[0]); for(int i=0;i<P;i++) cur[i].st=malloc(SZ); for(int i=0;i<P*CH;i++) nx[i].st=malloc(SZ);
  GB_save_state_to_buffer(gb[0],cur[0].st); int n=1; int G=maxf/SEG; hist=malloc(sizeof(Hist)*(size_t)G*P); int idx[P]={0}; int hn=0; int win=-1; int la=-1; int gi; double best=0;int since=0; double bmax=-1e9;
  int hid[P]; hid[0]=-1;
  for(gi=0;gi<G;gi++){ NC=0; int per=(P*CH)/n; int playing=0; for(int i=0;i<n;i++){ int m; GB_load_state_from_buffer(gb[0],cur[i].st,SZ); m=W(gb[0],0xc001)==4&&W(gb[0],0xc002)==10; playing|=m; int q=m?per:1; for(int j=0;j<q;j++){ Node*z=&nx[NC++]; z->parent=i; uint8_t last=hid[i]>=0?hist[hid[i]].k[SEG-1]&~B:R; if(m) genkeys(z->keys,&rs,last); else memset(z->keys,0,SEG);} }
    job=0; pthread_t th[T]; for(long t=0;t<T;t++) pthread_create(&th[t],0,wk,(void*)t); for(int t=0;t<T;t++) pthread_join(th[t],0);
    // select: best first, at most 2 per cell
    static int used[P*CH]; memset(used,0,sizeof used); int sel[P],ns=0; 
    while(ns<P){ int b=-1; for(int i=0;i<NC;i++) if(!used[i]&&nx[i].alive){ int same=0; if(nx[i].cell>=0) for(int j=0;j<ns;j++) same+=nx[sel[j]].cell==nx[i].cell; else for(int j=0;j<ns;j++) same+=2*(nx[sel[j]].cell<0); if(same>=2) continue; if(b<0||nx[i].sc>nx[b].sc) b=i; } if(b<0) break; used[b]=1; sel[ns++]=b; }
    if(!ns){ static int lastd=-99,depth=0; if(gi-lastd>40) depth=0; lastd=gi; depth+=2; if(depth>RN-1) depth=RN-1; int r=rtop-depth; if(r<0) r=0; fprintf(stderr,"all dead at gen %d: back %d\n",gi,depth); r%=RN; n=rn[r]; for(int j=0;j<n;j++){ memcpy(cur[j].st,ring[r][j],SZ); hid[j]=rh[r][j]; cur[j].sc=0; } if(++fails>400) break; rtop=rtop-depth<1?1:rtop-depth; continue; }
    int nh[P]; for(int j=0;j<ns;j++){ Hist*h=&hist[hn]; h->par=hid[nx[sel[j]].parent]; memcpy(h->k,nx[sel[j]].keys,SEG); nh[j]=hn++; }
    for(int j=0;j<ns;j++){ uint8_t*t=cur[j].st; cur[j].st=nx[sel[j]].st; nx[sel[j]].st=t; hid[j]=nh[j]; cur[j].sc=nx[sel[j]].sc; } n=ns; if(gi%3==0){ int r=rtop++%RN; rn[r]=n; for(int j=0;j<n;j++){ if(!ring[r][j]) ring[r][j]=malloc(SZ); memcpy(ring[r][j],cur[j].st,SZ); rh[r][j]=hid[j]; } }
    if(cur[0].sc>bmax){bmax=cur[0].sc;since=0;} else since++;
    if(gi%25==0||cur[0].sc>=1e9){ GB_load_state_from_buffer(gb[0],cur[0].st,SZ); GB_gameboy_t*g=gb[0]; int q,w; fprintf(stderr,"f%d area %d mode %d %d x%02x y%02x hp%d score %.0f n%d since%d\n",np+gi*SEG,W(g,0xc070),W(g,0xc001),W(g,0xc002),H(g,0xffc8),H(g,0xffca),bosshp(g,&q,&w),cur[0].sc,n,since); 
      dump(v[3],pre,np,hid[0]); }
    if(cur[0].sc>=1e9){win=gi;break;} if(since>250){fprintf(stderr,"stuck\n");break;} }
  dump(v[3],pre,np,hid[0]); int len=gi; fprintf(stderr,"%s frames %d\n",win>=0?"REACHED ENDING":"not finished",np+len*SEG); return win<0; }
