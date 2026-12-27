'use strict';
const o=document.getElementById('chon'),vd=document.getElementById('vd'),kd=document.getElementById('kd');
const m=L.map(o).setView({'67000':[23.0,120.2],'64000':[22.63,120.32]}[o.dataset.khu],13);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(m);
let c;const ve=()=>{const a=+vd.value,b=+kd.value;if(!a||!b)return;c?c.setLatLng([a,b]):c=L.circleMarker([a,b],{radius:7,color:'#111',weight:2,fillColor:'#ffe600',fillOpacity:1}).addTo(m)};
m.on('click',e=>{vd.value=e.latlng.lat.toFixed(4);kd.value=e.latlng.lng.toFixed(4);ve()});
vd.addEventListener('change',ve);kd.addEventListener('change',ve);ve();
for(const f of document.forms)f.addEventListener('submit',e=>{const b=e.submitter;if(b?.className==='chinh')setTimeout(()=>{b.disabled=true;b.textContent='Đang lưu và chạy dự đoán…'})});
