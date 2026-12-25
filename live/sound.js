/* The live voice's sound, on the browser's audio thread. 'ear' turns the microphone into what ElevenLabs asks for. 'mouth' plays what
   comes back with the same treatment as deepen() in app/index.html, but as it arrives instead of a whole line at once */
class Ear extends AudioWorkletProcessor{
 constructor(){super();const q=this.q=sampleRate/16000,H=this.H=Math.ceil(12*Math.max(1,q)),f=.46/Math.max(1,q);   /* 48,000 to 16,000 a second, with everything that would fold back removed */
  this.K=Array.from({length:33},(_,p)=>{const k=new Float32Array(2*H);let s=0;for(let n=0;n<2*H;n++){const x=n-H+1-p/32,w=.5+.5*Math.cos(Math.PI*x/H);s+=k[n]=Math.abs(x)>=H?0:(x?Math.sin(2*Math.PI*f*x)/(Math.PI*x):2*f)*w}return k.map(v=>v/s)});
  this.x=new Float32Array(8192);this.w=0;this.t=H;this.o=new Int16Array(400);this.n=0}
 process([i]){const a=i[0];if(!a)return true;const{x,H,K}=this;for(const v of a)x[this.w++&8191]=v;
  for(;this.t+H<this.w;this.t+=this.q){const j=Math.floor(this.t),k=K[Math.round((this.t-j)*32)];let v=0;for(let n=0;n<2*H;n++)v+=x[j-H+1+n&8191]*k[n];
   this.o[this.n++]=Math.max(-1,Math.min(1,v))*32767;if(this.n==400){this.port.postMessage(this.o.buffer,[this.o.buffer]);this.o=new Int16Array(400);this.n=0}}   /* 25 ms at a time */
  return true}}
registerProcessor('ear',Ear);
const Q=2**21-1,M=16383,ECHO=[[.029,.5],[.043,.42],[.067,.34],[.097,.26],[.139,.18],[.191,.12]];
class Mouth extends AudioWorkletProcessor{
 constructor({processorOptions:o}={}){super();const sr=sampleRate,lp=f=>1-Math.exp(-2*Math.PI*f/sr),W=this.W=sr*.06|0;
  Object.assign(this,{q:new Float32Array(Q+1),w:0,r:0,step:.9*(o?.rate||24000)/sr,rate:o?.rate||24000,on:false,since:0,dry:1e9,said:false,last:0,i:0,y:new Float32Array(M+1),e:new Float32Array(M+1),win:Float32Array.from({length:W+1},(_,i)=>Math.sin(Math.PI*i/W)**2),a:0,b:0,l:0,h:0,m:ECHO.map(()=>0),d:ECHO.map(([t])=>sr*t|0),c4:lp(420),c2:lp(200),c:lp(45),cm:1-.65**(24000/sr),p:o?.peak||.8});
  this.port.onmessage=({data:d})=>{if(d.cut){this.r=Math.max(this.r,this.w-(d.keep||0));if(!d.keep)this.dry=sampleRate*.3}else{for(const v of new Int16Array(d))this.q[this.w++&Q]=v/32768;this.since=this.since||currentTime||1e-9}}}
 process(_,[[out]]){const{q,y,e,win,W,m,d}=this,g=10**(3/20)-1,half=W>>1,top=.92/Math.tanh(1.25);
  /* a tenth of a second in hand before he starts, so an uneven connection is not heard; less if no more has come */
  if(!this.on&&this.w-this.r>2&&(this.w-this.r>this.rate*.1||currentTime-this.since>.08))this.on=true;
  if(!this.on&&this.dry>sampleRate){this.tell(false);return true}   /* nothing to say and the room has gone quiet */
  for(let s=0;s<out.length;s++){const i=this.i++;let v;if(this.on&&this.w-this.r>2){const k=Math.floor(this.r),f=this.r-k;v=q[k&Q]*(1-f)+q[k+1&Q]*f;this.r+=this.step;this.dry=0}else{if(this.on){this.on=false;this.since=0}v=this.last*.995;this.dry++}this.last=v;
   y[i&M]=v;let u=0;for(let h=0;h<2;h++){const D=(i*.5+h*half)%W,k=i-D,j=Math.floor(k),f=k-j;if(j>=0)u+=(y[j&M]*(1-f)+(j<i?y[j+1&M]:v)*f)*win[D|0]}
   this.a+=this.c4*(u-this.a);this.b+=this.c4*(this.a-this.b);v+=this.b*.36;this.l+=this.c2*(v-this.l);e[i&M]=v+=this.l*g;
   for(let n=0;n<6;n++)if(i>=d[n]){m[n]+=this.cm*(e[i-d[n]&M]-m[n]);v+=m[n]*ECHO[n][1]*.12}
   this.h+=this.c*(v-this.h);v-=this.h;this.p=Math.max(this.p,Math.abs(v));out[s]=Math.tanh(v*1.1125/this.p)*top}
  this.tell(this.dry<sampleRate*.3);return true}
 tell(on){if(on!=this.said){this.said=on;this.port.postMessage(on)}}}
registerProcessor('mouth',Mouth);
