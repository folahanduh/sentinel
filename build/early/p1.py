s=open('gen.py').read()
def r(a,b):
    global s
    assert a in s,a[:80]; s=s.replace(a,b)
r("cap(p,(.0,.155,.775),(.56,.345,.40),.07,.045)","cap(p,(.0,.15,.765),(.60,.36,.22),.062,.03)");r("d=U(.045,d,cap(p,(.17,-.2,.68)","d=U(.09,d,cap(p,(.17,-.2,.66)")
r("(.6,.0,.2),.055,.05))","(.60,.02,.02),.045,.02))")
r("bk=[-2.05,-2.15,-2.15,-2.05,-1.9]","bk=[-1.62,-1.74,-1.78,-1.74,-1.62]")
s=s.replace("(.26-.02*i)*(np.clip((-.3-u)/1.9,0,1)**1.6)","(.40-.035*i)*(np.clip((-.2-u)/1.5,0,1)**1.7)")
r("-(.4+.1*np.clip((-1.25-p[...,1])/.5,0,1)**2)","-(.45+.12*np.clip((-1.2-p[...,1])/.5,0,1)**1.5)")
i=s.index("limb('pauldron'");j=s.index("limb('uparm'")
s=s[:i]+'''PB=[(.95,1.36),(1.30,1.70),(1.64,2.04),(1.98,2.42)]
P_=Comp('pauldron',Surf(paul,sph((1.86,-2.3,-.1),(-1,.42,0)),1.7),1,(9,11),(1.4,-2.3,-.2),0);P_.aniso=sinax
guts(P_,(-PI,.7,PI,2.5),sinax,.14,.12,-.06,mir_=True)
PF=np.pi/2 # in this frame +y is front, pi/2 is up; found by test below
_o,_d=sph((0,0,0),(-1,.42,0))(np.array([0,PI/2,PI,-PI/2]),np.full(4,PI/2));PU=[0,PI/2,PI,-PI/2][int(np.argmax(_d[:,1]))]
for i,(a,b) in enumerate(PB): # overlapping lames draped over the shoulder
    us=np.linspace(-1.95,1.95,40);f=(np.abs(us)/1.95)
    P=Polygon([(u+PU,a+.10*g**2) for u,g in zip(us,f)]+[(u+PU,b-.05+.12*np.exp(-(u/.35)**2)-.16*g**3) for u,g in zip(us[::-1],f[::-1])]).buffer(-.01)
    P_.plate(P,.12-.022*i,.05,.016,[0,1,0,1][i],step=.05,k=.7+.14*i,lift=lambda u,v,a=a,b=b:.045*np.clip((v-a)/(b-a),0,1))
P_.bake()
'''+s[j:]
open('gen.py','w').write(s)
t=open('robot_v3.js').read()
def r(a,b):
    global t
    assert a in t,a[:80]; t=t.replace(a,b)
r("new T.PerspectiveCamera(26,1,.1,80)","new T.PerspectiveCamera(26,1,1.2,60)");r("new T.PerspectiveCamera(24,1,.1,40)","new T.PerspectiveCamera(24,1,1,30)");r("gl_Position.z-=.0006*gl_Position.w","gl_Position.z-=.0004*gl_Position.w")
i=t.index("vec3 col=vTone<.5");j=t.index("diffuseColor.rgb=col;`")
t=t[:i]+'''vec3 col=vTone<.5?vec3(.40,.43,.45):vTone<1.5?vec3(.21,.235,.255):vTone<2.5?vec3(.085,.098,.11):vTone<3.5?vec3(.04,.046,.05):vec3(.028,.032,.036);
    float n1=ns(vP*5.),n2=ns(vP*vec3(210.,30.,210.)),n3=ns(vP*70.);col*=.9+.16*n1;col*=.88+.2*vK;
    vec2 g2=vG*2.,fw=fwidth(g2)+1e-4,gl=abs(fract(g2-.5)-.5)/fw;float grid=1.-smoothstep(.0,1.3,min(gl.x,gl.y));grid*=1.-smoothstep(.25,.6,max(fw.x,fw.y));
    float rev=1.;float occ=mix(1.,vAO*vAO,.92);col*=mix(.35,1.,vAO);'''+t[j:]
