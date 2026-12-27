import datetime,io,re,sys
from pathlib import Path
import pytest
import chay
from csdl import noi
GOC=Path(__file__).resolve().parent.parent
D=datetime.date

@pytest.fixture(scope='module')
def web(cau_hinh):
    m=noi('mo_hinh')  # bỏ kết quả mà các tệp kiểm tra khác để lại trong cùng database
    for t in('bao_dong','nguy_co','lan_chay','tuan_cong_khai','tuan_da_chay'):m.execute('DELETE ket_qua.'+t)
    m.commit();chay.chay(m,D(2023,6,1),D(2023,6,20))
    sys.path.insert(0,str(GOC/'web'));import app;app.app.testing=True;return app.app

class Khach:
    def __init__(s,web,ten=None,mk=None):
        s.c=web.test_client()
        if ten:s.dn=s.gui('/dang-nhap',ten=ten,mat_khau=mk)
    def ma(s):
        s.c.get('/dang-nhap')
        with s.c.session_transaction() as p:return p['csrf']
    def gui(s,u,**k):return s.c.post(u,data=dict(k,csrf=s.ma()),follow_redirects=True,content_type='multipart/form-data')
    def lay(s,u):return s.c.get(u)

@pytest.fixture
def vao(web,cau_hinh):return lambda t:Khach(web,t,cau_hinh['tai_khoan_thu'][t])
CA=dict(ngay_khoi_phat='2023-06-01',ngay_thong_bao='2023-06-05',vi_do='22.999',kinh_do='120.2005',ho_ten='Nguyễn Văn Mẫu',dien_thoai='555 0101',dia_chi='Số 1',thu='on')

def test_chua_dang_nhap(web):
    k=Khach(web);assert k.lay('/').status_code==302 and k.lay('/api/ngay?ngay=2023-06-01').status_code==401 and k.gui('/xoa-ca-thu').status_code==401

def test_thieu_csrf_thi_tu_choi(web,vao):
    assert vao('canbo_dainam').c.post('/nhap-ca',data=CA).status_code==400

@pytest.mark.parametrize('ten,duoc',[('canbo_dainam',{'/nhap-ca','/ca','/api/cac-ngay','/api/ngay?ngay=2023-06-10'}),('nguoixem',{'/api/cac-tuan?khu=67000','/api/tuan?khu=67000&den=2023-06-11'}),('quantri',set())])
def test_moi_vai_chi_vao_phan_cua_minh(vao,ten,duoc):
    k=vao(ten);assert k.lay('/').status_code==200
    for u in('/nhap-ca','/ca','/api/cac-ngay','/api/ngay?ngay=2023-06-10','/api/cac-tuan?khu=67000','/api/tuan?khu=67000&den=2023-06-11'):assert k.lay(u).status_code==(200 if u in duoc else 403),u
    if ten!='quantri':assert k.gui('/tai-khoan',ten='hacker',vai_tro='quantri').status_code==403

def test_nhap_tep_mau_thi_co_bao_dong_roi_xoa_thi_het(vao):
    k=vao('canbo_dainam');u='/api/ngay?ngay=2023-06-06';assert k.lay(u).json['vong']==[]
    r=k.gui('/nhap-tep',thu='on',tep=(io.BytesIO((GOC/'mau'/'ca_gia_lap_dai_nam.csv').read_bytes()),'a.csv'));t=r.get_data(as_text=True)
    assert 'Đã thêm 5 ca' in t and 'Đã chạy lại dự đoán từ 02/06/2023' in t
    v=k.lay(u).json['vong'];assert len(v)==1 and v[0][2]==5
    assert vao('canbo_caohung').lay(u).json['vong']==[]
    q=vao('quantri').lay('/').get_data(as_text=True);assert '0x01' in q and 'Nguyễn Văn Mẫu' not in q
    assert 'Đã xóa 5 ca thử' in k.gui('/xoa-ca-thu').get_data(as_text=True) and k.lay(u).json['vong']==[]

def test_nhap_lai_cung_tep_thi_tu_choi_va_xoa_thi_moi_ngay_nhu_cu(vao):
    k=vao('canbo_dainam');L=lambda:[k.lay(f'/api/ngay?ngay=2023-06-{d:02}').json for d in range(1,21)];bo=lambda r:[{a:b for a,b in x.items() if a!='chay_luc'} for x in r]
    t=(GOC/'mau'/'ca_gia_lap_dai_nam.csv').read_bytes();truoc=bo(L());nhap=lambda:k.gui('/nhap-tep',thu='on',tep=(io.BytesIO(t),'a.csv')).get_data(as_text=True)
    assert 'đến 20/06/2023' in nhap() and bo(L())!=truoc and 'đã được nhập trước đó' in nhap()
    k.gui('/xoa-ca-thu');assert bo(L())==truoc

def test_tep_co_ca_2006_van_cap_nhat_duoc_2023(vao):
    k=vao('canbo_dainam');s='ngay_khoi_phat,ngay_thong_bao,vi_do,kinh_do\r2006-06-01,2006-06-02,22.999,120.2\r2023-06-18,2023-06-19,22.999,120.2\r'
    import app;goc=app.chay_lai;goi=[];app.chay_lai=lambda a,b:goi.append((a,b))
    try:assert 'Đã thêm 2 ca' in k.gui('/nhap-tep',thu='on',tep=(io.BytesIO(s.encode()),'a.csv')).get_data(as_text=True)
    finally:app.chay_lai=goc
    assert goi[0][0]==D(2007,1,1);noi_=noi('app_canbo','67000');noi_.execute('EXEC an_danh.xoa_ca_thu');noi_.commit()

