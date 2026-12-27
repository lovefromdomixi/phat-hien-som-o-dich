'use strict';
const $=i=>document.getElementById(i),A=$('app'),CB=A.dataset.vai==='canbo',MUC=['thấp','vừa','cao'],MAU=['#dcdcd7','#a9a9a3','#6f6f69'];
const TAM={'67000':[23.0,120.2],'64000':[22.63,120.32]};
let khu=A.dataset.khu,ds=[],so=[],i=0,hen=0,luot=0;
const bd=L.map('ban_do',{preferCanvas:true}).setView(TAM[khu],CB?13:11);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(bd);
L.control.scale({imperial:false}).addTo(bd);
const lop=L.layerGroup().addTo(bd);
const nf=n=>n.toLocaleString('vi-VN'),ngay=s=>s.split('-').reverse().join('/');
// Dựng phần tử bằng textContent, không ghép chuỗi HTML
const el=(t,c,...con)=>{const e=document.createElement(t);if(c)e.className=c;e.append(...con);return e};
const bang=(dau,hang,bam)=>{const b=el('tbody');hang.forEach((h,k)=>{const r=el('tr',bam?'bam':'',...h.map(v=>el('td','',String(v))));if(bam)r.addEventListener('click',()=>bam(k));b.append(r)});return el('div','cuon',el('table','',el('thead','',el('tr','',...dau.map(d=>el('th','',d)))),b))};
const lay=async u=>{const r=await fetch(u);if(r.status===401)location='/dang-nhap';const j=await r.json();if(!r.ok)throw Error(j.loi||'Lỗi máy chủ');return j};
const bao=e=>$('ben').replaceChildren(el('p','',e.message));

function cot(){const c=$('cot'),k=devicePixelRatio||1,w=c.clientWidth,h=c.clientHeight;c.width=w*k;c.height=h*k;if(!so.length)return;const g=c.getContext('2d');g.scale(k,k);const m=Math.max(...so,1),b=(w-16)/so.length;so.forEach((v,j)=>{g.fillStyle=j<=i?'#111':'#bcbcb6';const t=v?Math.max(v/m*(h-2),1):0;g.fillRect(8+j*b,h-t,Math.max(b-1,.6),t)})}

function veNgay(d,r){
  lop.clearLayers();const B=$('ben');
  if(!r.co){B.replaceChildren(el('h3','','Ngày '+ngay(d)),el('p','','Ngày này chưa chạy dự đoán. Bấm “Chạy dự đoán” ở dưới.'));return}
  for(const[a,b,m]of r.o)L.rectangle([a,b],{stroke:false,fillColor:MAU[m],fillOpacity:.5,interactive:false}).addTo(lop);
  for(const[a,b,n,ng]of r.vong){L.circle([a,b],{radius:150,color:'#111',weight:1.5,fillColor:'#ffe600',fillOpacity:.8}).bindTooltip(`${n} ca, nguy cơ ${MUC[5-ng]}, báo từ ${ng} ca`).addTo(lop);
    L.circleMarker([a,b],{radius:4,color:'#111',weight:1,fillColor:'#ffe600',fillOpacity:1,interactive:false}).addTo(lop)}
  for(const[a,b,tay]of r.ca)L.circleMarker([a,b],{radius:tay?4:2,weight:tay?2:0,color:'#111',fillColor:tay?'#fff':'#111',fillOpacity:1,interactive:false}).addTo(lop);
  const o=(n,t)=>el('div','',el('div','lon',nf(n)),t),con=[el('h3','','Ngày '+ngay(d)),el('div','doi',o(r.ca_moi,'ca mới'),o(r.vong.length,'vòng báo động'))];
  con.push(r.vong.length?bang(['Tâm vòng','Số ca','Nguy cơ'],r.vong.slice(0,10).map(v=>[v[0].toFixed(3)+', '+v[1].toFixed(3),v[2],MUC[5-v[3]]+' (≥'+v[3]+')']),k=>bd.setView([r.vong[k][0],r.vong[k][1]],16)):el('p','','Không có báo động mới. Điều này chỉ có nghĩa là chưa đủ ca, không có nghĩa là an toàn.'));
  if(r.vong.length>10)con.push(el('p','phu',`Hiện 10 vòng nhiều ca nhất trong ${nf(r.vong.length)} vòng.`));
  const a=el('a','','Xem các ca của ngày này');a.href='/ca?ngay='+d;con.push(el('p','',a),el('p','phu',`Mô hình số ${r.phien_ban}, học từ ${r.hoc}. Chạy lúc ${r.chay_luc}.`));B.replaceChildren(...con)}

