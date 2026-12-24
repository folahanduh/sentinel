/* unpack BODY into two typed arrays sets; mirrored parts are duplicated here */
async function unpackBody(){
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
