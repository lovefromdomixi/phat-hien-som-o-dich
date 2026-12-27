import sys,json,numpy as np,pandas as pd,pytest
sys.path.insert(0,'ct/dai_loan/ma')
import tien_ich as ti
@pytest.fixture(scope='module')
def B():return ti.chuan_bi('Đài Nam',2023)
def test_khop_ket_qua_da_khoa(B):
    k=ti.so_sanh(B).set_index('quy_tac')
    assert k.loc['Mới 3/4/5','o_dich']==89 and k.loc['Mới 3/4/5','bao_nham']==44 and k.loc['Cố định 4 ca','bao_nham']==30
    assert round(k.loc['Mới 3/4/5','tre_tb'],1)==6.7 and round(k.loc['Cố định 4 ca','tre_tb'],1)==10.8
def test_ban_do_khong_dung_ca_sau_ngay_du_bao(B):
    a=ti.ban_do(B,'2023-08-01');d=B['d'].copy();k=d.drp>ti.so_ngay('2023-08-01');d.loc[k,['x','y']]=0.
    b=ti.ban_do(dict(B,d=d),'2023-08-01');pd.testing.assert_frame_equal(a,b)
    assert a.xac_suat.between(0,1).all() and set(a.nguong)<={3,4,5}
