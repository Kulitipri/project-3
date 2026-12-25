# Project III — Phát hiện bất thường trong log hệ thống bằng DeepLog (HDFS_v1)

Mục tiêu: parse log HDFS → tạo chuỗi sự kiện theo block → train DeepLog (LSTM)
→ phát hiện bất thường bằng luật top-g → so sánh với một phương pháp cổ điển (PCA / Isolation Forest).

## Kết quả chấm cuối trên ba đoạn log mới

**Giảm số lượt hỏi chưa bảo đảm giữ được khả năng phát hiện lỗi.** Trên 15 triệu dòng của Liberty, Spirit và Thunderbird, phương án dành lượt cho mẫu mới đạt 5/12 phép kiểm chính. Khi người vận hành mô phỏng luôn đúng, phương án đạt 4/6 trường hợp. Khi mỗi câu trả lời sai độc lập với xác suất 5%, phương án giảm 35,9–67,1% lượt hỏi so với cơ chế hiện tại không giới hạn nhưng chỉ đạt đủ tiêu chí ở 1/6 trường hợp.

Trên BGL, khi sai độc lập 5% và gom toàn hệ thống, chia quỹ giúp F1 trung vị tăng từ 0,5443 lên 0,9492 so với cách dùng chung trần 512. Trên ba đoạn mới, hai cách cùng trần cho kết quả giống nhau ở cả 2.406 cặp chạy. Riêng Thunderbird cần 616–661 lượt chỉ để hỏi mỗi mẫu hiếm một lần. Vì vậy, nghiên cứu giữ cơ chế hiện tại làm mốc so sánh và chưa khuyến nghị dùng chung một trần cho mọi luồng.

[Đọc báo cáo chấm cuối](nghien_cuu/chang6/KET_QUA.md) · [Xem bảng so sánh](nghien_cuu/chang6/so_sanh.png) · [Xem phản biện và công trình liên quan](nghien_cuu/BAO_CAO.md) · [Tái lập thí nghiệm](nghien_cuu/chang6/CHAY_LAI.md)

Phần nghiên cứu bổ sung được lưu dưới dạng bản vá trong `nghien_cuu/`. Hướng dẫn tái lập áp bản vá vào bản sao tạm của commit `37af1a7` và chạy 100 kiểm thử. Mã tuần 9 trong kho giữ nguyên 82 kiểm thử.

## Kết quả tuần 9 trên các đoạn đã chọn trước đó

Hỏi người vận hành về mỗi mẫu log mới, gộp cảnh báo trùng trong lúc chờ, và tự tách nhỏ câu hỏi khi câu trả lời mâu thuẫn. Dùng cùng
luật hiếm (báo khi gặp mẫu có trong tối đa 5 chuỗi train), cơ chế này tăng F1 ở cả 6/6 phép thử trên ba log siêu máy tính chưa từng dùng
để phát triển, với giả thuyết khoá trước khi xem nhãn (bước 24). Chấm lại trên 8 đoạn log khác, F1 tăng ở 16/16 phép thử, trung bình từ
0,673 lên 0,957 (bước 25). Khi coi cảnh báo đúng nhưng đến muộn là bỏ sót, F1 có hỏi còn 0,926 và tăng ở 12/16 trường hợp. Mỗi đoạn được chấm theo hai cách gom. [Phép kiểm lại](nghien_cuu/chang1/E_kiem_tra_cheo.md) giải thích giới hạn của các con số này.

| F1, luật hiếm, gom toàn hệ thống | Không hỏi | Có hỏi |
|---|---:|---:|
| Liberty | 0,986 | 1,000 |
| Spirit | 0,577 | 0,964 |
| Thunderbird | 0,894 | 0,991 |
| BGL (dữ liệu phát triển) | 0,210 | 0,960 |

- **Bền khi người vận hành nhầm:** với 5% câu trả lời sai, trường hợp xấu (phân vị 5 của F1) tốt hơn hỏi xác nhận ở 6/6 phép thử (bước 24).
- **Ổn định theo thời gian:** trên BGL, F1 tăng ở 16/16 lượt đổi mốc với luật hiếm và DeepLog (bước 23).
- **Một quy tắc cho mọi log:** trên HDFS, F1 từ 0,928 lên 0,985 mà không phải chọn tay cách hỏi.
- **Vai trò của DeepLog:** trên HDFS, ghép 5 model nâng F1 từ 0,841 lên 0,891 (bước 10). Khi có cơ chế hỏi, luật hiếm đủ tốt và đơn giản hơn:
  ghép thêm DeepLog không đổi kết quả ở cả 16 phép thử trên đoạn log mới (bước 25).
- **Phạm vi:** người vận hành là mô phỏng và phải được xem đúng dòng log. Chi phí là số lượt hỏi: trung vị 82 mỗi ngày, cao nhất 393 trên các
  đoạn log siêu máy tính mới, khoảng 208 mỗi ngày trên HDFS.

## Tiến độ theo tuần

**Tuần 9** — kiểm chứng cơ chế hỏi theo mẫu log mới trên BGL ở 8 mốc thời gian và khi câu trả lời sai (bước 23);
cơ chế hỏi tự điều chỉnh, kiểm tra một lần trên Liberty, Spirit, Thunderbird (bước 24); ghép với DeepLog và chấm trên 8 đoạn log mới (bước 25).
Tuần 8: gộp câu hỏi cho người vận hành trên luồng HDFS (4.512 xuống 472 lượt hỏi, F1 giữ 0,9527), đo độ nhạy
với năm loại lỗi nhân tạo, tốc độ xử lý, ngưỡng thích nghi, và đánh giá cuốn chiếu 5 lượt có train lại LSTM (bước 18–22).
Tuần 7: sửa ranh giới thời gian giữa tập tune và tập eval cho mọi bước (`src/time_split.py`): tune được
chia theo lúc phiên bắt đầu, nhưng nội dung và nhãn của phiên chỉ có khi phiên kết thúc. Nay ở tune sớm nhất, eval chỉ gồm phiên
bắt đầu sau khi mọi phiên train / val / tune đã kết thúc (giờ 14,37); bước 17 không còn dùng nhãn của phiên eval lúc chọn ngưỡng;
cảnh báo giả mỗi giờ tính theo khung thời gian thực của từng tập. Đã chạy lại bước 7–17; các số dưới đây là số sau khi sửa.
Tuần 6: kiểm tra kết luận trên bộ log thứ hai (BGL, siêu máy tính BlueGene/L): DeepLog so với phép
đếm và Markov theo cùng giao thức chia thời gian; cơ chế hỏi người vận hành khi gặp mẫu log mới (BGL và HDFS), kèm
gộp cảnh báo trong lúc chờ trả lời (BGL toàn hệ thống: F1 0,466 → 0,960 trên eval, 0,367 → 0,958 trên nửa kiểm tra cuối).
Tuần 5: phát hiện theo luồng: demo phát lại log theo thời gian, cảnh báo kèm lý do, kiểm tra trùng kết quả
offline ở mọi block; tính lại kết quả và độ trễ theo quy tắc không dùng sự kiện tương lai;
cách chấm mới của DeepLog (độ bất ngờ trộn tần suất), phản hồi người vận hành, đối chứng không học sâu.
Tuần 4: luật bất biến học từ session Normal (sự kiện lạ, nhân bản đúng hạn) kết hợp với DeepLog;
chỉ số vận hành: cảnh báo giả mỗi giờ, độ trễ phát hiện, tỉ lệ báo nhầm theo thời gian; độ ổn định theo seed,
ghép 5 model DeepLog, đối chứng chia random; recall theo ngân sách cảnh báo giả; độ phủ thời gian của dữ liệu train;
bảng kết quả sinh tự động.
Tuần 3: cài và huấn luyện DeepLog bằng PyTorch, phát hiện bất thường bằng luật top-g, chọn ngưỡng
của mọi phương pháp (g của DeepLog, PCA, Isolation Forest) theo cùng một cách trên tập tune, phân tích lỗi.
Tuần 2: parse HDFS_v1 bằng Drain3 (khớp 100% với Loghub), dựng chuỗi theo block, EDA, chia dữ liệu theo thời gian,
baseline PCA / Isolation Forest.
Ghi chú tìm hiểu tuần 1 (bài toán, DeepLog, HDFS_v1, phạm vi, các quyết định): [documents/TUAN1_TIM_HIEU.md](documents/TUAN1_TIM_HIEU.md).

Pipeline:

```mermaid
flowchart LR
    A[Log HDFS thô] --> B["Phân tích log (Drain3)"] --> C[Gom theo block ID]
    C --> D[Chuỗi mã sự kiện] --> E["DeepLog (LSTM)"] --> F[Bình thường / Bất thường]
```

## 1. Cấu trúc thư mục

```
project-3/
├── configs/
│   ├── config.yaml          # toàn bộ đường dẫn + tham số (đọc qua src/config.py)
│   ├── config_random.yaml   # TUẦN 4: như trên nhưng chia random, kết quả ghi vào thư mục riêng
│   ├── config_bgl.yaml      # TUẦN 6: đường dẫn + tham số cho bộ BGL
│   ├── config_hpc.yaml      # TUẦN 9: ba log siêu máy tính và tham số cơ chế hỏi
│   ├── drain3_bgl.ini       # TUẦN 6: Drain3 cho BGL (che mã node, hex, đường dẫn, số)
│   ├── drain3_basic.ini     # TUẦN 1: Drain3 cơ bản, chỉ che mã block, IP, con số
│   └── drain3.ini           # TUẦN 2: Drain3 đã chỉnh cho HDFS_v1 (29 template)
├── data/                    # không đưa lên GitHub
│   ├── raw/                 # HDFS_2k/, HDFS_v1/, BGL/ (tự tải về, xem mục 3)
│   ├── interim/             # kết quả bước 1: log có cấu trúc, bảng template, block_stats.csv
│   └── processed/           # kết quả bước 2–3: sessions.pkl, event_index.json, splits/
├── documents/
│   └── TUAN1_TIM_HIEU.md    # TUẦN 1: ghi chú tìm hiểu tài liệu và bộ dữ liệu
├── notebooks/
│   └── 01_eda_hdfs.ipynb    # TUẦN 2: khám phá dữ liệu (EDA)
├── src/
│   ├── config.py            # đọc config.yaml
│   ├── utils.py             # seed, chọn device (MPS/CUDA/CPU), logger, JSON
│   ├── explore_hdfs_2k.py   # TUẦN 1: khảo sát HDFS_2k bằng Drain3
│   ├── parse_logs.py        # BƯỚC 1: parse log thô bằng Drain3
│   ├── build_sequences.py   # BƯỚC 2: gom sự kiện thành chuỗi theo block, gắn nhãn
│   ├── split_data.py        # BƯỚC 3: chia train / val / test
│   ├── dataset.py           # TUẦN 3: cửa sổ trượt h sự kiện + Dataset PyTorch (pad session ngắn)
│   ├── model.py             # TUẦN 3: mô hình DeepLog (Embedding → LSTM 2 lớp → Linear); tuần 4: ghép nhiều model
│   ├── train.py             # BƯỚC 4: train DeepLog, early stopping theo val loss
│   ├── detect.py            # BƯỚC 5: phát hiện bằng luật top-g
│   ├── baselines.py         # BƯỚC 6: PCA, Isolation Forest (ngưỡng mặc định)
│   ├── deeplog_scores.py    # BƯỚC 7a: rank của sự kiện thật ở mọi vị trí → kết quả của mọi g
│   ├── model_selection.py   # BƯỚC 7b: chọn phương án + ngưỡng trên tập tune, báo cáo trên tập eval
│   ├── evaluate.py          # precision / recall / F1, ROC-AUC, AP, recall theo nhóm, phân tích lỗi
│   ├── block_context.py     # BƯỚC 8a: thời điểm từng sự kiện + datanode của từng block (từ log thô)
│   ├── hybrid_detect.py     # BƯỚC 8b: luật bất biến + DeepLog; cảnh báo giả/giờ, độ trễ, drift
│   ├── plot_results.py      # BƯỚC 8c: hình kết quả (outputs/figures/fig_*.png)
│   ├── seed_study.py        # BƯỚC 9: train lại DeepLog với 5 seed, chạy lại bước 7–8
│   ├── ensemble.py          # BƯỚC 10: ghép 5 model của bước 9 (trung bình xác suất)
│   ├── operating_point.py   # BƯỚC 11: recall khi giới hạn số cảnh báo giả mỗi giờ
│   ├── time_coverage.py     # độ phủ thời gian: train trên 9 phút / 2 giờ / 3,5 giờ đầu
│   ├── report_tables.py     # bảng kết quả tổng hợp mọi seed, cách chia, cách tune
│   ├── audit_results.py     # kiểm tra nguồn gốc file kết quả
│   ├── stream_offline.py    # BƯỚC 12 (tuần 5): kết quả offline theo quy tắc chạy được theo luồng
│   ├── stream_detector.py   # TUẦN 5: bộ phát hiện theo luồng (DeepLog ghép + hai luật), không nhìn tương lai
│   ├── stream_compare.py    # BƯỚC 15 (tuần 5): độ bất ngờ trộn tần suất, luật hiếm, Markov, phản hồi; chốt trên holdout
│   ├── stream_feedback.py   # BƯỚC 14 (tuần 5): chờ xác nhận + phản hồi người vận hành, đối chứng n-gram
│   ├── stream_demo.py       # BƯỚC 13 (tuần 5): demo phát lại log, kiểm tra demo = offline, đo tốc độ
│   ├── bgl_prepare.py       # BƯỚC 16a (tuần 6): parse BGL theo thời gian, gom thành chuỗi (cửa sổ toàn hệ thống / midplane)
│   ├── bgl_compare.py       # BƯỚC 16b (tuần 6): DeepLog 5 seed so với luật hiếm, Markov, PCA, Isolation Forest trên BGL
│   ├── feedback_novelty.py  # BƯỚC 17 (tuần 6): hỏi người vận hành khi gặp mẫu log mới, trên BGL và HDFS
│   ├── pending_feedback.py  # TUẦN 8: gộp câu hỏi theo mẫu khi đang chờ người vận hành trả lời
│   ├── stream_grouping.py   # BƯỚC 18 (tuần 8): hỏi từng block so với gộp câu hỏi, lặp mô phỏng câu trả lời sai
│   ├── sequence_injection.py # BƯỚC 19 (tuần 8): năm loại lỗi nhân tạo, DeepLog so với Markov, PCA, luật hiếm
│   ├── stream_benchmark.py  # BƯỚC 20 (tuần 8): tốc độ và bộ nhớ của từng bộ phát hiện
│   ├── adaptive_threshold.py # TUẦN 8: ngưỡng cập nhật theo giờ từ phản hồi đã đến
│   ├── stream_adaptive.py   # BƯỚC 21 (tuần 8): ngưỡng cố định so với ngưỡng thích nghi
│   ├── walk_forward.py      # BƯỚC 22 (tuần 8): chia cuốn chiếu 5 lượt, train lại LSTM mỗi lượt
│   ├── walk_ablation.py     # BƯỚC 22 (tuần 8): chọn ngưỡng (giữ mọi cấu hình hoà), đóng góp từng thành phần
│   ├── feedback_robustness.py # BƯỚC 23 (tuần 9): cơ chế hỏi theo mẫu ở 8 mốc thời gian và khi câu trả lời sai (BGL)
│   ├── adaptive_questions.py # TUẦN 9: cơ chế hỏi tự điều chỉnh (hỏi lại, phân biệt trả lời nhầm và mẫu lẫn hai loại)
│   ├── hpc_prepare.py       # BƯỚC 24a (tuần 9): đọc Liberty, Spirit, Thunderbird
│   ├── hpc_compare.py       # BƯỚC 24b (tuần 9): kiểm tra cuối trên ba log mới, giả thuyết khoá trước
│   ├── template_semantics.py # BƯỚC 24c (tuần 9): mô hình ngôn ngữ đoán câu trả lời cho mẫu mới
│   ├── hybrid_questions.py  # TUẦN 9: ghép luật hiếm với mô hình chuỗi trong cơ chế hỏi
│   ├── hybrid_compare.py    # BƯỚC 25 (tuần 9): chấm bộ ghép trên 8 đoạn log chưa dùng
│   ├── block_stats.py       # vị trí, thời gian, nhãn của từng block
│   └── validate_parsing.py  # so kết quả parse với đáp án Loghub
├── outputs/
│   ├── figures/             # hình (fig_*.png: kết quả bước 8; figures/random/: bản chia random)
│   ├── models/              # checkpoint DeepLog (.pt), không đưa lên GitHub
│   └── results/             # file JSON/CSV kết quả (mỗi file JSON có mục `meta`: commit, config đã dùng)
├── tests/                   # TUẦN 4: kiểm thử tự động (python -m unittest discover -s tests)
├── scripts/run_pipeline.sh  # chạy bước 1–24 + phân tích lỗi (16, 17, 23 cần BGL, 24 cần ba log HPC4; bước 25 chạy riêng)
├── requirements.txt
└── README.md
```

