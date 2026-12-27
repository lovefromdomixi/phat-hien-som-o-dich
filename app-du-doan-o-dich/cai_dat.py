# Tạo database, khóa, quyền, nạp dữ liệu Đài Loan và tạo bốn tài khoản web đầu tiên. Chạy một lần.
#   python cai_dat.py                       cài mới
#   python cai_dat.py --may-chu .\SQLEXPRESS   khi SQL Server có tên instance
#   python cai_dat.py --dat-mat-khau quantri   quên mật khẩu một tài khoản web
#   python cai_dat.py --go-bo               xóa database của app để cài lại (có hỏi lại)
import argparse,getpass,gzip,csv,datetime,json,os,re,secrets,socket,subprocess,sys
from pathlib import Path
import pyodbc
from werkzeug.security import generate_password_hash
from csdl import THU_MUC

LOGIN=['app_dangnhap','app_canbo','app_xem','app_quantri','mo_hinh']
TAI_KHOAN=[('canbo_dainam','canbo','67000'),('canbo_caohung','canbo','64000'),('nguoixem','xem',None),('quantri','quantri',None)]

def mat_khau(n=24):
    # đủ loại ký tự theo chính sách mật khẩu của Windows
    return secrets.token_urlsafe(n).replace('_','x').replace('-','y')+'aA1!'

def chay_sql(cn,tep,**thay):
    s=(THU_MUC/'sql'/tep).read_text(encoding='utf-8')
    for k,v in thay.items():s=s.replace('{'+k+'}',str(v).replace("'","''"))
    for doan in re.split(r'(?im)^\s*GO\s*$',s):
        if doan.strip():
            cu=cn.execute(doan)
            while cu.nextset():pass

def khoa_windows(csdl):
    # bỏ PSModulePath: nếu đang mở PowerShell 7 thì biến này làm Windows PowerShell nạp nhầm module
    env={k:v for k,v in os.environ.items() if k.upper()!='PSMODULEPATH'}
    r=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(THU_MUC/'tao_khoa.ps1'),'-Ten',csdl],capture_output=True,text=True,errors='replace',env=env)
    d=r.stdout.split()
    if r.returncode or len(d)!=2:raise SystemExit('Không tạo được khóa mã hóa:\n'+r.stderr)
    return 'MSSQL_CERTIFICATE_STORE',d[0],d[1]

def so(v):return float(v) if v else None

def ca_dai_loan():
    d=datetime.date.fromisoformat
    with gzip.open(THU_MUC/'du_lieu'/'ca_dai_loan_1998.csv.gz','rt',encoding='utf-8') as f:
        return [(r['ma_khu'],d(r['ngay_khoi_phat']),d(r['ngay_thong_bao']),float(r['x_m']),float(r['y_m'])) for r in csv.DictReader(f)]

THEM_CA="INSERT an_danh.ca(ma_khu,ngay_khoi_phat,ngay_thong_bao,x_m,y_m,nguon) VALUES(?,?,?,?,?,'dai_loan')"

def nap(cn):
    """Nạp ca và thời tiết. Phải chạy trước khi bật lọc theo dòng."""
    cn.autocommit=False  # một giao dịch cho cả lần nạp, nhanh hơn nhiều so với ghi từng dòng
    cu=cn.cursor();cu.fast_executemany=True;d=datetime.date.fromisoformat
    L=ca_dai_loan();cu.executemany(THEM_CA,L)
    with open(THU_MUC/'du_lieu'/'thoi_tiet.csv',encoding='utf-8') as f:
        T=[(r['ma_khu'],d(r['ngay']),so(r['nhiet']),so(r['mua'])) for r in csv.DictReader(f)]
    cu.executemany('INSERT an_danh.thoi_tiet(ma_khu,ngay,nhiet,mua) VALUES(?,?,?,?)',T)
    cn.commit();cn.autocommit=True
    return len(L)

