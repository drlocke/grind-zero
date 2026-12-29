// How calm is the shown weight? Board C noise (0.075 g per sample at 90 SPS, measured), 60 runs.
#include <cstdio>
#include <cmath>
#include <random>
#include "ShownWeight.h"
int main(){ const float F=4195.7f; int dt=11; double chg[6]={0},T[6]={0},pk[6]={0},se[6]={0}; float setl=0,small=0,mx=0,lagm=0; int R=60, ns=0;
 for(int r=0;r<R;r++){ WeightFilter f; f.setFactor(F); f.setOffset(0); f.configure(90.9f); std::mt19937 g(r); std::normal_distribution<float> n(0,.075f);
  float shown=0; long last=0; float st=-1,sm=-1;
  ShownWeight sw;
  for(int ms=0;ms<60000;ms+=dt){ float t=ms/1000.f;
   float w= t<8?0: t<25?150: t<30?150.20f: t<50?150.20f+1.8f*(t-30)+.15f*sinf(t*9): 186.2f;
   if(t>=20&&t<20.15f) w+=.8f; // bump
   f.feed(lroundf((w+n(g))*F),ms); if(ms%22) continue; auto&o=f.out();
   shown=sw.update(o,true,ms);
   long d=lroundf(shown*100); int k= t<8?0:(t>=9.5f&&t<20)?1:(t>=20&&t<21.5f)?2:(t>=27&&t<30)?3:(t>31&&t<50)?4:t>52?5:-1;
   if(k>=0){ chg[k]+=d!=last; T[k]+=.022; se[k]=fmax(se[k],0); pk[k]=fmax(pk[k],fabs(shown-w)); }
   if(st<0&&t>=8&&fabsf(shown-150)<.05f) st=t-8; if(sm<0&&t>=25&&fabsf(shown-150.2f)<.05f) sm=t-25;
   if(k==4){lagm+=w-shown;ns++;}
   last=d; }
  setl+=st; small+=sm; mx=fmaxf(mx,st);} 
 const char*N[]={"empty from boot","150 g steady","bump 0.8g/150ms","after +0.2 g","shot 1.8 g/s","after shot"};
 for(int k=0;k<6;k++) printf("%-18s %6.2f number changes/s   worst error %.3f g\n",N[k],chg[k]/T[k],pk[k]);
 printf("settle to 0.05 g: %.2f s (max %.2f), +0.2 g step visible after %.2f s, mean lag in shot %.3f g\n",setl/R,mx,small/R,lagm/ns); }