## 2. Cài đặt

```bash
cd ~/project-3
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -c "import torch; print(torch.__version__, 'MPS:', torch.backends.mps.is_available())"
```

Dòng cuối in `MPS: True` nghĩa là PyTorch dùng được GPU của Mac; nếu không, `train.device: auto` tự lùi về CUDA hoặc CPU.

## 3. Tải dữ liệu

**Bộ mẫu HDFS_2k** (khảo sát tuần 1, từ GitHub `logpai/loghub`):

```bash
mkdir -p data/raw/HDFS_2k && cd data/raw/HDFS_2k
for f in HDFS_2k.log HDFS_2k.log_structured.csv HDFS_2k.log_templates.csv; do
  curl -sSfLO https://raw.githubusercontent.com/logpai/loghub/master/HDFS/$f
done
cd ../../..
```

**Bộ đầy đủ HDFS_v1:** vào GitHub `logpai/loghub`, mục **HDFS**, theo link Zenodo để tải `HDFS_v1.zip`,
rồi giải nén vào `data/raw/HDFS_v1/`:

```bash
mkdir -p data/raw/HDFS_v1
unzip HDFS_v1.zip -d data/raw/HDFS_v1
ls -lh data/raw/HDFS_v1 data/raw/HDFS_v1/preprocessed
```

Cần có `HDFS.log` (~1,5GB, 11.175.629 dòng) và trong `preprocessed/`: `anomaly_label.csv` (nhãn của từng block),
`HDFS.log_templates.csv`, `Event_traces.csv`. Hai file sau là kết quả parse của Loghub, chỉ dùng để kiểm tra.

**Bộ BGL (tuần 6):** bản của Loghub trên Zenodo (bản ghi 8196385), `BGL.zip` ~57MB, md5 `4452953c470f2d95fcb32d5f6e733f7a`:

```bash
mkdir -p data/raw/BGL && cd data/raw/BGL
curl -sSfL -o BGL.zip "https://zenodo.org/records/8196385/files/BGL.zip?download=1"
unzip BGL.zip && cd ../../..
```

Cần có `BGL.log` (~709MB, 4.747.963 dòng, 215 ngày). Cột đầu mỗi dòng là nhãn: `-` là bình thường, còn lại là cảnh báo.

## 4. Chạy

Luôn chạy bằng `python -m src.<tên_module>` từ thư mục `~/project-3`, vì các file import nhau theo dạng `from src.xxx import ...`.

```bash
python -m src.explore_hdfs_2k   # TUẦN 1: khảo sát bộ mẫu
python -m src.parse_logs        # BƯỚC 1: parse HDFS.log bằng Drain3
python -m src.build_sequences   # BƯỚC 2: chuỗi sự kiện theo block
python -m src.block_stats       # ~10 giây, cần cho validate_parsing và notebook EDA
python -m src.validate_parsing  # so kết quả bước 1–2 với đáp án Loghub
python -m src.split_data        # BƯỚC 3: chia train / val / test
jupyter notebook notebooks/01_eda_hdfs.ipynb
python -m src.train             # BƯỚC 4: train DeepLog (~15 giây trên Mac M-series)
python -m src.detect            # BƯỚC 5: top-g với g = detect.top_g (thử nhanh: --max-sessions 20000)
python -m src.detect --top-g 7  # g khác, ghi ra deeplog_metrics_g7.json, deeplog_predictions_g7.pkl
python -m src.evaluate --top-g 7  # phân tích lỗi + recall theo 2 nhóm bất thường
python -m src.baselines         # BƯỚC 6: PCA và Isolation Forest
python -m src.deeplog_scores    # BƯỚC 7a: rank DeepLog → kết quả của mọi g, không chạy lại model
python -m src.model_selection --tune-mode earliest   # BƯỚC 7b (chạy cả --tune-mode random)
python -m src.block_context     # BƯỚC 8a (~40 giây, quét log thô 1 lần)
python -m src.hybrid_detect     # BƯỚC 8b: luật bất biến + DeepLog (cần bước 7 chạy trước)
python -m src.plot_results      # BƯỚC 8c: hình kết quả
python -m src.seed_study        # BƯỚC 9 (~4 phút mỗi seed)
python -m src.ensemble          # BƯỚC 10 (~2 phút, cần bước 9)
python -m src.operating_point --tune-mode random   # BƯỚC 11 (chạy cả --tune-mode earliest; --all-runs cho mọi seed + ensemble)
python -m src.time_coverage --run                  # độ phủ thời gian (train lại 5 seed cho mỗi cấu hình)
python -m src.report_tables                        # bảng tổng hợp ở outputs/report_tables/
python -m src.stream_offline                       # BƯỚC 12 (~1 phút, cần bước 9–10)
python -m src.stream_demo --start-hour 31 --speed 600 --max-alerts 20 --show-labels   # BƯỚC 13: demo
python -m src.stream_demo --source log --speed 0   # demo đọc log thô (200 nghìn dòng đầu)
python -m src.stream_feedback                      # BƯỚC 14 (~3 phút, sau bước 12)
python -m src.stream_compare                       # BƯỚC 15 (~5 phút, cần bước 9–10)
python -m src.stream_demo --verify                 # phát lại toàn bộ, so từng block với bước 12 (~30 giây)
python -m unittest discover -s tests               # kiểm thử
python -m src.bgl_prepare --config configs/config_bgl.yaml       # BƯỚC 16a (~2 phút, parse BGL.log)
python -m src.bgl_compare --config configs/config_bgl.yaml       # BƯỚC 16b (~6 phút, 5 seed × 2 cách gom)
python -m src.feedback_novelty --config configs/config_bgl.yaml  # BƯỚC 17 (~20 phút; cần bước 16a và bước 8a của HDFS)
python -m src.feedback_robustness --config configs/config_bgl.yaml  # BƯỚC 23 (~30 phút, train 90 model nhỏ; cần bước 16a)
# BƯỚC 24: tải liberty2.gz, spirit2.gz, tbird2.gz từ https://www.usenix.org/cfdr-data vào data/raw/HPC4/ (3,6 GB)
python -m src.hpc_prepare         # 24a (~5 phút; cần bước 16a)
python -m src.hpc_compare         # 24b (~40 phút)
python -m src.template_semantics  # 24c (~1 phút; cần pip install sentence-transformers)
python -m src.hpc_prepare --later && python -m src.hybrid_compare  # BƯỚC 25 (vài giờ; thêm --resume để chạy tiếp)
```

Hoặc chạy bước 1–15 và phân tích lỗi liên tiếp: `bash scripts/run_pipeline.sh` (có `data/raw/BGL/BGL.log` thì chạy thêm bước 16–17).
Đối chứng chia random: `bash scripts/run_pipeline.sh configs/config_random.yaml` (kết quả ở
`data/processed/splits_random/`, `outputs/models/random/`, `outputs/results/random/`).

**Nguồn gốc kết quả:** mọi file JSON kết quả có mục `meta` (thời điểm, commit git, toàn bộ config). Checkpoint
DeepLog lưu cấu hình lúc train; các bước sau in cảnh báo nếu checkpoint được train với cấu hình khác config hiện tại.

**Chạy thử nhanh:** trong `configs/config.yaml`, đặt `parse.max_lines: 200000` để chỉ parse 200 nghìn dòng đầu.
Khi mọi bước chạy thông suốt, đổi lại `max_lines: null` để chạy toàn bộ dữ liệu.

## 5. Kết quả đúng phải là

**Khảo sát HDFS_2k (tuần 1)** — `outputs/results/hdfs2k_survey.json`, `hdfs2k_templates.csv`, `outputs/figures/hdfs2k_template_freq.png`:
- 2.000 dòng, không dòng nào lệch định dạng: 1.920 INFO, 80 WARN, 6 component.
- Drain3 cơ bản tìm được 16 template, đáp án Loghub có 14 (template "BLOCK* ask ... to delete ..." bị tách theo số mã block).
- 2.194 trên 2.200 mã block chỉ có 1 dòng, nên bộ mẫu không dựng được chuỗi theo block.

**Parse HDFS_v1 (bước 1–2)** — `outputs/results/parsing_validation.json`, `drain_vs_reference.csv`:
- 11.175.629 dòng, 29 template (khớp 29 template của Loghub), `grouping_accuracy = 1.0`.
- 575.061 block (16.838 bất thường), chuỗi sự kiện khớp chính xác `Event_traces.csv` ở cả 575.061 block (`match_rate = 1.0`).
- Vì kết quả parse khớp hoàn toàn, không cần phương án dự phòng (dùng chuỗi đã tiền xử lý của Loghub) ở mục 8 báo cáo tuần 1.
- Nếu `parse_logs` cho kết quả khác thì lỗi nằm ở code parse, không phải ở cấu hình Drain3.
- So với `drain3_basic.ini` (45 template, grouping accuracy 0,85), `drain3.ini` che thêm exception, đường dẫn file,
  danh sách IP và tăng `sim_th` lên 0,9 (giải thích trong file).

