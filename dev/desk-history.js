/* Tests the paper desk's setups on years of real perpetuals candles, using the same rules file the desk trades with (app/desk.js).
   node dev/desk-history.js <folder of <COIN>-<tf>.json> <tf> [type]
   Settings are chosen on the months before July 2025 and then judged once on the months after, which the choosing never saw. */
const D=require('../app/desk.js'),fs=require('fs'),path=require('path');
const [,,dir,tf,only]=process.argv,CUT=Date.UTC(2025,6,1);
const files=fs.readdirSync(dir).filter(f=>f.endsWith(`-${tf}.json`)),B={};for(const f of files){const b=JSON.parse(fs.readFileSync(path.join(dir,f)));B[f.split('-')[0]]={b,I:D.ind(b)}}
/* every signal on its own, one position a coin at a time, no account limits */
function run(S){const out=[];for(const c in B){const{b,I}=B[c];let i=D.WARM;while(i<b.length-1){const s=D.signal(S,b,I,i);if(!s){i++;continue}const P=D.enter(S,b,I,i,s);let j=i+1,q=null;for(;j<b.length&&!(q=D.leave(P,b[j],S.tf));j++);if(!q)break;out.push({c,t:P.at,r:D.gain(P,q),w:q.why});i=j}}return out}
const sum=L=>{const n=L.length;if(!n)return{n:0,avg:0,win:0,t:0,coins:0,avgx:0};const m=L.reduce((a,x)=>a+x.r,0)/n,v=L.reduce((a,x)=>a+(x.r-m)**2,0)/n,by={},dy={};for(const x of L){by[x.c]=(by[x.c]||0)+x.r;const d=x.t/864e5|0;dy[d]=(dy[d]||0)+x.r}
 const best=Object.entries(dy).sort((a,b)=>b[1]-a[1]).slice(0,3).map(x=>+x[0]),R=L.filter(x=>!best.includes(x.t/864e5|0)),k=Object.values(by);return{n,avg:100*m,win:100*L.filter(x=>x.r>0).length/n,t:m/Math.sqrt(v/n),coins:k.filter(x=>x>0).length+'/'+k.length,avgx:100*R.reduce((a,x)=>a+x.r,0)/Math.max(1,R.length)}};
const G={momentum:[3,4,5,6].flatMap(x=>[6,12,24].map(n=>({x,n}))),fade:[2,3,4,5].map(x=>({x})),wick:[2,3,4].map(x=>({x})),dip:[35,30,25,20].map(x=>({x})),breakout:[0,1].flatMap(x=>[20,55,100].map(n=>({x,n})))};
const show=s=>`${String(s.n).padStart(6)} trades  ${s.win.toFixed(0).padStart(3)}% won  ${(s.avg>=0?'+':'')+s.avg.toFixed(3)}% each  ${(s.avgx>=0?'+':'')+s.avgx.toFixed(3)}% without its 3 best days  t ${s.t.toFixed(1)}  coins ${s.coins}`;
module.exports={run,sum,B};
if(require.main==module)for(const type in G){if(only&&only!=type)continue;const all=[];for(const p of G[type])for(const target of[1,1.5,2,3,5])for(const stop of[1.5,2,3,4,6])for(const hold of[24,60]){const S={type,tf,...p,target,stop,hold},L=run(S),a=sum(L.filter(x=>x.t<CUT));all.push({S,a,L})}
 const ok=all.filter(x=>x.a.n>=150&&x.a.avg>0&&x.a.avgx>0).sort((p,q)=>q.a.t-p.a.t);console.log(`\n== ${type} ${tf}: ${all.length} settings, ${ok.length} made money on the old months`);
 for(const x of ok.slice(0,4))console.log(JSON.stringify(x.S),'\n   old   ',show(x.a),'\n   unseen',show(sum(x.L.filter(y=>y.t>=CUT))));
 const hw=all.filter(x=>x.a.n>=150&&x.a.win>=88).sort((p,q)=>q.a.avg-p.a.avg)[0];if(hw)console.log('  best with 88%+ wins',JSON.stringify(hw.S),'\n   old   ',show(hw.a),'\n   unseen',show(sum(hw.L.filter(y=>y.t>=CUT))))}
