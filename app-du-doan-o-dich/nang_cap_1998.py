# Nâng app đã cài bằng bản cũ (học từ 2007) lên đúng mô hình đã đo (học từ 1998). Đóng app trước khi chạy.
#   python nang_cap_1998.py
# Chỉ thêm ca Đài Loan 1998-2006 và tính lại các ngày đã chạy. Giữ nguyên tài khoản, mật khẩu, ca đã nhập và nhật ký.
# Chạy lại nhiều lần cũng không sao.
import datetime,sys
import pyodbc
import cai_dat
from csdl import THU_MUC,doc_cau_hinh,noi
sys.path.insert(0,str(THU_MUC/'mo_hinh'))
import chay

def them_ca_cu(cn):
    """cn: kết nối quản trị, đang ở database của app. Tất cả trong một giao dịch: có lỗi thì trở lại như cũ, bộ lọc theo khu vẫn bật."""
    cn.autocommit=False
    try:
        cu=cn.cursor();cu.execute('ALTER SECURITY POLICY bao_mat.loc_theo_khu WITH(STATE=OFF)')
        if cu.execute("SELECT TOP 1 1 FROM an_danh.ca WHERE nguon='dai_loan' AND ngay_thong_bao<'2007-01-01'").fetchone():return 0
        L=[r for r in cai_dat.ca_dai_loan() if r[2]<datetime.date(2007,1,1)]
        cu.fast_executemany=True;cu.executemany(cai_dat.THEM_CA,L)
        cu.execute('ALTER SECURITY POLICY bao_mat.loc_theo_khu WITH(STATE=ON)');cn.commit();return len(L)
    finally:cn.rollback();cn.autocommit=True

def chay_lai(cn):
    """Tính lại những ngày còn mang kết quả của mô hình cũ. cn: tài khoản mo_hinh."""
    n=0;mot=datetime.timedelta(days=1)
    for c in chay.KHU:
        N=[r.ngay for r in cn.execute('SELECT l.ngay FROM ket_qua.lan_chay l JOIN ket_qua.mo_hinh m ON m.phien_ban=l.phien_ban WHERE l.ma_khu=? AND m.hoc_tu<>? ORDER BY l.ngay',c,chay.ngay(chay.BAT_DAU))]
        S=set(N);dau=[d for d in N if d-mot not in S];cuoi=[d for d in N if d+mot not in S]
        for a,b in zip(dau,cuoi):print(f'Tính lại khu {c}: {a} đến {b}');chay.chay(cn,a,b,(c,))
        n+=len(N)
    return n

if __name__=='__main__':
    try:c=doc_cau_hinh()
    except SystemExit:raise SystemExit('Không thấy cau_hinh.json. Hãy chép các tệp mới đè vào đúng thư mục đã cài app rồi chạy lại ở đó. Đừng chạy cai_dat.py hay --go-bo, vì sẽ mất dữ liệu đã nhập.')
    try:q=cai_dat.noi_quan_tri(c)
    except pyodbc.Error as e:raise SystemExit(f'Không nối được SQL Server. Kiểm tra dịch vụ SQL Server đã chạy, và dùng đúng tài khoản Windows đã cài app.\nChi tiết: {e}')
    q.execute(f"USE [{c['csdl']}]")
    n=them_ca_cu(q);print(f'Đã thêm {n} ca từ 1998 đến 2006' if n else 'Ca từ 1998 đã có sẵn')
    try:n=chay_lai(noi('mo_hinh'))
    except chay.LoiChay as e:raise SystemExit(str(e))
    print(f'Xong. Đã tính lại {n} lượt ngày bằng mô hình học từ 1998. Mật khẩu và ca đã nhập giữ nguyên.')