function veTuan(d,r){
  lop.clearLayers();for(const[a,b,n,m]of r){const h=L.rectangle([a,b],{color:'#111',weight:1,fillColor:n===null?'#fff':MAU[m??0],fillOpacity:.65,interactive:false}).addTo(lop);L.marker(h.getBounds().getCenter(),{interactive:false,icon:L.divIcon({className:'so',iconSize:[60,24],html:el('span','',n===null?'<5':nf(n))})}).addTo(lop)}
  const t=new Date(d+'T00:00');t.setDate(t.getDate()-6);const p=x=>String(x).padStart(2,'0');
  $('ben').replaceChildren(el('h3','',`Tuần ${p(t.getDate())}/${p(t.getMonth()+1)} đến ${ngay(d)}`),r.length?bang(['Vùng 5 km','Số ca','Nguy cơ cao nhất'],r.map((c,k)=>['Vùng '+(k+1),c[2]===null?'<5':nf(c[2]),c[2]===null?'không ghi':MUC[c[3]??0]]),k=>bd.fitBounds([r[k][0],r[k][1]],{maxZoom:13})):el('p','','Không có ca nào trong tuần.'))}

async function hien(d){const m=++luot;try{const r=await lay(CB?'/api/ngay?ngay='+d:`/api/tuan?khu=${khu}&den=${d}`);if(m!==luot)return;(CB?veNgay:veTuan)(d,r);if(CB)$('ngay').value=d;cot()}catch(e){dung();bao(e)}}
const toi=k=>{if(!ds.length)return;i=Math.max(0,Math.min(ds.length-1,k));$('keo').value=i;return hien(ds[i])};
const dung=()=>{hen=0;$('chay').textContent='Phát lại'};
async function phat(){while(hen){if(i>=ds.length-1)return dung();const t=performance.now();await toi(i+1);await new Promise(r=>setTimeout(r,Math.max(0,(CB?350:900)-(performance.now()-t))))}}
$('chay').addEventListener('click',()=>{if(hen)return dung();if(!ds.length)return;if(i>=ds.length-1)i=-1;hen=1;$('chay').textContent='Dừng';phat()});
$('lui').addEventListener('click',()=>toi(i-1));$('toi').addEventListener('click',()=>toi(i+1));
$('keo').addEventListener('input',e=>toi(+e.target.value));
if(CB){$('xem').addEventListener('click',()=>{const d=$('ngay').value;if(!d)return;const k=ds.indexOf(d);k<0?hien(d):toi(k)});
  $('f_chay').addEventListener('submit',e=>{const b=e.submitter;setTimeout(()=>{b.disabled=true;b.textContent='Đang chạy…'})})}
else $('khu').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;for(const x of $('khu').children)x.setAttribute('aria-pressed',x===b);khu=b.dataset.k;bd.setView(TAM[khu],11);mo()});
async function mo(){try{const r=await lay(CB?'/api/cac-ngay':'/api/cac-tuan?khu='+khu);ds=CB?r.map(x=>x[0]):r;so=CB?r.map(x=>x[1]):[];$('keo').max=Math.max(0,ds.length-1);
  const d=A.dataset.ngay;if(!ds.length&&!d){lop.clearLayers();$('ben').replaceChildren(el('p','','Chưa có kết quả nào. Cần chạy mô hình trước, xem HUONG-DAN.md.'));return}
  const k=ds.indexOf(d);if(CB&&d&&k<0)return hien(d);await toi(k>=0?k:ds.length-1)}catch(e){bao(e)}}
addEventListener('resize',cot);mo();
