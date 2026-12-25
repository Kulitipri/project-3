# Project III — Phát hiện bất thường trong log hệ thống

Từ dòng log thô tới cảnh báo gửi cho người vận hành: tách mẫu log bằng Drain3, gom thành chuỗi, phát hiện bất thường, rồi hỏi người vận hành khi gặp mẫu log mới. Mô hình học sâu là DeepLog (LSTM), so sánh với PCA, Isolation Forest, Markov và luật hiếm (báo khi gặp mẫu log gần như chưa thấy lúc huấn luyện). Đánh giá trên HDFS_v1 và bốn log siêu máy tính BGL, Liberty, Spirit, Thunderbird, luôn chia dữ liệu theo thời gian.

Dự án hoàn thành tháng 12/2026.

```mermaid
flowchart LR
    A[Log thô] --> B["Tách mẫu log (Drain3)"] --> C[Gom thành chuỗi]
    C --> D["Bộ phát hiện: DeepLog, Markov hoặc luật hiếm"] --> E[Cảnh báo]
    E -- mẫu log mới --> F[Hỏi người vận hành] -- câu trả lời --> D
```

## Kết quả chính

**Hỏi người vận hành về mỗi mẫu log mới làm tăng F1 ở cả 28 phép thử trên ba log không dùng để phát triển.** Mỗi phép thử là một đoạn log với một cách gom chuỗi. Bảng ghi F1 trung bình của luật hiếm khi câu trả lời luôn đúng và đến sau 24 giờ. F1 đúng hạn coi cảnh báo đến muộn là bỏ sót.

| Lần chấm trên Liberty, Spirit, Thunderbird | Phép thử | Không hỏi | Có hỏi | Có hỏi, đúng hạn |
|---|---:|---:|---:|---:|
| Lần 1: ba đoạn 10 triệu dòng | 6 | 0,695 | 0,958 | 0,906 |
| Lần 2: tám đoạn 10 triệu dòng khác | 16 | 0,673 | 0,957 | 0,926 |
| Lần cuối: ba khối 5 triệu dòng, chọn theo vị trí | 6 | 0,154 | 0,537 | 0,311 |

- **Mức F1 phụ thuộc nhiều vào đoạn log.** Hai lần đầu chọn đoạn có đủ dòng lỗi. Lần cuối không xét số lỗi, nên có khối chỉ chứa 8–9 chuỗi bất thường và F1 thấp hơn hẳn. Tính theo F1 đúng hạn, có hỏi cao hơn không hỏi ở 24/28 phép thử.
- **DeepLog trên HDFS:** ghép 5 mô hình đạt F1 0,891, so với trung bình 0,841 của một mô hình. Khi đã có cơ chế hỏi, luật hiếm đạt F1 bằng hoặc cao hơn DeepLog trên các log mới và chạy nhanh hơn, nên hệ thống đề xuất dùng luật hiếm.
- **Chi phí:** trung vị 82 lượt hỏi mỗi ngày ở lần 2, cao nhất 393. Thử giới hạn ở 512 lượt chỉ đạt 5/12 phép kiểm đặt trước, nên cơ chế không giới hạn lượt được giữ lại.
- **Giới hạn:** câu trả lời của người vận hành được mô phỏng từ nhãn của đúng dòng log được hỏi. Người thật có thể cho kết quả thấp hơn.

## Tài liệu

| Tài liệu | Nội dung |
|---|---|
| [documents/KET_QUA_THEO_BUOC.md](documents/KET_QUA_THEO_BUOC.md) | Số liệu và cách đo của từng bước, để đối chiếu khi chạy lại |
| [nghien_cuu/](nghien_cuu/README.md) | Nghiên cứu giảm số lượt hỏi, công trình liên quan và lần chấm cuối |
| [documents/TUAN1_TIM_HIEU.md](documents/TUAN1_TIM_HIEU.md) | Ghi chú tìm hiểu bài toán, DeepLog và HDFS_v1 |
| [notebooks/01_eda_hdfs.ipynb](notebooks/01_eda_hdfs.ipynb) | Khám phá dữ liệu HDFS_v1 |

## Cài đặt

