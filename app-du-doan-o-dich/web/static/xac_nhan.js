'use strict';
for(const f of document.querySelectorAll('form[data-hoi]'))f.addEventListener('submit',e=>{if(!confirm(f.dataset.hoi))return e.preventDefault();const b=e.submitter;setTimeout(()=>{b.disabled=true;b.textContent='Đang xóa…'})});
