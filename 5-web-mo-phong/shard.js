// node shard.js <kind:null|alt|fa> rate noise from to -> file
const fs=require('fs');const F=new Function('require',fs.readFileSync(__dirname+'/core.js','utf8')+';return {runOnce,step}')(require);
const [,,kind,rate,noise,a,b]=process.argv;const S={null:1e6,alt:5e6,fa:9e6}[kind];const out=[];
for(const k of kind==='null'?[8,20]:[20]){const cfg={rate:+rate,noise:+noise,k,growth:.12};
for(let i=+a;i<+b;i++){const r=F.runOnce(S+i,cfg,kind==='alt');
 if(kind==='null')out.push({k,m:Object.fromEntries(['km','mc','px','scan'].map(m=>[m,Math.max(...r.log.map(o=>o[m].s))]))});
 else out.push({ob:r.ob,log:r.log.map(o=>Object.fromEntries(['km','mc','px','scan'].map(m=>[m,{s:+o[m].s.toFixed(3),x:+(o[m].x||0).toFixed(4),y:+(o[m].y||0).toFixed(4),ms:+o[m].ms.toFixed(3)}])))});}}
fs.mkdirSync('out',{recursive:true});
fs.writeFileSync(`out/${kind}_${rate}_${noise}_${a}.json`,JSON.stringify(out));
