process.argv[2]='null';const {F,multi}=require('./run.js');let bad=0,n=0;
for(const rate of[20,80])for(let sd=1;sd<4;sd++){const w=F.makeWorld(sd,{rate,noise:.3,k:20,growth:.12}),s=F.newDetector(w,sd);for(let d=0;d<60;d++){const o=F.step(s,F.dayCases(w,d,[{x:.5,y:.4,day:20}]),['scan']).scan,m=multi(s.win.flat(),s.win.flat(),s);n++;if(o.s!==m.s||o.x!==m.x||o.y!==m.y)bad++}}
console.log('scan khớp core.js:',n-bad,'/',n)
