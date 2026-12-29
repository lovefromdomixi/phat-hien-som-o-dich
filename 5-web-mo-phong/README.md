# Web mô phỏng

Mở `index.html` bằng trình duyệt. Không cần cài gì, không cần mạng. Trang dùng ca giả lập, không phải ca thật.

- `page.html`: khung trang. `core.js`: thuật toán. `why.txt`: đoạn giải thích.
- `build.js`: ghép ba tệp trên với các ngưỡng và bảng của `4-mo-phong/` thành `index.html`.
- `shard.js` và `ket-qua-hieu-chinh/`: lần chỉnh ngưỡng đầu tiên, khi mới có bốn cách. `build.js` không dùng tới, chỉ giữ để tham khảo.

Dựng lại trang (cần Node.js):

```
mkdir tho && tar -xf ../4-mo-phong/mo-phong-can-bang/ket_qua_tho.tar.xz -C tho
node build.js tho ../4-mo-phong/mo-phong-can-bang/bang
```
