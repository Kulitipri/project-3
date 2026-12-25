# Tái lập vòng phân bổ lượt và chấm cuối

Chạy các lệnh từ gốc kho sau khi cài môi trường theo [README](../../README.md). Cần có lịch sử Git chứa commit 37af1a7. Bước 16a tạo dữ liệu BGL, bước 24a tạo tệp bgl_content.npy. Nếu chỉ kiểm thử mã thì có thể dừng sau lệnh unittest và không cần tải log.

Tôi sử dụng kho ở commit 37af1a7, Python 3.12.14, drain3 0.9.11 và dữ liệu gốc sẵn có trên máy. Hai bản vá áp theo thứ tự vào bản sao tạm. Các lệnh sau chạy tuần tự để hạn chế bộ nhớ. Trong lần đo, tôi chia việc chấm thành các tiến trình độc lập theo hệ thống và cách gom, dùng cùng tham số và hạt giống. Nếu chạy song song, phải tạo xong từng khối trước khi dùng trong nhiều tiến trình.

~~~bash
set -e
cd "$(git rev-parse --show-toplevel)"
source venv/bin/activate
root="$PWD"
OUT="$root/nghien_cuu/chang6"
(cd "$OUT" && tail -n +2 khoa.sha256 | shasum -a 256 -c - && tail -n +2 ma_nguon.sha256 | shasum -a 256 -c -)
run=$(mktemp -d "${TMPDIR:-/tmp}/prj3-phanbo.XXXXXXXX")
git archive 37af1a7 src configs tests | tar -x -C "$run"
cd "$run"
git apply "$OUT/../chang5/01_ngan_sach.patch"
git apply --check "$OUT/02_phan_bo.patch"
git apply "$OUT/02_phan_bo.patch"
mkdir -p data/interim
ln -s "$root/data/raw" data/raw
ln -s "$root/data/interim/bgl" data/interim/bgl
ln -s "$root/data/interim/hpc4" data/interim/hpc4
printf '%s\n' "$run"
python -m unittest discover -s tests
python -m src.review_experiment --resume
python -m src.review_results
python -m src.review_experiment --final --resume
python -m src.review_results --final
~~~

Các đầu vào gồm hai tệp BGL đã chuẩn bị ở bước trước và ba tệp nén HPC4 theo README. Khi cần chạy tiếp, sử dụng lại đúng thư mục tạm đã in, môi trường ảo, cấu hình và dữ liệu. Tùy chọn --resume chỉ bỏ qua tệp kết quả đã ghi trọn vẹn. Thư mục outputs/results/review trong bản sao chứa dev cho BGL và final cho ba khối mới. Tệp JSON đi kèm kết quả lưu thông tin môi trường. Trường Git có thể trống do dùng git archive.

## Đọc kết quả

Mỗi thư mục có bảng summary.csv chứa trung vị từng chỉ số, bảng verdict.csv cho phương pháp dùng chung trần và verdict_reserve.csv cho phương pháp phân bổ. Các bảng gốc được tách theo tên hệ thống, cách gom và loại lỗi. Chữ global chỉ cách gom toàn hệ thống, node là gom theo máy hoặc nửa tủ máy trên BGL. Ba kịch bản clean, iid, common lần lượt là luôn đúng, sai độc lập từng phiếu và sai chung theo mẫu.

Mã adaptive chỉ cơ chế hiện tại không trần. Mã select là cách xác nhận ở chuỗi thứ năm dùng chung ngân sách. Mã reserve là phiên bản mới dành lượt cho mẫu mới. Mã random và random_reserve lần lượt là hai đối chứng ngẫu nhiên khớp chi phí của select và reserve theo từng giai đoạn. Mã once chỉ hỏi một lần có gộp. Mã history tận dụng nhãn dòng lịch sử. Giá trị cap bằng -1 là không áp trần.

Cột first đếm phiếu hỏi đầu, confirmations đếm tất cả phiếu sau. Cột unknown đếm số mẫu chưa từng nhận được lượt hỏi trong suốt luồng. Cột fp_unknown đếm số chuỗi lành báo nhầm trong phần chấm có ít nhất một mẫu như vậy. Cột blocked đếm số mẫu đã đến lần gặp thứ năm nhưng chỉ gửi được một phiếu. Các cột này chỉ được ghi cho select và reserve. Cột late đếm bất thường báo muộn, strict ghi F1 khi coi các lần bắt đúng muộn là bỏ sót. Các trung vị theo từng cột có thể đến từ các lần chạy khác nhau.

## Đối chiếu và tạo hình so sánh

Sau khi có đủ hai thư mục kết quả, vẫn trong bản sao tạm, có thể chạy [bản vá kiểm tra](03_kiem_tra.patch). Bản vá này chỉ đọc số liệu và tạo hình cùng hai bảng so sánh, không can thiệp vào chính sách hoặc chấm lại log. Biến OUT chỉ tới thư mục bàn giao để đối chiếu với BGL gốc của vòng trước.

~~~bash
export OUT
git apply "$OUT/03_kiem_tra.patch"
python -m src.review_validate dev
python -m src.review_validate final
python -m src.review_compare dev
python -m src.review_compare final
python -m src.review_presentation
~~~

Bảng comparison.csv đếm số lượt chạy mà ít nhất một trong các chỉ số F1, F1 đúng hạn, báo muộn, báo nhầm, bỏ sót, chi phí hoặc chỉ số phân bổ khác nhau giữa hai cách cùng trần 512. Cột changed đếm số lần có khác biệt, f1_changed chỉ xét F1. Hai cột hit_total và hit_confirm đếm lần chạm 512 lượt tổng và lần chạm 204 lượt xác nhận của cách phân bổ. Phép so không chứng minh hai phương pháp phát đúng cùng từng cảnh báo khi mọi số đếm bằng nhau.
