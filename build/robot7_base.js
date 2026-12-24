/* unpack BODY into two typed arrays sets; mirrored parts are duplicated here */
async function unpackBody(BODY){
 const {v,t,l,d}=BODY,bin=Uint8Array.from(atob(d),c=>c.charCodeAt(0)),raw=new Uint8Array(await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());let o=0;
 const planes=(n,b,A)=>{const out=new Uint8Array(n*b);for(let k=0;k<b;k++)for(let i=0;i<n;i++)out[i*b+k]=raw[o+k*n+i];o+=n*b;return new A(out.buffer)};
 const cols=(n,c,A)=>{const out=new A(n*c),s=new A(raw.buffer,o,n*c);for(let k=0;k<c;k++)for(let i=0;i<n;i++)out[i*c+k]=s[k*n+i];o+=n*c;return out};
 const P=planes(v*3,2,Int16Array),N=cols(v,3,Int8Array),UV=planes(v*2,2,Int16Array),D=cols(v,3,Int8Array),M=cols(v,4,Uint8Array),I=planes(t*3,4,Uint32Array),LP=planes(l*3,2,Int16Array),LD=cols(l,3,Int8Array),LM=cols(l,4,Uint8Array);
 let a=0;for(let i=0;i<I.length;i++){const z=I[i];a+=(z>>>1)^-(z&1);I[i]=a}
 const dup=(P,arr,M,n)=>{const map=new Int32Array(n).fill(-1);let c=n;for(let i=0;i<n;i++)if(M[i*4+3]&16)map[i]=c++;
  const big=(A,s,neg)=>{const O=new A.constructor(c*s);O.set(A);for(let i=0;i<n;i++)if(map[i]>=0)for(let k=0;k<s;k++)O[map[i]*s+k]=neg&&k==0?-A[i*s]:A[i*s+k];return O};
  const m=big(M,4);for(let i=3;i<m.length;i+=4)m[i]&=15;return{map,P:big(P,3,1),A:arr.map(([A,s,g])=>big(A,s,g)),M:m}};
 const V=dup(P,[[N,3,1],[UV,2,0],[D,3,1]],M,v),W=dup(LP,[[LD,3,1]],LM,l);
 const J=[];for(let i=0;i<I.length;i+=3)if(V.map[I[i]]>=0&&V.map[I[i+1]]>=0&&V.map[I[i+2]]>=0)J.push(V.map[I[i]],V.map[I[i+2]],V.map[I[i+1]]);
 const idx=new Uint32Array(I.length+J.length);idx.set(I);idx.set(J,I.length);
 return{pos:V.P,nor:V.A[0],uv:V.A[1],dir:V.A[2],m:V.M,idx,lpos:W.P,ldir:W.A[0],lm:W.M}
}
/* Sentinel as a hologram. One mesh lit in the shader, with his thoughts drawn inside the skull. Needs THREE r128 and the data in body.json. */
async function makeRobot(canvas,opt){
 const T=THREE,G=await unpackBody(opt.data),still=opt.still,ren=new T.WebGLRenderer({canvas,antialias:true});ren.autoClear=false;
 const U={uT:{value:0},uPw:{value:1},uAmp:{value:0},uJaw:{value:0},uOut:{value:0},uMind:{value:0},uRev:{value:still?9:-6},uSweep:{value:9},uHead:{value:new T.Matrix4()},uHot:{value:new T.Vector4(0,0,0,0)},uPx:{value:1}};
 const MOVE=`attribute vec3 aDir;attribute vec4 aM;uniform float uOut,uJaw,uAmp,uT;uniform mat4 uHead;
 vec3 mv(vec3 p,float fl,float k,float g){
  if(abs(fl-1.)<.1){float a=uJaw;vec3 h=vec3(0.,-.42,.02);p-=h;p.yz=mat2(cos(a),sin(a),-sin(a),cos(a))*p.yz;p+=h;}
  if(abs(fl-2.)<.1)p+=aDir*uAmp*.03*(1.+sin(uT*17.+k*40.));
  p+=aDir*(.003*sin(uT*1.1+k*30.)+uOut*(.25+k*1.1));
  if(g<.5)p=(uHead*vec4(p,1.)).xyz;return p;}`;
 const B=(a,n,z)=>new T.BufferAttribute(a,n,z),geo=new T.BufferGeometry();
 geo.setAttribute('position',B(G.pos,3));geo.setAttribute('normal',B(G.nor,3,true));geo.setAttribute('uv',B(G.uv,2));geo.setAttribute('aDir',B(G.dir,3,true));geo.setAttribute('aM',B(G.m,4));geo.setIndex(B(G.idx,1));
 const VS=MOVE+`varying float vTone,vAO,vCr;varying vec2 vG;varying vec3 vP,vN,vV;void main(){vTone=mod(aM.y+.01,16.);vAO=aM.z/255.;vG=uv/300.;vP=position/5000.;vCr=aM.w<.5?smoothstep(-.02,.30,vP.y):0.;vec3 n=normal;if(aM.w<.5)n=mat3(uHead)*n;vN=normalMatrix*n;vec4 m=modelViewMatrix*vec4(mv(vP,floor(aM.y/16.+.01),aM.x/100.,aM.w),1.);vV=m.xyz;gl_Position=projectionMatrix*m;}`;
 const LIFE=`uniform float uRev,uSweep,uPw;float life(float y){return smoothstep(-4.3,-2.2,y)*(1.-smoothstep(uRev-.25,uRev,y));}float edge(float y){return exp(-abs(y-uRev+.12)*14.)+exp(-abs(y-uSweep)*9.)*.55;}`;
 const pre=new T.Mesh(geo,new T.ShaderMaterial({uniforms:U,vertexShader:VS,fragmentShader:LIFE+'varying vec3 vP;void main(){if(life(vP.y)<.02)discard;gl_FragColor=vec4(0.);}',colorWrite:false}));
 const skin=new T.Mesh(geo,new T.ShaderMaterial({uniforms:U,vertexShader:VS,transparent:true,depthWrite:false,blending:T.AdditiveBlending,extensions:{derivatives:true},fragmentShader:LIFE+`varying float vTone,vAO,vCr;varying vec2 vG;varying vec3 vP,vN,vV;uniform float uT,uAmp,uMind;uniform vec4 uHot;
  float ln(float x,float w){float f=fwidth(x);return (1.-smoothstep(w*f,(w+1.)*f,abs(fract(x-.5)-.5)))*(1.-smoothstep(.22,.5,f));}
  void main(){vec3 N=normalize(vN),V=normalize(-vV);float L=life(vP.y),nv=max(dot(N,V),0.),fr=pow(1.-nv,2.6);
   vec3 l1=normalize(vec3(-.55,.62,.56)),l2=normalize(vec3(.9,.1,-.15));float d=max(dot(N,l1),0.),s=pow(max(dot(N,normalize(l1+V)),0.),26.),r2=pow(max(dot(N,normalize(l2+V)),0.),9.);
   float ao=mix(.12,1.,vAO*vAO),t=vTone<.5?1.:vTone<1.5?.74:vTone<2.5?.5:vTone<3.5?.34:.2;
   float slice=ln(vP.y*34.,.0),fine=ln(vG.x*2.,.0)*.5;
   float I=(.012+.085*d*d)*t+s*.46*t+r2*.24*t+fr*.62;I*=ao;I*=.62+slice*1.25;I+=slice*.075*ao+fine*.02*ao;
   float hot=uHot.w*(1.-smoothstep(.0,.95,distance(vP,uHot.xyz)));I*=1.+hot*1.5;I*=mix(1.,.30,uMind*vCr);I+=edge(vP.y)*(.18+slice*.5)*ao;
   vec3 c=mix(vec3(.78,.27,.08),vec3(1.,.56,.24),smoothstep(.01,.26,I));c=mix(c,vec3(1.,.88,.74),smoothstep(.34,1.1,I));c*=I*1.18;
   if(vTone>4.5&&vTone<5.5){float g=.62+.38*smoothstep(1.56,1.36,vG.y/14.);c=vec3(1.,.90,.78)*g*(1.5+uAmp*.5);}
   else if(vTone>5.5)c=vec3(1.,.42,.12)*(.22+uAmp*1.6);
   gl_FragColor=vec4(c*L*uPw,1.);}`}));
 const lg=new T.BufferGeometry();lg.setAttribute('position',B(G.lpos,3));lg.setAttribute('aDir',B(G.ldir,3,true));lg.setAttribute('aM',B(G.lm,4));
 const lines=new T.LineSegments(lg,new T.ShaderMaterial({uniforms:U,vertexShader:MOVE+LIFE+'uniform float uMind;varying float a;void main(){vec3 p=position/5000.;float g=mod(aM.w+.01,16.);a=(aM.y<1.5?.46:aM.y<2.5?.16:.05)*life(p.y)*uPw*(1.+edge(p.y)*2.);if(g<.5)a*=mix(1.,.55,uMind*smoothstep(-.02,.3,p.y));gl_Position=projectionMatrix*modelViewMatrix*vec4(mv(p,aM.z,aM.x/100.,g),1.);gl_Position.z-=.0004*gl_Position.w;}',fragmentShader:'varying float a;void main(){gl_FragColor=vec4(vec3(1.,.60,.30)*a,1.);}',transparent:true,depthWrite:false,blending:T.AdditiveBlending}));
 const root=new T.Group(),sc=new T.Scene(),skull=new T.Group();skull.matrixAutoUpdate=false;root.add(pre,skin,lines,skull);sc.add(root);[pre,skin,lines].forEach((m,i)=>{m.frustumCulled=false;m.renderOrder=i});
 /* thoughts: big dots are points he made; the haze only marks where each line lives */
 const PV='attribute vec3 aC;attribute vec2 aS;uniform float uPx,uMind,uPw,uT;varying vec3 vC;varying float vK;void main(){vC=aC*uMind*uPw;vK=aS.y;float on=aS.y<-1.5?.35+.65*pow(.5+.5*sin(uT*4.5-position.y*16.-position.z*9.),3.):1.;if(aS.y<-.5)vC*=on;vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=aS.x*uPx/-m.z;}',
  PF='varying vec3 vC;varying float vK;void main(){float r=length(gl_PointCoord-.5)*2.;if(r>1.)discard;float a;if(vK<-.5)a=(1.-r)*(1.-r);else{float core=1.-smoothstep(.40,.48,r);if(vK>.5&&vK<1.5)core*=smoothstep(.26,.34,r);a=core+pow(1.-r,2.)*.55;if(vK>1.5)a+=smoothstep(.66,.70,r)*(1.-smoothstep(.76,.80,r));}gl_FragColor=vec4(vC*a,1.);}';
 const pm=new T.ShaderMaterial({uniforms:U,vertexShader:PV,fragmentShader:PF,transparent:true,depthTest:false,depthWrite:false,blending:T.AdditiveBlending}),dots=new T.Points(new T.BufferGeometry(),pm),web=new T.LineSegments(new T.BufferGeometry(),new T.ShaderMaterial({uniforms:U,vertexShader:'attribute vec3 aC;uniform float uMind,uPw;varying vec3 v;void main(){v=aC*uMind*uPw;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 v;void main(){gl_FragColor=vec4(v,1.);}',transparent:true,depthTest:false,depthWrite:false,blending:T.AdditiveBlending}));
 dots.frustumCulled=web.frustumCulled=false;dots.renderOrder=9;web.renderOrder=8;skull.add(web,dots);
 const at=(p,o)=>new T.Vector3(p[0]*.44+(o?o[0]:0),.33+p[1]*.42+(o?o[1]:0),-.12+p[2]*.62+(o?o[2]:0));let spots=[],seats=[],seatOf={},where=new Map();const haze=[];{let s=9;const rn=()=>(s=s*16807%2147483647)/2147483647;for(let i=0;i<7;i++){const a=[];for(let j=0;j<110;j++){const u=rn()*6.283,z=rn()*2-1,r=Math.cbrt(rn())*.2,q=Math.sqrt(1-z*z);a.push([q*Math.cos(u)*r,z*r*.9,q*Math.sin(u)*r*1.2])}haze.push(a)}}
 /* seat i never moves when more points arrive */
 const seat=(l,i)=>{const n=i+1,r=Math.min(.31,.075*Math.cbrt(n*1.5)),z=1-2*((n*.7549+.2)%1),a=((n*.5698)%1)*6.2832,q=Math.sqrt(1-z*z);return at(l.p,[q*Math.cos(a)*r*1.05,z*r*.8,q*Math.sin(a)*r])};
 function mind(L,pick){const P=[],C=[],S=[],WP=[],WC=[],add=(v,c,k,s,y)=>{P.push(v.x,v.y,v.z);C.push(c.r*k,c.g*k,c.b*k);S.push(s,y)},V=L[L.length-1],mid=at(V.p);spots=[];seats=[];seatOf={V:mid};where=new Map();
  L.slice(0,-1).forEach((l,i)=>{const c=new T.Color(l.c),n=l.points.length,sc=n>12?.62:1,dim=n>12?.62:1;seatOf[l.k]=at(l.p);seats.push([at([l.p[0]*1.05,l.p[1]*1.05,l.p[2]*1.05]),l.k]);for(const h of haze[i])add(at(l.p,h),c,l.state=='on'?.6:l.state=='done'?.17:.10,.024,l.state=='on'?-2:-1);const last={};
   l.points.forEach((p,j)=>{const v=seat(l,j);spots.push([v,p.id]);where.set(p.id,v);add(v,c,p.used?1:.55*dim,(.058+p.c*.0007)*(p.used?1:sc),pick==p.id?2:p.ns?1:0);if(p.used){WP.push(v,mid);WC.push(c.r*.8,c.g*.8,c.b*.8,.9,.8,.7)}if(p.th!==undefined){if(last[p.th]){WP.push(last[p.th],v);WC.push(c.r*.13,c.g*.13,c.b*.13,c.r*.13,c.g*.13,c.b*.13)}last[p.th]=v}})});
  if(V.state=='done')add(mid,new T.Color(0xfff1e2),1.0,.13,0);
  const f=(g,n,a,k)=>g.setAttribute(n,new T.Float32BufferAttribute(a,k));const g=new T.BufferGeometry();f(g,'position',P,3);f(g,'aC',C,3);f(g,'aS',S,2);dots.geometry.dispose();dots.geometry=g;const w=new T.BufferGeometry().setFromPoints(WP);f(w,'aC',WC,3);web.geometry.dispose();web.geometry=w;poke()}
 /* the wisp, and sparks that carry each fact or memory to its seat */
 const MX=900,wg=new T.BufferGeometry(),wp=new Float32Array(MX*3),wc=new Float32Array(MX*3),ws=new Float32Array(MX);for(const[n,a,k]of[['position',wp,3],['aC',wc,3],['aZ',ws,1]])wg.setAttribute(n,new T.BufferAttribute(a,k).setUsage(T.DynamicDrawUsage));
 const wm=new T.ShaderMaterial({uniforms:U,vertexShader:'attribute vec3 aC;attribute float aZ;uniform float uPx,uPw;varying vec3 v;void main(){v=aC*uPw;vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=aZ*uPx/-m.z;}',fragmentShader:'varying vec3 v;void main(){float r=length(gl_PointCoord-.5)*2.;if(r>1.)discard;float q=1.-r;gl_FragColor=vec4(v*(q*q*q*.9+smoothstep(.80,.92,q)*1.2),1.);}',transparent:true,depthTest:false,depthWrite:false,blending:T.AdditiveBlending}),sparks=new T.Points(wg,wm);sparks.frustumCulled=false;sparks.renderOrder=10;skull.add(sparks);
 const wisp=new T.Vector3(1,.5,.6),wv=new T.Vector3(),trail=[],fl=[];let goTo='idle',wt=new T.Vector3();
 const bend=(a,b,k,h)=>new T.Vector3().lerpVectors(a,b,k).add(new T.Vector3(h[0],h[1],h[2]).multiplyScalar(Math.sin(k*3.1416)));
 const fly=(a,b,c,o={})=>{if(fl.length<150&&a&&b&&!still)fl.push({a:a.clone(),b:b.clone(),c:new T.Color(c),t:-(o.wait||0),d:o.d||1.1,z:o.z||.05,h:[(Math.random()-.5)*.5,Math.random()*.35,(Math.random()-.5)*.4]})};
 const outside=()=>{const a=Math.random()*6.283;return new T.Vector3(Math.cos(a)*1.5,.1+Math.random()*1.1,Math.sin(a)*1.5)};
 function motes(dt){const t=st.t,p=typeof goTo=='string'?null:goTo;if(p)wt.copy(p).add(new T.Vector3(Math.sin(t*1.9)*.03,.07+Math.sin(t*2.6)*.02,Math.cos(t*1.7)*.03));else if(goTo=='hunt'){const a=t*2.1;wt.set(Math.cos(a)*(1.0+.14*Math.sin(t*1.3)),.35+.42*Math.sin(t*1.1),Math.sin(a)*(1.02)-.1)}else{const a=t*.5+.4;wt.set(Math.cos(a)*1.12,.12+.3*Math.sin(t*.7),Math.sin(a)*1.12)}
  wm.depthTest=goTo=='idle';if(still)wisp.copy(wt);else{wv.addScaledVector(v3.copy(wt).sub(wisp),dt*(p?20:26));wv.multiplyScalar(Math.exp(-dt*(p?6.5:5.5)));wisp.addScaledVector(wv,dt)}trail.unshift(wisp.clone());if(trail.length>30)trail.pop();
  let n=0;const put=(v,r,g,b,z)=>{if(n>=MX)return;wp[n*3]=v.x;wp[n*3+1]=v.y;wp[n*3+2]=v.z;wc[n*3]=r;wc[n*3+1]=g;wc[n*3+2]=b;ws[n++]=z};
  put(wisp,.95,.86,.74,.30+.03*Math.sin(t*3.1));put(wisp,1,.95,.88,.09);trail.forEach((v,i)=>{if(i){const k=1-i/30;put(v,.62*k*k,.46*k*k,.32*k*k,.085*k+.012)}});
  for(let i=fl.length-1;i>=0;i--){const f=fl[i];f.t+=dt;if(f.t<0)continue;const k=f.t/f.d;if(k>1.25){fl.splice(i,1);continue}for(let j=0;j<5;j++){const q=k-j*.035;if(q<0||q>1)continue;const e=q*q*(3-2*q),m=(1-j/5)*(k>1?.3:1);put(bend(f.a,f.b,e,f.h),f.c.r*m,f.c.g*m,f.c.b*m,f.z*(1-j*.13))}}
  wg.setDrawRange(0,n);for(const a of['position','aC','aZ'])wg.attributes[a].needsUpdate=true}
 /* soft light around him: the same picture, small and blurred */
 const rt=()=>new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType}),r0=rt(),r1=rt(),qs=new T.Scene(),qc=new T.OrthographicCamera(-1,1,1,-1,0,1),quad=new T.Mesh(new T.PlaneGeometry(2,2));quad.frustumCulled=false;qs.add(quad);const QV='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
 const bl=new T.ShaderMaterial({uniforms:{t:{value:null},d:{value:new T.Vector2()}},vertexShader:QV,fragmentShader:'varying vec2 v;uniform sampler2D t;uniform vec2 d;void main(){vec4 c=texture2D(t,v)*.16;for(int i=1;i<8;i++){float f=float(i),w=.115*exp(-f*f*.045);c+=(texture2D(t,v+d*f)+texture2D(t,v-d*f))*w;}gl_FragColor=c;}',depthTest:false}),
  ad=new T.ShaderMaterial({uniforms:{t:{value:null}},vertexShader:QV,fragmentShader:'varying vec2 v;uniform sampler2D t;void main(){gl_FragColor=vec4(texture2D(t,v).rgb*.42,1.);}',blending:T.AdditiveBlending,transparent:true,depthTest:false}),
  bg=new T.ShaderMaterial({uniforms:{uPw:U.uPw,r:{value:new T.Vector2()},c:{value:new T.Vector2(.5,.5)}},vertexShader:QV,depthTest:false,depthWrite:false,fragmentShader:'varying vec2 v;uniform vec2 r,c;uniform float uPw;float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}void main(){vec2 p=(v-c)*vec2(r.x/r.y,1.);vec3 k=vec3(.030,.031,.035)+vec3(.062,.034,.018)*exp(-3.4*dot(p*vec2(1.15,.8),p*vec2(1.15,.8)))*(.25+.75*uPw);gl_FragColor=vec4(k+(h(v*r)-.5)/255.,1.);}'});
 const cam=new T.PerspectiveCamera(24,1,1.2,60),v3=new T.Vector3(),hm=new T.Matrix4(),e3=new T.Euler(),sm=[],st={pw:1,by:-.5,bx:.02,amp:0,nod:0,talk:0,mind:0,px:0,py:0,hx:0,hy:0,t:0,hot:0,rev:still?9:-4.4,sweep:9},goal={pw:1,by:null,mind:0,hot:0},hotP=new T.Vector3();let W=1,H=1,dpr=1,slow=0,glow=true,mood='on',fr=null;
 function size(){W=canvas.clientWidth;H=canvas.clientHeight;if(!W||!H)return;dpr=Math.min(devicePixelRatio||1,slow>1?1:2);ren.setPixelRatio(dpr);ren.setSize(W,H,false);const w=Math.max(8,W*dpr/4|0),h=Math.max(8,H*dpr/4|0);r0.setSize(w,h);r1.setSize(w,h);bg.uniforms.r.value.set(W,H);cam.aspect=W/H;cam.updateProjectionMatrix();step(0)}
 function step(dt){st.t+=dt;const k=still?1:1-Math.exp(-dt*2.6),k2=still?1:1-Math.exp(-dt*6),t=st.t,al=mood=='on';st.pw+=(goal.pw-st.pw)*k2;st.mind+=(goal.mind-st.mind)*k;st.hot+=(goal.hot-st.hot)*k;if(goal.by!==null){st.by+=(goal.by-st.by)*k;st.bx+=(.02-st.bx)*k;if(Math.abs(goal.by-st.by)<.003)goal.by=null}
  st.nod*=Math.exp(-dt*2.5);const tw=st.talk&&al?.25+.75*Math.abs(Math.sin(t*8.3)*Math.sin(t*5.1+1)):0;st.amp+=(tw-st.amp)*(still?1:Math.min(1,dt*16));if(st.rev<4)st.rev+=dt*2.4;if(st.sweep<8){st.sweep-=dt*2.6;if(st.sweep<-5)st.sweep=9}
  const fx=1-st.mind*.75;st.hx+=((al?st.py*.16*fx+Math.sin(t*.45)*.012:.34)+st.nod*.18*Math.sin(st.nod*8)-st.hx)*k2;st.hy+=((al?st.px*.5*fx+Math.sin(t*.31)*.03:0)-st.hy)*k2*.7;
  motes(dt);root.rotation.set(st.bx,st.by,0);e3.set(st.hx,st.hy,-st.hy*.08,'YXZ');hm.makeTranslation(0,-1,-.08);U.uHead.value.copy(hm).multiply(new T.Matrix4().makeRotationFromEuler(e3)).multiply(new T.Matrix4().makeTranslation(0,1,.08));skull.matrix.copy(U.uHead.value);
  U.uT.value=t;U.uPw.value=st.pw;U.uAmp.value=st.amp;U.uJaw.value=st.amp*.12;U.uMind.value=st.mind;U.uRev.value=st.rev;U.uSweep.value=st.sweep;U.uOut.value=(1-st.pw)*.12;U.uHot.value.set(hotP.x,hotP.y,hotP.z,st.hot);
  const f=opt.frame(W,H);if(!fr)fr={...f};for(const q in f)fr[q]+=(f[q]-fr[q])*k;const d=fr.span/2/Math.tan(12*Math.PI/180);cam.position.set(0,fr.y+.08,d);cam.lookAt(0,fr.y,0);cam.setViewOffset(W,H,W/2-fr.cx,H/2-fr.cy,W,H);U.uPx.value=H*dpr/2/Math.tan(12*Math.PI/180);bg.uniforms.c.value.set(fr.cx/W,1-fr.cy/H);root.updateMatrixWorld(true);cam.updateMatrixWorld();
  ren.setViewport(0,0,W,H);if(glow){const px=U.uPx.value;U.uPx.value=px/dpr/4*dpr;ren.setRenderTarget(r0);ren.setClearColor(0,1);ren.clear();ren.render(sc,cam);U.uPx.value=px;quad.material=bl;for(const w of[1,2.4]){bl.uniforms.t.value=r0.texture;bl.uniforms.d.value.set(w/r0.width,0);ren.setRenderTarget(r1);ren.render(qs,qc);bl.uniforms.t.value=r1.texture;bl.uniforms.d.value.set(0,w/r0.height);ren.setRenderTarget(r0);ren.render(qs,qc)}ren.setRenderTarget(null)}
  ren.clear();quad.material=bg;ren.render(qs,qc);ren.clearDepth();ren.render(sc,cam);if(glow){quad.material=ad;ad.uniforms.t.value=r0.texture;ren.render(qs,qc)}opt.after&&opt.after()}
 const scr=p=>{v3.copy(p).applyMatrix4(U.uHead.value);root.localToWorld(v3);v3.project(cam);return[(v3.x+1)/2*W,(1-v3.y)/2*H]};
 let drag=null,moved=0;canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];moved=0;canvas.setPointerCapture(e.pointerId)};canvas.onpointermove=e=>{if(!drag)return;const dx=e.clientX-drag[0],dy=e.clientY-drag[1];moved+=Math.abs(dx)+Math.abs(dy);if(moved>4){goal.by=null;st.by+=dx*.008;st.bx=Math.max(-.35,Math.min(.4,st.bx+dy*.003))}drag=[e.clientX,e.clientY];poke()};canvas.onpointercancel=()=>drag=null;
 canvas.onpointerup=e=>{drag=null;if(moved>4||goal.mind<.5)return;const r=canvas.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;let b=null,m=26;for(const[v,id]of spots){const q=scr(v),d=Math.hypot(q[0]-x,q[1]-y);if(d<m){m=d;b=id}}if(b)opt.pick(b)};
 addEventListener('pointermove',e=>{const f=opt.frame(W,H);st.px=Math.max(-1,Math.min(1,(e.clientX-f.cx)/(W*.5)));st.py=Math.max(-1,Math.min(1,(e.clientY-f.cy)/(H*.6)))},{passive:true});
 let due=0;const poke=()=>{if(still&&fr&&!due){due=1;requestAnimationFrame(()=>{due=0;step(0)})}};const ro=new ResizeObserver(size);ro.observe(canvas);size();
 let last=0,acc=0,n=0;if(!still)(function run(now){if(document.visibilityState!='hidden'){step(Math.min(.05,(now-last)/1000||0));acc+=now-last;if(++n==90){if(acc/90>38&&slow<2){slow++;if(slow==1)glow=false;else size()}acc=n=0}}last=now;requestAnimationFrame(run)})(0);
 return{wisp:g=>{goTo=g=='hunt'||g=='idle'?g:where.get(g)||seatOf[g]||'idle';poke()},wispAt:()=>scr(wisp),
  arrive:(ids,c)=>ids.forEach((id,i)=>fly(i?outside():wisp,where.get(id),c,{wait:i*.09,d:1.3,z:.06})),recall:(ids,c)=>ids.forEach((id,i)=>fly(where.get(id),seatOf.V,c,{wait:.2+i*.16,d:1.2,z:.06})),feed:(k,ids,c)=>{const id=ids[Math.random()*ids.length|0];fly(where.get(id),seatOf[k],c,{d:.9,z:.034})},
  mood:m=>{mood=m;goal.pw=m=='on'?1:.07;poke()},talk:v=>{st.talk=v;poke()},nod:()=>{st.nod=1},scan:()=>{if(!still)st.sweep=1.3},mindOn:v=>{goal.mind=v?1:0;goal.by=v?-.62:-.45;poke()},mind,hot:p=>{goal.hot=p?1:0;if(p)hotP.set(...p);poke()},seats:()=>seats.map(([v,k])=>[k,...scr(v)]),step,st}
}
