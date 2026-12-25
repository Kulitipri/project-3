# Chạy lại vòng chấm cuối (bước 26)

Chạy từ thư mục gốc, sau khi cài môi trường và tải dữ liệu theo [README](../../README.md). Cần `data/interim/bgl/` (bước 16a), `data/interim/hpc4/bgl_content.npy` (bước 24a) và ba tệp nén trong `data/raw/HPC4/`.

```bash
python -m src.review_experiment --resume            # BGL, dữ liệu phát triển
python -m src.review_results                        # bảng và hình của BGL
python -m src.review_experiment --final --resume    # Liberty, Spirit, Thunderbird
python -m src.review_results --final
```

Kết quả ghi vào `outputs/results/review/dev` (BGL) và `outputs/results/review/final` (ba khối mới). `--resume` bỏ qua các tệp đã ghi trọn vẹn. Có thể tách việc theo hệ thống và cách gom bằng `--system` và `--kind` để chạy song song, sau khi tệp dữ liệu của từng khối đã được tạo.

Lần chấm chính thức dùng commit `37af1a7` cộng hai bản vá, lưu tại [commit 9ed2e8c](https://github.com/Kulitipri/project-3/tree/9ed2e8c/nghien_cuu/chang6). Hai bản vá nay đã nằm trong `src/`. Các bảng trong thư mục này được tạo lại bằng mã hiện tại từ số liệu gốc và khớp ở mọi hàng.

## Đọc kết quả

Mỗi thư mục có `summary.csv` (trung vị từng chỉ số), `verdict.csv` (cách dùng chung trần), `verdict_reserve.csv` (cách phân bổ) và `comparison.csv` (so hai cách cùng trần 512 theo từng lần chạy). `global` là gom toàn hệ thống, `node` là gom theo máy, hoặc theo nửa tủ máy trên BGL. `clean`, `iid`, `common` lần lượt là luôn trả lời đúng, sai độc lập từng phiếu và sai chung theo mẫu.

| Mã phương pháp | Ý nghĩa |
|---|---|
| `adaptive` | Cơ chế hỏi tự điều chỉnh hiện tại, không giới hạn lượt |
| `select` | Xin xác nhận khi mẫu xuất hiện ở chuỗi thứ năm, mọi lượt dùng chung một trần |
| `reserve` | Như `select`, dành phần lớn trần cho lần hỏi đầu của mẫu mới |
| `once` | Hỏi một lần cho mỗi mẫu, có gộp cảnh báo |
| `history` | Như `once`, dùng thêm nhãn từng dòng của phần lịch sử |
| `random`, `random_reserve` | Hỏi ngẫu nhiên với cùng số lượt như `select`, `reserve` |

Cột `cap` bằng −1 là không áp trần. `strict` là F1 khi coi cảnh báo muộn là bỏ sót, `late` là số bất thường báo muộn. `first` và `confirmations` đếm phiếu hỏi đầu và các phiếu sau. `unknown` là số mẫu chưa từng được hỏi, `fp_unknown` là số báo giả có ít nhất một mẫu như vậy, `blocked` là số mẫu đã tới lần gặp thứ năm nhưng mới có một phiếu. Trung vị của các cột có thể đến từ các lần chạy khác nhau.