**Chia dữ liệu (bước 3)** — `data/processed/splits/summary.json`:
- train 5.024 + val 558 session, toàn bộ là Normal: 1% session Normal *sớm nhất*, thực tế chỉ là 9 phút log đầu
  (20:35 → 20:45 ngày 09/11/2008).
- test 569.276 session (16.635 bất thường), kéo dài khoảng 38,5 giờ. 203 session bất thường bắt đầu trước mốc cắt bị bỏ,
  để test chỉ chứa "tương lai".
- Notebook EDA giải thích vì sao chọn cách chia này và các đặc điểm của dữ liệu (độ dài session, bất thường theo thời gian,
  sự kiện chỉ có ở session bất thường, chuỗi trùng lặp). Hình lưu ở `outputs/figures/eda_*.png`.

**Baseline (bước 6)** — `outputs/results/baselines.json`. Mỗi phương pháp được fit theo 2 cách: trên session Normal của
train + val (cùng dữ liệu DeepLog sẽ dùng), hoặc trên 10% session sớm nhất của test **bỏ nhãn** (log không nhãn,
3,5 giờ ngay sau train). Cả 4 cách chấm trên cùng tập eval: 90% test còn lại (512.348 session, 14.027 bất thường).

| Phương pháp | Fit trên | Precision | Recall | F1 | ROC-AUC | AP |
|---|---|---|---|---|---|---|
| PCA | session Normal | 0,747 | 0,830 | 0,786 | 0,932 | 0,810 |
| PCA | log không nhãn | 0,172 | 0,753 | 0,280 | 0,902 | 0,507 |
| Isolation Forest | session Normal | 0,028 | 0,987 | 0,054 | 0,578 | 0,112 |
| Isolation Forest | log không nhãn | 0,936 | 0,537 | 0,683 | 0,977 | 0,865 |

- ROC-AUC, AP không phụ thuộc ngưỡng (AUC = 0,5 là đoán mò). P/R/F1 dùng ngưỡng mặc định, chưa chỉnh theo nhãn.
- Isolation Forest fit trên session Normal gần như đoán mò: cây chỉ cắt được trên 12/29 loại sự kiện có thay đổi trong
  train, trong khi 60% session bất thường chứa sự kiện chưa từng xuất hiện trong train (mục `diagnostics`).
- PCA thì ngược lại: TF-IDF cho sự kiện chưa từng thấy trọng số rất lớn, nên fit trên session Normal cho kết quả tốt nhất.

**Train DeepLog (bước 4)** — `outputs/models/deeplog_best.pt`, `outputs/results/train_history.json`:
- Mô hình theo bài báo: cửa sổ h = 10, Embedding 32 chiều → LSTM 2 lớp × 64 đơn vị → Linear 30 lớp (29 sự kiện + PAD),
  61.278 tham số. Session có ≤ h sự kiện được thêm PAD vào đầu nên vẫn có 1 cửa sổ (notebook EDA, Phần 2).
- 80.619 cặp (cửa sổ, sự kiện kế tiếp) từ 5.024 session train, 8.329 cặp từ 558 session val.
- Adam, lr = 0,001, batch 512, seed 42. Early stopping dừng ở epoch 11; val loss thấp nhất 0,210 ở epoch 6.

**Phát hiện top-g (bước 5)** — `outputs/results/deeplog_metrics_g{g}.json` (toàn bộ test, 569.276 session):

| g | Precision | Recall | F1 | FP | FN |
|---|---|---|---|---|---|
| 5 | 0,708 | 0,998 | 0,829 | 6.832 | 30 |
| 7 | 0,847 | 0,993 | 0,914 | 2.985 | 122 |
| 9 (bài báo) | 0,839 | 0,861 | 0,850 | 2.754 | 2.311 |
| 11 | 0,838 | 0,747 | 0,790 | 2.400 | 4.208 |
| 15 | 0,910 | 0,596 | 0,720 | 984 | 6.719 |

- Bảng chỉ để xem độ nhạy theo g; g dùng để báo cáo được chọn trên tập tune ở bước 7 (không chọn theo F1 trên test).
- Phân tích lỗi ở g = 7 (`python -m src.evaluate --top-g 7` → `error_analysis_g7.csv`):
  119/122 FN chứa sự kiện chưa từng có trong train (chủ yếu E15 "Receiving empty packet") nhưng chỉ nằm trong 10 sự kiện
  đầu, phần mà cách cắt cửa sổ của DeepLog không bao giờ dự đoán. 1.778/2.985 FP là session Normal có nhân bản lại block
  (E6–E9; chỉ 1/5.582 session train có); trong số còn lại, 218 FP chứa sự kiện chưa từng thấy (chủ yếu E23) và 269 FP
  bị đọc (E10) từ 4 lần trở lên, trong khi trung vị ở train là 1.

**Chọn phương án công bằng (bước 7)** — `outputs/results/model_selection_{earliest,random}.json`.
Test chia làm tập tune (10%, có nhãn, chỉ để chọn phương án và ngưỡng) và tập eval (chỉ để báo cáo). Tune ngẫu nhiên: eval là
90% còn lại (512.348 session). Tune sớm nhất (`src/time_split.py`, sửa 08/12): tune là 10% session bắt đầu sớm nhất (56.928, kết
thúc muộn nhất ở giờ 14,37 vì session HDFS kéo dài hàng giờ); eval chỉ gồm 453.161 session (10.943 bất thường) bắt đầu sau khi
mọi session train / val / tune đã kết thúc; 59.187 session vắt ngang mốc không được chấm. Trước 08/12, eval bắt đầu ngay sau tune
(giờ 3,57), tức cấu hình dùng cho đoạn 3,57–14,37 giờ được chọn bằng thông tin chưa có ở thời điểm đó.
Ngưỡng của MỌI phương pháp là ngưỡng cho F1 cao nhất trên tune; điểm của DeepLog là rank lớn nhất của sự kiện thật
trong session, nên "max rank > g" chính là luật top-g. F1 trên eval (seed 42):

| Phương pháp | Fit trên | Tune ngẫu nhiên | Tune sớm nhất |
|---|---|---|---|
| DeepLog (g chọn được = 7 ở cả hai) | 5.582 session Normal | 0,915 | 0,897 |
| PCA | 5.582 session Normal | 0,848 | 0,174 |
| PCA | tập tune, không dùng nhãn | 0,973* | 0,174 |
| Isolation Forest | 5.582 session Normal | 0,258 | 0,287 |
| Isolation Forest | tập tune, không dùng nhãn | 0,713 | 0,812 |

\* Tập tune ngẫu nhiên rải khắp thời gian test, nên phương án này đã thấy log (không nhãn) của tương lai: chỉ là cận trên.

- Cùng dữ liệu fit và tune ngẫu nhiên (seed 42): DeepLog 0,915, PCA 0,848. Tune trên 3,5 giờ đầu: ngưỡng PCA không dùng
  được về sau (báo nhầm hơn 100 nghìn session), còn g = 7 của DeepLog vẫn dùng được.
- ROC-AUC của DeepLog trên eval: 0,997 / 0,998 ở seed 42; trung bình 5 seed ở bước 9–10.
- Recall theo 2 nhóm bất thường của EDA (`recall_structural` / `recall_sequence`): DeepLog (seed 42) 0,988 / 0,997;
  PCA fit trên Normal 0,569 / 0,996 (bỏ sót toàn bộ 2.601 session chỉ có `E2 E1` hoặc `E1 E2`).
- Độ dao động theo seed và số trung bình 5 seed: xem bước 9–10 bên dưới.

**Luật bất biến và bộ phát hiện kết hợp (bước 8)** — `outputs/results/hybrid_detection.json`, `hybrid_deadline.csv`,
`hybrid_drift.csv`, `outputs/figures/fig_*.png`. `block_context.py` quét log thô một lần (~40 giây) để lấy thời điểm của
từng sự kiện. Hai luật học từ 5.582 session Normal của train + val, không dùng nhãn:
- Luật sự kiện lạ: train chỉ chứa 15/29 loại sự kiện. Session có sự kiện ngoài 15 loại này bị báo ngay khi sự kiện xuất hiện,
  kể cả trong 10 sự kiện đầu mà DeepLog không dự đoán.
- Luật nhân bản đúng hạn: mọi session Normal của train có ít nhất 3 lần E5 (`addStoredBlock: blockMap updated`, mỗi bản sao
  được lưu xong sinh 1 dòng), lần thứ 3 đến chậm nhất 352 giây sau sự kiện đầu. Session chưa đủ 3 lần E5 sau m × 352 giây bị
  báo; m ∈ {1, 2, 5, 10} chọn trên tập tune. Luật này bắt các session dừng giữa chừng như `E2 E1`.
- Kết hợp: báo nếu một trong hai luật hoặc DeepLog báo; m và g chọn cùng lúc trên tập tune theo F1.

Kết quả trên eval (seed 42, tune ngẫu nhiên; độ trễ tính từ sự kiện đầu tiên của block):

| Phương pháp | Precision | Recall | F1 | Cảnh báo giả / giờ | Độ trễ trung vị |
|---|---|---|---|---|---|
| DeepLog (g = 7) | 0,847 | 0,993 | 0,915 | 77 | 148 giây |
| Luật sự kiện lạ | 0,977 | 0,588 | 0,735 | 5,9 | 341 giây |
| Luật nhân bản đúng hạn | 0,978 | 0,384 | 0,551 | 3,7 | 704 giây |
| 2 luật | 0,972 | 0,776 | 0,863 | 9,6 | 704 giây |
| Kết hợp luật + DeepLog | 0,847 | 1,000 | 0,917 | 78 | 112 giây |
| PCA, cùng dữ liệu fit | 0,874 | 0,823 | 0,848 | 51 | 4.888 giây (chờ hết session) |

- Hai luật có ít cảnh báo giả nhất và không phụ thuộc seed. Độ trễ của DeepLog trong bảng này được đo trên session đã đủ
  sự kiện: session có từ 10 sự kiện trở xuống được chấm ở sự kiện cuối, điều mà hệ thống chạy theo luồng không biết trước.
  Số đo theo luồng ở bước 12–13 bên dưới thay cho nhận định "phát hiện sớm hơn nhiều" của bản tuần 4.
- Tỉ lệ báo nhầm theo từng khoảng 2 giờ (`hybrid_drift.csv`, `fig_drift.png`): DeepLog có hai đỉnh 2,4% (giờ 12–14) và
  1,8% (giờ 30–32), tức hành vi bình thường thay đổi so với đoạn train; hai luật ở mức ≤ 0,6% trừ khoảng giờ 12–14.
- Đã thử thêm điểm rủi ro theo datanode (`hybrid_node_risk`), nhưng điểm này không phân biệt được bất thường (ROC-AUC 0,47)
  nên không dùng.

**Độ ổn định theo seed và ghép 5 model (bước 9–10)** — `outputs/results/seed_study_summary.csv`, `ensemble_summary.csv`.
`seed_study.py` train lại DeepLog với seed 42, 1, 2, 3, 4 (giữ nguyên dữ liệu, tập tune, tập eval) rồi chạy lại bước 7–8;
`ensemble.py` lấy trung bình phân phối xác suất của 5 model rồi áp luật top-g như cũ (g chọn trên tune).
F1 trên eval, chia theo thời gian (cảnh báo giả mỗi giờ ghi theo tune ngẫu nhiên / sớm nhất):

| Phương pháp | Tune ngẫu nhiên | Tune sớm nhất | Cảnh báo giả / giờ |
|---|---|---|---|
| DeepLog, 1 model (trung bình 5 seed) | 0,840 ± 0,054 | 0,841 ± 0,055 | 70 / 123 |
| DeepLog, ghép 5 model | 0,889 | 0,891 | 75 / 106 |
| 2 luật | 0,863 | 0,877 | 9,7 / 0,4 |
| Kết hợp, 1 model (trung bình 5 seed) | 0,883 ± 0,025 | 0,856 ± 0,058 | 63 / 122 |
| Kết hợp, ghép 5 model | 0,893 | 0,895 | 74 / 107 |
| PCA, cùng dữ liệu fit | 0,848 | 0,174 | 51 / 4.296 |
| Isolation Forest, log không nhãn của tập tune | 0,731 ± 0,065 | 0,812 ± 0,003 | 112 / 10 |

- Kết hợp ≥ DeepLog ở cả 10 lần chạy (5 seed × 2 cách tune), độ lệch chuẩn nhỏ hơn.
- Cập nhật so với tuần 3: các số 0,915 / 0,897, ROC-AUC 0,997 và recall theo 2 nhóm ở bước 7 là của seed 42. Trung bình
  5 seed: F1 0,840 ± 0,054 / 0,841 ± 0,055 (từ 0,76 đến 0,92 theo seed), ROC-AUC 0,955 / 0,990 (từ 0,913 đến 0,998).
  Khi tune sớm nhất, F1 thấp nhất của DeepLog là 0,755, vẫn cao hơn nhiều PCA (0,174), và thấp hơn Isolation Forest học
  trên log không nhãn (0,812).
