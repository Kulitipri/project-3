# Chặng 1, phần B — Đối chứng (agent c1b)

## 0. Thiết kế đối chứng, ghi TRƯỚC khi chạy (24/12/2026)

Dữ liệu: BGL, hai cách gom `global` và `node`, chia 40/10/50 như `src/feedback_novelty.py:84-97`. BGL là dữ liệu phát triển.
Bộ phát hiện: luật hiếm (mẫu có trong tối đa 5 chuỗi train). Trễ trả lời 24 giờ. Câu trả lời đúng (lấy từ nhãn dòng). Chấm F1 theo chuỗi trên eval.
"Sự kiện" ở đây là một cặp (chuỗi, mẫu hiếm có trong chuỗi). Mọi đối chứng dùng chung luật cảnh báo: mẫu gặp lần đầu thì báo; mẫu đang chờ
trả lời thì giữ; mẫu đã biết xấu thì báo; mẫu đã biết lành thì bỏ. Chỗ duy nhất khác nhau là CHỌN CHỖ HỎI và CÁCH XỬ LÝ MẪU KHÔNG ĐƯỢC HỎI.

Hai mặc định cho mẫu không được hỏi: `luôn báo` (chuỗi nào mang mẫu đó cũng báo) và `báo lần đầu` (chỉ báo ở lần gặp đầu, về sau im).

| Mã | Đối chứng | Ngân sách |
|---|---|---|
| A0 | Không hỏi, luôn báo (chính là "không hỏi" của README) | 0 |
| E1 | Không hỏi, chỉ báo lần đầu mỗi mẫu | 0 |
| E2 | Không hỏi, báo rồi im 1 giờ / 24 giờ / 7 ngày cho mỗi mẫu, sau đó báo lại | 0 |
| A2 | Hỏi một lần một người, không gộp (bước 17) | tự nhiên |
| A3 | Hỏi một lần một người, có gộp (bước 17 + gộp) | tự nhiên |
| A3x | Hỏi xác nhận hai người, có gộp (bước 23) | tự nhiên |
| A4 | Hỏi hai người, tự điều chỉnh (bước 24, cấu hình đang dùng) | tự nhiên = Q |
| R1 | Hỏi ngẫu nhiên trong các sự kiện mang mẫu hiếm; đúng Q lượt của A4, khớp riêng phần tune và phần eval; 50 seed; hai mặc định | Q và Q của A3 |
| R2 | Hỏi ngẫu nhiên trên MỌI chuỗi, cùng số lượt; một lượt hỏi cho biết nhãn của mọi mẫu trong chuỗi (rộng rãi cho đối chứng); R2b: thêm cả mẫu quen bị trả lời "xấu" vào danh sách luôn báo; 50 seed | Q |
| R3 | Hỏi ngẫu nhiên một TẬP CON mẫu mới, tại lần gặp đầu; 50 seed | 10/25/50/75/100% số mẫu |
| C | Hỏi mẫu hiếm nhất trước: theo số chuỗi train chứa mẫu (có thể chạy thật), và theo tổng số lần xuất hiện trong luồng (biết trước tương lai, chỉ để tham chiếu) | như R3 |
| D | Hỏi mẫu nhiều nhất trước theo tổng số lần xuất hiện (biết trước tương lai); bản chạy thật Dn: chỉ hỏi khi mẫu xuất hiện lần thứ n = 2, 3, 5, 10 | như R3; Dn tự nhiên |
| H1 | Dùng nhãn lịch sử đã có sẵn ở 40% đầu (nhãn mà bước lọc "chỉ chuỗi Normal" đã dùng) để tự trả lời: mẫu từng mang dòng xấu là "xấu", mẫu từng gặp mà không xấu là "lành"; chỉ hỏi mẫu chưa từng gặp | tự nhiên |
| H2 | Chỉ hỏi trong phần tune, sang eval thì ngừng hỏi (không lấy nhãn của luồng eval); hai mặc định | 0 trong eval |
| S | Giống A3 nhưng câu trả lời bị xáo trộn giữa các mẫu (giữ nguyên tỉ lệ xấu); 50 seed | như A3 |

