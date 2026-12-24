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
/* Sentinel's body: one merged mesh, moved and lit in the shader. Needs THREE r128 and the data in body.json. */
async function makeRobot(canvas,opt){
 const T=THREE,G=await unpackBody(opt.data),still=opt.still,ren=new T.WebGLRenderer({canvas,antialias:true});
 ren.outputEncoding=T.sRGBEncoding;ren.toneMapping=T.ACESFilmicToneMapping;ren.toneMappingExposure=1.0;ren.autoClear=false;
 const lin=c=>new T.Color(c).convertSRGBToLinear();
 const env=new T.Scene(),box=(c,p,x,y,z,w,h)=>{const m=new T.Mesh(new T.BoxGeometry(w,h,.1),new T.MeshBasicMaterial({color:lin(c).multiplyScalar(p)}));m.position.set(x,y,z);m.lookAt(0,0,0);env.add(m)};
 env.add(new T.Mesh(new T.SphereGeometry(20,24,16),new T.MeshBasicMaterial({color:0x010304,side:T.BackSide})));
 box(0xe4f0f4,7,-8,6,7,4,8);box(0xf2f8fa,9,3,11,3,8,3);box(0x7fb7ca,6,11,1,0,2,10);box(0x2c6478,3,-11,-1,-4,4,10);box(0xff7a2c,5,8,-6,-5,5,5);box(0xffffff,3,2,0,13,.35,6);box(0xff6a1e,2,-4,-9,5,8,1);
 const envT=new T.PMREMGenerator(ren).fromScene(env,.03).texture;
 const U={uEx:{value:0},uHolo:{value:0},uJaw:{value:0},uAmp:{value:0},uT:{value:0},uPw:{value:1},uPul:{value:0},uOnly:{value:-1},uGaze:{value:new T.Vector2()},uHead:{value:new T.Matrix4()},uSel:{value:new T.Vector4(0,0,0,0)},uScan:{value:9}};
 const MOVE=`attribute vec3 aDir;attribute vec4 aM;uniform float uEx,uJaw,uAmp,uT,uOnly;uniform vec2 uGaze;uniform mat4 uHead;
 vec3 mv(vec3 p,float fl,float k,float g){
  if(abs(fl-1.)<.1){float a=uJaw;vec3 h=vec3(0.,-.42,.02);p-=h;p.yz=mat2(cos(a),sin(a),-sin(a),cos(a))*p.yz;p+=h;}
  if(abs(fl-2.)<.1)p+=aDir*uAmp*.03*(1.+sin(uT*17.+k*40.));
  if(abs(fl-3.)<.1)p+=vec3(uGaze.x*.045,uGaze.y*.02,0.);
  p+=aDir*(uEx*(.07+(k-.4)*.42)+.004*sin(uT*1.2+k*30.));
  if(g<.5)p=(uHead*vec4(p,1.)).xyz;return p;}`;
 const geo=new T.BufferGeometry(),pA=new T.BufferAttribute(G.pos,3),B=(a,n,z)=>new T.BufferAttribute(a,n,z);
 geo.setAttribute('position',pA);geo.setAttribute('normal',B(G.nor,3,true));geo.setAttribute('uv',B(G.uv,2));geo.setAttribute('aDir',B(G.dir,3,true));geo.setAttribute('aM',B(G.m,4));geo.setIndex(B(G.idx,1));
 const mat=new T.MeshStandardMaterial({metalness:1,roughness:.35,envMap:envT,envMapIntensity:1.15,transparent:true});
 const NO=`float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
 float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
 mat.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+MOVE+'varying float vTone,vK,vAO;varying vec2 vG;varying vec3 vP;')
   .replace('#include <beginnormal_vertex>','vec3 objectNormal=normal;if(aM.w<.5)objectNormal=mat3(uHead)*objectNormal;')
   .replace('#include <begin_vertex>','vTone=mod(aM.y+.01,16.);vK=aM.x/100.;vG=uv/300.;vP=position/5000.;vAO=aM.z/255.;vec3 transformed=mv(vP,floor(aM.y/16.+.01),vK,aM.w);if(uOnly>-.5&&abs(uOnly-aM.w)>.5)transformed=vec3(1e4);');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vTone,vK,vAO;varying vec2 vG;varying vec3 vP;uniform float uHolo,uT,uPw,uPul,uAmp,uScan;uniform vec4 uSel;'+NO)
   .replace('#include <color_fragment>',`vec3 col=vTone<.5?vec3(.33,.36,.38):vTone<1.5?vec3(.165,.187,.205):vTone<2.5?vec3(.085,.098,.11):vTone<3.5?vec3(.04,.046,.05):vec3(.028,.032,.036);
    float n1=ns(vP*5.),n2=ns(vP*vec3(210.,30.,210.)),n3=ns(vP*70.);col*=.9+.16*n1;col*=.88+.2*vK;
    vec2 g2=vG*2.,fw=fwidth(g2)+1e-4,gl=abs(fract(g2-.5)-.5)/fw;float grid=1.-smoothstep(.0,1.3,min(gl.x,gl.y));grid*=1.-smoothstep(.25,.6,max(fw.x,fw.y));
    float rev=1.;float occ=mix(1.,vAO*vAO,.92);col*=mix(.35,1.,vAO);diffuseColor.rgb=col;`)
   .replace('void main() {',`uniform vec2 uGaze;vec3 iris(){vec2 q=(vG/vec2(11.,14.)-vec2(.365,1.472)-uGaze*vec2(.035,.02))*vec2(1.,1.05);float r=length(q)/.078,a=atan(q.y,q.x);
 float fib=.55+.45*sin(a*46.+sin(a*7.)*2.)*sin(r*9.);float ring=smoothstep(.36,.44,r)*(1.-smoothstep(.86,1.,r));float rim=exp(-pow((r-.90)/.06,2.)),inn=exp(-pow((r-.42)/.05,2.)),pin=1.-smoothstep(.07,.13,r);
 vec3 I=vec3(.10,.55,.85)*ring*fib*1.5+vec3(.3,.8,1.)*(rim*1.6+inn*3.6)+vec3(.9,.98,1.)*pin*5.;I*=smoothstep(-1.15,-.35,q.y/.078);I+=vec3(.004,.028,.045)*exp(-r*.5);return I*uPw*1.25;}
void main() {`)
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(.27+.07*n3+.06*n2+.09*n1+(vTone>1.5?.09:0.)+(1.-vAO)*.25,.12,.9);')
   .replace('#include <emissivemap_fragment>',`vec3 V0=normalize(vViewPosition);float fr=pow(1.-abs(dot(V0,normalize(vNormal))),2.2);vec3 OR=vec3(1.,.27,.035);float only=vTone<4.5?1.:0.;
    float near=1.-smoothstep(.0,.5,distance(vP,uSel.xyz)),sc=exp(-abs(vP.y-uScan)*16.);
    totalEmissiveRadiance=OR*only*uPw*(grid*(uHolo*.6+near*uSel.w*.10+sc*1.5+uPul*.3)+fr*(uHolo*.25)+sc*.12);
    if(vTone>4.5){diffuseColor.rgb=vec3(0.);totalEmissiveRadiance=vTone<5.5?iris():vTone<6.5?OR*(.9+uAmp*4.)*uPw:vec3(.85,.97,1.)*6.*uPw;}`)
   .replace('vec3 outgoingLight =','float oc=vTone>4.5?1.:occ;reflectedLight.directDiffuse*=oc;reflectedLight.indirectDiffuse*=oc;reflectedLight.directSpecular*=mix(oc,1.,.25);reflectedLight.indirectSpecular*=oc;vec3 outgoingLight =')
   .replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );','gl_FragColor=vec4(outgoingLight,mix(1.,clamp(fr*.35+grid*.55+.05,0.,1.),vTone>4.5?0.:uHolo));')};
 const body=new T.Mesh(geo,mat);body.frustumCulled=false;
 const LV='varying float vA;uniform float uHolo;'+MOVE+`void main(){vec3 p=mv(position/5000.,aM.z,aM.x/100.,aM.w);if(uOnly>-.5&&abs(uOnly-aM.w)>.5)p=vec3(1e4);vA=aM.y<1.5?1.:aM.y<2.5?.3:.7;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);gl_Position.z-=.0004*gl_Position.w;}`;
 const lg=new T.BufferGeometry();lg.setAttribute('position',B(G.lpos,3));lg.setAttribute('aDir',B(G.ldir,3,true));lg.setAttribute('aM',B(G.lm,4));
 const lm=new T.ShaderMaterial({uniforms:{...U,uA:{value:.24}},vertexShader:LV,fragmentShader:'varying float vA;uniform float uPw,uPul,uA;void main(){gl_FragColor=vec4(vec3(1.,.5,.14)*(.12+.88*uPw),vA*uA*(.25+.75*uPw)*(1.+uPul*.6));}',transparent:true,depthWrite:false});
 const lines=new T.LineSegments(lg,lm);lines.frustumCulled=false;
 const root=new T.Group();root.add(body,lines);const sc=new T.Scene();sc.add(root);
 const key=new T.DirectionalLight(0xe6f4f9,2.2);key.position.set(-3,5,6);const rim=new T.DirectionalLight(0xff8a3c,.7);rim.position.set(5,-1,-4);const rim2=new T.DirectionalLight(0x58b4d0,1.6);rim2.position.set(-6,2,-4);sc.add(key,rim,rim2);
 /* glow pass: only what shines, small and blurred */
 const gm=new T.ShaderMaterial({uniforms:U,vertexShader:MOVE+'varying float vTone;void main(){vTone=mod(aM.y+.01,16.);vec3 p=mv(position/5000.,floor(aM.y/16.+.01),aM.x/100.,aM.w);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',fragmentShader:'varying float vTone;uniform float uPw,uAmp;void main(){gl_FragColor=vec4(vTone<4.5?vec3(0.):vTone<5.5?vec3(.2,.7,1.)*.55*uPw:vTone<6.5?vec3(1.,.3,.05)*(.25+uAmp*2.):vec3(.5,.85,1.)*6.*uPw,1.);}'});
 const rt=()=>new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType}),r0=rt(),r1=rt(),qs=new T.Scene(),qc=new T.OrthographicCamera(-1,1,1,-1,0,1),quad=new T.Mesh(new T.PlaneGeometry(2,2));quad.frustumCulled=false;qs.add(quad);
 const QV='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
 const bl=new T.ShaderMaterial({uniforms:{t:{value:null},d:{value:new T.Vector2()}},vertexShader:QV,fragmentShader:'varying vec2 v;uniform sampler2D t;uniform vec2 d;void main(){vec4 c=texture2D(t,v)*.16;for(int i=1;i<8;i++){float f=float(i),w=.115*exp(-f*f*.045);c+=(texture2D(t,v+d*f)+texture2D(t,v-d*f))*w;}gl_FragColor=c;}',depthTest:false});
 const ad=new T.ShaderMaterial({uniforms:{t:{value:null},k:{value:.55}},vertexShader:QV,fragmentShader:'varying vec2 v;uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(texture2D(t,v).rgb*k,1.);}',blending:T.AdditiveBlending,transparent:true,depthTest:false});
 const bg=new T.ShaderMaterial({uniforms:{uT:U.uT,uPw:U.uPw,r:{value:new T.Vector2()},c:{value:new T.Vector2(.5,.6)}},vertexShader:QV,depthTest:false,depthWrite:false,fragmentShader:`varying vec2 v;uniform vec2 r,c;uniform float uT,uPw;float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}
  void main(){vec2 p=(v-c)*vec2(r.x/r.y,1.);float d=length(p*vec2(.8,1.));vec3 k=mix(vec3(.0045,.02,.024),vec3(.0006,.0018,.0024),smoothstep(.0,.85,d));
  k+=vec3(.003,.016,.02)*exp(-9.*dot(p-vec2(.5,.1),p-vec2(.5,.1)));k+=vec3(.03,.006,.001)*exp(-14.*dot(p+vec2(.13,.18),p+vec2(.13,.18)))*uPw;
  vec2 q=v*r;vec2 g=mod(q,20.)-10.;k+=vec3(.02,.03,.032)*step(max(abs(g.x),abs(g.y)),.55);
  for(int i=0;i<34;i++){float f=float(i);vec2 s=vec2(h(vec2(f,1.)),fract(h(vec2(f,2.))+uT*.004*(1.+h(vec2(f,5.)))));float z=h(vec2(f,3.));float R=mix(1.2,13.,z*z*z);float e=length(q-s*r);k+=vec3(.55,.75,.78)*mix(.35,.018,z)*(1.-smoothstep(R*.55,R,e));}
  gl_FragColor=vec4(pow(k,vec3(.4545)),1.);}`});
 /* shade behind the side panels */
 const sh=new T.ShaderMaterial({uniforms:{e:{value:new T.Vector2(-1,2)}},vertexShader:QV,fragmentShader:'varying vec2 v;uniform vec2 e;void main(){float a=max(1.-smoothstep(e.x-.02,e.x+.035,v.x),smoothstep(e.y-.035,e.y+.02,v.x));gl_FragColor=vec4(.012,.034,.042,a*.9);}',transparent:true,depthTest:false});
 /* the brain, for its own window */
 const bs=new T.Scene(),bw=new T.Group();bs.add(bw);{let s=9;const rn=()=>(s=s*16807%2147483647)/2147483647,pts=[],lk=[];for(let i=0;i<900;i++){const a=rn()*6.283,z=rn()*2-1,q=Math.sqrt(1-z*z),f=.72+.28*rn(),sx=Math.sign(Math.cos(a))||1,fold=1+.07*Math.sin(a*9+z*11);pts.push(new T.Vector3(q*Math.cos(a)*.78*f*fold+sx*.05,z*.68*f*fold+(z<0?.1:0),q*Math.sin(a)*1.05*f*fold))}
  pts.forEach((p,i)=>{let b=[];pts.forEach((o,j)=>{if(j!=i){const d=o.distanceToSquared(p);if(d<.05)b.push([d,j])}});b.sort((a,c)=>a[0]-c[0]).slice(0,4).forEach(([,j])=>j>i&&lk.push(p,pts[j]))});
  const uu={uT:U.uT,uPw:U.uPw,s:{value:1}},vs='varying float a;uniform float uT,s;void main(){a=.35+.65*pow(.5+.5*sin(position.z*7.+position.y*5.-uT*3.),6.);vec4 m=modelViewMatrix*vec4(position,1.);gl_PointSize=(1.+a*2.6)*s;gl_Position=projectionMatrix*m;}',fs=c=>`varying float a;uniform float uPw;void main(){gl_FragColor=vec4(${c}*a*(.1+.9*uPw),a);}`;
  const M=c=>new T.ShaderMaterial({uniforms:uu,vertexShader:vs,fragmentShader:fs(c),transparent:true,blending:T.AdditiveBlending,depthWrite:false});bw.add(new T.LineSegments(new T.BufferGeometry().setFromPoints(lk),M('vec3(1.,.42,.12)*1.3')),new T.Points(new T.BufferGeometry().setFromPoints(pts),M('vec3(1.,.78,.5)')));bw.userData=uu}
 const cam=new T.PerspectiveCamera(26,1,1.2,60),c2=new T.PerspectiveCamera(24,1,1,30),v3=new T.Vector3(),hm=new T.Matrix4(),e3=new T.Euler();
 const st={ex:0,holo:0,pw:1,by:-.5,bx:.02,pul:0,amp:0,nod:0,talk:0,zoom:0,zp:new T.Vector3(),zt:null,px:0,py:0,hx:0,hy:0,clock:0,scan:9};const goal={ex:0,holo:0,pw:1,by:null};let W=1,H=1,dpr=1,slow=0,bloom=true,mood='on';
 const tgt=new T.Vector3(0,-1.55,0),look=tgt.clone();
 function size(){W=innerWidth;H=opt.height();dpr=Math.min(devicePixelRatio||1,slow>1?1:2);ren.setPixelRatio(dpr);ren.setSize(W,H,false);canvas.style.height=H+'px';const w=Math.max(8,W*dpr/4|0),h=Math.max(8,H*dpr/4|0);r0.setSize(w,h);r1.setSize(w,h);bg.uniforms.r.value.set(W,H);cam.aspect=W/H;cam.updateProjectionMatrix();step(0)}
 function step(dt){st.clock+=dt;const k=still?1:1-Math.exp(-dt*3.2),k2=still?1:1-Math.exp(-dt*6),t=st.clock,al=mood=='on';for(const q of['ex','holo','pw'])st[q]+=(goal[q]-st[q])*k;if(goal.by!==null){st.by+=(goal.by-st.by)*k;st.bx+=(.02-st.bx)*k;if(Math.abs(goal.by-st.by)<.003)goal.by=null}
  st.pul*=Math.exp(-dt*1.8);st.nod*=Math.exp(-dt*2.5);const tw=st.talk&&al?.25+.75*Math.abs(Math.sin(t*8.3)*Math.sin(t*5.1+1)):0;st.amp+=(tw-st.amp)*(still?1:Math.min(1,dt*16));
  st.hx+=((mood=='dead'?.38:mood=='sleep'?.26:st.py*.2+Math.sin(t*.45)*.015)+st.nod*.2*Math.sin(st.nod*8)-st.hx)*k2;st.hy+=((al?st.px*.55+Math.sin(t*.31)*.03:0)-st.hy)*k2*.7;
  root.rotation.set(st.bx,st.by,0);e3.set(st.hx,st.hy,mood=='dead'?.07:-st.hy*.08,'YXZ');hm.makeTranslation(0,-1,-.08);U.uHead.value.copy(hm).multiply(new T.Matrix4().makeRotationFromEuler(e3)).multiply(new T.Matrix4().makeTranslation(0,1,.08));
  U.uEx.value=st.ex;U.uHolo.value=st.holo;U.uPw.value=st.pw*(al&&!still&&t%4.7<.09?.35:1);U.uPul.value=st.pul;U.uAmp.value=st.amp;U.uJaw.value=st.amp*.13;U.uT.value=t;U.uGaze.value.set(st.px,-st.py);
  if(st.scan<8){st.scan-=dt*3;if(st.scan<-6)st.scan=9}U.uScan.value=st.scan;
  st.zoom+=((st.zt?1:0)-st.zoom)*k;if(st.zt)st.zp.lerp(st.zt,k);U.uSel.value.set(st.zp.x,st.zp.y,st.zp.z,st.zoom);
  const f=opt.frame(W,H),base=f.span/2/Math.tan(13*Math.PI/180);root.updateMatrixWorld();v3.copy(st.zp);root.localToWorld(v3);look.copy(tgt);look.y=f.y;look.lerp(v3,st.zoom*.8);const d=base*(1-.42*st.zoom)*(1+st.ex*.16);cam.position.set(look.x,look.y+.15,d);cam.lookAt(look);
  cam.setViewOffset(W,H,W/2-f.cx,H/2-f.cy,W,H);bg.uniforms.c.value.set(f.cx/W,1-f.cy/H);mat.depthWrite=st.holo<.5;draw();opt.after&&opt.after()}
 function draw(){
  ren.setScissorTest(false);ren.setViewport(0,0,W,H);
  if(bloom){ren.setRenderTarget(r0);ren.setClearColor(0,1);ren.clear();sc.overrideMaterial=null;body.material=gm;const a=lm.uniforms.uA.value;lm.uniforms.uA.value=.03;ren.render(sc,cam);body.material=mat;lm.uniforms.uA.value=a;
   quad.material=bl;for(const w of[1,2.6]){bl.uniforms.t.value=r0.texture;bl.uniforms.d.value.set(w/r0.width,0);ren.setRenderTarget(r1);ren.render(qs,qc);bl.uniforms.t.value=r1.texture;bl.uniforms.d.value.set(0,w/r0.height);ren.setRenderTarget(r0);ren.render(qs,qc)}ren.setRenderTarget(null)}
  ren.clear();quad.material=bg;ren.render(qs,qc);ren.clearDepth();ren.render(sc,cam);if(bloom){quad.material=ad;ad.uniforms.t.value=r0.texture;ren.render(qs,qc)}
  const eg=opt.edges();if(eg){sh.uniforms.e.value.set(eg[0]/W,eg[1]/W);quad.material=sh;ren.render(qs,qc)}
  ren.setScissorTest(true);for(const[el,kind]of opt.windows){const r=el.getBoundingClientRect(),y0=canvas.getBoundingClientRect();if(!r.width||r.bottom<0||r.top>innerHeight)continue;const x=r.left,y=H-(r.bottom-y0.top);ren.setViewport(x,y,r.width,r.height);ren.setScissor(x,y,r.width,r.height);ren.setClearColor(0x04100f,1);ren.clear();c2.aspect=r.width/r.height;c2.updateProjectionMatrix();
   if(kind=='head'){const s=[root.rotation.x,root.rotation.y,U.uHolo.value,U.uEx.value];root.rotation.set(0,1.25+Math.sin(st.clock*.25)*.7,0);U.uHolo.value=.35;U.uEx.value=st.ex*.3;U.uOnly.value=0;c2.position.set(0,0,6.6);c2.lookAt(0,-.02,0);ren.render(sc,c2);root.rotation.set(s[0],s[1],0);U.uHolo.value=s[2];U.uEx.value=s[3];U.uOnly.value=-1;root.updateMatrixWorld()}
   else{bw.rotation.set(.35,st.clock*.3+.6,0);bw.userData.s.value=dpr;c2.position.set(0,0,4.9);c2.lookAt(0,0,0);ren.render(bs,c2)}}
  ren.setScissorTest(false)}
 let drag=null,moved=0;canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];moved=0;goal.by=null;canvas.setPointerCapture(e.pointerId)};canvas.onpointermove=e=>{if(!drag)return;const dx=e.clientX-drag[0],dy=e.clientY-drag[1];moved+=Math.abs(dx)+Math.abs(dy);st.by+=dx*.008;st.bx=Math.max(-.35,Math.min(.4,st.bx+dy*.003));drag=[e.clientX,e.clientY];if(still)step(0)};canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
 addEventListener('pointermove',e=>{const f=opt.frame(W,H);st.px=Math.max(-1,Math.min(1,(e.clientX-f.cx)/(W*.5)));st.py=Math.max(-1,Math.min(1,(e.clientY-H*.25)/(H*.6)))},{passive:true});
 addEventListener('resize',size);size();
 let last=0,acc=0,n=0;if(!still)(function run(now){const dt=Math.min(.05,(now-last)/1000||0);if(document.visibilityState!='hidden'&&scrollY<H){step(dt);acc+=now-last;if(++n==90){if(acc/90>38&&slow<2){slow++;if(slow==1)bloom=false;else size()}acc=n=0}}last=now;requestAnimationFrame(run)})(0);
 const poke=()=>still&&step(0);
 return{set:(k,v)=>{goal[k]=v;poke()},mood:m=>{mood=m;goal.pw=m=='on'?1:m=='sleep'?.14:0;poke()},talk:v=>{st.talk=v;poke()},pulse:()=>{if(!still)st.pul=1},nod:()=>{st.nod=1},scan:()=>{st.scan=1.3},face:()=>{goal.by=0;st.zt=null;poke()},zoom:p=>{st.zt=p?new T.Vector3(...p):null;poke()},
  project:(p,hd)=>{v3.set(...p);if(hd)v3.applyMatrix4(U.uHead.value);root.localToWorld(v3);v3.project(cam);return[(v3.x+1)/2*W,(1-v3.y)/2*H]},step,size,st}
}
