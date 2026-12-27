# Chọn điểm cắt trên 2007-2014 rồi ghi tệp khóa. Trọng số nền w=0,5 chọn bằng xem_dev2.py (bỏ ra từng năm).
import json,datetime
from xem_dev import *
W=.5
TEP=['ma/'+f for f in('nguy_co.py','kiem_tra.py','det.py','ev.py','prep.py','du_lieu.py')]+['ca_da_xu_ly.csv.gz','thoi_tiet_dai_loan.csv']
if __name__=='__main__':
    p=GOC/'thiet_lap_khoa.json'
    if p.exists():raise SystemExit('Đã khóa, không ghi đè')
    G={c:o[c]['g']-W*np.log(o[c]['l0']+.01) for c in CIT};t=toi_uu(G);h=toi_uu({c:chi_thoi_diem(o[c]['A'],G[c]) for c in CIT})
    # vượt cùng kỳ năm trước: số ca vượt nhỏ nhất có báo nhầm không quá quy tắc 4 ca
    vk={c:o[c]['A'][:,3]-dem_cung_ky(o[c]['d'],o[c]['A']) for c in CIT};k=next(k for k in range(1,50) if do({c:v+4-k for c,v in vk.items()})[0]<=FA[4])
    r=dict(w=W,thap=float(t[0]),cao=float(t[1]),bao_nham_nam_cu=float(t[2]),tre_nam_cu=float(t[3]),tg_thap=float(h[0]),tg_cao=float(h[1]),vuot_cung_ky=k,ma_bam={f:bam(GOC/f) for f in TEP},khoa_luc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'))
    p.write_text(json.dumps(r,indent=1));print(r)
