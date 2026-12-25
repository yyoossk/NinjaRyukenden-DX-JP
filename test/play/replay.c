// replays an .inp from power-on on a clean emulator with rendering; log + screenshots. replay ROM BOOT IN OUTDIR step
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <Core/gb.h>
static uint32_t px[256*224];static int v;static void vb(GB_gameboy_t*g,GB_vblank_type_t t){v=1;}static uint32_t enc(GB_gameboy_t*g,uint8_t r,uint8_t q,uint8_t b){return r<<16|q<<8|b;}static void lg(GB_gameboy_t*g,const char*s,GB_log_attributes_t a){}static char*ni(GB_gameboy_t*g){return 0;}
#define W(a) (g->ram[(a)-0xc000])
#define H(a) (g->hram[(a)-0xff80])
int main(int c,char**a){ GB_random_set_enabled(false); GB_gameboy_t*g=GB_alloc();GB_init(g,GB_MODEL_CGB_E);GB_load_boot_rom(g,a[2]);GB_load_rom(g,a[1]);GB_set_vblank_callback(g,vb);GB_set_rgb_encode_callback(g,enc);GB_set_color_correction_mode(g,GB_COLOR_CORRECTION_DISABLED);GB_set_pixels_output(g,px);GB_set_log_callback(g,lg);GB_set_async_input_callback(g,ni);GB_set_input_callback(g,ni);GB_set_turbo_mode(g,true,true);
 FILE*f=fopen(a[3],"rb");char n[300];int step=atoi(a[5]);int k,fr=0,lm=-1,la=-1,cnt=0,bad=0,still=0;
 int total=0; int px0=-1,py0=-1; int minsp=0xffff; int mism=0;
 for(;;fr++){ k=fgetc(f); if(k<0){ if(cnt++>(c>7?atoi(a[7]):14000)) break; k=0; }
  if(W(0xc001)==4&&W(0xc002)==10){ if(W(0xc095)<3) W(0xc095)=3; if(W(0xc09b)) W(0xc09b)=6; }
  for(int i=0;i<8;i++) GB_set_key_state(g,i,(k>>i)&1); v=0; while(!v){GB_run(g); int sp=g->registers[GB_REGISTER_SP]; if(sp>0xc000&&sp<0xe000&&sp<minsp) minsp=sp;}
  int m=W(0xc001)*100+W(0xc002), ar=W(0xc070);
  if(m!=lm||ar!=la){ printf("%6d %5.1fs mode %d/%d area %d life %d lives %d nin %d\n",fr,fr/59.73,W(0xc001),W(0xc002),ar,W(0xc09b),W(0xc09c),W(0xc093)); lm=m;la=ar; }
  if(m==410){ int s=0,e=0,q=0; for(int i=0;i<128;i+=16) s+=!!W(0xc280+i); for(int i=0;i<256;i+=32) e+=!!W(0xc400+i); for(int i=0;i<256;i+=16) q+=!!W(0xc300+i); if(s!=H(0xfffc)||e!=H(0xfffd)||q!=H(0xfffe)) mism++; else { if(mism>20) printf("  counter mismatch %d frames at %d\n",mism,fr); mism=0; } }
  int skipto=c>8?atoi(a[8]):0; if(fr<skipto){ GB_set_rendering_disabled(g,fr<skipto-3); continue; }
  if(c>6&&fr%step==0){ printf("%d",fr); for(int i=0;i<256;i+=32) if(W(0xc400+i)){printf(" ["); for(int j=0;j<24;j++) printf("%02x",W(0xc400+i+j)); printf("]");} printf(" c1c0 %02x%02x.. c8:%02x%02x%02x%02x%02x inv %02x\n",W(0xc1c0),W(0xc1c1),W(0xc1c8),W(0xc1c9),W(0xc1ca),W(0xc1cb),W(0xc1cc),W(0xc095)); }
  if(fr%step==0){ snprintf(n,300,"%s/%06d.ppm",a[4],fr); FILE*o=fopen(n,"wb"); fprintf(o,"P6 160 144 255\n"); for(int i=0;i<160*144;i++){uint8_t z[3]={px[i]>>16,px[i]>>8,px[i]};fwrite(z,1,3,o);} fclose(o);} }
 printf("c0a4 %02x ",W(0xc0a4)); printf("end %d mode %d/%d pc %04x minsp %04x\n",fr,W(0xc001),W(0xc002),g->pc,minsp); }