- Sửa ranh giới thời gian (08/12, tune sớm nhất): DeepLog 1 model 0,827 → 0,841, ghép 5 model 0,885 → 0,891, 2 luật 0,855 → 0,877,
  kết hợp ghép 5 model 0,889 → 0,895. Cảnh báo giả của 2 luật giảm 6,6 → 0,4 mỗi giờ vì 216/222 báo nhầm cũ của luật sự kiện lạ nằm
  ở đoạn 3,57–14,37 giờ, nay không còn được chấm; cảnh báo giả của DeepLog tăng 84 → 106 mỗi giờ (đoạn sau giờ 14 báo nhầm nhiều hơn,
  và số giờ nay là khung thời gian thực 24,1 giờ thay cho 34,7 giờ quy đổi). Batch 2048 (bản tuần 2–3) và batch 512 cho F1 trung bình tương đương
  (0,855 và 0,840 khi tune ngẫu nhiên).
- Nguồn dao động: 36,7% session bất thường có ≤ 10 sự kiện; với chúng DeepLog chỉ đoán sự kiện cuối từ cửa sổ gần như toàn
  PAD, loại cửa sổ chưa gặp khi train (session train ngắn nhất dài 22 sự kiện). Ghép 5 model làm mất phần tuỳ ý này.

**Đối chứng chia random** — `bash scripts/run_pipeline.sh configs/config_random.yaml` (kết quả ở `outputs/results/random/`,
không ghi đè bản chia theo thời gian). 5.582 session Normal của train + val lấy ngẫu nhiên trên cả 38 giờ:

| Phương pháp | Tune ngẫu nhiên | Tune sớm nhất |
|---|---|---|
| DeepLog, 1 model (trung bình 5 seed) | 0,776 ± 0,005 | 0,718 ± 0,017 |
| DeepLog, ghép 5 model | 0,782 | 0,728 |
| 2 luật | 0,698 | 0,565 |
| Kết hợp, 1 model (trung bình 5 seed) | 0,782 ± 0,006 | 0,705 ± 0,017 |
| PCA, cùng dữ liệu fit | 0,987 | 0,929 |

Khi train trải đều theo thời gian, PCA phù hợp hơn. Lợi thế của luật và DeepLog gắn với trường hợp train chỉ phủ một đoạn
ngắn trong quá khứ: khi chia theo thời gian, 59% session bất thường của eval có sự kiện chưa thấy khi train, khi chia
random chỉ 34–36%.

**Điểm vận hành theo ngân sách cảnh báo giả (bước 11)** — `outputs/results/operating_points_summary.csv`. Với ngân sách
B = 1, 5, 10, 25 cảnh báo giả mỗi giờ, mỗi phương pháp chọn trên tune tham số / ngưỡng bắt nhiều bất thường nhất mà không
vượt B, rồi chấm một lần trên eval; bộ kết hợp được phép tắt DeepLog. Chia theo thời gian, tune ngẫu nhiên, recall trên eval
(trong ngoặc: cảnh báo giả thực tế mỗi giờ):

| Phương pháp | B = 10 | B = 25 |
|---|---|---|
| DeepLog, 1 model (trung bình 5 seed) | 0,16 ± 0,20 (4,8) | 0,33 ± 0,31 (18,5) |
| DeepLog, ghép 5 model | 0,42 (10,3) | 0,68 (24,4) |
| 2 luật | 0,78 (9,6) | 0,78 (9,6) |
| Kết hợp, 1 model (trung bình 5 seed) | 0,78 (10,0) | 0,79 (18,0) |
| PCA, cùng dữ liệu fit | 0,59 (5,9) | 0,71 (15,4) |
| PCA, log không nhãn của tập tune* | 0,86 (10,6) | 1,00 (23,2) |

\* Tập tune ngẫu nhiên rải khắp 38 giờ nên chỉ là cận trên. Khi ngân sách được đặt trên 3,5 giờ đầu (tune sớm nhất), số
cảnh báo giả thực tế trên eval vượt ngân sách ở hầu hết phương pháp vì hành vi bình thường thay đổi theo thời gian
(B = 10, ghép 5 model: DeepLog 12,9, 2 luật 22,5, kết hợp 30,5 cảnh báo giả mỗi giờ); ngưỡng cần được hiệu chỉnh định kỳ (mục 6).
Số giờ của tune và eval nay là khung thời gian thực (3,41 và 24,1 giờ khi tune sớm nhất), thay cho tổng số giờ × tỉ lệ số session.

**Độ phủ thời gian của dữ liệu train** — `python -m src.time_coverage --run`, kết quả ở `outputs/time_coverage/`
(`design.json`: thiết kế và độ phủ thực tế). Giữ nguyên 5.024 train + 558 val nhưng lấy mẫu session Normal bắt đầu trong
9 phút, 2 giờ hoặc 3,5 giờ đầu; validation là phần muộn nhất. Cả ba cấu hình dùng chung tập test (506.515 session bắt
đầu sau 00:27 ngày 10/11) và train lại đủ 5 seed. F1 trên eval (tune sớm nhất / tune ngẫu nhiên):

| Phương pháp | 9 phút đầu | 2 giờ đầu | 3,5 giờ đầu |
|---|---|---|---|
| DeepLog, 1 model (trung bình 5 seed) | 0,86 / 0,84 | 0,78 / 0,69 | 0,85 / 0,85 |
| DeepLog, ghép 5 model | 0,88 / 0,89 | 0,89 / 0,60 | 0,83 / 0,90 |
| 2 luật | 0,92 / 0,87 | 0,83 / 0,88 | 0,83 / 0,86 |
| Kết hợp, 1 model (trung bình 5 seed) | 0,88 / 0,88 | 0,84 / 0,85 | 0,83 / 0,89 |
| PCA, cùng dữ liệu fit | 0,09 / 0,84 | 0,14 / 0,84 | 0,14 / 0,84 |

- Ở cả ba khoảng, ngưỡng của PCA chọn trên 10% sớm nhất không dùng được về sau, còn luật, DeepLog và bộ kết hợp giữ được.
  Hai luật và bộ kết hợp có F1 bằng hoặc cao hơn PCA cùng dữ liệu ở cả 6 cấu hình.
- Ở khoảng 2 giờ với tune ngẫu nhiên, ghép 5 model cho F1 0,60, thấp hơn trung bình từng model; nguyên nhân chưa phân tích (mục 6).
- Cách chia train chỉ dựa trên thời điểm *bắt đầu* session: sự kiện của các session train kéo dài tới khoảng giờ thứ 14 của log.
  Từ 08/12, tune sớm nhất chỉ chấm session bắt đầu sau khi mọi session train / val / tune kết thúc (với cấu hình 2 giờ và
  3,5 giờ, mốc này là giờ 24,81 vì tập tune của chúng có session kéo dài tới đó).

**Phát hiện theo luồng (bước 12–14, tuần 5)** — `outputs/results/stream/`: `offline.json`, `offline_summary.csv`,
`verify.json`, `feedback.json`, `feedback_table.csv`, `log_sample.json`, `demo_alerts.csv`. Khi log đang chảy, DeepLog chỉ
chấm được từ sự kiện thứ 11; session ngắn (37% bất thường của tập eval tune ngẫu nhiên, không có session Normal nào) do hai
luật phụ trách. Ngưỡng chọn trên 10% session sớm nhất; trong các m có F1 không khác nhau có ý nghĩa (bootstrap theo cặp) lấy
m nhỏ nhất. Tập "strict" gồm 453.152 session (10.943 bất thường) bắt đầu sau giờ 14,4, khi mọi session train / val / tune đã
kết thúc. Từ 08/12 tập eval của tune sớm nhất cũng theo đúng mốc này (`src/time_split.py`), nên eval và strict trùng nhau.
DeepLog ghép 5 model, g = 7:

| Phương pháp (tập strict) | Precision | Recall | F1 | Cảnh báo giả / giờ | Độ trễ trung vị |
|---|---|---|---|---|---|
| DeepLog chấm cả session như tuần 3–4 (không chạy được theo luồng) | 0,809 | 0,992 | 0,891 | 105 | 358 giây |
| DeepLog theo luồng | 0,741 | 0,669 | 0,703 | 105 | 4.723 giây |
| 2 luật (m = 1) | 0,944 | 0,839 | 0,888 | 22 | 352 giây |
| 2 luật (m = 2) | 0,988 | 0,810 | 0,890 | 4,5 | 704 giây |
| Kết hợp theo luồng (m = 2) | 0,805 | 1,000 | 0,892 | 109 | 704 giây |
| Kết hợp + phản hồi sau 1 giờ + chờ xác nhận | 0,895 | 0,983 | 0,937 | 52 | 1.263 giây |
| Kết hợp + phản hồi sau 6 giờ + chờ xác nhận | 0,836 | 0,990 | 0,907 | 88 | 1.405 giây |
| Kết hợp + phản hồi sau 24 giờ + chờ xác nhận | 0,824 | 0,999 | 0,903 | 96 | 1.609 giây |
| *Đối chứng:* n-gram n = 2 + 2 luật, không phản hồi | 0,038 | 1,000 | 0,074 | 11.310 | 704 giây |
| *Đối chứng:* n-gram n = 2 + 2 luật + phản hồi sau 1 giờ + chờ | 0,888 | 0,996 | 0,939 | 57 | 1.560 giây |

- Không phản hồi: DeepLog bắt 2.073 trong 2.074 bất thường mà hai luật (m = 2) bỏ sót, đổi lại 2.536 cảnh báo giả. Nguyên nhân báo
  nhầm: tại lúc trượt top-g nhiều phiên bình thường và bất thường có đúng cùng 10 sự kiện; sự kiện E9 (sao chép lại block)
  chỉ có trong 1/5.582 session train.
- Phản hồi (bước 14): khi DeepLog trượt thì chờ tối đa k sự kiện / H giây rồi mới báo, mẫu đã được xác nhận bình thường thì
  thôi báo. Nhãn chỉ có cho block DeepLog đã báo và chỉ về sau khi session kết thúc + delay. k = 20, H = 3600 chọn trên tune.
  Trung bình 5 seed (strict): F1 0,857 ± 0,059 → 0,914 ± 0,036 (nhãn sau 1 giờ).
- Giới hạn: n-gram cùng cơ chế phản hồi đạt F1 tương đương trên strict (0,939), nên phần tăng chủ yếu nhờ phản hồi chứ không
  phải riêng học sâu. DeepLog hỏi người vận hành ít hơn (4.169 so với 6.441 lần trên toàn luồng). Nhận định cũ "DeepLog hơn ở tập
  eval đầy đủ (0,923 so với 0,897)" đến từ đoạn 3,57–14,37 giờ mà cấu hình chưa được khoá; sau khi sửa ranh giới (08/12) hai bên
  là 0,937 và 0,939. Với chia random, phản hồi không giúp (F1 0,768 → 0,763). Tinh chỉnh LSTM bằng phản hồi đã thử 4 cấu hình
  và không dùng: mỗi cấu hình đều làm sụp F1 ở đoạn đầu hoặc đoạn sau.
- Demo và bản chạy luồng có phản hồi trùng bản offline viết độc lập ở cả 569.276 block. Tốc độ lõi khoảng 600 nghìn sự
  kiện/giây, kể cả parse trên 200 nghìn dòng log thô khoảng 77 nghìn dòng/giây; log thật trung bình 80, cao nhất 5.173.
- Chuyển dòng log thô thành sự kiện theo template đã đóng băng: khớp chuỗi của bước 2 ở cả 15.639 block trong 200 nghìn
  dòng đầu (chưa chạy trên toàn bộ file log).

**So sánh cuối và cách chấm mới của DeepLog (bước 15)** — `<results_dir>/stream/compare.csv` của từng config. Tham số chọn trên tune; phần
`holdout` (phiên bắt đầu sau giờ 26) được chạy sau khi đã chốt các ứng viên, nhưng nó nằm trong tập strict mà bước 12–14 đã
xem cho các phương pháp trước, nên không hoàn toàn độc lập. Cách chấm mới: DeepLog báo theo độ bất ngờ −log p,
p = (1 − eps)·p_LSTM + eps·tần suất chung của sự kiện, thay cho xếp hạng top-g. Lý do: sự kiện hiếm có trong 1–3 session train
(E24, E23) lọt cả luật "chưa từng thấy" lẫn top-7. Đối chứng không học sâu: "luật hiếm" = báo sự kiện có trong ≤ c session
train (c chọn trên tune; trước đây khóa c = 0) và Markov cùng phép trộn. F1 (tập eval / holdout):