def test_loi_hien_bang_tieng_viet(vao,monkeypatch):
    k=vao('canbo_dainam');assert k.c.post('/nhap-ca',data={'csrf':'ă'}).status_code==400 and 'trực tiếp' in k.lay('/chay').get_data(as_text=True)
    assert 'javascript' in k.lay('/static/ban_do.js').content_type
    import app;monkeypatch.setattr(app,'mot_ca',lambda m:1/0);t=k.gui('/ca/1/mo');assert t.status_code==500 and 'App gặp lỗi' in t.get_data(as_text=True)

def test_mo_sua_danh_tinh_va_nhat_ky(vao):
    k=vao('canbo_dainam');k.gui('/nhap-ca',**CA);ma=re.search(r'/ca/(\d+)/mo',k.lay('/ca').get_data(as_text=True))[1]
    assert 'Nguyễn Văn Mẫu' not in k.lay('/ca').get_data(as_text=True)
    assert 'Nguyễn Văn Mẫu' in k.gui(f'/ca/{ma}/mo').get_data(as_text=True)
    k.gui(f'/ca/{ma}/danh-tinh',ho_ten='Tên Đã Sửa',dien_thoai='',dia_chi='');assert 'Tên Đã Sửa' in k.gui(f'/ca/{ma}/mo').get_data(as_text=True)
    assert vao('canbo_caohung').gui(f'/ca/{ma}/mo').status_code==404
    q=vao('quantri').lay('/').get_data(as_text=True);assert 'Mở danh tính' in q and 'Sửa danh tính' in q
    assert f'Đã xóa ca {ma}' in k.gui(f'/ca/{ma}/xoa').get_data(as_text=True)

@pytest.mark.parametrize('sua,loi',[({'ngay_thong_bao':'2023-05-01'},'sớm hơn'),({'ngay_thong_bao':'2999-01-01'},'tương lai'),({'vi_do':'abc'},'phải là số'),({'vi_do':'nan'},'nằm ngoài'),({'vi_do':'10.7'},'nằm ngoài'),({'ngay_khoi_phat':'1/6/2023'},'dạng 2023-06-10')])
def test_ca_sai_thi_khong_luu(vao,sua,loi):
    k=vao('canbo_dainam');assert loi in k.gui('/nhap-ca',**{**CA,**sua}).get_data(as_text=True);assert '/mo' not in k.lay('/ca').get_data(as_text=True)

def test_tep_co_mot_dong_sai_thi_khong_luu_dong_nao(vao):
    k=vao('canbo_dainam');s='ngay_khoi_phat;ngay_thong_bao;vi_do;kinh_do\n2023-06-01;2023-06-02;22.999;120.2\n2023-06-01;2023-06-02;0;0\n'
    assert 'Dòng 3' in k.gui('/nhap-tep',tep=(io.BytesIO(s.encode()),'a.csv')).get_data(as_text=True) and 'Chưa có ca nào' in k.lay('/ca').get_data(as_text=True)

def test_du_lieu_hien_thi_duoc_thoat_html(vao):
    k=vao('canbo_dainam');k.gui('/nhap-ca',**{**CA,'ho_ten':'<script>x</script>'});ma=re.search(r'/ca/(\d+)/mo',k.lay('/ca').get_data(as_text=True))[1]
    assert '<script>x' not in k.gui(f'/ca/{ma}/mo').get_data(as_text=True);k.gui('/xoa-ca-thu')

def test_quan_tri_tao_khoa_va_dat_lai_mat_khau(web,vao):
    q=vao('quantri');m=re.search(r'chỉ hiện một lần\): ([\w-]+)',q.gui('/tai-khoan',ten='moi_1',vai_tro='canbo',ma_khu='64000').get_data(as_text=True))[1]
    k=Khach(web,'moi_1',m);assert k.lay('/').status_code==200
    q.gui('/tai-khoan/moi_1/mat-khau');assert k.lay('/').status_code==302           # phiên cũ hết hiệu lực
    q.gui('/tai-khoan/moi_1/khoa');assert 'Sai tên hoặc mật khẩu' in Khach(web,'moi_1',m).dn.get_data(as_text=True)
    assert 'Không thể tự khóa' in q.gui('/tai-khoan/quantri/khoa').get_data(as_text=True)

def test_sai_5_lan_thi_khoa_tam(web,vao):
    m=re.search(r'chỉ hiện một lần\): ([\w-]+)',vao('quantri').gui('/tai-khoan',ten='moi_2',vai_tro='xem').get_data(as_text=True))[1]
    for _ in range(5):Khach(web,'moi_2','sai')
    assert Khach(web,'moi_2',m).lay('/').status_code==302

def test_nguoi_xem_khong_thay_so_nho(vao):
    k=vao('nguoixem');w=k.lay('/api/cac-tuan?khu=67000').json;assert w==['2023-06-04','2023-06-11','2023-06-18']
    r=k.lay('/api/tuan?khu=67000&den=2023-06-18').json;assert r and all(x[2] is None or x[2]>=5 for x in r)
