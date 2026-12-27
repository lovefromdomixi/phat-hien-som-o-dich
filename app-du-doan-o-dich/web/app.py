# Trang web. Mỗi vai trò dùng một login SQL riêng nên lỗi ở trang này cũng không đọc được quá quyền của vai trò đó.
#   python web/app.py      rồi mở http://127.0.0.1:8000
import csv,datetime,io,math,mimetypes,os,re,secrets,subprocess,sys,threading
from functools import wraps
from pathlib import Path
import pyodbc
from flask import Flask,abort,flash,g,jsonify,redirect,render_template,request,session,url_for
from werkzeug.security import check_password_hash,generate_password_hash
GOC=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(GOC))
from csdl import doc_cau_hinh,noi

for k,v in(('text/javascript','.js'),('text/css','.css'),('font/woff2','.woff2')):mimetypes.add_type(k,v)  # một số máy Windows khai báo sai kiểu tệp .js
app=Flask(__name__)
app.config.update(SECRET_KEY=doc_cau_hinh()['khoa_phien'],SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',MAX_CONTENT_LENGTH=1024*1024,PERMANENT_SESSION_LIFETIME=datetime.timedelta(hours=8))
LON0,LAT0,M_LON,M_LAT=120.3,22.85,111320*math.cos(math.radians(22.85)),110750   # cùng phép đổi tọa độ với dữ liệu gốc
VAI={'canbo':'Cán bộ y tế','xem':'Người xem','quantri':'Quản trị'}
BAM_GIA=generate_password_hash(secrets.token_hex(8))
dang_chay=threading.Lock()

def vi_do(x,y):return round(LAT0+y/M_LAT,6),round(LON0+x/M_LON,6)
def o_vuong(i,j,m):return [vi_do(i*m,j*m),vi_do((i+1)*m,(j+1)*m)]
def doc_ngay(s):
    try:return datetime.date.fromisoformat((s or '').strip())
    except ValueError:return None

# ---------- đăng nhập và quyền
@app.before_request
def ai_dang_vao():
    g.nd=None
    if request.endpoint=='static':return
    if 'ten' in session:
        r=noi('app_dangnhap').execute('EXEC bao_mat.tra_nguoi_dung ?',session['ten']).fetchone()
        if r and not r.khoa and r.mat_khau_bam[-16:]==session.get('dau'):g.nd=r
        else:session.clear()
    session.setdefault('csrf',secrets.token_hex(16))
    if request.method=='POST' and not secrets.compare_digest(request.form.get('csrf','').encode(),session['csrf'].encode()):abort(400,'Trang đã cũ, hãy tải lại rồi thử lại')

@app.context_processor
def chung():return dict(nd=g.get('nd'),csrf=session.get('csrf'),VAI=VAI)

@app.after_request
def dau_trang(r):
    r.headers['Content-Security-Policy']="default-src 'self'; img-src 'self' data: https://tile.openstreetmap.org; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
    r.headers['X-Content-Type-Options']='nosniff'
    if request.endpoint!='static':r.headers['Cache-Control']='no-store'
    return r

def can(*vai):
    def b(f):
        @wraps(f)
        def h(*a,**k):
            if not g.nd:return redirect(url_for('dang_nhap')) if request.method=='GET' and not request.path.startswith('/api/') else abort(401)
            if g.nd.vai_tro not in vai:abort(403)
            return f(*a,**k)
        return h
    return b

def db(giai_ma=False):
    return noi('app_canbo',g.nd.ma_khu,giai_ma) if g.nd.vai_tro=='canbo' else noi('app_'+g.nd.vai_tro)

def ghi_lai(cn,viec,ma_ca=None,chi_tiet=None):cn.execute('EXEC bao_mat.ghi_nhat_ky ?,?,?,?',g.nd.ten,viec,ma_ca,chi_tiet)

@app.errorhandler(400)
@app.errorhandler(401)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(405)
@app.errorhandler(413)
def loi(e):
    t={401:'Bạn cần đăng nhập lại',403:'Vai trò của bạn không được mở trang này',404:'Không có trang này',405:'Không mở trang này trực tiếp được',413:'Tệp quá lớn, tối đa 1 MB'}.get(e.code,e.description)
    return (jsonify(loi=t) if request.path.startswith('/api/') else render_template('loi.html',t=t)),e.code

@app.errorhandler(Exception)
def loi_khac(e):
    app.logger.error('Lỗi ở %s',request.path,exc_info=e);g.nd=None
    if isinstance(e,(pyodbc.OperationalError,pyodbc.InterfaceError)):t='Không nối được SQL Server. Kiểm tra dịch vụ SQL Server đã chạy chưa.'
    elif isinstance(e,pyodbc.Error):t='SQL Server báo lỗi. Nếu lỗi xảy ra khi mở hoặc lưu danh tính, hãy chạy app bằng đúng tài khoản Windows đã cài.'
    else:t='App gặp lỗi. Chi tiết nằm ở cửa sổ đang chạy app.'
    return (jsonify(loi=t) if request.path.startswith('/api/') else render_template('loi.html',t=t)),500

@app.route('/dang-nhap',methods=['GET','POST'])
def dang_nhap():
    if request.method=='POST':
        ten=request.form.get('ten','').strip()[:40];cn=noi('app_dangnhap')
        r=cn.execute('EXEC bao_mat.tra_nguoi_dung ?',ten).fetchone()
        dung=check_password_hash(r.mat_khau_bam if r else BAM_GIA,request.form.get('mat_khau',''))
        if r and not r.khoa and not r.tam_khoa:
            cn.execute('EXEC bao_mat.ghi_dang_nhap ?,?',ten,dung);cn.commit()
            if dung:
                session.clear();session.permanent=True;session['ten'],session['dau']=r.ten,r.mat_khau_bam[-16:]
                return redirect(url_for('trang_dau'))
        flash('Sai tên hoặc mật khẩu, hoặc tài khoản đang bị khóa. Sai 5 lần liên tiếp thì phải chờ 10 phút.')
    return render_template('dang_nhap.html')

@app.post('/dang-xuat')
def dang_xuat():session.clear();return redirect(url_for('dang_nhap'))

@app.get('/')
@can('canbo','xem','quantri')
def trang_dau():
    if g.nd.vai_tro=='quantri':return trang_quan_tri()
    khu=db().execute('SELECT ma_khu,ten FROM ket_qua.khu ORDER BY ma_khu DESC').fetchall()
    if g.nd.vai_tro=='canbo':khu=[k for k in khu if k.ma_khu==g.nd.ma_khu]
    return render_template('ban_do.html',khu=khu,ngay=doc_ngay(request.args.get('ngay')))

# ---------- cán bộ y tế
@app.get('/api/cac-ngay')
@can('canbo')
def cac_ngay():return jsonify([[r.ngay.isoformat(),r.ca_moi] for r in db().execute('SELECT ngay,ca_moi FROM ket_qua.lan_chay WHERE ma_khu=? ORDER BY ngay',g.nd.ma_khu)])

@app.get('/api/ngay')
@can('canbo')
def mot_ngay():
    d=doc_ngay(request.args.get('ngay')) or abort(400,'Ngày không hợp lệ');cn=db();k=g.nd.ma_khu
    r=cn.execute('SELECT l.ca_moi,l.chay_luc,l.phien_ban,m.hoc_tu,m.hoc_den FROM ket_qua.lan_chay l JOIN ket_qua.mo_hinh m ON m.phien_ban=l.phien_ban WHERE l.ma_khu=? AND l.ngay=?',k,d).fetchone()
    if not r:return jsonify(co=False)
    return jsonify(co=True,ca_moi=r.ca_moi,chay_luc=f'{r.chay_luc:%H:%M %d/%m/%Y}',phien_ban=r.phien_ban,hoc=f'{r.hoc_tu:%d/%m/%Y} đến {r.hoc_den:%d/%m/%Y}',
        ca=[[*vi_do(x.x_m,x.y_m),x.nguon!='dai_loan'] for x in cn.execute('SELECT x_m,y_m,nguon FROM an_danh.ca WHERE ngay_thong_bao>DATEADD(day,-14,?) AND ngay_thong_bao<=?',d,d)],
        vong=[[*vi_do(x.x_m,x.y_m),x.so_ca,x.nguong] for x in cn.execute('SELECT x_m,y_m,so_ca,nguong FROM ket_qua.bao_dong WHERE ma_khu=? AND ngay=? ORDER BY so_ca DESC',k,d)],
        o=[[*o_vuong(x.ox,x.oy,1000),x.muc] for x in cn.execute('SELECT ox,oy,muc FROM ket_qua.nguy_co WHERE ma_khu=? AND ngay=?',k,d)])

def chay_lai(tu,den):
    """Chạy mô hình cho khu của cán bộ, bằng tài khoản riêng của mô hình, trong một tiến trình khác. Trả về lỗi hoặc None."""
    with dang_chay:
        try:r=subprocess.run([sys.executable,str(GOC/'mo_hinh'/'chay.py'),'--tu',str(tu),'--den',str(den),'--khu',g.nd.ma_khu],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=600,env={**os.environ,'PYTHONIOENCODING':'utf-8'})
        except subprocess.TimeoutExpired:return 'Mô hình chạy quá 10 phút nên đã dừng'
    if r.returncode:
        app.logger.error(r.stderr)
        return 'mô hình bị lỗi, chi tiết ở cửa sổ đang chạy app' if 'Traceback' in r.stderr or not r.stderr.strip() else r.stderr.strip().splitlines()[-1]

def cap_nhat_quanh(cn,tu,den):
    """Ca thêm hoặc xóa làm đổi mức nguy cơ các ngày sau đó: chạy lại hết những ngày liền sau đã có kết quả, tối đa một năm."""
    tu=max(tu,NGAY_DAU)
    if den<tu:return flash('App chỉ dự đoán từ năm 2007, nên không có ngày nào cần chạy lại.')
    co={r.ngay for r in cn.execute('SELECT ngay FROM ket_qua.lan_chay WHERE ma_khu=? AND ngay>?',g.nd.ma_khu,den)};d,mot=den,datetime.timedelta(days=1)
    while d+mot in co and (d-tu).days<365:d+=mot
    e=chay_lai(tu,d)
    if e:flash(f'Chưa cập nhật được dự đoán: {e}')
    else:flash(f'Đã chạy lại dự đoán từ {tu:%d/%m/%Y} đến {d:%d/%m/%Y}.'+(' Các ngày sau đó chưa tính lại.' if co and max(co)>d else ''))

@app.post('/chay')
@can('canbo')
def chay():
    d=doc_ngay(request.form.get('ngay')) or abort(400,'Ngày không hợp lệ');e=chay_lai(d,d);cn=db();ghi_lai(cn,'Chạy mô hình',chi_tiet=str(d));cn.commit()
    flash(e or f'Đã chạy dự đoán ngày {d:%d/%m/%Y}.');return redirect(url_for('trang_dau',ngay=d))

NGAY_DAU=datetime.date(2007,1,1)  # các năm trước chỉ dùng để học
COT=['ngay_khoi_phat','ngay_thong_bao','vi_do','kinh_do']
DANH_TINH=[('ho_ten',100),('dien_thoai',20),('dia_chi',200)]
def kiem_ca(r):
    """Đổi một dòng nhập thành ca; trả về (ca, danh tính) hoặc câu báo lỗi."""
    a,b=doc_ngay(r.get('ngay_khoi_phat')),doc_ngay(r.get('ngay_thong_bao'))
    if not a or not b:return 'ngày phải có dạng 2023-06-10'
    if b<a:return 'ngày thông báo sớm hơn ngày khởi phát'
    if b>datetime.date.today():return 'ngày thông báo ở tương lai'
    if a<datetime.date(1998,1,1):return 'app chỉ nhận ca từ 1998'
    try:la,lo=float(r['vi_do']),float(r['kinh_do'])
    except(KeyError,TypeError,ValueError):return 'vĩ độ, kinh độ phải là số'
    if not(22.4<=la<=23.5 and 120<=lo<=121.1):return 'vị trí nằm ngoài vùng Đài Nam và Cao Hùng'
    dt=[(r.get(k) or '').strip() or None for k,_ in DANH_TINH]
    for (k,n),v in zip(DANH_TINH,dt):
        if v and len(v)>n:return f'{k} dài quá {n} ký tự'
    # làm tròn 100 m: không lưu đúng vị trí nhà trong phần ẩn danh
    return (a,b,float(round((lo-LON0)*M_LON/100)*100),float(round((la-LAT0)*M_LAT/100)*100)),dt

def ghi_danh_tinh(cn,s,dau,dt,cuoi=()):
    cu=cn.cursor();cu.setinputsizes([None]*len(dau)+[(pyodbc.SQL_WVARCHAR,n,0) for _,n in DANH_TINH]+[None]*len(cuoi));cu.execute(s,*dau,*dt,*cuoi);return cu.rowcount

def them_ca(ds,thu):
    cn=db(giai_ma=True);k=g.nd.ma_khu;nguon='thu' if thu else 'nhap'
    xa=sum(not cn.execute("SELECT TOP 1 1 FROM an_danh.ca WHERE nguon='dai_loan' AND x_m BETWEEN ? AND ? AND y_m BETWEEN ? AND ?",x-3000,x+3000,y-3000,y+3000).fetchone() for (_,_,x,y),_ in ds)
    if xa:flash(f'Lưu ý: {xa} ca nằm cách hơn 3 km mọi ca từng có của khu này. Hãy kiểm tra lại vị trí.')
    for (a,b,x,y),dt in ds:
        m=cn.execute('INSERT an_danh.ca(ma_khu,ngay_khoi_phat,ngay_thong_bao,x_m,y_m,nguon) OUTPUT inserted.ma_ca VALUES(?,?,?,?,?,?)',k,a,b,x,y,nguon).fetchval()
        if any(dt):ghi_danh_tinh(cn,'INSERT danh_tinh.benh_nhan(ma_ca,ma_khu,ho_ten,dien_thoai,dia_chi) VALUES(?,?,?,?,?)',(m,k),dt)
        ghi_lai(cn,'Nhập ca',m,nguon)
    cn.commit();flash(f'Đã thêm {len(ds)} ca.');tu,den=min(c[0][1] for c in ds),max(c[0][1] for c in ds);cap_nhat_quanh(cn,tu,den);return den

@app.route('/nhap-ca',methods=['GET','POST'])
@can('canbo')
def nhap_ca():
    if request.method=='POST':
        r=kiem_ca(request.form)
        if not isinstance(r,str):return redirect(url_for('trang_dau',ngay=them_ca([r],'thu' in request.form)))
        flash('Chưa lưu: '+r)
    ten=db().execute('SELECT ten FROM ket_qua.khu WHERE ma_khu=?',g.nd.ma_khu).fetchval()
    return render_template('nhap_ca.html',f=request.form,ten_khu=ten,cot=COT+[k for k,_ in DANH_TINH])

@app.post('/nhap-tep')
@can('canbo')
def nhap_tep():
    t=request.files.get('tep');loi_,ds=[],[]
    try:s=t.read().decode('utf-8-sig') if t else ''
    except UnicodeDecodeError:s='';loi_=['Tệp không phải UTF-8. Trong Excel hãy lưu dạng “CSV UTF-8”.']
    s=s.replace('\r\n','\n').replace('\r','\n').replace('\0','');dong1=s.split('\n',1)[0];R=csv.DictReader(io.StringIO(s),delimiter=';' if dong1.count(';')>dong1.count(',') else ',')
    if not loi_ and not set(COT)<=set(R.fieldnames or []):loi_=['Tệp cần có các cột: '+', '.join(COT)]
    if not loi_:
        for i,r in enumerate(R,2):
            if i>1001:loi_.append('Mỗi tệp tối đa 1.000 ca');break
            c=kiem_ca(r)
            if isinstance(c,str):loi_.append(f'Dòng {i}: {c}')
            else:ds.append(c)
        if not ds and not loi_:loi_=['Tệp không có ca nào']
        cn=db()
        if not loi_ and all(cn.execute("SELECT TOP 1 1 FROM an_danh.ca WHERE nguon<>'dai_loan' AND ngay_khoi_phat=? AND ngay_thong_bao=? AND x_m=? AND y_m=?",*c[0]).fetchone() for c in ds):loi_=['Mọi ca trong tệp này đã được nhập trước đó']
    if loi_:
        flash('Chưa lưu ca nào. '+'; '.join(loi_[:5])+(f'; và {len(loi_)-5} lỗi khác' if len(loi_)>5 else ''));return redirect(url_for('nhap_ca'))
    return redirect(url_for('trang_dau',ngay=them_ca(ds,'thu' in request.form)))

@app.get('/ca')
@can('canbo')
def ds_ca():
    d=doc_ngay(request.args.get('ngay'));cn=db();s='SELECT TOP 500 c.ma_ca,c.ngay_khoi_phat,c.ngay_thong_bao,c.nguon,c.x_m,c.y_m,CASE WHEN b.ma_ca IS NULL THEN 0 ELSE 1 END co FROM an_danh.ca c LEFT JOIN danh_tinh.benh_nhan b ON b.ma_ca=c.ma_ca '
    r=cn.execute(s+'WHERE c.ngay_thong_bao=? ORDER BY c.ma_ca',d).fetchall() if d else cn.execute(s+"WHERE c.nguon<>'dai_loan' ORDER BY c.ma_ca DESC").fetchall()
    return render_template('ds_ca.html',ds=[(x,vi_do(x.x_m,x.y_m)) for x in r],ngay=d,mo=None)

def mot_ca(ma):
    r=db(giai_ma=True).execute('SELECT c.ma_ca,c.ngay_khoi_phat,c.ngay_thong_bao,c.nguon,c.x_m,c.y_m,b.ma_ca co,b.ho_ten,b.dien_thoai,b.dia_chi FROM an_danh.ca c LEFT JOIN danh_tinh.benh_nhan b ON b.ma_ca=c.ma_ca WHERE c.ma_ca=?',ma).fetchone()
    return r or abort(404)

@app.post('/ca/<int:ma>/mo')
@can('canbo')
def mo_ca(ma):
    cn=db();ghi_lai(cn,'Mở danh tính',ma);cn.commit()  # ghi nhật ký trước, không ghi được thì không mở
    return render_template('mot_ca.html',c=mot_ca(ma))

@app.post('/ca/<int:ma>/danh-tinh')
@can('canbo')
def sua_danh_tinh(ma):
    dt=[request.form.get(k,'').strip() or None for k,_ in DANH_TINH]
    if any(v and len(v)>n for v,(_,n) in zip(dt,DANH_TINH)):abort(400,'Thông tin quá dài')
    if mot_ca(ma).nguon=='dai_loan':abort(400,'Ca từ dữ liệu công khai Đài Loan không có danh tính')
    cn=db(giai_ma=True);ghi_lai(cn,'Sửa danh tính',ma)
    if not ghi_danh_tinh(cn,'UPDATE danh_tinh.benh_nhan SET ho_ten=?,dien_thoai=?,dia_chi=? WHERE ma_ca=?',(),dt,(ma,)):ghi_danh_tinh(cn,'INSERT danh_tinh.benh_nhan(ma_ca,ma_khu,ho_ten,dien_thoai,dia_chi) VALUES(?,?,?,?,?)',(ma,g.nd.ma_khu),dt)
    cn.commit();flash('Đã lưu danh tính, ở dạng mã hóa.');return redirect(url_for('ds_ca'))

@app.post('/ca/<int:ma>/xoa')
@can('canbo')
def xoa_ca(ma):
    c=mot_ca(ma);cn=db();n=cn.execute('EXEC an_danh.xoa_ca_nhap ?',ma).fetchval()
    if n:ghi_lai(cn,'Xóa ca',ma)
    cn.commit();flash(f'Đã xóa ca {ma}.' if n else 'Không xóa được ca từ dữ liệu Đài Loan.')
    if n:cap_nhat_quanh(cn,c.ngay_thong_bao,c.ngay_thong_bao)
    return redirect(url_for('ds_ca'))

@app.post('/xoa-ca-thu')
@can('canbo')
def xoa_ca_thu():
    cn=db();r=cn.execute("SELECT MIN(ngay_thong_bao) a,MAX(ngay_thong_bao) b FROM an_danh.ca WHERE nguon='thu'").fetchone();n=cn.execute('EXEC an_danh.xoa_ca_thu').fetchval()
    if n:ghi_lai(cn,'Xóa ca thử',chi_tiet=f'{n} ca')
    cn.commit();flash(f'Đã xóa {n} ca thử.')
    if n:cap_nhat_quanh(cn,r.a,r.b)
    return redirect(url_for('ds_ca'))

# ---------- người xem
@app.get('/api/cac-tuan')
@can('xem')
def cac_tuan():return jsonify([r.den_ngay.isoformat() for r in db().execute('SELECT den_ngay FROM ket_qua.tuan_da_chay WHERE ma_khu=? ORDER BY den_ngay',request.args.get('khu',''))])

@app.get('/api/tuan')
@can('xem')
def mot_tuan():
    d=doc_ngay(request.args.get('den')) or abort(400,'Ngày không hợp lệ')
    return jsonify([[*o_vuong(r.ox,r.oy,5000),r.so_ca,r.muc] for r in db().execute('SELECT ox,oy,so_ca,muc FROM ket_qua.tuan_cong_khai WHERE ma_khu=? AND den_ngay=? ORDER BY so_ca DESC,ox,oy',request.args.get('khu',''),d)])

# ---------- quản trị
def trang_quan_tri():
    cn=db()
    return render_template('quan_tri.html',nguoi=cn.execute('SELECT n.*,k.ten ten_khu FROM bao_mat.ds_nguoi_dung n LEFT JOIN ket_qua.khu k ON k.ma_khu=n.ma_khu ORDER BY n.vai_tro,n.ten').fetchall(),
        nhat_ky=cn.execute('SELECT TOP 100 * FROM bao_mat.nhat_ky ORDER BY id DESC').fetchall(),khu=cn.execute('SELECT ma_khu,ten FROM ket_qua.khu').fetchall(),
        ma=[(r.ma_ca,*('0x'+v.hex().upper()[:28]+'…' if v else '' for v in(r.ho_ten,r.dien_thoai,r.dia_chi))) for r in cn.execute('SELECT TOP 8 ma_ca,ho_ten,dien_thoai,dia_chi FROM danh_tinh.benh_nhan ORDER BY ma_ca DESC')])

@app.post('/tai-khoan')
@can('quantri')
def them_tai_khoan():
    t,v,k=request.form.get('ten','').strip(),request.form.get('vai_tro'),request.form.get('ma_khu') or None
    if not re.fullmatch(r'[A-Za-z0-9_.]{3,40}',t):flash('Tên tài khoản gồm 3 đến 40 chữ không dấu, số, dấu chấm hoặc gạch dưới');return redirect('/')
    if v not in VAI or (v=='canbo' and not k):flash('Hãy chọn vai trò; cán bộ y tế cần có khu phụ trách');return redirect('/')
    m=secrets.token_urlsafe(9);cn=db()
    try:cn.execute('EXEC bao_mat.them_nguoi_dung ?,?,?,?',t,generate_password_hash(m),v,k if v=='canbo' else None)
    except pyodbc.IntegrityError:flash('Tên này đã có, hoặc khu không hợp lệ');return redirect('/')
    ghi_lai(cn,'Thêm tài khoản',chi_tiet=t);cn.commit();flash(f'Đã tạo {t}. Mật khẩu (chỉ hiện một lần): {m}');return redirect('/')

@app.post('/tai-khoan/<ten>/<viec>')
@can('quantri')
def sua_tai_khoan(ten,viec):
    cn=db()
    if viec=='mat-khau':
        m=secrets.token_urlsafe(9);n=cn.execute('EXEC bao_mat.dat_mat_khau ?,?',ten,generate_password_hash(m)).rowcount;t=f'Mật khẩu mới của {ten} (chỉ hiện một lần): {m}';v='Đặt lại mật khẩu'
    elif viec in('khoa','mo'):
        if ten.lower()==g.nd.ten.lower():flash('Không thể tự khóa tài khoản đang dùng');return redirect('/')
        n=cn.execute('EXEC bao_mat.dat_khoa ?,?',ten,viec=='khoa').rowcount;v='Khóa tài khoản' if viec=='khoa' else 'Mở khóa tài khoản';t=f'{v}: {ten}'
    else:abort(404)
    if n!=1:abort(404)
    ghi_lai(cn,v,chi_tiet=ten);cn.commit();flash(t);return redirect('/')

if __name__=='__main__':
    from waitress import serve
    print('Mở http://127.0.0.1:8000 (bấm Ctrl+C để dừng)');serve(app,host='127.0.0.1',port=8000)