| Phương pháp | Chia thời gian | Chia ngẫu nhiên | Train 2 giờ đầu | Train 3,5 giờ đầu |
|---|---|---|---|---|
| Hai luật cũ (c = 0) | 0,888 / 0,914 | 0,610 / 0,645 | 0,899 / 0,895 | 0,899 / 0,894 |
| DeepLog xếp hạng + hai luật cũ | 0,892 / 0,872 | 0,726 / 0,710 | 0,899 / 0,894 | 0,891 / 0,877 |
| **DeepLog độ bất ngờ trộn + hai luật cũ** | 0,925 / 0,893 | 0,927 / 0,893 | 0,892 / 0,878 | 0,892 / 0,878 |
| Luật hiếm + hạn chờ (đối chứng) | 0,925 / 0,893 | 0,928 / 0,894 | 0,892 / 0,878 | 0,892 / 0,878 |
| Markov trộn tần suất + hai luật cũ (đối chứng) | 0,925 / 0,893 | 0,927 / 0,893 | 0,892 / 0,878 | 0,892 / 0,878 |

Cập nhật 08/12: eval theo mốc thời gian mới (`src/time_split.py`; với cấu hình 2 giờ và 3,5 giờ eval chỉ còn phiên bắt đầu sau giờ
24,81) và lưới eps có thêm 0,5 (eps chọn được ở cấu hình chia thời gian chạm biên 0,2). Holdout không bị ranh giới mới tác động.
Với lưới mới, tune chọn eps = 0,5 ở chia thời gian và chia ngẫu nhiên (trước đây 0,2, chạm biên); hai cấu hình độ phủ vẫn chọn
0,05. F1 eval của DeepLog độ bất ngờ trộn nay bằng luật hiếm ở cả 4 cấu hình (chênh ≤ 0,001). Ưu thế cũ ở chia ngẫu nhiên
(0,956 / 0,937 so với 0,934 / 0,894) phụ thuộc vào việc lưới dừng ở 0,2.

- So với DeepLog xếp hạng: hơn ở 3 cấu hình trên eval (ở cấu hình 3,5 giờ chỉ hơn 0,001), thua ở cấu hình 2 giờ (0,892 so với
  0,899); trên holdout hơn rõ ở 2 cấu hình, bằng ở 1, thua ở 1 (0,878 so với 0,894).
- Chia thời gian, tập eval: cảnh báo giả 110 → 73 mỗi giờ so với DeepLog xếp hạng, sót 1 / 10.943 bất thường.
- Không còn cấu hình nào DeepLog hơn luật hiếm. Trước đây chia ngẫu nhiên là ngoại lệ, nhưng ở đó 3.015 / 5.582 session train bắt
  đầu sau giờ 26, tức mạng đã thấy tương lai, nên kể cả khi đó kết quả cũng chỉ để tham khảo.
- Hiệu F1 holdout (chia thời gian) giữa DeepLog độ bất ngờ và hai luật cũ: −0,021, khoảng tin cậy 95% [−0,19; 0,09] khi lấy mẫu lại
  theo giờ (11 giờ, báo nhầm dồn vào giờ 31). Không kết luận được bên nào hơn.
- So với luật hiếm: bằng ở cả 4 cấu hình. Bản chất HDFS_v1 là phần lớn bất thường chứa một loại sự kiện hiếm,
  nên phép đếm đơn giản đã rất mạnh.
- Trên holdout, hai luật cũ cao nhất ở 3/4 cấu hình (0,914; 0,895; 0,894) vì ít báo nhầm nhất; báo nhầm của các cách còn lại tập trung
  vào E9, sự kiện chỉ có 1 session train, khi hành vi bình thường đổi (F1 phần phát triển 0,972 nhưng holdout 0,893).

Độ ổn định theo seed: F1 của MỘT model DeepLog + hai luật cũ, trung bình ± độ lệch chuẩn trên 5 seed (cột chia ngẫu nhiên chỉ để
tham khảo, lý do như trên):

| Cách chấm, tập | Chia thời gian | Chia ngẫu nhiên | Train 2 giờ đầu | Train 3,5 giờ đầu |
|---|---|---|---|---|
| Xếp hạng, eval | 0,857 ± 0,059 | 0,719 ± 0,019 | 0,891 ± 0,012 | 0,892 ± 0,004 |
| **Độ bất ngờ trộn, eval** | 0,925 ± 0,000 | 0,928 ± 0,000 | 0,891 ± 0,002 | 0,892 ± 0,000 |
| Xếp hạng, holdout | 0,873 ± 0,022 | 0,709 ± 0,004 | 0,884 ± 0,016 | 0,879 ± 0,008 |
| **Độ bất ngờ trộn, holdout** | 0,893 ± 0,000 | 0,894 ± 0,001 | 0,877 ± 0,002 | 0,878 ± 0,000 |

- Cách chấm mới giảm độ lệch chuẩn ở cả 4 cấu hình và một model gần bằng ghép 5 model, nhưng F1 nay bằng luật hiếm ở cả 4; trên holdout F1 trung bình tăng ở 2 cấu hình, giảm nhẹ ở 2 cấu hình.
- Phản hồi khái quát bằng biểu diễn LSTM (cosin trung bình trạng thái ẩn) trên DeepLog trộn, nhãn sau 1 giờ, so với khớp mẫu chính
  xác (holdout, sau 08/12): 0,938 / 0,938 (thời gian), 0,936 / 0,932 (ngẫu nhiên), 0,939 / 0,918 (2 giờ), 0,900 / 0,918 (3,5 giờ).
  Không nhất quán nên KHÔNG đặt làm mặc định.
- Đã thử và không dùng: cập nhật LSTM mỗi giờ bằng log chưa nhãn (phần phát triển 0,858, thua 0,902 của cách đứng yên); giải phóng
  trạng thái block theo khoảng lặng (block lặng tới 14,9 giờ, cắt ở 12 giờ làm sai 7.720 block).
- Demo dùng cách chấm mới: `python -m src.stream_demo --score mixed ...`; trùng offline ở 569.276 block.

**Bộ log thứ hai: BGL (bước 16)** — `outputs/results/bgl/bgl_compare.{csv,json}`. Câu hỏi: trần F1 ~0,93 ở HDFS (báo nhầm dồn vào
phiên chứa sự kiện hiếm lúc train) là của riêng HDFS hay của cách làm? Giao thức và tiêu chí kết luận chốt trong docstring
`src/bgl_compare.py` trước khi chạy. BGL: 4.747.963 dòng trong 215 ngày, 7,34% dòng bất thường, 397 mẫu Drain3 (mã mẫu gán theo
thứ tự thời gian). Chuỗi gom theo hai cách: 100 dòng liên tiếp của toàn hệ thống ("toàn hệ thống") và phiên của một midplane
("midplane"). Chia theo thời điểm kết thúc chuỗi: 40% đầu để train (chỉ chuỗi Normal), 10% tune, 50% eval. DeepLog: 5 seed,
siêu tham số như HDFS, điểm = trung bình độ bất ngờ trộn tần suất của 5 seed.

| Phương pháp (eval) | Toàn hệ thống: AP | F1 | Midplane: AP | F1 |
|---|---|---|---|---|
| Luật hiếm (mẫu có trong ≤ 5 chuỗi train) | 0,142 | 0,248 | **0,292** | **0,451** |
| Markov bậc 2 | 0,144 | 0,213 | 0,279 | 0,447 |
| PCA | 0,185 | 0,238 | 0,219 | 0,391 |
| Isolation Forest | **0,202** | 0,179 | 0,167 | 0,301 |
| DeepLog độ bất ngờ trộn (5 seed) | 0,162 | 0,233 | 0,273 | 0,444 |

- Hiệu AP DeepLog − luật hiếm, khoảng tin cậy 95% lấy mẫu lại theo ngày: toàn hệ thống +0,021 [−0,029; 0,076] (không phân thắng
  bại); midplane −0,017 [−0,026; −0,011] (DeepLog kém hơn một chút). Cách xếp hạng top-g của DeepLog cho đúng thứ tự của luật hiếm.