Câu (g): với mỗi câu trả lời của A3, chạy lại mô phỏng với ĐÚNG câu đó bị đảo, đếm số chuỗi khác (ngoài chuỗi được hỏi) đổi quyết định. Đảo mà
không đổi gì thì câu hỏi vô ích. Với A4, đếm thêm lượt hỏi theo loại: người thứ nhất, người thứ hai, hỏi lại khi gấp 10 lần, hỏi lại do mâu thuẫn, do tách khoá.

Phân rã (câu 3): hai yếu tố "có câu trả lời" và "có gộp". Câu trả lời không bao giờ về (trễ vô hạn) và không gộp chính là A0; trễ vô hạn và có gộp
chính là E1. Vậy A0, E1, A2, A3 tạo thành bảng 2×2. Phần đóng góp lấy trung bình hai thứ tự (giá trị Shapley). "Chọn chỗ hỏi" = A3/A4 trừ R1 cùng ngân sách.

Thước đo phụ, vì F1 theo chuỗi phạt mỗi lần lặp của cùng một nguyên nhân: F1 theo SỰ CỐ. Sự cố bất thường = các chuỗi bất thường nối nhau với khoảng
cách ≤ 1 giờ; được bắt nếu có ít nhất một chuỗi bất thường trong đó được báo. Đợt cảnh báo = các chuỗi được báo nối nhau ≤ 1 giờ; đúng nếu chứa ít nhất một chuỗi
bất thường được báo. F1 sự cố = trung bình điều hoà của hai tỉ lệ. Báo cả bản không tính cảnh báo muộn. Tổng số chuỗi được báo cũng ghi lại.

Khoảng tin cậy 95%: lấy mẫu lại theo ngày bằng `day_bootstrap` của kho mã. Lặp lại A0, E1, E2 (24 giờ), A3, A4, H1 ở 8 mốc cuốn chiếu của bước 23.
Tiêu chí: kết luận "hỏi người vận hành có ích" chỉ đứng vững trước đối chứng nếu A4 (và A3) hơn đối chứng tốt nhất trong E1, E2, R1, R2 với khoảng tin cậy không chứa 0 ở cả hai cách gom.
Phần nào chạy thêm sau khi xem kết quả sẽ được ghi rõ là "thăm dò".

## 1. Kết quả thô

Lượt chạy chính đã xong: `scripts/c1b_ket_qua.csv`, `scripts/c1b_ket_qua.json`, `scripts/c1b_tung_mau_{global,node}.csv`. A0/A2/A3 trùng README:572-573 và README:614
(global 0,210 / 0,466 / 0,960, 258 câu hỏi; node 0,450 / 0,824 / 0,994, 149 câu hỏi).

## 2. Cách kiểm bổ sung đã chốt trước khi chạy lại

Các điểm F1 đã được xem. Tệp JSON cũ chỉ so với một lần chạy R1 gần trung vị, chưa kiểm đối thủ mạnh nhất như mục 0 yêu cầu. Tôi giữ 50 hạt giống (số khởi tạo bộ sinh ngẫu nhiên) và hai ngân sách riêng. Trong từng lượt lấy lại các ngày giống nhau cho mọi cách, tôi tính lại trung vị F1 của từng biến thể R1, R2, kể cả R2b, rồi lấy giá trị lớn nhất giữa chúng và E1 cùng mọi E2. Tôi báo phân vị 2,5% và 97,5% của hiệu so với giá trị lớn nhất ấy, với 1.000 lượt và hạt 0 như hàm day_bootstrap. Đây là phân tích bổ sung có điều kiện trên các luồng đã mô phỏng. Phép đo không huấn luyện lại và không sinh lại lịch hỏi khi đổi ngày.

## 3. Điều gì tạo ra mức tăng?

