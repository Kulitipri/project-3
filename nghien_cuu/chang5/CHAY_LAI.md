# Tái lập và lệnh chấm cuối

Đây là bản lưu của vòng đầu. [Hướng dẫn vòng cuối](../chang6/CHAY_LAI.md) bao gồm cả thay đổi về phân bổ lượt hỏi và kết quả trên ba khối mới.

Tôi đã chạy toàn bộ BGL và kiểm thử luồng chấm cuối bằng dữ liệu nhân tạo. Tôi chưa chấm ba khối mới. Để không thay đổi bản làm việc, đoạn lệnh sau lấy mã từ commit chỉ định vào một thư mục tạm, dùng môi trường ảo của kho, liên kết đầu vào sẵn có và ghi kết quả vào thư mục riêng trong outputs. Lệnh giả định chạy từ gốc kho trên máy hiện tại, nơi đã có BGL và ba tệp nén theo README. Không cần cài gói mới. Mọi tệp Python mới của bước E nằm trong [bản vá chính](01_ngan_sach.patch). Các bản vá ở chang1 phục vụ riêng cho kiểm toán A.

## Chuẩn bị bản sao, kiểm thử và chấm cuối

~~~bash
set -e
cd "$(git rev-parse --show-toplevel)"
source venv/bin/activate
root="$PWD"
run=$(mktemp -d "${TMPDIR:-/tmp}/p3-final.XXXXXXXX")
git archive 37af1a7 src configs tests | tar -x -C "$run"
mkdir -p "$run/data/interim" "$root/outputs"
ln -s "$root/data/raw" "$run/data/raw"
ln -s "$root/data/interim/bgl" "$run/data/interim/bgl"
ln -s "$root/data/interim/hpc4" "$run/data/interim/hpc4"
dest=$(mktemp -d "$root/outputs/cham-cuoi.XXXXXXXX")
ln -s "$dest" "$run/outputs"
cd "$run"
printf 'Bản sao %s\nKết quả %s/results/review/final\n' "$run" "$dest"
git apply --check "$root/nghien_cuu/chang5/01_ngan_sach.patch"
git apply "$root/nghien_cuu/chang5/01_ngan_sach.patch"
python -m unittest discover -s tests
python -m src.review_experiment --final --resume
python -m src.review_results --final
~~~

Script mở lần lượt `liberty2.gz`, `spirit2.gz` và `tbird2.gz`. Các số dòng và chỉ số khối đã ghi ở [giao thức](../chang4/KHOA.md) và [kết quả đếm](so_dong.log). Chỉ dùng các tệp đúng phiên bản này. Bộ đọc bỏ qua phần trước bằng cách duyệt tuần tự tệp nén, tách mẫu mới độc lập cho từng khối và kiểm đủ dòng trước khi chấm. Nếu bị ngắt, vào lại thư mục bản sao đã in và chạy lại hai lệnh cuối sau khi kích hoạt venv. Chỉ dùng `--resume` với cùng mã, cấu hình và tệp đầu vào. Mỗi tệp CSV chỉ được đổi sang tên chính thức khi đã ghi đủ.

Tệp `summary.csv` lưu mọi trần và mọi phương pháp. Tệp `verdict.csv` đánh giá trần chính, mỗi hàng là một hệ thống, cách gom và kịch bản. Phải có đủ 18 hàng, trong đó 12 hàng đúng hoặc sai độc lập đều đạt thì mới kết luận đạt mục tiêu chính. Sáu hàng cùng sai kiểm riêng. Ô thiếu bất thường có kết luận trống và vẫn giữ số báo giả. Bảng và hình không loại ô yếu. Nếu gặp tệp lỗi hoặc khối thiếu dòng, cần giữ thông tin lỗi và dừng, không tìm đoạn thay thế.

## Tái lập BGL trong bản sao đó

Ba lệnh dưới độc lập với việc chấm cuối. Máy đã có `lines.npz` và `bgl_content.npy`. Không chạy lại bước chuẩn bị dữ liệu vào các thư mục liên kết.

~~~bash
python -m src.review_experiment --resume
python -m src.review_results
python -m src.review_audit
~~~

Kết quả nằm trong `outputs/results/review/dev` của bản sao. Có thể chạy riêng từng tổ hợp bằng `--kind global` hoặc `--kind node` và `--scenario clean`, `--scenario iid` hoặc `--scenario common`. Tôi đã chạy sáu tổ hợp độc lập như vậy. Các tệp JSON ghi cấu hình khi chạy, trường Git để trống vì bản sao được tạo bằng git archive. Mã gốc là `37af1a758aaa4d2a319d8936e46198d1a139dc25`. Phiên bản kèm bản vá được kiểm bằng cách áp vào một bản sao sạch thứ hai. Thời điểm tạo metadata dùng giờ địa phương, tệp khoá dùng UTC.

Mã `adaptive` là cơ chế hiện tại, `once` là hỏi một lần có gộp, `select` là xác nhận theo số chuỗi, `history` là H1 dùng nhãn dòng lịch sử, `random` chọn cặp chuỗi và mẫu ngẫu nhiên. Giá trị `cap=-1` biểu thị chạy không áp trần. Các cột `tune`, `evaluation`, `total` tính theo lúc gửi. Cột `late` đếm chuỗi xấu bắt đúng muộn. Cột `strict` giữ mọi báo giả kể cả báo muộn. Cột `low` đếm số lần F1 dưới 0,8. Các phương pháp xác định trong trường hợp đáp án đúng chỉ chạy một lần. Có 200 lịch ngẫu nhiên ngay cả khi người trả lời đúng.
