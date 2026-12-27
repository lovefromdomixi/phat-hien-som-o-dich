# Test cần một SQL Server trống để thử. Đặt biến môi trường SQL_THU là chuỗi kết nối quản trị (không ghi DATABASE).
# Trên Linux đặt thêm KHO_KHOA_THU là đường dẫn khoa_thu.so (xem khoa_thu.c). Database thử bị xóa và tạo lại mỗi lần chạy.
import json,os,secrets,sys
from pathlib import Path
import pyodbc,pytest
GOC=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(GOC),str(GOC/'mo_hinh')]
import cai_dat
HAU=os.environ.get('HAU_TO_THU','')  # để chạy nhiều nhóm test cùng lúc
CSDL='DuDoanODich_Test'+HAU;TT='test'+HAU+'_'

def _khoa_thu(csdl):return 'KHOA_THU','thu',bytes(b^0x5A for b in secrets.token_bytes(32)).hex()

@pytest.fixture(scope='session')
def quan_tri():
    if 'SQL_THU' not in os.environ:pytest.skip('Chưa đặt SQL_THU')
    return pyodbc.connect(os.environ['SQL_THU'],autocommit=True)

@pytest.fixture(scope='session')
def cau_hinh(quan_tri,tmp_path_factory):
    cai_dat.go_bo(quan_tri,CSDL,TT);so=os.environ.get('KHO_KHOA_THU')
    c=dict(may_chu=os.environ.get('MAY_CHU_THU','localhost'),csdl=CSDL,tien_to=TT,driver='ODBC Driver 18 for SQL Server',tin_chung_chi=True,mat_khau={x:cai_dat.mat_khau() for x in cai_dat.LOGIN},khoa_phien=secrets.token_hex(32),kho_khoa_thu=so)
    c['tai_khoan_thu']=cai_dat.cai(quan_tri,c,_khoa_thu if so else cai_dat.khoa_windows)
    p=tmp_path_factory.mktemp('ch')/'cau_hinh.json';p.write_text(json.dumps(c),encoding='utf-8');os.environ['CAU_HINH']=str(p)
    return c
