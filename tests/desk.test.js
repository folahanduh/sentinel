/* The paper desk's rules, on made-up TEST candles.  node --test tests/desk.test.js */
const test=require('node:test'),A=require('node:assert/strict'),D=require('../app/desk.js');
const H=36e5,T0=Date.UTC(2026,0,1),near=(a,b,e=1e-9)=>A.ok(Math.abs(a-b)<=e,`${a} is not ${b}`);
/* quiet candles around 100, each 1 high; `at` puts named candles in place */
const calm=(n,at={},p=100)=>Array.from({length:n},(_,i)=>at[i]?[T0+i*H,...at[i]]:[T0+i*H,p,p+.5,p-.5,p,10]);
const jump={60:[100,105,100,104.5,40]};          // a 4.5 move after a quiet spell: long signal on the close of candle 60
const up=(n,x)=>calm(n,{...Object.fromEntries(Array.from({length:n-60},(_,i)=>[i+61,[104.5,105,104,104.5,10]])),...jump,...x});   // stays up after the jump
const S={id:'m',name:'TEST momentum',type:'momentum',tf:'1h',x:3,n:6,target:2,stop:3,hold:10,coins:['AAA'],mode:'money'};
const at=i=>T0+i*H,begin=(i,x={})=>({...D.fresh(at(i)),...x});

test('candles: finished ones only, joined without repeats, cut at the last hole',()=>{const b=calm(5);A.equal(D.done(b,'1h',at(4)+H/2).length,4);A.equal(D.join(b.slice(0,3),b.slice(1)).length,5);const j=D.join([[at(1),1,1,1,1,1]],[[at(1),2,2,2,2,2]]);A.equal(j[0][4],2,'the newer copy wins');A.equal(D.whole(b.filter((_,i)=>i!=2),'1h').length,2)});
test('a quiet hour with no trades is filled with a flat candle, and only inside one answer',()=>{const b=D.fill(calm(5).filter((_,i)=>i!=2),'1h');A.equal(b.length,5);A.deepEqual(b[2],[at(2),100,100,100,100,0])});
test('a signal never looks ahead',()=>{const b=calm(80,jump),full=D.ind(b);for(let i=50;i<80;i++){const c=b.slice(0,i+1);A.equal(D.signal(S,c,D.ind(c),i),D.signal(S,b,full,i),'candle '+i)}});
test('if one candle touches both the stop and the target, the stop counts',()=>{const P={side:1,e:100,at:at(1),stop:97,target:103,until:at(9)},q=D.leave(P,[at(1),100,104,96,103,1],'1h');A.equal(q.why,'stop');A.ok(q.x<97)});
test('a gap through the stop pays the worse price',()=>{const q=D.leave({side:1,e:100,at:at(1),stop:97,target:110,until:at(9)},[at(1),90,91,89,90,1],'1h');near(q.x,90*(1-D.SLIP))});
test('costs come off a win and add to a loss',()=>{const P={side:-1,e:100,at:0};near(D.gain(P,{x:98,why:'target',end:288e5}),.02-(D.FEE+D.MAKER*.98+.0001));A.ok(D.gain(P,{x:102,why:'stop',end:0})<-.02-D.FEE)});
test('opens on the close of the signal candle, risks half a percent, and closes at the target',()=>{const b=up(75,{67:[104.5,130,104,104.5,40]}),r=D.step(begin(60),[S],{'AAA|1h':b.slice(0,62)},at(61)+1),P=r.st.open[0];
 A.equal(r.opened.length,1);A.equal(P.at,at(61));near(P.e,104.5*(1+D.SLIP),1e-9);A.ok(P.money);const worst=P.size*((P.e-P.stop)/P.e+2*D.FEE);near(worst,D.START*D.RISK,.02);
 const z=D.step(r.st,[S],{'AAA|1h':b},at(70));A.equal(z.closed.length,1);A.equal(z.closed[0].why,'target');near(z.st.bal,D.START+z.closed[0].pnl,1e-6);A.equal(z.st.open.length,0);A.equal(z.st.won,1);A.equal(z.st.n,1)});
test('running it again, or in small steps, gives the same trades',()=>{const b=up(75,{67:[104.5,130,104,104.5,40]}),one=D.step(begin(55),[S],{'AAA|1h':b},at(74));let st=begin(55),ids=[];for(let i=56;i<=74;i++){const r=D.step(st,[S],{'AAA|1h':b.slice(0,i+1)},at(i)+5);st=r.st;ids.push(...r.closed.map(x=>x.id));const again=D.step(st,[S],{'AAA|1h':b.slice(0,i+1)},at(i)+9);A.equal(again.closed.length+again.opened.length,0)}
 A.deepEqual(ids,one.closed.map(x=>x.id));near(st.bal,one.st.bal,1e-9)});
