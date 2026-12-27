# Chạy chính các ô của notebook với nhiều ngày khác nhau. python test_o_chon_ngay.py <kmeans phần tổng_số_phần|dubao1|dubao2|vietnam>
import sys,re,io,contextlib,warnings,collections,nbformat
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,pandas as pd
O=[c.source for c in nbformat.read('du_bao_o_dich.ipynb',4).cells if c.cell_type=='code'];lay=lambda s:next(c for c in O if s in c)
G={};exec(O[0],G);plt.show=lambda:None;loi=collections.Counter();vd={};dem=collections.Counter()
def thu(ma,thay,g,khoa):
    for k,v in thay.items():ma,n=re.subn(rf'^{k} = \S+(?: \w+\')?',f'{k} = {v!r}',ma,flags=re.M);assert n==1,k
    b=io.StringIO()
    try:
        with contextlib.redirect_stdout(b):exec(ma,g)
        td=' '.join(a.get_title('left') for i in plt.get_fignums() for a in plt.figure(i).axes);dem['có hình' if td else 'không hình']+=1
        assert td or b.getvalue(),'không có hình lẫn lời giải thích'
        assert 'nan' not in td+b.getvalue(),'có chữ nan: '+td
    except Exception as e:x=type(e).__name__+': '+str(e)[:60];loi[x]+=1;vd.setdefault(x,khoa)
    plt.close('all')
m=sys.argv[1]
if m=='kmeans':
    exec(re.search(r'^ca = .*$',lay('CACH = {'),re.M)[0],G);ma=lay('Voronoi')
    for i,d in enumerate(pd.date_range('2015-01-01','2024-12-31',freq='D')):
        if i%int(sys.argv[3])==int(sys.argv[2]):thu(ma,{'NGAY':f'{d.date()}','K':(4,16,20,40)[i//4%4]},G,(str(d.date()),(4,16,20,40)[i//4%4]))
elif m.startswith('dubao'):
    a,b,c=lay('NGAY_XEM = '),lay('Bản đồ ngưỡng'),lay('ti.so_sanh')
    for tp in(['Đài Nam'] if m[-1]=='1' else ['Cao Hùng']):
        for y in(2007,2008,2013,2016,2017,2018,2020,2021,2022,2024):
            for i,md in enumerate(('01-01','12-31')):thu(a+'\n'+b+('\n'+c if i==0 else ''),{'NGAY_XEM':f'{y}-{md}','THANH_PHO_XEM':tp},G,(tp,y,md))
else:
    exec(lay('import chay as vn'),G)
    for t in pd.period_range('2013-01','2019-12',freq='M'):thu(lay('THANG = '),{'THANG':str(t)},G,str(t))
print(m,'| đạt:',dict(dem),'| lỗi:',dict(loi),vd);sys.exit(bool(loi))