def cai(cn,c,khoa,tde=True):
    """cn: kết nối quản trị SQL Server (autocommit, database master). c: cấu hình, được điền thêm. khoa: hàm tạo khóa cột."""
    csdl,tt=c['csdl'],c['tien_to']
    if not re.fullmatch(r'\w+',csdl):raise SystemExit('Tên database chỉ gồm chữ, số và dấu gạch dưới')
    if cn.execute('SELECT DB_ID(?)',csdl).fetchval() is not None:raise SystemExit(f'Database {csdl} đã có. Không ghi đè; xem HUONG-DAN.md, mục "Cài lại từ đầu".')
    if cn.execute("SELECT CAST(SERVERPROPERTY('IsIntegratedSecurityOnly') AS int)").fetchval()==1:
        raise SystemExit('SQL Server đang chỉ cho đăng nhập bằng Windows. Hãy bật chế độ hỗn hợp (Mixed Mode) rồi khởi động lại dịch vụ; xem HUONG-DAN.md.')
    trung=[x for x in LOGIN if cn.execute('SELECT SUSER_ID(?)',tt+x).fetchval() is not None]
    if trung:raise SystemExit(f'Login đã có sẵn: {trung}. Xem HUONG-DAN.md, mục "Cài lại từ đầu".')
    kho,duong_dan,gia_tri=khoa(csdl)
    if not re.fullmatch(r'[0-9A-Fa-f]+',gia_tri):raise SystemExit('Giá trị khóa cột không hợp lệ')
    cn.execute(f'CREATE DATABASE [{csdl}] COLLATE Latin1_General_100_CI_AS');cn.execute(f'USE [{csdl}]')
    print('Tạo bảng');chay_sql(cn,'01_bang.sql')
    cn.execute(f"CREATE COLUMN MASTER KEY KHOA_CHU WITH(KEY_STORE_PROVIDER_NAME=N'{kho}',KEY_PATH=N'{duong_dan}')")
    cn.execute(f"CREATE COLUMN ENCRYPTION KEY KHOA_COT WITH VALUES(COLUMN_MASTER_KEY=KHOA_CHU,ALGORITHM='RSA_OAEP',ENCRYPTED_VALUE=0x{gia_tri})")
    chay_sql(cn,'02_danh_tinh.sql');chay_sql(cn,'03_thu_tuc.sql')
    print('Nạp dữ liệu Đài Loan từ 1998');print(f'  {nap(cn)} ca')
    print('Tạo quyền và bật lọc theo khu')
    for x in LOGIN:cn.execute(f"CREATE LOGIN [{tt}{x}] WITH PASSWORD='{c['mat_khau'][x]}',DEFAULT_DATABASE=[{csdl}]")
    chay_sql(cn,'04_quyen.sql',tien_to=tt)
    tm=cn.execute("SELECT CAST(SERVERPROPERTY('InstanceDefaultLogPath') AS nvarchar(400))").fetchval()
    sao=cn.execute("SELECT CAST(SERVERPROPERTY('InstanceDefaultBackupPath') AS nvarchar(400))").fetchval() or tm
    print('Bật nhật ký của SQL Server');chay_sql(cn,'05_nhat_ky_sql.sql',csdl=csdl,thu_muc_nhat_ky=tm)
    # 4 = Express: không có TDE
    if cn.execute("SELECT CAST(SERVERPROPERTY('EngineEdition') AS int)").fetchval()==4:print('  Bản Express: bỏ qua mã hóa cả tệp (TDE)')
    elif tde:
        ngan='\\' if '\\' in sao else '/'
        c['chung_chi_tde']=sao.rstrip('\\/')+ngan+f'{csdl}_tde_{datetime.datetime.now():%Y%m%d%H%M%S}'
        c['mk_chung_chi_tde'],c['mk_khoa_chu']=mat_khau(),mat_khau()
        print('Mã hóa cả tệp database');chay_sql(cn,'06_ma_hoa_tep.sql',csdl=csdl,mk_khoa_chu=c['mk_khoa_chu'],chung_chi=c['chung_chi_tde'],mk_chung_chi=c['mk_chung_chi_tde'])
    cn.execute(f'USE [{csdl}]');o={}
    for ten,vai,khu in TAI_KHOAN:
        o[ten]=secrets.token_urlsafe(9);cn.execute('EXEC bao_mat.them_nguoi_dung ?,?,?,?',ten,generate_password_hash(o[ten]),vai,khu)
    return o

def go_bo(cn,csdl,tt=''):
    """Xóa database, audit, chứng chỉ TDE và các login của app. Không đụng tới tệp nào trên đĩa ngoài tệp của database."""
    for s in(f"IF EXISTS(SELECT 1 FROM sys.server_audits WHERE name='{csdl}_audit') BEGIN ALTER SERVER AUDIT [{csdl}_audit] WITH(STATE=OFF); DROP SERVER AUDIT [{csdl}_audit] END",
             f"IF DB_ID('{csdl}') IS NOT NULL BEGIN ALTER DATABASE [{csdl}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [{csdl}] END",
             f"IF CERT_ID('{csdl}_tde') IS NOT NULL DROP CERTIFICATE [{csdl}_tde]",
             *[f"IF SUSER_ID('{tt}{x}') IS NOT NULL DROP LOGIN [{tt}{x}]" for x in LOGIN]):
        cu=cn.execute('USE master;'+s)
        while cu.nextset():pass
    if cn.execute('SELECT DB_ID(?)',csdl).fetchval() is not None:raise SystemExit(f'Chưa xóa được database {csdl}. Đóng SSMS và app rồi thử lại.')

def la_may_nay(may_chu):
    t=may_chu.lower().removeprefix('tcp:').split('\\')[0].split(',')[0].strip()
    return t in('localhost','.','127.0.0.1','::1','(local)',socket.gethostname().lower())

