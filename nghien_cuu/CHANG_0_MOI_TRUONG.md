# Chặng 0 — Kiểm tra môi trường (24/12/2026)

| Việc | Kết quả | Ghi chú |
|---|---|---|
| Mở trang bài báo | Mở được phần lớn | arXiv, OpenAlex, Crossref, OpenReview, ACL Anthology, PMLR, USENIX, NDSS, Zenodo trả mã 200. |
| Trang không mở được | Có | ACM Digital Library trả 403, IEEE Xplore trả 418, vldb.org trả 403, API Semantic Scholar trả 429 (giới hạn tần suất). Bài ở các nơi này phải đọc qua bản arXiv hoặc bản trên trang tác giả. |
| Chạy kiểm thử | 82/82 đạt, 14 giây | Chạy từng file trong `tests/` bằng Python 3.12, torch 2.16.0 bản CPU. |
| Cài thư viện | Cần đường vòng | `pip install drain3==0.9.11` hỏng với Python 3.13 và bộ setuptools của hệ điều hành trong container (lỗi `install_layout`). Môi trường ảo riêng bằng `uv` với Python 3.12 cài được. Môi trường ảo này nằm ngoài kho mã. |
| Tải BGL từ Zenodo | Được | `BGL.zip` 57,5 MB, md5 `4452953c470f2d95fcb32d5f6e733f7a` khớp README; `BGL.log` có 4.747.963 dòng, khớp README. |
| Liberty, Spirit, Thunderbird | Không tải | Các log này chỉ dành cho lần chấm cuối trên máy của bạn, nên phiên này không mở. |
| GPU | Không có | Máy có 4 nhân CPU, 15 GB RAM. Bước cần huấn luyện LSTM nhiều lần sẽ chậm. |

**Thiếu gì:** quyền đọc ACM và IEEE. Bài nào chỉ có ở hai nơi này sẽ được ghi "chỉ đọc tóm tắt" hoặc "không mở được".
