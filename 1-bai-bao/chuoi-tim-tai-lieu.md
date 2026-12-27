# Chuỗi tìm tài liệu nguyên văn, chạy ngày 25/12/2026

Chép từ nhật ký các lệnh đã chạy, không viết lại. Không giới hạn năm. Chưa tìm trên Scopus và Web of Science.

## PubMed (E-utilities esearch, db=pubmed)

A, 10 kết quả:
```
("scan statistic"[tiab] OR "scan statistics"[tiab] OR "spatial scan"[tiab] OR SaTScan[tiab]) AND ("micro-cluster"[tiab] OR "micro-clusters"[tiab] OR microcluster*[tiab] OR "stream clustering"[tiab] OR "data stream"[tiab] OR "data streams"[tiab] OR DenStream[tiab] OR CluStream[tiab])
```
B, 2 kết quả:
```
("stream clustering"[tiab] OR "data stream clustering"[tiab] OR DenStream[tiab] OR CluStream[tiab] OR "online clustering"[tiab] OR "incremental clustering"[tiab]) AND (outbreak*[tiab] OR epidemic*[tiab] OR surveillance[tiab])
```
C, 4 kết quả:
```
("k-means"[tiab] OR DBSCAN[tiab] OR "density-based clustering"[tiab]) AND ("scan statistic"[tiab] OR "scan statistics"[tiab] OR SaTScan[tiab])
```
D, 30 kết quả:
```
("k-means"[tiab] OR DBSCAN[tiab] OR "spatial clustering"[tiab] OR "scan statistic"[tiab] OR "scan statistics"[tiab] OR SaTScan[tiab]) AND ("detection delay"[tiab] OR "time to detection"[tiab] OR "days to detection"[tiab] OR timeliness[tiab] OR "false alarm rate"[tiab] OR "false alarms"[tiab]) AND (outbreak*[tiab] OR epidemic*[tiab] OR surveillance[tiab])
```
E, 4 kết quả:
```
("scan statistic"[tiab] OR "scan statistics"[tiab] OR "spatial scan"[tiab]) AND (EWMA[tiab] OR "exponentially weighted"[tiab] OR decay*[tiab] OR "forward selection"[tiab])
```
F, 12 kết quả:
```
dengue[tiab] AND ("scan statistic"[tiab] OR "scan statistics"[tiab] OR SaTScan[tiab] OR DBSCAN[tiab] OR "k-means"[tiab]) AND (prospective*[tiab] OR "early detection"[tiab] OR "early warning"[tiab] OR "real-time"[tiab])
```

## IEEE Xplore (ô tìm kiếm mặc định, matchBoolean=true)

I1, 20 kết quả:
```
("scan statistic*" OR SaTScan) AND (outbreak OR epidemic OR "disease surveillance")
```
I2, 7 kết quả:
```
("stream clustering" OR "micro-cluster" OR "k-means" OR DBSCAN OR "density-based clustering") AND ("outbreak detection" OR "disease surveillance" OR "syndromic surveillance")
```
I3, 11 kết quả:
```
("scan statistic*" OR "spatial scan") AND ("data stream*" OR "stream clustering" OR "micro-cluster*" OR EWMA OR "k-means" OR DBSCAN)
```
I4, 39 kết quả (danh sách xem được chỉ hiện khoảng 34):
```
dengue AND ("scan statistic*" OR SaTScan OR DBSCAN OR "k-means" OR "cluster detection")
```

## OpenAlex (title_and_abstract.search)

A, 30 kết quả:
```
("scan statistic" OR "scan statistics" OR "spatial scan" OR SaTScan) AND ("micro-cluster" OR "micro-clusters" OR microcluster OR microclusters OR "stream clustering" OR "data stream" OR "data streams" OR DenStream OR CluStream)
```
B, 18 kết quả:
```
("stream clustering" OR "data stream clustering" OR "evolving clustering" OR DenStream OR CluStream OR "micro-clusters") AND (outbreak OR epidemic OR "disease surveillance" OR "syndromic surveillance" OR dengue OR "COVID-19")
```
C, 7 kết quả:
```
("k-means" OR "k means" OR DBSCAN OR "density-based clustering") AND ("scan statistic" OR "scan statistics" OR SaTScan) AND (outbreak OR surveillance OR disease OR epidemic)
```
D, 160 kết quả:
```
("k-means" OR DBSCAN OR "spatial clustering" OR "scan statistic" OR "scan statistics" OR SaTScan) AND ("detection delay" OR "time to detection" OR "days to detection" OR "timeliness" OR "false alarm rate" OR "false alarms") AND (outbreak OR epidemic OR "disease surveillance" OR "syndromic surveillance")
```
E, 23 kết quả:
```
("scan statistic" OR "scan statistics" OR "spatial scan") AND (EWMA OR "exponentially weighted" OR decay OR decayed OR "forward selection") AND (outbreak OR surveillance OR disease)
```
F, 35 kết quả:
```
dengue AND ("scan statistic" OR "scan statistics" OR SaTScan OR DBSCAN OR "k-means") AND (prospective OR "early detection" OR "early warning" OR "real-time")
```
G, 29 kết quả:
```
("k-means" OR "k-means++" OR "k means") AND ("outbreak detection" OR "early detection of outbreaks" OR "disease surveillance" OR "syndromic surveillance")
```
H, 28 kết quả:
```
(DBSCAN OR "density-based clustering" OR "ST-DBSCAN") AND ("outbreak detection" OR "disease surveillance" OR "syndromic surveillance" OR dengue)
```
I, 30 kết quả:
```
("online clustering" OR "incremental clustering" OR "streaming clustering" OR "sequential clustering" OR "real-time clustering") AND (outbreak OR epidemic OR "disease surveillance" OR "infectious disease")
```
J, 238 kết quả (chỉ tải và xem 200 kết quả đầu):
```
("spatial scan" OR "scan statistic" OR "scan statistics") AND ("candidate centers" OR "candidate clusters" OR "cluster centers" OR "coreset" OR "sampling" OR "reduced") AND ("faster" OR "speed" OR "scalable" OR "computational cost")
```
K, 80 kết quả:
```
dengue AND ("cluster detection" OR "outbreak detection") AND (comparison OR comparative OR evaluation OR benchmark)
```
L, 12 kết quả:
```
"spatial clustering" AND "outbreak detection" AND ("scan statistic" OR "scan statistics")
```

## Semantic Scholar (paper/search/bulk)

A, 1 kết quả:
```
("scan statistic" | "spatial scan" | SaTScan) + ("micro-cluster" | "micro-clusters" | "stream clustering" | DenStream | CluStream)
```
B, 3 kết quả:
```
("stream clustering" | DenStream | CluStream | "micro-clusters") + (outbreak | epidemic | "disease surveillance")
```
D, 125 kết quả (chỉ xem 120 kết quả đầu):
```
("k-means" | DBSCAN | "spatial clustering" | "scan statistic") + ("detection delay" | "timeliness" | "false alarm rate" | "time to detection") + (outbreak | epidemic)
```
C, không chạy được (lỗi HTTP 429):
```
("k-means" | DBSCAN) + ("scan statistic" | SaTScan) + (outbreak | surveillance | epidemic)
```