test('nothing before he started is ever counted',()=>{const r=D.step(begin(70),[S],{'AAA|1h':calm(75,jump)},at(74));A.equal(r.opened.length+r.closed.length,0)});
test('missing prices make him wait, then he says what he missed',()=>{const b=calm(150,jump),late={'AAA|1h':b.slice(66)};let r=D.step(begin(55),[S],late,at(74));A.equal(r.st.at['1h'],at(55),'he waits');A.deepEqual(r.wait,['AAA|1h']);
 r=D.step(r.st,[S],late,at(149));A.equal(r.st.gaps.length,1);A.equal(r.st.at['1h'],at(149));A.equal(r.opened.length,0,'the signal in the hole is not invented')});
test('no more than the limit is open at once, and a skipped trade is watched without money',()=>{const C='ABCDEFGHIJ'.split(''),s={...S,coins:C},d=Object.fromEntries(C.map(c=>[c+'|1h',calm(62,jump)])),r=D.step(begin(60),[s],d,at(61)+1);A.equal(r.st.open.filter(p=>p.money).length,D.MAXOPEN);A.equal(r.st.open.length,10);A.ok(r.st.open.filter(p=>!p.money).every(p=>p.skip))});
test('one coin is never held twice with money',()=>{const r=D.step(begin(60),[S,{...S,id:'k'}],{'AAA|1h':calm(62,jump)},at(61)+1);A.deepEqual(r.st.open.map(p=>!!p.money),[true,false])});
test('a watched setup never moves the balance',()=>{const b=up(75,{67:[104.5,130,104,104.5,40]}),r=D.step(begin(55),[{...S,mode:'watch'}],{'AAA|1h':b},at(74));A.equal(r.closed.length,1);A.equal(r.st.bal,D.START);A.equal(r.st.n,0)});
const rows=(k,f)=>Array.from({length:k},(_,i)=>f(i));
test('a setup that loses over a hundred trades is rested, even at a 90% win rate, and must earn its way back',()=>{const st=begin(0),s=[S];for(const r of rows(D.BENCH,i=>i%10==9?-.2:.01))D.learn(st,s,{s:'m',r,end:at(1),money:1});A.equal(D.modeOf(st,S),'watch');A.equal(st.learn.length,1);A.match(st.learn[0].t,/won 90/);
 rows(D.BENCH,i=>D.learn(st,s,{s:'m',r:i==3?5:-.01,end:at(24*i),money:0}));A.equal(D.modeOf(st,S),'watch','one lucky day is not enough');rows(D.BENCH,i=>D.learn(st,s,{s:'m',r:.01,end:at(24*i),money:0}));A.equal(D.modeOf(st,S),'money')});
const week=(n,f)=>rows(n,i=>[new Date(Date.UTC(2025,0,3)+i*7*864e5).toISOString().slice(0,10),f(i)]);
const shop=(w,x={})=>{const st=begin(0);return{st,go:n=>D.stocks(st,[{sym:'AAA',name:'TEST',w:w.slice(0,n+1),d:w.slice(0,n+1),...x}],Date.parse(w[n][0])+3*864e5)}};
test('stocks: decides after the week, buys at the next close, and one week below is not enough to sell',()=>{const{st,go}=shop(week(73,i=>i<71?100+i:60));A.equal(go(69).length,0);A.ok(st.ask.AAA.buy);const r=go(70);A.equal(r[0].why,'bought');near(st.hold.AAA.e,170*(1+D.STOCKFEE));A.equal(go(70).length,0,'once a week');go(71);A.ok(st.hold.AAA&&!st.ask.AAA)});
test('stocks: two weeks below sells at the next close, and the loss reaches the balance',()=>{const{st,go}=shop(week(75,i=>i<71?100+i:60));for(const n of[69,70,71,72])go(n);A.equal(st.ask.AAA.buy,0);const r=go(73);A.equal(r[0].why,'below');A.ok(!st.hold.AAA);A.ok(st.bal<D.START);A.equal(st.n,1)});
test('a whole-market fund is bought and never sold',()=>{const{st,go}=shop(week(80,i=>200-i),{fund:1});for(let n=69;n<80;n++)go(n);A.ok(st.hold.AAA);A.ok(!st.ask.AAA)});
test('an unfinished week decides nothing',()=>{const st=begin(0),w=week(70,i=>i<69?200-i:900);A.equal(D.stocks(st,[{sym:'AAA',name:'TEST',w,d:w}],Date.parse(w[69][0])+36e5).length,0)});
test('worth counts open trades at the price now, and leaves out watched ones',()=>{const st=begin(0);st.open=[{c:'AAA',side:-1,e:100,size:200,money:1},{c:'AAA',side:1,e:100,size:999}];st.hold={BBB:{e:10,size:50}};near(D.worth(st,{AAA:95,BBB:11}),1000+200*(.05-D.FEE)+5,1e-9)});
