/* Downloads past candles for dev/desk-history.js from the same place the desk reads its prices. Public prices, no key.
   node dev/desk-prices.js <folder> <tf> <from, such as 2025-04-01> <COIN,COIN,...> [Bitunix or Hyperliquid]     Hyperliquid keeps only its last 5,000 candles */
const P=require('../relay/perps.js'),fs=require('fs'),path=require('path'),[,,dir,tf,from,coins,ex='Bitunix']=process.argv;fs.mkdirSync(dir,{recursive:true});
(async()=>{for(const c of coins.split(',')){const b=(await P.candles(ex,c,tf,Math.ceil((Date.now()-Date.parse(from))/P.TF[tf]))).filter(x=>x[0]>=Date.parse(from));let holes=0;for(let i=1;i<b.length;i++)holes+=b[i][0]-b[i-1][0]!=P.TF[tf];
 fs.writeFileSync(path.join(dir,`${c}-${tf}.json`),JSON.stringify(b));console.log(c,tf,b.length,'candles from',new Date(b[0][0]).toISOString().slice(0,10),holes?holes+' holes':'no holes')}})();