r("clamp(mix(.2,.46,n3*.55+n2*.45)+(vTone>1.5?.1:0.)-.05*n1,.12,.8)","clamp(.27+.07*n3+.06*n2+.09*n1+(vTone>1.5?.09:0.)+(1.-vAO)*.25,.12,.9)")
r("grid*(mix(.13,.02,rev)+uHolo*.4+near*uSel.w*.8","grid*(uHolo*.6+near*uSel.w*.10")
r("fr*(.06+uHolo*.2)","fr*(uHolo*.25)")
r("totalEmissiveRadiance=vTone<5.5?vec3(.28,.78,1.)*3.4*uPw:","totalEmissiveRadiance=vTone<5.5?iris():")
r("vTone<6.5?OR*(.35+uAmp*3.2)*uPw","vTone<6.5?OR*(.9+uAmp*4.)*uPw")
IR='''uniform vec2 uGaze;vec3 iris(){vec2 q=(vG/vec2(11.,14.)-vec2(.365,1.472)-uGaze*vec2(.035,.02))*vec2(1.,1.05);float r=length(q)/.088,a=atan(q.y,q.x);
 float fib=.55+.45*sin(a*46.+sin(a*7.)*2.)*sin(r*9.);float ring=smoothstep(.36,.44,r)*(1.-smoothstep(.86,1.,r));float rim=exp(-pow((r-.90)/.06,2.)),inn=exp(-pow((r-.42)/.05,2.)),pin=1.-smoothstep(.07,.13,r);
 vec3 I=vec3(.10,.55,.85)*ring*fib*1.5+vec3(.35,.85,1.)*(rim*1.8+inn*2.4)+vec3(.9,.98,1.)*pin*5.;I+=vec3(.03,.17,.26)*(.5+exp(-r*.9));return I*uPw*1.25;}
void main() {'''
r(".replace('#include <roughnessmap_fragment>'",".replace('void main() {',`"+IR+"`)\n   .replace('#include <roughnessmap_fragment>'")
r(".replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );'",".replace('vec3 outgoingLight =','float oc=vTone>4.5?1.:occ;reflectedLight.directDiffuse*=oc;reflectedLight.indirectDiffuse*=oc;reflectedLight.directSpecular*=mix(oc,1.,.25);reflectedLight.indirectSpecular*=oc;vec3 outgoingLight =')\n   .replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );'")
r("vTone<5.5?vec3(.3,.8,1.)*4.5*uPw","vTone<5.5?vec3(.2,.7,1.)*1.1*uPw");r("vec3(1.,.3,.05)*uAmp*2.","vec3(1.,.3,.05)*(.25+uAmp*2.)")
i=t.index(" box(0xd8ecf2,16");j=t.index(" const envT=")
t=t[:i]+" box(0xe4f0f4,7,-8,6,7,4,8);box(0xf2f8fa,9,3,11,3,8,3);box(0x7fb7ca,6,11,1,0,2,10);box(0x2c6478,3,-11,-1,-4,4,10);box(0xff7a2c,5,8,-6,-5,5,5);box(0xffffff,3,2,0,13,.35,6);box(0xff6a1e,2,-4,-9,5,8,1);\n"+t[j:]
r("fromScene(env,.012)","fromScene(env,.03)");r("toneMappingExposure=.8","toneMappingExposure=1.0");r("uA:{value:.5}","uA:{value:.24}");r("lm.uniforms.uA.value=.07;","lm.uniforms.uA.value=.03;")
r("0xdff2f8,1.6)","0xe6f4f9,2.2)")
open('robot_v3.js','w').write(t)
