# Số báo nhầm của từng cách theo từng năm kiểm tra, trung bình hai thành phố. Chạy sau det.py và fin.py; ghi bao_nham_theo_nam.csv.
import pickle

import pandas as pd

from det import D1
from du_lieu import EP, GOC, doc_ca
from ev import CIT, SPLIT, nfa, prep
from fin import M


def dau_nam(nam):
    return (pd.Timestamp(f'{nam}-01-01') - EP).days


if __name__ == '__main__':
    ca = doc_ca()
    ket_qua = pickle.load(open('fin.pkl', 'rb'))
    ung_vien = pickle.load(open('cand.pkl', 'rb'))
    assert dau_nam(2015) == SPLIT
    dong = []
    for ten, cau_hinh in M.items():
        nguong = ket_qua[ten, 'chính'][12, 'dev']['th']
        bang = [prep(ca[ca.city == tp], 'A', 10, ung_vien[tp, cau_hinh][0]) for tp in CIT]
        d = {'phuong_phap': ten}
        for nam in range(2015, 2025):
            den = min(dau_nam(nam + 1), D1 + 1)
            d[nam] = sum(nfa(q['F'], nguong, dau_nam(nam), den) for q in bang) / 2
        dong.append(d)
    kq = pd.DataFrame(dong)
    kq.to_csv(GOC / 'bao_nham_theo_nam.csv', index=False, encoding='utf-8-sig')
    print(kq.to_string(index=False))
