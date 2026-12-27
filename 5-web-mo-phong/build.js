// node build.js <thư mục chứa out, outb, outw, outk> <thư mục bang> [nhap]
// Ngưỡng lấy từ các lần chạy không có dịch; bảng mặc định và bảng theo số ca lấy từ do_tre.csv.
const fs=require('fs');const [,,O,B,draft]=process.argv;const core=fs.readFileSync(__dirname+'/core.js','utf8');
const quant=(a,q)=>{a=[...a].sort((x,y)=>x-y);const i=(a.length-1)*q,l=Math.floor(i);return a[l]+(a[Math.min(l+1,a.length-1)]-a[l])*(i-l)};
const rd=(d,r,z)=>fs.readdirSync(`${O}/${d}`).filter(f=>f.startsWith(`null_${r}_${z}_`)&&f.endsWith('.json')).flatMap(f=>JSON.parse(fs.readFileSync(`${O}/${d}/${f}`)));
const THR={};
for(const r of[20,40,80,200])for(const z of['0.3','0.1']){const t=THR[r+'|'+z]={},put=(dirs,ms)=>{const R=dirs.flatMap(d=>rd(d,r,z));if(R.length<1000){if(!draft)throw Error([dirs,r,z,R.length]);ms.forEach(m=>t[m]=m==='cnt'?r*1.6:11.5);return}ms.forEach(m=>t[m]=+quant(R.map(x=>x.max[m]),.95).toFixed(2))};
 put(z==='0.3'||r===40?(r===200?['out','oute']:['out']):['outw'],['km8','km20','mc','px','scan']);put(z==='0.3'&&r<200?['outb']:['outk'],['kmn3','cnt']);}
const L=fs.readFileSync(B+'/do_tre.csv','utf8').trim().split(/\r?\n/).map(l=>l.split(',')),H=L[0];
const row=(m,r=40,bo='main')=>{const l=L.find(l=>l[H.indexOf('bo')]===bo&&l[H.indexOf('ca_ngay')]===r+''&&l[H.indexOf('nhieu')]==='0.3'&&l[H.indexOf('cach')]===m);return Object.fromEntries(l.map((v,i)=>[H[i],v]))};
const PRE=Object.fromEntries([['km','km20'],['mc','mc'],['px','px'],['scan','scan'],['cnt','cnt']].map(([a,b])=>{const r=row(b);return[a,{avg:+r.tre_tb,hit:+r.dung_cho,fa:+r.bao_nham}]}));
const vn=(x,d)=>x.toFixed(d).replace('.',','),fa=Object.values(PRE).map(p=>p.fa*100),mean=m=>vn(+row(m).tre_tb,1),RT=[20,40,80,200,500];
const BYRATE=`<table><thead><tr><th scope="col">Cách làm</th>${RT.map(r=>`<th scope="col">${r}</th>`).join('')}</tr></thead><tbody>${[['km20','K-means++, k = 20'],['px','Vi cụm và quét (đề xuất)'],['scan','Quét Kulldorff đầy đủ']].map(([m,n])=>`<tr><th scope="row">${n}</th>${RT.map(r=>`<td>${vn(+row(m,r,'gop').tre_tb,1)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
const WHY=fs.existsSync(__dirname+'/why.txt')?fs.readFileSync(__dirname+'/why.txt','utf8').trim():draft?'(chờ kết quả)':(()=>{throw Error('thiếu why.txt')})();
const V={CORE:core,THR:JSON.stringify(THR),PRE:JSON.stringify(PRE),SEED:11,DAY0:26,FALO:vn(Math.min(...fa),1)+'%',FAHI:vn(Math.max(...fa),1)+'%',D1:mean('km20'),D2:mean('kmr20'),D3:mean('px'),BYRATE,WHY};
let s=fs.readFileSync(__dirname+'/page.html','utf8');for(const[k,v]of Object.entries(V))s=s.replace(`/*${k}*/`,()=>v);
if(/\/\*[A-Z0-9]+\*\//.test(s))throw Error('còn chỗ trống');fs.writeFileSync(__dirname+(draft?'/nhap.html':'/index.html'),s);console.log(THR,PRE);