Cần Python 3.12.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests    # 100 kiểm thử, không cần tải dữ liệu
```

PyTorch tự chọn GPU của Mac (MPS), CUDA hoặc CPU qua `train.device: auto`.

## Dữ liệu

Dữ liệu không nằm trong kho mã. Tải về `data/raw/` theo bảng, chỉ cần tải phần ứng với bước muốn chạy.

| Bộ log | Đặt tại | Nguồn | Dùng cho bước |
|---|---|---|---|
| HDFS_v1 | `data/raw/HDFS_v1/` | `HDFS_v1.zip` ở [Zenodo 8196385](https://zenodo.org/records/8196385) (Loghub) | 1–15, 17–22, 24 |
| BGL | `data/raw/BGL/` | `BGL.zip` ở cùng trang, md5 `4452953c470f2d95fcb32d5f6e733f7a` | 16, 17, 23–26 |
| Liberty, Spirit, Thunderbird | `data/raw/HPC4/` | `liberty2.gz`, `spirit2.gz`, `tbird2.gz` ở [USENIX CFDR](https://www.usenix.org/cfdr-data), không giải nén | 24–26 |
| HDFS_2k | `data/raw/HDFS_2k/` | ba tệp `HDFS_2k.log*` ở [Loghub](https://github.com/logpai/loghub/tree/master/HDFS) | khảo sát tuần 1 |

```bash
unzip HDFS_v1.zip -d data/raw/HDFS_v1    # HDFS.log (1,5 GB) và preprocessed/
unzip BGL.zip -d data/raw/BGL            # BGL.log (709 MB)
```

## Chạy

Mọi lệnh chạy từ thư mục gốc, dạng `python -m src.<module>`. Đường dẫn và tham số nằm trong `configs/`.

```bash
bash scripts/run_pipeline.sh                              # bước 1–24, bỏ qua bước thiếu dữ liệu BGL hoặc HPC4
bash scripts/run_pipeline.sh configs/config_random.yaml   # đối chứng: chia dữ liệu ngẫu nhiên
```

Để thử nhanh, đặt `parse.max_lines: 200000` trong `configs/config.yaml`. Demo phát lại log theo thời gian và in cảnh báo kèm lý do, cần bước 1–12:

```bash
python -m src.stream_demo --start-hour 31 --speed 600 --max-alerts 20 --show-labels
```

| Bước | Module trong `src/` | Việc |
|---|---|---|
| 1–3 | `parse_logs`, `build_sequences`, `split_data` | Tách mẫu log, dựng chuỗi theo block, chia theo thời gian |
| 4–5 | `train`, `detect` | Huấn luyện DeepLog, phát hiện bằng quy tắc top-g |
| 6–7 | `baselines`, `deeplog_scores`, `model_selection` | PCA, Isolation Forest, chọn ngưỡng trên tập tune |
| 8 | `block_context`, `hybrid_detect`, `plot_results` | Hai luật học từ phiên bình thường, độ trễ, hình kết quả |
| 9–11 | `seed_study`, `ensemble`, `operating_point` | Độ ổn định theo seed, ghép 5 mô hình, ngân sách báo giả |
| 12–15 | `stream_offline`, `stream_demo`, `stream_feedback`, `stream_compare` | Phát hiện theo luồng và phản hồi trên HDFS |
| 16–17 | `bgl_prepare`, `bgl_compare`, `feedback_novelty` | BGL, hỏi theo mẫu log mới |
| 18–22 | `stream_grouping`, `sequence_injection`, `stream_benchmark`, `stream_adaptive`, `walk_forward` | Gộp câu hỏi, lỗi nhân tạo, tốc độ, ngưỡng thích nghi, đánh giá cuốn chiếu |
| 23 | `feedback_robustness` | Cơ chế hỏi ở 8 mốc thời gian và khi câu trả lời sai |
| 24 | `hpc_prepare`, `hpc_compare`, `template_semantics` | Cơ chế hỏi tự điều chỉnh, lần chấm 1 |
| 25 | `hpc_prepare --later`, `hybrid_compare` | Ghép luật hiếm với DeepLog, lần chấm 2 (vài giờ, chạy riêng) |
| 26 | `review_experiment`, `review_results` | Giới hạn số lượt hỏi, lần chấm cuối ([cách chạy](nghien_cuu/chang6/CHAY_LAI.md)) |

`template_semantics` cần thêm `pip install sentence-transformers`. Các module còn lại là phần dùng chung (`config`, `utils`, `model`, `time_split`, `adaptive_questions`, `review_policy`...) hoặc công cụ khảo sát, kiểm tra và báo cáo (`explore_hdfs_2k`, `validate_parsing`, `block_stats`, `time_coverage`, `report_tables`, `audit_results`).

Kết quả ghi vào `outputs/results/`, mô hình vào `outputs/models/`, cả hai không đưa lên GitHub. Mỗi file JSON kết quả có mục `meta` ghi thời điểm chạy, commit và toàn bộ cấu hình. Huấn luyện trên MPS không hoàn toàn tất định, nên số của DeepLog có thể lệch nhẹ khi chạy lại.

## Cấu trúc thư mục

```
configs/      tham số, đường dẫn và cấu hình Drain3
data/         log thô và dữ liệu trung gian (không đưa lên GitHub)
documents/    kết quả chi tiết và ghi chú tìm hiểu
nghien_cuu/   nghiên cứu bổ sung về số lượt hỏi
notebooks/    khám phá dữ liệu
outputs/      hình, mô hình và kết quả (GitHub chỉ có figures/)
scripts/      run_pipeline.sh
src/          mã nguồn
tests/        kiểm thử tự động
```
