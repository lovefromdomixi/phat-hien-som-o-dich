# Kết nối SQL Server theo từng vai trò. Đọc cau_hinh.json (do cai_dat.py tạo).
import json,os,sys
from pathlib import Path
import pyodbc

for s in(sys.stdout,sys.stderr):
    if hasattr(s,'reconfigure'):s.reconfigure(encoding='utf-8')  # để in tiếng Việt không lỗi khi ghi ra tệp nhật ký trên Windows
pyodbc.pooling=False  # mỗi lần nối là một phiên mới, khu của cán bộ trước không sót lại
THU_MUC=Path(__file__).resolve().parent
KHO_KHOA=1251  # SQL_COPT_SS_CEKEYSTOREPROVIDER, chỉ dùng khi chạy test trên Linux

def doc_cau_hinh():
    p=Path(os.environ.get('CAU_HINH',THU_MUC/'cau_hinh.json'))
    if not p.exists():raise SystemExit(f'Chưa có {p.name}. Hãy chạy: python cai_dat.py')
    return json.loads(p.read_text(encoding='utf-8'))

def noi(vai,ma_khu=None,giai_ma=False,cau_hinh=None):
    """Nối bằng login của một vai trò. ma_khu: khu của cán bộ, ghi vào phiên và khóa lại. giai_ma: đọc được cột danh tính."""
    c=cau_hinh or doc_cau_hinh()
    s=(f"DRIVER={{{c['driver']}}};SERVER={c['may_chu']};DATABASE={c['csdl']};UID={c['tien_to']}{vai};PWD={{{c['mat_khau'][vai]}}};"
       f"Encrypt=yes;TrustServerCertificate={'yes' if c['tin_chung_chi'] else 'no'};APP=DuDoanODich;")
    truoc={}
    if giai_ma:
        s+='ColumnEncryption=Enabled;'
        if c.get('kho_khoa_thu'):truoc={KHO_KHOA:c['kho_khoa_thu']}
    cn=pyodbc.connect(s,attrs_before=truoc,timeout=10)
    if ma_khu is not None:cn.execute("EXEC sp_set_session_context N'ma_khu',?,@read_only=1",ma_khu)
    return cn