def cau_hinh_moi(may_chu,csdl):
    dr=[x for x in pyodbc.drivers() if re.fullmatch(r'ODBC Driver \d+ for SQL Server',x)]
    if not dr:raise SystemExit('Chưa cài ODBC Driver 18 for SQL Server')
    return dict(may_chu=may_chu,csdl=csdl,tien_to='',driver=max(dr,key=lambda x:int(x.split()[2])),tin_chung_chi=la_may_nay(may_chu),
           mat_khau={x:mat_khau() for x in LOGIN},khoa_phien=secrets.token_hex(32))

def noi_quan_tri(c):
    return pyodbc.connect(f"DRIVER={{{c['driver']}}};SERVER={c['may_chu']};DATABASE=master;Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate={'yes' if c['tin_chung_chi'] else 'no'};",autocommit=True)

def main():
    a=argparse.ArgumentParser();a.add_argument('--may-chu',default='localhost');a.add_argument('--csdl',default='DuDoanODich');a.add_argument('--dat-mat-khau',metavar='TEN');a.add_argument('--go-bo',action='store_true');a=a.parse_args()
    tep=Path(os.environ.get('CAU_HINH',THU_MUC/'cau_hinh.json'))
    if a.dat_mat_khau:
        from csdl import noi
        m=secrets.token_urlsafe(9);cn=noi('app_quantri');n=cn.execute('EXEC bao_mat.dat_mat_khau ?,?',a.dat_mat_khau,generate_password_hash(m)).rowcount
        if n==1:cn.execute('EXEC bao_mat.ghi_nhat_ky ?,?,NULL,?','cai_dat.py','Đặt lại mật khẩu',a.dat_mat_khau)
        cn.commit();print(f'Mật khẩu mới của {a.dat_mat_khau}: {m}' if n==1 else 'Không có tài khoản này');return
    if a.go_bo:
        c=json.loads(tep.read_text(encoding='utf-8')) if tep.exists() else None
        ten=c['csdl'] if c else a.csdl
        if not re.fullmatch(r'\w+',ten):raise SystemExit('Tên database không hợp lệ')
        print(f'Sẽ XÓA HẲN database {ten}, gồm mọi ca đã nhập, tài khoản và nhật ký trong app. Không lấy lại được.')
        print('Mật khẩu của chứng chỉ sao lưu vẫn được giữ trong tệp cau_hinh.cu-*.json.')
        if input(f'Gõ đúng tên {ten} để xóa: ').strip()!=ten:print('Không xóa gì.');return
        go_bo(noi_quan_tri(c or cau_hinh_moi(a.may_chu,ten)),ten)
        if tep.exists():tep.rename(tep.with_name(f'cau_hinh.cu-{datetime.datetime.now():%Y%m%d%H%M%S}.json'))
        print('Đã xóa. Chạy lại python cai_dat.py để cài mới.');return
    if tep.exists():raise SystemExit(f'Đã có {tep.name}, nghĩa là app đã được cài. Xem HUONG-DAN.md, mục "Cài lại từ đầu".')
    c=cau_hinh_moi(a.may_chu,a.csdl)
    try:cn=noi_quan_tri(c)
    except pyodbc.Error as e:raise SystemExit(f'Không nối được SQL Server "{a.may_chu}" bằng tài khoản Windows {getpass.getuser()}.\nKiểm tra dịch vụ SQL Server đã chạy và tên máy chủ (xem trong SSMS), rồi thử lại với --may-chu.\nChi tiết: {e}')
    try:o=cai(cn,c,khoa_windows)
    except pyodbc.Error as e:raise SystemExit(f'Cài đặt dừng giữa chừng: {e}\n\nDọn phần đang dở rồi cài lại:\n  python cai_dat.py --go-bo --may-chu "{a.may_chu}" --csdl {a.csdl}\n  python cai_dat.py --may-chu "{a.may_chu}" --csdl {a.csdl}')
    tep.write_text(json.dumps(c,ensure_ascii=False,indent=1),encoding='utf-8')
    if os.name=='nt':
        sid=re.search(r'S-1-[\d-]+',subprocess.run(['whoami','/user'],capture_output=True,text=True,errors='replace').stdout)
        if not sid or subprocess.run(['icacls',str(tep),'/inheritance:r','/grant:r',f'*{sid[0]}:F'],capture_output=True).returncode:
            print(f'CHÚ Ý: chưa khóa được quyền đọc tệp {tep}. Tệp này chứa mật khẩu, đừng gửi cho ai và đừng đưa lên GitHub.')
    print(f'App chỉ chạy được bằng tài khoản Windows đã cài: {getpass.getuser()}')
    print('\nXong. Tài khoản web (ghi lại ngay, chỉ hiện một lần):')
    for t,m in o.items():print(f'  {t:15} {m}')
    print('\nBước tiếp: python mo_hinh/chay.py --tu 2023-05-15 --den 2023-09-15')

if __name__=='__main__':main()