Tôi dùng F1, tức trung bình điều hoà của tỉ lệ cảnh báo đúng và tỉ lệ bắt được bất thường. Hai cột dưới ghi F1 và số lượt hỏi trong phần chấm (eval). Mỗi midplane là một nửa tủ máy. Phần hiệu chỉnh (tune) khởi tạo lịch sử trước khi chấm. Các số điểm lấy từ `scripts/c1b_ket_qua.csv`, các tần suất lấy từ `scripts/c1b_ket_qua.json`. R1 và R2 dùng trung vị của 50 lần mô phỏng. Tôi lấy cách xử lý mẫu chưa hỏi tốt hơn giữa hai mặc định cho từng hàng ngẫu nhiên.

| Cách | Toàn hệ thống | Theo midplane |
|---|---:|---:|
| A0 luôn báo khi có mẫu hiếm | 0,2105 (0) | 0,4498 (0) |
| E1 chỉ báo lần đầu | 0,0631 (0) | 0,0084 (0) |
| E2 tốt nhất trong ba khoảng im, 1 giờ | 0,4201 (0) | 0,1224 (0) |
| A2 hỏi một lần, vẫn báo khi chờ | 0,4656 (258) | 0,8237 (149) |
| A3 hỏi một lần, gộp lúc chờ | 0,9602 (258) | 0,9940 (149) |
| A3x xác nhận song song | 0,9602 (516) | 0,9940 (298) |
| A4 tự điều chỉnh | 0,9602 (729) | 0,9940 (455) |
| R1 chọn lần xuất hiện hiếm, ngân sách A4 | 0,8593 (729) | 0,9761 (455) |
| R2 chọn chuỗi, ngân sách A4 | 0,8656 (729) | 0,9724 (455) |
| R2b khai thác cả mẫu quen, ngân sách A4 | 0,8790 (729) | 0,9771 (455) |
| Tốt nhất trong R1, R2 và R2b ở ngân sách A3 | 0,7867 (258) | 0,9611 (149) |
| H1 tận dụng nhãn dòng lịch sử | 0,9614 (187) | 0,9944 (127) |
| D2 chờ tới lần thứ hai | 0,9448 (229) | 0,9911 (129) |
| H2 dừng hỏi sau tune, chỉ báo lần đầu với mẫu chưa hỏi | 0,3211 (0) | 0,6871 (0) |
| S hoán đổi nhãn giữa các mẫu | 0,2732 (258) | 0,2350 (149) |

**Gộp chỉ có ích khi phản hồi đủ tốt.** Nếu hỏi và nhận đáp án đúng, gộp tăng F1 thêm 0,495 và 0,170. Nếu im sau lần đầu mà không bao giờ nhận đáp án, F1 giảm 0,147 và 0,441 so với luôn báo. Khi chia đều phần tương tác theo hai thứ tự thêm thành phần, phản hồi đóng góp +0,576 và +0,680. Phần gộp là +0,174 và −0,136, với cả hai khoảng 95% đi qua 0 (`scripts/c1b_phan_ra.json`). Hoán đổi câu trả lời giữ số lượt nhưng phá quan hệ giữa mẫu và nhãn. Kết quả S vì thế bác bỏ cách giải thích rằng chỉ cần giảm số lần cảnh báo. Các phép tách này mô tả chính sách mô phỏng, chưa đo năng lực người trực thật.

**Chọn đơn vị hỏi thay đổi độ phủ.** R1 có thể chọn lại cùng một mẫu. Với ngân sách A4, trung vị số mẫu phân biệt của R1 là 146 và 87 theo `scripts/c1b_them.json`. R2 tính một lượt cho cả chuỗi, dù người trả lời có thể phải gán nhiều nhãn dòng. R2b còn cho mẫu quen đã thấy xấu quyền phát cảnh báo (`scripts/c1b_run.py:86-133`). Các lịch ngẫu nhiên này biết trước số phần tử để lấy đúng ngân sách nên là đối chứng hồi cứu. Trong nhóm lấy một nửa số mẫu và chỉ báo lần đầu nếu chưa hỏi, chọn ngẫu nhiên R3 đạt 0,711 và 0,792. Biết trước mẫu nào nhiều nhất cho 0,929 và 0,989, còn chọn ít nhất chỉ đạt 0,272 và 0,035. Ngay cả C dùng số lần train cũng chọn từ danh sách mẫu của toàn luồng ở dòng 135–146. Thứ tự chấm điểm có thể tính trực tuyến nhưng danh sách và kích cỡ tập con chưa có khi vận hành.