- Báo nhầm: 97–100% báo nhầm của luật hiếm, Markov và DeepLog nằm ở chuỗi Normal chứa mẫu hiếm lúc train. Ở tập eval, 68% (toàn
  hệ thống) và 53% (midplane) chuỗi Normal có mẫu như vậy; chỉ 5 mẫu (ví dụ `iar <HEX> dear <HEX>`, "ddr error(s) detected and
  corrected", "ciod: generated core files") phủ 71–75% số chuỗi đó. Đây là cùng lớp lỗi với HDFS: "chưa thấy lúc train" bị coi
  là bất thường.
- Theo tiêu chí chốt trước: kết luận (b) "trần là của cách làm" đạt ở midplane; toàn hệ thống không phân thắng bại. Tập tune
  của cách toàn hệ thống chỉ có 0,8% bất thường nên ngưỡng chọn trên đó kém tin cậy (F1 nếu biết trước ngưỡng tốt nhất: 0,295).
- Huấn luyện trên MPS không hoàn toàn tất định: chạy lại cùng code, AP DeepLog toàn hệ thống 0,159 → 0,162; các phương pháp khác
  trùng khớp.
- Độ nhạy theo eps (tỉ lệ trộn tần suất, khoá 0,1 ở bước này): với eps từ 0 đến 0,5 chọn ngưỡng trên tune, F1 eval của DeepLog
  chỉ đổi trong 0,232–0,238 (toàn hệ thống) và 0,441–0,443 (midplane), nên kết luận không phụ thuộc eps.

**Hỏi người vận hành khi gặp mẫu log mới (bước 17)** — `outputs/results/bgl/feedback_novelty.{csv,json}`. Lớp lỗi chung của
HDFS và BGL là "chưa thấy lúc train" bị coi là bất thường, kể cả khi đó chỉ là log mới lành tính. Cơ chế: khi một lý do cảnh báo
xuất hiện lần đầu, hỏi người vận hành "lành hay xấu?" một lần; câu trả lời đến sau một độ trễ (1 giờ, 24 giờ, 7 ngày), trong lúc
chờ vẫn báo. Lý do "lành" được bỏ qua về sau. Khoá câu hỏi: "mẫu" (từng mẫu log), "bộ mẫu" (tập mẫu trong chuỗi), "số đếm" (hỏi
theo chuỗi, đối chứng). Cả ba phương pháp (luật hiếm, Markov bậc 2, DeepLog 5 seed) dùng cùng cơ chế; Markov và DeepLog cùng
phép trộn tần suất, eps và ngưỡng chọn trên phần tune. Giao thức và tiêu chí chốt trong docstring trước khi chạy.

F1 trên eval, trễ trả lời 24 giờ, khoá chính (BGL: "mẫu"; HDFS: "bộ mẫu"); trong ngoặc là số câu hỏi trong phần eval:

| Phương pháp | BGL midplane | BGL toàn hệ thống | HDFS |
|---|---|---|---|
| Luật hiếm, không hỏi | 0,450 | 0,210 | 0,929 |
| Luật hiếm + hỏi | **0,824** (149) | **0,466** (258) | 0,927 (53) |
| Markov bậc 2 + hỏi | **0,824** (152) | 0,414 (148) | 0,927 (53) |
| DeepLog 5 seed + hỏi | 0,823 (179) | 0,387 (167) | 0,927 (53) |
| DeepLog 1 model + hỏi (TB ± độ lệch 5 seed) | 0,808 ± 0,019 | 0,420 ± 0,021 | 0,927 ± 0,001 |

- Cơ chế có ích ở BGL (tiêu chí (i) đạt): hiệu F1 có hỏi − không hỏi của luật hiếm +0,38 [0,23; 0,53] (midplane) và +0,27
  [0,10; 0,62] (toàn hệ thống), khoảng tin cậy 95% lấy mẫu lại theo ngày. Trễ 1 giờ: 0,890 / 0,570; trễ 7 ngày: 0,740 / 0,403.
- Học sâu không có giá trị thêm (tiêu chí (ii) không đạt): midplane DeepLog − luật hiếm −0,001 [−0,002; 0,000]; toàn hệ thống
  −0,081 [−0,155; −0,043]; HDFS ba phương pháp cho cùng một bộ cảnh báo. Eps chọn trên tune của DeepLog là 0,5 ở cả ba bộ, tức
  điểm tốt nhất là điểm nghiêng hẳn về tần suất chung của mẫu.
- HDFS là phép thử ngược: phần lớn bất thường HDFS mang mẫu hiếm, nên hỏi theo bộ mẫu không giúp (0,927 so với 0,928). Hỏi theo
  chuỗi (khoá "số đếm") với trễ 1 giờ đạt 0,981 nhưng hỏi 206 lần trong eval.
- Rủi ro: danh sách "lành" làm bỏ sót bất thường dùng chung mẫu (luật hiếm, khoá "mẫu", trễ 24 giờ: bỏ sót 22 → 59 ở midplane,
  27 → 103 ở toàn hệ thống). Nhãn trả lời ở BGL khoá "mẫu" lấy từ nhãn của chính các dòng mang mẫu, mà nhãn BGL gần như quyết
  định theo mẫu, nên con số BGL là cận trên.
- Sửa sau khi chạy (01/12, công khai): bản 25/11 khoá eps = 0,1 cho DeepLog, Markov không trộn, và ngưỡng chọn trên lưới phân
  vị điểm train. Ở HDFS (train chỉ phủ 9 phút đầu) ngưỡng tốt nằm ngoài lưới, nên Markov chỉ đạt 0,073 và DeepLog 0,753 khi
  không hỏi. Bản hiện tại chọn eps trên tune và tính ngưỡng tốt nhất chính xác trên tune; kết quả với lưới cũ vẫn ghi trong cột
  `grid = train`. Ở cấu hình chính (trễ 24 giờ, khoá "mẫu"), số liệu BGL thay đổi không quá 0,002 và kết luận không đổi.
- Sửa ranh giới thời gian (08/12, phát hiện qua review): ở HDFS, phần lịch sử để chọn ngưỡng gồm mọi phiên bắt đầu trước giờ 14,4,
  kéo dài tới giờ 24,81, và lúc chọn ngưỡng mô phỏng hỏi–đáp đã xử lý cả 56.568 phiên eval kết thúc trước mốc đó, tức nhãn eval
  thành câu trả lời trong lúc chọn. Nay lịch sử chỉ gồm phiên kết thúc trước mốc 14,37 giờ, eval là phiên bắt đầu từ mốc, và mô
  phỏng lúc chọn chỉ chạy trên lịch sử. Kiểm thử bất biến (đảo mọi nhãn ngoài lịch sử thì ngưỡng và cảnh báo trên lịch sử không
  đổi) đạt với bản sửa và bắt được bản cũ. Ảnh hưởng đo được: ngưỡng của Markov không đổi, F1 HDFS ở cấu hình chính vẫn 0,928;
  BGL không dính (chuỗi sắp theo lúc kết thúc), luật hiếm và Markov giống hệt, DeepLog lệch ≤ 0,005 do MPS không tất định.

**Gộp cảnh báo trong lúc chờ trả lời (bước 17, bổ sung 01/12)** — cột `hold` trong cùng file kết quả. Chẩn đoán chỉ trên tune và
nửa đầu eval: ở BGL toàn hệ thống, 1.203/1.224 báo nhầm của luật hiếm có hỏi (trễ 24 giờ) là chuỗi chỉ mang lý do *đang chờ* trả lời.
Một mẫu mới đến thành loạt, mỗi cửa sổ 100 dòng trong lúc chờ lại báo thêm một lần cho cùng nguyên nhân. Đây là lỗi của cơ chế cảnh
báo, không của mô hình, nên cách sửa áp cho mọi phương pháp: chuỗi mà mọi lý do chưa "lành" đều đang chờ thì không báo lại mà gộp
vào cảnh báo đã gửi; câu trả lời "xấu" thì báo chuỗi đó (muộn), "lành" thì bỏ. Lý do mới hoặc đã biết "xấu" vẫn báo ngay, nên mỗi
nguyên nhân vẫn được báo ở lần đầu. Không thêm câu hỏi, không dùng thêm nhãn. Tiêu chí (iii) chốt trước khi chạy: nửa sau eval
(chưa dùng để chẩn đoán) là phần kiểm tra cuối.

| F1, trễ 24 giờ, khoá chính | BGL midplane | BGL toàn hệ thống | HDFS |
|---|---|---|---|
| Luật hiếm + hỏi | 0,824 | 0,466 | 0,927 |
| Luật hiếm + hỏi + gộp | **0,994** | **0,960** | 0,928 |
| Markov bậc 2 + hỏi + gộp | **0,996** | 0,867 | 0,928 |
| DeepLog 5 seed + hỏi + gộp | **0,996** | 0,880 | 0,928 |
| DeepLog 1 model + hỏi + gộp (TB ± độ lệch) | 0,996 ± 0,000 | 0,906 ± 0,032 | 0,928 ± 0,000 |
| Luật hiếm, nửa kiểm tra cuối: không gộp → gộp | 0,734 → 0,994 | 0,367 → 0,958 | 0,875 → 0,890 |

- Tiêu chí (iii) đạt: gộp − không gộp trên nửa kiểm tra cuối, BGL toàn hệ thống: luật hiếm +0,58 [0,06; 0,79], Markov +0,48
  [0,03; 0,65], DeepLog +0,54 [0,10; 0,70]; midplane +0,25 [0,03; 0,56] cả ba phương pháp; HDFS +0,015 [0,006; 0,024].
- Khi gộp, F1 không còn phụ thuộc độ trễ trả lời (BGL toàn hệ thống 0,960 ở cả 1 giờ, 24 giờ, 7 ngày; midplane 0,994). Độ trễ
  chuyển thành báo muộn: trễ 24 giờ thì 2% (midplane) và 5% (toàn hệ thống) chuỗi bất thường được báo muộn, trung vị 23 giờ;
  trễ 7 ngày thì 18–22%, trung vị 66–103 giờ.
- Tiêu chí (ii) vẫn không đạt: BGL toàn hệ thống DeepLog − luật hiếm −0,084 [−0,106; −0,066]; midplane +0,002 [0,001; 0,003]
  nhưng hỏi 169 lần so với 149.
- Giới hạn: số BGL gần 1 là cận trên, vì nhãn BGL gần như quyết định theo mẫu, nên một câu trả lời cho một mẫu gần như là nhãn của
  mọi lần mẫu đó xuất hiện. Lỗi còn lại chủ yếu là bỏ sót mẫu có sẵn lúc train (`machine check`). Ở HDFS, gộp đổi 231 báo nhầm
  lấy 187 bỏ sót (khoá "bộ mẫu" dùng chung cho phiên lành và xấu); hỏi theo chuỗi (khoá "số đếm") kèm gộp đạt 0,999 với 206 câu
  hỏi trong eval, 12% bất thường báo muộn ở trễ 1 giờ.

**Tuần 8, HDFS theo thời gian (bước 18–22).** Sau bước 15, chạy từ thư mục gốc. Kết quả lưu riêng ở
`outputs/results/week8/`. Các lệnh này dùng lại checkpoint và dữ liệu đã parse.

```bash
source venv/bin/activate
python -m src.stream_grouping
python -m src.sequence_injection
python -m src.stream_adaptive
python -m src.walk_forward
for score in mixed single rare; do python -m src.stream_benchmark --score "$score"; done
python -m src.stream_demo --score single --feedback ask-only --start-hour 0 --speed 0 --max-alerts 20
```

**Phản hồi mô phỏng.** Trên 453.161 phiên eval, nhãn đúng về sau 1 giờ kể từ lúc muộn hơn giữa kết thúc phiên và lúc hỏi.
Số lượt hỏi tính trên toàn luồng 569.276 block. Với `ask-only`, khi một mẫu đang chờ, chỉ hỏi thêm khi quy mô nhóm
tăng gấp đôi. Các cảnh báo vẫn được gửi ngay sau bước chờ xác nhận của tuần 7. Với `hold`, các cảnh báo trùng
không cần hỏi được giữ tối đa 2 giờ, trừ khi có bằng chứng độc lập hoặc mẫu đã biết xấu.

| Cấu hình trong grouping.csv | F1 | Recall | Báo giả/giờ | Lượt hỏi | Bất thường báo chậm thêm so với cùng model tuần 7 |
|---|---:|---:|---:|---:|---:|
| 5 model, tuần 7 (exact) | 0,9527 | 98,32% | 36,7 | 4.512 | 0 |
| 5 model, gộp và chỉ hỏi lần đầu trong nhóm (group) | 0,9333 | 98,32% | 56,1 | 193 | 1.149 |
| 5 model, gộp và hỏi thêm (probe) | 0,9527 | 98,32% | 36,7 | 528 | 1.087 |
| 5 model, chỉ gộp câu hỏi (ask_only) | 0,9527 | 98,32% | 36,7 | 472 | 0 |
| 1 model seed 42, chỉ gộp câu hỏi | 0,9527 | 98,28% | 36,5 | 457 | 0 |
| Luật hiếm, chỉ gộp câu hỏi (đối chứng không học sâu) | 0,9531 | 98,39% | 36,7 | 495 | 0 |

Giảm 89,5% lượt hỏi với 5 model, chưa đạt mục tiêu 25 báo giả/giờ. Luật hiếm đạt F1 ngang DeepLog (bỏ sót 176 so với 184).

Khi 10% câu trả lời bị sai, `grouping_flips.csv` lặp mô phỏng 20 lượt. Với 5 model, trung vị vẫn là 184 bỏ sót và 884 báo
giả. Lượt xấu nhất lên 311 bỏ sót hoặc 1.353 báo giả, trong khi hỏi từng block xấu nhất là 192 và 885. Một câu trả lời sai khi
gộp ảnh hưởng cả nhóm, nên gộp câu hỏi đổi ít lượt hỏi lấy rủi ro cao hơn khi người vận hành trả lời nhầm.

Các biến thể hỏi thêm được thử sau khi xem kết quả gộp lần đầu. Đoạn sau giờ 26 đã được xem từ tuần trước. Cần dữ liệu mới để xác nhận khả năng khái quát.

**Lỗi nhân tạo.** `injection.csv` so DeepLog, Markov dùng hai sự kiện trước, PCA và luật hiếm. Mỗi chuỗi Normal
phân biệt có tối đa một biến thể mỗi loại, tính trọng số theo số phiên. Loại chuỗi trùng Normal đã quan sát.
`new_detection` chỉ tính khi phiên gốc không báo và phiên biến đổi báo. Cả bốn ngưỡng đạt trần 25 báo giả/giờ
trên tune, cả bốn vượt trần trên eval. `rank_new` chỉ dùng mô tả thứ hạng offline, tính tỷ lệ biến thể mới
vượt vào nhóm có tối đa 602 phiên Normal đồng điểm hoặc cao hơn.

| Biến đổi | Phiên | Phát hiện mới ở ngưỡng: DeepLog | Markov | PCA | Luật hiếm | `rank_new`: DeepLog | Markov |
|---|---:|---:|---:|---:|---:|---:|---:|
| Đảo liền kề | 364.414 | 0,942% | 1,960% | 0% | 0% | 0,049% | 0,007% |
| Đảo cách xa | 428 | 0% | 0% | 0% | 0% | 0% | 0% |
| Xoá sự kiện | 442.212 | 0,586% | 0,038% | 64,500% | 0% | 0,052% | 0,006% |
| Lặp sự kiện | 442.212 | 0,122% | 0,018% | 64,737% | 0% | 0% | 0,006% |
| Chèn sự kiện hiếm | 442.212 | 95,004% | 98,158% | 70,802% | 99,621% | 36,005% | 38,656% |
| Báo giả/giờ trên eval | | 916,6 | 164,3 | 5.355,8 | 69,9 | | |

Ở ngưỡng cảnh báo, Markov phát hiện đảo liền kề nhiều hơn DeepLog với ít báo giả hơn. DeepLog nhỉnh hơn Markov khi xoá và lặp
sự kiện, nhưng đi kèm số báo giả cao hơn 5,6 lần. PCA báo giả quá nhiều nên tỷ lệ phát hiện không dùng được. 428 phiên đảo xa
giữ nguyên tập bộ ba được chấm. Biến đổi nhân tạo kiểm tra độ nhạy với thứ tự, chưa chứng minh được lợi thế vận hành trên lỗi HDFS thật.

**Tốc độ.** Ba lần chạy CPU riêng biệt trên 11.027.141 sự kiện đã parse, không phản hồi. `bench_mixed.json`
ghi 613 nghìn sự kiện/giây, `bench_single.json` 1,41 triệu và `bench_rare.json` 7,00 triệu. Lần lượt bỏ sót
1, 2 và 0 phiên trên eval. Bộ nhớ cực đại cả tiến trình lần lượt 2,30, 2,34 và 1,84 GB. Tốc độ phụ thuộc máy và cache.

**Ngưỡng thích nghi (bước 21).** Thử nghiệm dùng cùng chế độ chỉ gộp câu hỏi. Sau mốc khóa 14,37 giờ,
mỗi giờ xét các phản hồi đã đến trong 6 giờ trước đó. Mỗi mẫu chỉ đóng góp một điểm đại diện. Cần ít nhất
3 mẫu thuần bình thường và 3 mẫu có nhãn bất thường. Ngưỡng tăng tối đa đến trung vị của nhóm bình thường
và phải thấp hơn mọi điểm đã xác nhận bất thường trong cửa sổ. Khi thiếu bằng chứng thì trở về ngưỡng gốc.
Chỉ lọc quyết định DeepLog sau thời gian chờ xác nhận. Không cập nhật trọng số và không thay đổi hai luật.

Với phản hồi đúng trễ 1 giờ, 5 model giảm từ 884 xuống 879 báo giả nhưng tăng từ 184 lên 194 bỏ sót.
Một model giảm từ 880 xuống 879 báo giả và tăng từ 188 lên 189 bỏ sót. Giữ ngưỡng cố định làm mặc định.
Thêm `--adaptive` vào lệnh demo có `--feedback ask-only` để thử. Xem `adaptive.csv` để so sánh theo khoảng
thời gian, độ trễ và nhãn sai, `adaptive_thresholds.csv` để xem các lần cập nhật. Chỉ những block được hỏi
mới có phản hồi nên không thể suy ra tỷ lệ bỏ sót toàn luồng từ các câu trả lời. Đoạn sau giờ 26 đã được
xem nhiều lần, chưa đủ để kết luận về khả năng khái quát trên dữ liệu mới.

**Đánh giá cuốn chiếu và đóng góp từng thành phần (bước 22).** Chạy `python -m src.walk_forward` để huấn luyện
và đánh giá, hoặc thêm `--stage evaluate` để dùng lại 5 checkpoint trong `outputs/models/week8/walk_forward/`.
Mỗi lượt bắt đầu bằng một LSTM mới (seed 42). Từ các phiên Normal đã kết thúc trước 4 giờ chọn ngưỡng,
lấy mẫu 5.582 phiên với cùng ngân sách mỗi lượt. Trong đó 558 phiên kết thúc muộn nhất dùng để dừng sớm.
Giả định có nhãn lịch sử khi phiên kết thúc. Tập chọn ngưỡng chỉ gồm các phiên nằm trọn trong 4 giờ đó.

Mỗi block kiểm tra được tính một lần theo giờ bắt đầu, theo dõi đến hết log. Mỗi lượt đặt lại bộ nhớ phản hồi.
PCA và Isolation Forest chấm khi phiên kết thúc. DeepLog và Markov bắt đầu chấm từ sự kiện thứ 11.
Markov chọn bậc trong `markov_orders` (nhìn 1, 2 hoặc 4 sự kiện trước). Số báo giả/giờ tính theo độ dài cửa sổ bắt đầu phiên.

**Cách chọn ngưỡng.** DeepLog, Markov và luật hiếm chọn tham số theo F1 của bộ chấm kèm hai luật trên tập chọn ngưỡng. Tập này
nhỏ nên nhiều cấu hình hoà điểm. Mọi cấu hình hoà đều được chấm trên tập kiểm tra và báo trung vị, kèm khoảng thấp nhất–cao nhất,
thay vì lấy cấu hình đứng đầu lưới. PCA và Isolation Forest chọn theo F1 riêng, cùng cách xử lý hoà. Các cấu hình được giữ
nguyên khi thêm hai luật, chờ xác nhận, phản hồi trễ 1 giờ rồi gộp câu hỏi.

| Cấu hình | F1 trung bình ± độ lệch chuẩn | Khoảng F1 trung bình khi hoà | F1 gộp 391.394 phiên |
|---|---:|---:|---:|
| DeepLog xếp hạng, g = 9, không kèm luật | 0,4055 ± 0,0773 | | 0,4246 |
| DeepLog trộn tần suất, không kèm luật | 0,6783 ± 0,1017 | 0,5099–0,7451 | 0,6273 |
| Hai luật | 0,7369 ± 0,1599 | | 0,6834 |
| DeepLog + hai luật | 0,8954 ± 0,1141 | 0,8422–0,9442 | 0,8516 |
| DeepLog + hai luật + chờ + phản hồi + gộp câu hỏi | 0,9059 ± 0,0961 | 0,8520–0,9551 | 0,8721 |
| Giữ nguyên bộ phát hiện của lượt đầu, cùng cơ chế phản hồi | 0,9324 ± 0,0399 | 0,9193–0,9529 | 0,9227 |
| Markov + hai luật + chờ + phản hồi + gộp câu hỏi | 0,8704 ± 0,1465 | 0,8526–0,9549 | 0,8415 |
| Luật hiếm + hạn nhân bản + chờ + phản hồi + gộp câu hỏi | 0,8990 ± 0,1346 | 0,8572–0,9555 | 0,8931 |
| PCA | 0,9127 ± 0,0655 | 0,7879–0,9331 | 0,8934 |
| Isolation Forest | 0,1718 ± 0,1096 | 0,1647–0,1891 | 0,1083 |

F1 trung bình cho mỗi lượt trọng số bằng nhau. F1 gộp tính từ tổng trung vị TP, FP và FN của các lượt. Khoảng F1 của DeepLog,
Markov và luật hiếm gần trùng nhau, nên phép thử này chưa phân biệt được ba phương pháp. Nguyên nhân là ở lượt 2 và 4 chỉ có 2/253
và 9/121 bất thường trong tập chọn ngưỡng đủ dài để mô hình chuỗi chấm điểm, vì phiên ngắn dễ nằm trọn trong 4 giờ hơn. Ở lượt 2,
cả 119 cấu hình DeepLog hoà nhau và cho F1 kiểm tra từ 0,6053 đến 0,9517, nên trung vị của lượt này phụ thuộc lưới tham số. Ở
lượt 4 có 50/119 cấu hình hoà, F1 từ 0,7446 đến 0,9041.

Giữ nguyên bộ phát hiện của lượt đầu cho ít báo giả hơn (497 so với 1.348) và ít bỏ sót hơn (886,5 so với 1.030,5) so với học và
chọn lại mỗi lượt. Học lại chỉ tốt hơn ở lượt 3, lượt có nhiều bất thường đủ dài nhất để chọn ngưỡng (899). So với hai luật kèm
DeepLog, bước chờ làm mất thêm 28 bất thường, phản hồi loại 486 báo giả, gộp câu hỏi giảm số lượt hỏi từ 4.424,5 xuống 353,5 và
giữ nguyên F1 của DeepLog ở mọi cấu hình.

Kết quả phụ thuộc mốc chia, một seed và dữ liệu HDFS đã xem. Phép thử chưa chứng minh lợi thế trên log mới.
Không so trực tiếp với F1 của bước 18 vì tập kiểm tra và cách đặt lại phản hồi khác nhau.

Kết quả ở `outputs/results/week8/walk_forward/`. File `folds.csv` ghi ranh giới và số phiên, `metrics.csv` ghi
từng cấu hình hoà theo lượt (cột `configs` là số cấu hình cho cùng quyết định), `by_fold.csv` lấy trung vị và khoảng F1 mỗi lượt,
`summary.csv` tổng hợp, còn `ablation.csv` lấy trung vị sau trừ trung vị trước trong cùng một lượt.
Mỗi thư mục `fold*` có `choices.json` ghi mọi cấu hình hoà và số cấu hình đã thử.

**Kiểm chứng cơ chế hỏi theo mẫu (bước 23, tuần 9)** — `outputs/results/bgl/robust_rolling.csv`, `robust_answers.csv`, `robust.json`.
Cơ chế lấy nguyên từ bước 17: khoá "mẫu", trễ 24 giờ, gộp cảnh báo trong lúc chờ. Giao thức và tiêu chí nằm trong docstring của
`src/feedback_robustness.py`. Luật hiếm đã được thử thăm dò trước khi viết giao thức, nên tiêu chí là phép kiểm cho Markov và DeepLog.

*Đổi mốc thời gian.* Tám mốc từ 20% đến 90% log. Mỗi lượt train trên phần trước, chọn ngưỡng trên 10% kế tiếp, chấm trên 10% sau
mốc, train lại DeepLog 5 seed. F1 trung bình 8 lượt, trong ngoặc là lượt thấp nhất:

| Cách gom | Phương pháp | Không hỏi | Hỏi | Hỏi + gộp | Số lượt tăng | Báo giả, tổng 8 lượt | Bỏ sót, tổng 8 lượt |
|---|---|---:|---:|---:|---:|---:|---:|
| Toàn hệ thống | Luật hiếm | 0,324 | 0,639 | 0,898 (0,731) | 8/8 | 11.791 → 92 | 20 → 114 |
| Toàn hệ thống | Markov bậc 2 | 0,467 | 0,585 | 0,881 (0,731) | 7/8 | 8.632 → 122 | 87 → 114 |
| Toàn hệ thống | DeepLog 5 seed | 0,253 | 0,484 | 0,880 (0,731) | 8/8 | 5.314 → 128 | 1.034 → 115 |
| Midplane | Luật hiếm | 0,587 | 0,822 | 0,972 (0,900) | 8/8 | 17.053 → 154 | 23 → 210 |
| Midplane | Markov bậc 2 | 0,647 | 0,813 | 0,972 (0,900) | 8/8 | 14.003 → 151 | 60 → 199 |
| Midplane | DeepLog 5 seed | 0,610 | 0,803 | 0,973 (0,892) | 8/8 | 14.686 → 184 | 492 → 36 |

- Tiêu chí A đạt (ít nhất 7/8 lượt ở cả hai cách gom). Lượt duy nhất không tăng là Markov ở mốc 50% toàn hệ thống: 0,960 và 0,958.
- Hai lượt thấp nhất của toàn hệ thống là mốc 20% và 30%, mỗi lượt chỉ có 41–42 chuỗi bất thường.
- Với luật hiếm và Markov, cơ chế đổi nhiều báo giả lấy một ít bỏ sót, do mẫu đã được trả lời "lành" về sau xuất hiện trong chuỗi bất thường.
- Ở midplane, DeepLog bỏ sót ít hơn hai phương pháp kia (36 so với 199 và 210). Phần lớn chênh lệch đến từ một lượt (mốc 40%: 0 so với
  137), nên đây là quan sát, chưa phải kết luận.

*Câu trả lời sai.* Cấu hình chính của bước 17, 100 lần mô phỏng mỗi dòng, 5% câu trả lời sai. "Xác nhận": hai người trả lời, khác nhau
thì hỏi người thứ ba. Mỗi ô là trung vị F1, trong ngoặc là phân vị 5:

| Cách gom | Phương pháp | Trả lời đúng | Hỏi một lần | Xác nhận, sai độc lập | Xác nhận, một nửa số sai lặp lại | Lượt hỏi |
|---|---|---:|---:|---:|---:|---:|
| Toàn hệ thống | Luật hiếm | 0,960 | 0,842 (0,413) | 0,959 (0,879) | 0,870 (0,474) | 295 → 618 |
| Toàn hệ thống | Markov bậc 2 | 0,867 | 0,791 (0,563) | 0,867 (0,831) | 0,827 (0,387) | 161 → 337 |
| Toàn hệ thống | DeepLog 5 seed | 0,883 | 0,806 (0,478) | 0,883 (0,787) | 0,827 (0,499) | 250 → 524 |
| Midplane | Luật hiếm | 0,994 | 0,947 (0,678) | 0,994 (0,970) | 0,980 (0,731) | 251 → 526 |
| Midplane | Markov bậc 2 | 0,996 | 0,898 (0,696) | 0,996 (0,846) | 0,947 (0,696) | 333 → 698 |
| Midplane | DeepLog 5 seed | 0,996 | 0,921 (0,684) | 0,996 (0,870) | 0,942 (0,696) | 332 → 696 |

- Tiêu chí B đạt: hỏi xác nhận đưa trung vị F1 về mức trả lời đúng, đổi lại khoảng gấp đôi số lượt hỏi.
- Hiệu quả này cần người trả lời độc lập với nhau. "Một nửa số sai lặp lại" là trường hợp người sau có xác suất 50% chép câu trả lời
  của người đầu; khi đó xác nhận chỉ khắc phục được một phần. Kết quả ở 2% và 10% có trong `robust_answers.csv`.
- Câu hỏi phải kèm dòng log mang mẫu. Nếu chỉ trả lời theo nhãn của cả chuỗi 100 dòng, F1 toàn hệ thống của luật hiếm, Markov, DeepLog là
  0,610 / 0,804 / 0,627, còn midplane là 0,966 / 0,857 / 0,850.
- Nhãn BGL gần như quyết định theo mẫu log, nên các số trên là cận trên cho hệ thống thật. BGL đã được dùng từ tuần 6, nên đây là kiểm
  chứng theo thời gian trong cùng một bộ log, chưa phải trên bộ log mới.

**Cơ chế hỏi tự điều chỉnh và kiểm tra cuối trên ba log mới (bước 24, tuần 9)** — `outputs/results/hpc4/{compare.csv,compare.json,semantics.json}`.
Bước 23 cho thấy hai điểm yếu: câu trả lời sai không bao giờ được xem lại, và mỗi bộ log phải chọn tay khoá hỏi. `src/adaptive_questions.py`
dùng một quy tắc cho mọi log: bắt đầu bằng câu hỏi thô nhất (theo mẫu) cho hai người; hỏi lại khi mẫu xuất hiện gấp 10 lần; khi câu trả lời
mâu thuẫn thì hỏi lại đúng trường hợp cũ. Nếu câu trả lời cũ tự đổi thì đó là nhầm, nếu cả hai phía đứng vững thì tách câu hỏi xuống mức mịn hơn.

Cơ chế và tham số chọn trên BGL và HDFS. Giả thuyết được viết và khoá trước khi xem nhãn của ba log Liberty, Spirit, Thunderbird
(USENIX CFDR, Oliner và Stearley 2007). Mỗi log dùng một đoạn 10 triệu dòng liền nhau, chọn theo quy tắc cố định; chấm một lần.

F1 khi không hỏi → hỏi tự điều chỉnh, trễ trả lời 24 giờ; cột cuối là số lượt hỏi mỗi ngày của luật hiếm:

| Log | Luật hiếm | Markov bậc 2 | DeepLog 5 seed | Lượt hỏi/ngày |
|---|---:|---:|---:|---:|
| Liberty, toàn hệ thống | 0,986 → 1,000 | 0,891 → 0,898 | 0,821 → 0,828 | 9 |
| Liberty, theo máy | 0,990 → 0,999 | 0,996 → 0,717 | 0,995 → 0,696 | 8 |
| Spirit, toàn hệ thống | 0,577 → 0,964 | 0,641 → 0,968 | 0,581 → 0,957 | 18 |
| Spirit, theo máy | 0,480 → 0,968 | 0,236 → 0,887 | 0,536 → 0,928 | 19 |
| Thunderbird, toàn hệ thống | 0,894 → 0,991 | 0,914 → 0,990 | 0,813 → 0,986 | 47 |
| Thunderbird, theo máy | 0,244 → 0,828 | 0,443 → 0,767 | 0,424 → 0,821 | 91 |

Luật hiếm khi 5% câu trả lời sai và một nửa số lần hỏi lại cùng trường hợp lặp lại kết quả cũ: trung vị F1, trong ngoặc là phân vị 5 của 50 lần mô phỏng:

| Log | Hỏi một lần | Hỏi xác nhận | Tự điều chỉnh |
|---|---:|---:|---:|
| Liberty, toàn hệ thống | 0,998 (0,973) | 0,998 (0,542) | 0,999 (0,996) |
| Liberty, theo máy | 0,998 (0,134) | 0,999 (0,997) | 0,999 (0,999) |
| Spirit, toàn hệ thống | 0,941 (0,580) | 0,947 (0,667) | 0,949 (0,908) |
| Spirit, theo máy | 0,925 (0,650) | 0,942 (0,648) | 0,949 (0,827) |
| Thunderbird, toàn hệ thống | 0,981 (0,488) | 0,984 (0,949) | 0,984 (0,960) |
| Thunderbird, theo máy | 0,585 (0,323) | 0,671 (0,397) | 0,699 (0,424) |

| Giả thuyết (cần ít nhất 5/6 ô) | Luật hiếm | Markov | DeepLog |
|---|---|---|---|
| H1: F1 cao hơn không hỏi, KTC 95% không chứa 0 | 6/6 đạt | 4/6 không đạt | 5/6 đạt |
| H2: bền hơn hỏi xác nhận khi trả lời sai | 6/6 đạt | 5/6 đạt | 6/6 đạt |
| H3: không kém hỏi một lần quá 0,01 khi trả lời đúng | 6/6 đạt | 6/6 đạt | 6/6 đạt |

- HDFS (dữ liệu phát triển): cùng quy tắc, không chọn khoá riêng, F1 từ 0,928 lên 0,985, đổi lại 211 lượt hỏi trong một ngày eval.
- Khi câu trả lời luôn đúng, trên ba log mới cơ chế này ngang hỏi một lần; lợi ích là bền hơn khi có câu trả lời sai. Số lượt hỏi gấp khoảng 2,2–3,3 lần với luật hiếm.
- Thunderbird theo máy là ô khó nhất: F1 0,828, 91 lượt hỏi mỗi ngày, 48% bất thường bắt được báo muộn.
- Liberty theo máy, DeepLog và Markov giảm từ khoảng 0,995 xuống 0,70 khi có hỏi (cả ba cách hỏi). Kiểm tra với Markov: 13.735/13.846 chuỗi bỏ
  sót do mô hình đánh dấu dòng lành đứng cạnh dòng lỗi, người vận hành trả lời "lành" và cả chuỗi không báo nữa. Luật hiếm hỏi đúng dòng
  mang mẫu mới nên không gặp. Thăm dò sau khi xem kết quả: buộc hỏi thêm mọi mẫu hiếm thì Markov đạt 0,999 ở ô này.
- DeepLog so với luật hiếm: khi có hỏi, luật hiếm bằng hoặc cao hơn ở cả 6 ô. Khi không có người vận hành và gom theo máy, DeepLog cao hơn ở cả ba
  log (+0,005 [0,002; 0,102], +0,055 [0,020; 0,094], +0,170 [0,088; 0,227]); đây là quan sát, không được xác nhận khi chấm lại ở bước 25 (G5).
- Mô hình ngôn ngữ đoán trước câu trả lời cho mẫu mới (bước 24c): AUC của all-mpnet-base-v2 so với TF-IDF ký tự là 0,806 / 0,783 (Liberty), 0,904 /
  0,846 (Spirit), 0,973 / 0,931 (Thunderbird). Giả thuyết H4 chưa đạt: hiệu +0,039 [−0,009; 0,099], vì mỗi log chỉ có 3–7 mẫu xấu để chấm.

**Ghép luật hiếm với DeepLog, chấm trên 8 đoạn log mới (bước 25, tuần 9)** — `outputs/results/hpc4/{hybrid.csv,hybrid.json}`. Lỗi ở Liberty theo
máy (bước 24) đến từ việc hỏi về dòng lành đứng cạnh dòng lỗi. `src/hybrid_questions.py` luôn hỏi mọi mẫu hiếm; mô hình chuỗi chỉ thêm lý do ở
mẫu đã quen, và chỉ được bật khi giảm lỗi có ý nghĩa trên tune (kiểm định dấu 5%). Giả thuyết khoá trước khi chấm 8 đoạn 10 triệu dòng chưa dùng.
Trước khi có kết quả, quy tắc chọn đoạn được thêm điều kiện dài ít nhất 5 ngày, vì các đoạn Liberty kế tiếp chỉ dài 1–3 ngày, không đủ cho câu trả
lời trễ 24 giờ. Số sau tên log là thứ tự đoạn 10 triệu dòng.

| Đoạn | Luật hiếm, không hỏi | Luật hiếm, có hỏi | DeepLog, có hỏi | DeepLog + luật hiếm, có hỏi | Lượt hỏi/ngày (luật hiếm) |
|---|---:|---:|---:|---:|---:|
| Liberty 18, toàn hệ thống | 0,973 | 0,999 | 0,999 | 0,999 | 215 |
| Liberty 18, theo máy | 0,970 | 0,998 | 0,930 | 0,998 | 174 |
| Liberty 9, toàn hệ thống | 1,000 | 1,000 | 0,998 | 1,000 | 238 |
| Liberty 9, theo máy | 0,945 | 1,000 | 0,999 | 1,000 | 87 |
| Spirit 12, toàn hệ thống | 0,049 | 0,873 | 0,873 | 0,873 | 77 |
| Spirit 12, theo máy | 0,095 | 0,935 | 0,934 | 0,935 | 33 |
| Spirit 13, toàn hệ thống | 0,657 | 0,963 | 0,938 | 0,963 | 23 |
| Spirit 13, theo máy | 0,493 | 0,967 | 0,868 | 0,967 | 22 |
| Spirit 14, toàn hệ thống | 0,423 | 0,803 | 0,710 | 0,803 | 34 |
| Spirit 14, theo máy | 0,418 | 0,811 | 0,541 | 0,811 | 36 |
| Thunderbird 1, toàn hệ thống | 0,929 | 1,000 | 0,984 | 1,000 | 33 |
| Thunderbird 1, theo máy | 0,646 | 0,998 | 0,950 | 0,998 | 35 |
| Thunderbird 2, toàn hệ thống | 0,844 | 0,999 | 0,999 | 0,999 | 331 |
| Thunderbird 2, theo máy | 0,470 | 0,995 | 0,993 | 0,995 | 393 |
| Thunderbird 3, toàn hệ thống | 0,884 | 0,998 | 0,991 | 0,998 | 198 |
| Thunderbird 3, theo máy | 0,966 | 0,980 | 0,978 | 0,980 | 194 |
| **Trung bình** | **0,673** | **0,957** | 0,918 | 0,957 | |

| Giả thuyết | Hiệu F1 trung bình [KTC 95% theo đoạn] | Kết quả |
|---|---|---|
| G1: luật hiếm, có hỏi hơn không hỏi | +0,285 [0,128; 0,469], tăng 16/16 ô | Đạt |
| G2: ghép không kém luật hiếm, và hơn DeepLog đứng riêng | +0,039 [0,009; 0,085] so với DeepLog | Đạt |
| G3: DeepLog thêm được gì cho luật hiếm | 0 ở cả 16 ô | Không đạt |
| G4: phần thêm thuộc về học sâu (so với Markov) | 0 ở cả 16 ô | Không đạt |
| G5: không có người vận hành, theo máy, DeepLog hơn luật hiếm | +0,020 [−0,041; 0,088], tăng 7/8 ô | Không đạt |

- Ở cả 16 ô, phần chọn trên tune đều tắt DeepLog và Markov, nên bộ ghép trùng với luật hiếm. G2 đạt là nhờ luật hiếm. Trên dữ liệu phát triển, mô
  hình chỉ được bật ở BGL theo midplane (bỏ sót 62 → 22 với DeepLog, 62 → 20 với Markov).
- Số lượt hỏi là chi phí chính: từ 22 đến 393 mỗi ngày, trung vị 82, vì mỗi mẫu mới hỏi hai người và mỗi đoạn chỉ học trên vài ngày đầu.
- Spirit 14 là đoạn thấp nhất (0,80–0,81): chỉ có 131–159 chuỗi bất thường, nên 61–78 báo giả ở lần đầu gặp mẫu mới kéo F1 xuống; không bỏ sót chuỗi nào.

**Bảng kết quả sinh tự động** — `python -m src.report_tables` đọc kết quả của mọi seed, ensemble, hai cách chia, hai cách
tune và ba cấu hình độ phủ, rồi ghi `outputs/report_tables/` (`tables.md`, `f1_same_training.csv`,
`operating_all_selected.csv`, ...). Biến thể và ngưỡng chỉ được chọn trên tập tune; script dừng nếu thiếu seed, cách tune
hoặc chỉ số. `python -m src.audit_results` kiểm tra nguồn gốc (mục `meta`) của các file kết quả và chuyển file không xác
minh được vào thư mục archive (không xoá). `python -m unittest discover -s tests` chạy 82 kiểm thử cho các bước chọn ngưỡng,
ngân sách cảnh báo giả, chia nhóm sự kiện lạ, thiết kế độ phủ thời gian, bộ phát hiện theo luồng, mô phỏng hỏi người
vận hành (bước 17 và 23), ranh giới thời gian giữa tune và eval, và số giờ dùng để tính cảnh báo giả mỗi giờ.

## 6. Kế hoạch

| Tuần | Công việc |
|---|---|
| 1 | Tìm hiểu DeepLog, HDFS_v1; khảo sát HDFS_2k bằng Drain3 |
| 2 | Tải HDFS_v1, parse bằng Drain3, dựng chuỗi theo block, chia dữ liệu theo thời gian, phương pháp cổ điển |
| 3 | Cài đặt và train DeepLog, chọn g và ngưỡng của mọi phương pháp trên tập tune, phân tích lỗi (đã xong) |
| 4 | Độ ổn định theo seed; xử lý các điểm mù của DeepLog tìm được ở phân tích lỗi; đánh giá theo số cảnh báo giả mỗi giờ, độ trễ phát hiện, drift; đối chứng chia random (đã xong) |
| 5 | Phát hiện theo luồng: quy tắc không dùng sự kiện tương lai, demo, chọn ngưỡng có tính độ trễ, cách chấm độ bất ngờ trộn tần suất, phản hồi người vận hành, đối chứng không học sâu (đã xong) |
| 6 | Bộ log thứ hai (BGL): DeepLog so với phép đếm và Markov theo cùng giao thức; hỏi người vận hành khi gặp mẫu log mới, trên BGL và HDFS (đã xong) |
| 7 | Sửa ranh giới thời gian giữa tune và eval ở mọi bước (phát hiện qua review), kiểm thử bất biến, tính lại cảnh báo giả mỗi giờ, chạy lại bước 7–17 (đã xong) |
| 8 | Gộp câu hỏi và cảnh báo HDFS, thử năm loại lỗi nhân tạo, đo tốc độ một và năm model cùng luật hiếm, thử hiệu chỉnh ngưỡng định kỳ, đánh giá cuốn chiếu và tách đóng góp các thành phần (đã xong) |
| 9 | Kiểm chứng cơ chế hỏi theo mẫu log mới trên BGL: 8 mốc chia thời gian, câu trả lời sai và hỏi xác nhận; cơ chế hỏi tự điều chỉnh, kiểm tra cuối trên Liberty, Spirit, Thunderbird (đã xong) |
| Chấm cuối | Đã kiểm tra phản hồi đến trễ, giới hạn lượt hỏi và chấm ba đoạn mới. Phương án ghép mô hình khi huấn luyện trên hai giờ đầu chưa thực hiện và nằm ngoài phạm vi chấm cuối. |