**Hai người chưa đem lại lợi ích với đáp án hoàn hảo.** A4 dùng 258 + 258 + 213 lượt và 149 + 149 + 157 lượt lần lượt cho người đầu, người thứ hai và hỏi định kỳ. Không có lần tách khoá. A3 và A4 có cùng F1 ở cả hai cách gom. [Phép so từng phần tử](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1d.log) xác nhận cảnh báo giống nhau, riêng một chuỗi midplane chậm thêm 2.214 giây ở A4. Phép đảo từng câu của A3 làm 79/258 và 35/149 câu eval không thay đổi quyết định nào. Năm câu ảnh hưởng nhất chiếm 62% và 69% tổng số quyết định đổi khi cộng từng phép đảo riêng lẻ. Đây là ảnh hưởng quan sát sau khi luồng kết thúc, không thể biết sẵn để bỏ qua một câu.

**H1 đòi hỏi nhãn chi tiết.** Mã ở `scripts/c1b_run.py:153-162` lấy cả nhãn của dòng xấu trong 40% đầu. Việc lọc chuỗi lành để huấn luyện ở `src/feedback_novelty.py:91-97` chỉ cần nhãn chuỗi. Vì thế H1 mua thêm thông tin nếu đơn vị vận hành chỉ có nhãn chuỗi. Với tám mốc cuốn chiếu, trung bình F1 và số lượt của A4 là 0,8983 (126,75) và 0,9719 (108,63). H1 cho 0,9197 (30,13) và 0,9730 (24,38). H1c chỉ tận dụng chuỗi lành cho 0,9059 (37) và 0,9731 (33,5), theo `scripts/c1b_cuon_chieu.csv`. Các mốc dùng lịch sử chồng nhau. D2 làm mất 0,0154 F1 toàn hệ thống so với A3. Chờ lâu hơn có thể đẩy cả lượt hỏi từ tune sang eval, như D3 ở midplane tăng lên 162 lượt.

**Đổi đơn vị chấm làm thu hẹp mức tăng.** F1 sự cố theo khoảng cách một giờ của A0, A2 và A3 là 0,725, 0,915 và 0,929 toàn hệ thống. Ở midplane các số tương ứng là 0,588, 0,923 và 0,936. Phép này có thể nhập nhiều lỗi đồng thời, khác với cách ghép thêm mã mẫu ở phần C. Cột `F1_late_miss` trong tệp cũ bỏ mọi báo muộn, kể cả báo nhầm (`scripts/c1b_common.py`, hàm measure). Phép nghiêm ngặt của báo cáo giữ cả báo nhầm muộn.

## 4. Khoảng tin cậy sau khi so với đối chứng mạnh nhất

Tôi chạy lại hai cách gom bằng [bản vá kiểm toán](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1b_ci.patch). Từ gốc kho, sau khi áp dụng bản vá trong bản sao, chạy `PYTHONPATH="$PWD/nghien_cuu/chang1/scripts" python -m nghien_cuu.chang1.scripts.c1b_ci`. [Kết quả](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1b_ci.log) cho khoảng 95% của A3 trừ đối chứng mạnh nhất là [0,1304 đến 0,2134] toàn hệ thống và [0,0173 đến 0,0510] theo midplane. Với A4, hai khoảng là [0,0534 đến 0,1049] và [0,0081 đến 0,0272]. Tiêu chí ở mục 0 đạt trên BGL khi người trả lời biết chính xác nhãn dòng. Đây là so sánh giữa những chiến lược đưa ra quyết định khác nhau, gồm cả thời điểm hỏi và cách xử lý mẫu chưa hỏi. R1 và R2 cũng hỏi người vận hành. Khoảng dương so với chúng chứng minh lợi ích của chính sách trong mô phỏng, chưa cô lập được giá trị của con người. R3 ở 100% số mẫu chính là A3, nên không có lợi thế trước mọi dạng ngẫu nhiên.
