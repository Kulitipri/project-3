# Chặng 1, phần A — Nhãn và thông tin tương lai (agent c1a)

Các phép đo ở đây dùng bộ log Blue Gene/L (BGL), dữ liệu phát triển. Tôi dùng luật hiếm, tức là hệ thống đánh dấu mẫu xuất hiện trong tối đa 5 chuỗi huấn luyện bình thường. Phần huấn luyện (train), phần hiệu chỉnh (tune) và phần chấm (eval) lần lượt chiếm 40%, 10% và 50% số chuỗi theo thứ tự kết thúc. Cách gom toàn hệ thống lấy tối đa 100 dòng liên tiếp. Cách gom midplane gom theo nửa tủ máy, cắt khi khoảng cách giữa hai dòng vượt một giờ hoặc khi đủ 100 dòng.

Cơ chế tự điều chỉnh hỏi hai lượt lúc đầu, rồi hỏi thêm khi số lần gặp tăng gấp mười và đã có kết luận. Mỗi câu trả lời về sau 24 giờ. F1 là trung bình điều hòa của tỷ lệ cảnh báo đúng trong số cảnh báo phát ra và tỷ lệ bất thường được phát hiện trong số bất thường thực tế. Khi câu trả lời đúng, cơ chế này đạt F1 bằng 0,960 và 0,994 với 729 và 455 lượt hỏi trong phần chấm. Cơ chế hỏi một lần **có gộp** đạt hai mức F1 tương tự với 258 và 149 lượt. Bảng chính của bước 17 dùng phiên bản **không gộp**, với F1 bằng 0,466 và 0,824 (xem `README.md:558-569` và `c1a_logs/c1a_1.log:21-27,41-47`).

Thuật ngữ. *Mẫu* là khuôn dòng log do Drain3 tách. *Chuỗi báo muộn* là chuỗi bị giữ lúc câu trả lời chưa về, và chỉ được báo sau khi câu trả lời "xấu" về.
*F1 nghiêm ngặt* coi mỗi chuỗi bất thường báo muộn là bỏ sót; báo nhầm báo muộn vẫn tính là báo nhầm. *Tiên tri theo mẫu* là bộ phát hiện biết trước nhãn của mọi mẫu.

## 1. Bảng phát hiện

| # | Phát hiện | File:dòng | Mức | Ảnh hưởng đo được |
|---|---|---|---|---|
| A1 | Câu trả lời giả lập lấy từ chính nhãn dùng để chấm. | `src/adaptive_questions.py:79-87`, `src/feedback_novelty.py:88,270-273`, `src/bgl_prepare.py:58` | Cao | F1 0,960 gần bằng tiên tri theo mẫu hiếm (0,971). Xem mục 2. |
| A2 | F1 công bố tính cả chuỗi báo muộn khoảng 24 giờ là bắt đúng. | `src/adaptive_questions.py:135-139`, `src/hybrid_compare.py:61-64` | Cao | BGL chia 40/10/50: 0,960 → 0,933 và 0,994 → 0,984. Đoạn BGL ngắn: 0,972 → 0,729. Xem mục 3. |
| A3 | Mã không xử lý câu hỏi không có câu trả lời; một phiếu thiếu làm bộ đếm chờ của khoá không về 0. | `src/adaptive_questions.py:113-118` | Cao | Mất 10% lượt trả lời: 0,960 → 0,847, khoảng 3.570 chuỗi bị giữ mà không bao giờ được quyết định. Xem mục 4. |
| A4 | Lỗi có hệ thống theo mẫu không được mô phỏng. | `src/adaptive_questions.py:23-34` | Cao | 5% mẫu bị cả nhóm hiểu sai: 0,960 → 0,873, phân vị 5 là 0,490. Xem mục 4. |
| A5 | 40% đầu log cần nhãn chuỗi để lọc "chỉ chuỗi Normal", và nhãn đó không được tính vào chi phí. | `src/feedback_novelty.py:93-94` | Cao | Bỏ lọc nhãn: 0,960 → 0,910 (toàn hệ thống), 0,994 → 0,857 (midplane). Xem mục 5. |
| A6 | Lượt hỏi trong phần tune không được đếm vào "lượt hỏi/ngày". | `src/hybrid_compare.py:63`, `src/hpc_compare.py:72,77` | Vừa | Bỏ sót 78 lượt (bên cạnh 729) và 231 lượt (bên cạnh 455). |
| A7 | Quy tắc chọn đoạn log dùng nhãn của cả đoạn, gồm cả phần eval. | `src/hpc_prepare.py:27-30,55,63` | Vừa | Khúc BGL đạt quy tắc có F1 0,956, khúc không đạt 0,808. Xem mục 6. |
| A8 | Cơ chế vẫn hỏi về mẫu chỉ từng có dòng lành trong train. | `src/feedback_novelty.py:161-164` | Vừa (cơ hội) | Khi có thêm nhãn từng dòng, số lượt hỏi giảm từ 729 xuống 522 và từ 455 xuống 369. Mỗi cách gom bỏ sót thêm một chuỗi. |
| A9 | Điều kiện dài ít nhất 5 ngày được thêm giữa chừng. | `src/hybrid_compare.py:7-8`, `src/hpc_prepare.py:63` | Vừa | Điều kiện có thể loại các đoạn mà câu trả lời khó về kịp. Đã được công khai. |
| A10 | Lấy mẫu con 20.000 chuỗi train làm vài mẫu quen thành "hiếm". | `src/feedback_novelty.py:94` | Thấp | 5 trên 251 khoá, 9 trên 455 lượt hỏi. |
| A11 | Độ trễ báo tính từ lúc chuỗi kết thúc, không từ dòng xấu đầu tiên. | `src/adaptive_questions.py:139` | Thấp | 10,7% (toàn hệ thống) và 3,9% (midplane) chuỗi bất thường có trễ ẩn trên 1 giờ. |

## 2. Nhãn: người trả lời chính là đáp án (A1)

**Đường đi của nhãn.** `y[c].any()` ở `bgl_prepare.py:58` tạo nhãn chuỗi để chấm. `line_data` (dòng 88) lấy cùng cột `y` làm nhãn dòng. `truth` trả về
nhãn của các dòng mang mẫu được hỏi trong chuỗi đó. Vì vậy câu trả lời và đáp án là cùng một cột dữ liệu. README đã ghi số BGL là cận trên, nhưng bảng chính
của bước 24 và 25 không lặp lại cảnh báo đó.

**(a) Nhãn dòng gần như là hàm của mẫu.**

| Phạm vi | Mức khoá | Số khoá | Chỉ xấu | Chỉ lành | Lẫn hai nhãn | Dòng trùng nhãn đa số | Dòng trùng nhãn ở lần đầu gặp |
|---|---|---:|---:|---:|---:|---:|---:|
| Cả log | mẫu | 397 | 45 | 342 | 10 | 99,932% | 99,779% |
| Cả log | nội dung | 676 | 73 | 599 | 4 | 99,9998% | 99,9998% |
| Nửa sau | mẫu | 373 | 45 | 321 | 7 | 99,952% | 99,918% |

Nếu lấy nhãn dòng đầu tiên của mỗi mẫu gán cho toàn bộ các dòng cùng mẫu, tỷ lệ khớp là 99,8% trên toàn log. Cơ chế hỏi thực tế xét tất cả dòng cùng mẫu trong chuỗi được hỏi, có thể khác nhãn dòng đầu tiên. Tám mẫu lẫn đáng kể nhất là 144 (2.512/5.464 dòng xấu), 61 (816/1.288), 21 (161/6.755),
86 (47/141), 200 (512/520), 153 (5/3.667), 35 (3/6.544) và 122 (63.491/63.493).

**(b) Tiên tri theo mẫu, F1 trên eval.** Quy tắc: mẫu xấu nếu có ít nhất một dòng xấu trong cả log.

| | Toàn hệ thống | Midplane |
|---|---:|---:|
| Cơ chế hiện tại | 0,960 | 0,994 |
| Tiên tri, chỉ trên mẫu hiếm | 0,971 | 0,996 |
| Tiên tri, mọi mẫu | 0,984 | 0,9997 |
| Tiên tri theo nội dung, mọi mẫu | 0,9998 | 1,000 |

Cơ chế hiện tại thấp hơn quy tắc tiên tri trên mẫu hiếm khoảng 0,011 và 0,002 ở phép chia chính. **Đây chỉ là mốc tham khảo.** Quy tắc “có một dòng xấu” có thể gây nhiều báo giả với mẫu lẫn nhãn. Ở mốc cuốn chiếu 20% toàn hệ thống, chính cơ chế hiện tại đạt 0,731 trong khi quy tắc tiên tri này chỉ đạt 0,453 (`c1a_logs/c1a_4.log:87`). Các dòng BGL thường mang nhãn nhất quán theo mẫu và luật hiếm bao phủ nhiều chuỗi bất thường.
F1 đó không đo khả năng phát hiện khi người trả lời không biết đáp án. Trong 1.905 chuỗi bắt đúng (toàn hệ thống), chỉ 123 chuỗi có đặt câu hỏi; năm mẫu xấu gánh
1.456 chuỗi. Ở midplane, hai mẫu 352 và 216 gánh 5.815 trên 8.674 chuỗi. Phép đếm này gán mỗi chuỗi cho mẫu hiếm xấu đầu tiên theo thứ tự mã khi có nhiều mẫu cùng thoả (`scripts/c1a_1_base.py:45-51`).

Cách sửa: đặt tiên tri theo mẫu cạnh mọi F1 có hỏi; báo thêm độ phủ theo mẫu xấu hoặc theo sự cố; ghi rõ giả định đáp án đúng ngay trong bảng bước 24 và 25.

## 3. F1 nghiêm ngặt (A2)

`receive` đặt `alert[j] = True` cho chuỗi đang giữ khi câu trả lời "xấu" về (dòng 139). `cell` tính F1 trên `alert` và không trừ độ trễ. Độ trễ chỉ nằm ở cột `TP_late_frac`.

| BGL 40/10/50 | F1 công bố | Chỉ nhận trễ dưới 1 giờ | Nghiêm ngặt | Không hỏi | Bắt muộn |
|---|---:|---:|---:|---:|---:|
| Toàn hệ thống, trễ 1 giờ | 0,960 | 0,960 | 0,949 | 0,210 | 44/1.905 |
| Toàn hệ thống, trễ 24 giờ | 0,960 | 0,933 | 0,933 | 0,210 | 101/1.905 |
| Toàn hệ thống, trễ 7 ngày | 0,960 | 0,840 | 0,840 | 0,210 | 411/1.905 |
| Midplane, trễ 24 giờ | 0,994 | 0,985 | 0,984 | 0,450 | 165/8.674 |
| Midplane, trễ 7 ngày | 0,994 | 0,893 | 0,893 | 0,450 | 1.590/8.674 |
| 8 mốc cuốn chiếu, toàn hệ thống (trung bình) | 0,898 | 0,851 | 0,851 | 0,324 | 9,2% |
| 8 mốc cuốn chiếu, midplane (trung bình) | 0,972 | 0,935 | 0,934 | 0,587 | 6,7% |

Ở hai phép chia chính với câu trả lời đúng, F1 công bố giống nhau ở ba độ trễ 1 giờ, 24 giờ và 7 ngày (`c1a_logs/c1a_1.log:25-31,45-51`). Nếu độ trễ làm thay đổi các quyết định sau, điểm này vẫn có thể thay đổi.

**Đoạn log ngắn chịu ảnh hưởng nặng hơn nhiều.** Tôi cắt BGL thành khúc 500.000 dòng, chồng lấn một nửa, và chia 40/10/50 trong từng khúc. Ở 12 ô đạt quy tắc chọn đoạn và dài ít
nhất 5 ngày, F1 trung bình là 0,524 khi không hỏi, 0,972 khi có hỏi, và 0,729 khi chấm nghiêm ngặt. F1 nghiêm ngặt thấp hơn cả không hỏi ở 2 trên 12 ô. Trên cả 34 ô 500.000
dòng, ba số là 0,424, 0,909 và 0,649, và F1 nghiêm ngặt thấp hơn không hỏi ở 8 ô. Các khúc chồng nhau nên các ô không độc lập.

**Kiểm tra thêm từ kết quả từng ô.** Gọi l là tỉ lệ bắt đúng nhưng muộn. Khi F1 dương, F1 nghiêm ngặt bằng 2(1 − l) / (2/F1 − l). Phải tính từng ô trước khi lấy trung bình. [Phép tính trên bảng gốc](E_kiem_tra_cheo.md) cho 0,9260 và chỉ 12/16 ô còn tăng, thay cho ví dụ giả định trong bản bàn giao.

Cách đọc công bằng: người vận hành đã nhận một cảnh báo cho cùng mẫu ở lần đầu, nên chuỗi giữ không hoàn toàn là bỏ sót. Nếu giữ nguyên các dự đoán và chỉ thay đổi mức công nhận các lần bắt đúng nhưng muộn, F1 công bố là cận trên và F1 nghiêm ngặt là cận dưới. Cách sửa:
báo cả hai số cạnh nhau ở mọi bảng, và đặt F1 nghiêm ngặt làm thước đo phụ bắt buộc cho chặng 4 và 5.

## 4. Người trả lời không hoàn hảo (A1, A3, A4)

Tôi đã khoá phép kiểm trong [c1a_khoa.log](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1a_khoa.log) trước khi tính kết quả mới. Tôi chạy lại đủ 36 cấu hình cho từng cách gom, tổng cộng 2.724 lần mô phỏng. Cả 27 dòng đã có trong [log cũ](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1a_tra_loi.log) khớp với [log mới](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1a_tra_loi_day_du.log) ở mọi trường kết quả đến ba chữ số sau dấu phẩy. Các số cũ đã được xem trước nên đây là kiểm tra thăm dò.

Bảng ghi trung vị, và cột F1 ghi thêm phân vị thứ 5 (P5) trong ngoặc. P5 mô tả phía kết quả xấu của 40 lần mô phỏng trên cùng log, với hạt giống ngẫu nhiên từ 0 đến 39. Chỉ vài lần chạy quyết định P5, nên số này có thể dao động mạnh. Hai dòng đầu không có nhiễu, mỗi cách gom chỉ chạy một lần. Lượt hỏi tính theo chuỗi thuộc phần chấm, gồm cả lần hỏi lại. Trung vị có thể là số lẻ. [Bảng đầy đủ](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1a_tra_loi.csv) còn ghi F1 thấp nhất, số báo nhầm, số bỏ sót, số chuỗi còn giữ sau khi xử lý hết câu trả lời và số khoá bị tách.

Khi lỗi độc lập, từng phiếu có xác suất đảo nhãn như ghi trong bảng. Khi lỗi lặp lại cùng ca, mỗi lần hỏi lại cùng khoá và cùng chuỗi có xác suất 50% dùng lại trạng thái đúng hoặc sai lần trước. Khi lỗi cố định theo mẫu, bộ mô phỏng rút một trạng thái sai cho mỗi cặp mẫu và người. Ba người luân phiên trả lời hoặc cả nhóm dùng chung một trạng thái. Tỷ lệ ghi trong bảng là xác suất rút, tỷ lệ sai thực tế theo lượt có thể khác (`src/adaptive_questions.py:23-34`, `scripts/c1a_common.py:87-101`).

Khi thiếu phản hồi, các phiếu về đều đúng. Bộ mô phỏng cho mất ngẫu nhiên từng phiếu hoặc cho cả nhóm không biết một số mẫu. Chính sách “để mất” giữ nguyên bộ đếm chờ. Chính sách “hỏi lại” gửi lại sau 24 giờ, không giới hạn số lần. Chính sách “mặc định” bỏ qua phiếu thiếu và chỉ dùng giá trị mặc định khi khoá chưa có phiếu thật nào (`scripts/c1a_common.py:46-84`). Khi cả nhóm không biết một mẫu, hỏi lại vô hạn không thể kết thúc nên kịch bản này không có dòng hỏi lại.

| Cách mô phỏng | Toàn hệ thống, F1 (P5) | Nghiêm ngặt | Lượt hỏi | Midplane, F1 (P5) | Nghiêm ngặt | Lượt hỏi |
|---|---:|---:|---:|---:|---:|---:|
| Đúng, nhãn dòng | 0,960 | 0,933 | 729 | 0,994 | 0,984 | 455 |
| Đúng, chỉ thấy nhãn cả chuỗi | 0,617 | 0,598 | 1092 | 0,974 | 0,964 | 514 |
| Sai 5% độc lập | 0,959 (0,954) | 0,932 | 781,5 | 0,994 (0,970) | 0,984 | 491,5 |
| Sai 5%, xác suất lặp 50% cùng ca | 0,938 (0,758) | 0,906 | 813,5 | 0,985 (0,851) | 0,975 | 521,5 |
| Sai 5% cố định theo mẫu, mỗi người một kiểu (3 người) | 0,958 (0,886) | 0,928 | 795,5 | 0,994 (0,953) | 0,984 | 501 |
| Sai 5% cố định theo mẫu, cả nhóm cùng sai | 0,873 (0,490) | 0,850 | 729 | 0,954 (0,673) | 0,945 | 455 |
| Sai 10% độc lập | 0,945 (0,571) | 0,917 | 853,5 | 0,990 (0,847) | 0,978 | 547 |
| Sai 10%, xác suất lặp 50% cùng ca | 0,819 (0,415) | 0,788 | 913 | 0,962 (0,800) | 0,944 | 588,5 |
| Sai 10% cố định theo mẫu, mỗi người một kiểu (3 người) | 0,932 (0,765) | 0,904 | 853,5 | 0,980 (0,720) | 0,970 | 542,5 |
| Sai 10% cố định theo mẫu, cả nhóm cùng sai | 0,752 (0,335) | 0,730 | 729 | 0,816 (0,641) | 0,806 | 455 |
| Sai 20% độc lập | 0,789 (0,426) | 0,756 | 1055 | 0,945 (0,785) | 0,925 | 703,5 |
| Sai 20%, xác suất lặp 50% cùng ca | 0,637 (0,383) | 0,608 | 1138 | 0,825 (0,596) | 0,806 | 733,5 |
| Sai 20% cố định theo mẫu, mỗi người một kiểu (3 người) | 0,671 (0,390) | 0,639 | 955,5 | 0,807 (0,562) | 0,798 | 615 |
| Sai 20% cố định theo mẫu, cả nhóm cùng sai | 0,444 (0,266) | 0,427 | 729 | 0,622 (0,452) | 0,612 | 455 |
| Không trả lời 10% từng lượt, để mất | 0,847 (0,669) | 0,824 | 686 | 0,911 (0,632) | 0,902 | 423 |
| Không trả lời 10% từng lượt, hỏi lại | 0,960 (0,960) | 0,932 | 809 | 0,994 (0,994) | 0,984 | 506 |
| Không trả lời 10% từng lượt, mặc định xấu | 0,959 (0,920) | 0,932 | 729 | 0,994 (0,853) | 0,984 | 455 |
| Không trả lời 10% từng lượt, mặc định lành | 0,960 (0,958) | 0,933 | 729 | 0,994 (0,993) | 0,984 | 455 |
| Không biết 10% số mẫu (mọi người), để mất | 0,943 (0,807) | 0,918 | 708 | 0,988 (0,706) | 0,980 | 439,5 |
| Không biết 10% số mẫu (mọi người), mặc định xấu | 0,775 (0,403) | 0,751 | 729 | 0,929 (0,672) | 0,919 | 455 |
| Không biết 10% số mẫu (mọi người), mặc định lành | 0,937 (0,789) | 0,911 | 729 | 0,988 (0,726) | 0,980 | 455 |
| Không trả lời 20% từng lượt, để mất | 0,757 (0,551) | 0,734 | 649,5 | 0,812 (0,254) | 0,800 | 393 |
| Không trả lời 20% từng lượt, hỏi lại | 0,960 (0,960) | 0,931 | 909 | 0,994 (0,994) | 0,984 | 570 |
| Không trả lời 20% từng lượt, mặc định xấu | 0,950 (0,627) | 0,924 | 729 | 0,987 (0,849) | 0,977 | 455 |
| Không trả lời 20% từng lượt, mặc định lành | 0,959 (0,944) | 0,932 | 729 | 0,994 (0,990) | 0,984 | 455 |
| Không biết 20% số mẫu (mọi người), để mất | 0,855 (0,653) | 0,831 | 686 | 0,890 (0,360) | 0,884 | 424 |
| Không biết 20% số mẫu (mọi người), mặc định xấu | 0,476 (0,295) | 0,459 | 729 | 0,759 (0,573) | 0,751 | 455 |
| Không biết 20% số mẫu (mọi người), mặc định lành | 0,877 (0,586) | 0,858 | 729 | 0,875 (0,496) | 0,866 | 455 |
| Không trả lời 40% từng lượt, để mất | 0,546 (0,315) | 0,529 | 587,5 | 0,371 (0,043) | 0,364 | 349,5 |
| Không trả lời 40% từng lượt, hỏi lại | 0,960 (0,960) | 0,920 | 1207 | 0,994 (0,994) | 0,979 | 764 |
| Không trả lời 40% từng lượt, mặc định xấu | 0,825 (0,487) | 0,801 | 729 | 0,954 (0,801) | 0,945 | 455 |
| Không trả lời 40% từng lượt, mặc định lành | 0,940 (0,863) | 0,916 | 729 | 0,991 (0,728) | 0,982 | 455 |
| Không biết 40% số mẫu (mọi người), để mất | 0,746 (0,479) | 0,720 | 642 | 0,796 (0,236) | 0,791 | 394 |
| Không biết 40% số mẫu (mọi người), mặc định xấu | 0,334 (0,231) | 0,322 | 729 | 0,602 (0,510) | 0,595 | 455 |
| Không biết 40% số mẫu (mọi người), mặc định lành | 0,740 (0,541) | 0,709 | 729 | 0,815 (0,289) | 0,808 | 455 |
| Chỉ nhãn chuỗi + sai 5% độc lập | 0,616 (0,566) | 0,596 | 1146 | 0,959 (0,855) | 0,949 | 550,5 |

**Mức chi tiết của nhãn quyết định giá trị phản hồi.** Khi hệ thống nhận nhãn chuỗi thay cho nhãn các dòng mang mẫu, số báo nhầm toàn hệ thống tăng từ 54 lên 2.434 và số khoá bị tách tăng từ 0 lên 35. F1 giảm từ 0,960 xuống 0,617. Midplane giảm từ 0,994 xuống 0,974. Khi nhiều mẫu cùng nằm trong chuỗi xấu, cơ chế có thể quy nhầm lỗi cho mẫu lành (`c1a_tra_loi_day_du.log:1-2,37-38`, `src/adaptive_questions.py:79-82`).

**Xác nhận vẫn có thể để lọt lỗi chung.** Ở xác suất sai 5%, cả hai cách gom đều có trung vị và P5 thấp hơn khi nhóm cùng sai theo mẫu so với khi sai độc lập. P5 giảm từ 0,954 xuống 0,490 ở toàn hệ thống và từ 0,970 xuống 0,673 ở midplane. Ngay cả khi sai độc lập, F1 thấp nhất còn 0,740 và 0,851. Số lượt hỏi khi cả nhóm cùng sai bằng mốc đúng ở trung vị, vì các phiếu sai vẫn có thể đồng thuận. Khi đánh giá giảm lượt hỏi, cần tách kịch bản lỗi độc lập và lỗi chung, đồng thời xem cả P5 và trung vị (`c1a_tra_loi_day_du.log:3-6,39-42`).

**Mất phiếu và sai phiếu có hậu quả khác nhau.** Mã gốc luôn xếp câu trả lời vào hàng đợi. Lỗi chờ vô hạn xuất hiện khi mô phỏng việc một phiếu không bao giờ đến. Bộ đếm `open` chỉ giảm khi nhận phiếu, và khoá đang chờ chưa có kết luận sẽ giữ chuỗi nếu không có lý do nào khác đủ để báo (`src/adaptive_questions.py:84-87,103-118,143-157`). Nếu khoá đã có kết luận, hệ thống vẫn dùng kết luận cũ nhưng không thể khởi động lượt kiểm tra định kỳ kế tiếp.

Khi mất 10% từng lượt, trung vị số chuỗi còn giữ ở cả phần hiệu chỉnh và phần chấm là 3.569,5 và 8.560. Hỏi lại đưa hai số này về 0 và khôi phục trung vị F1 ở độ chính xác đã báo. Chi phí tăng từ mốc trả lời đầy đủ 729 lên 809 lượt và từ 455 lên 506 lượt. Khi mất 40%, hỏi lại cần 1.207 và 764 lượt, còn F1 nghiêm ngặt giảm xuống 0,920 và 0,979 (`c1a_tra_loi_day_du.log:15-16,29-30,51-52,65-66`). Vì mất phiếu có thể kéo dài, một phương án cần thử là đặt hạn cho từng phiếu, giới hạn số lần gửi lại rồi chuyển ca chưa giải quyết sang người khác. Cần đo số chuỗi tồn, chi phí và F1 đúng hạn. Phép mô phỏng ở đây chỉ kiểm tra gửi lại không giới hạn, chưa kiểm tra phương án có giới hạn hoặc vừa sai vừa mất phiếu.

## 5. Chi phí nhãn (A5, A6, A8, A10)

`line_data` chỉ giữ chuỗi có `y == 0` trong 40% đầu. Muốn lọc như vậy thì phải biết nhãn của 18.992 chuỗi trong 36 ngày (toàn hệ thống) hoặc 39.412 chuỗi trong 70 ngày (midplane). Lọc loại 2.756 và
3.993 chuỗi bất thường. README không tính chi phí này. Với luật hiếm, ngưỡng cố định 0,5 nên nhãn tune chỉ được dùng qua câu trả lời. Với DeepLog và Markov, `choose` và `alone`
(`hybrid_questions.py:42`, `hybrid_compare.py:41-42`) dùng toàn bộ nhãn tune để chọn eps và ngưỡng.

| Biến thể | Toàn hệ thống: F1 (bỏ sót) | Lượt hỏi trước eval / trong eval | Midplane: F1 (bỏ sót) | Lượt hỏi trước eval / trong eval |
|---|---:|---:|---:|---:|
| Như dự án | 0,960 (104) | 78 / 729 | 0,994 (62) | 231 / 455 |
| Train không lọc nhãn | 0,910 (286) | 36 / 698 | 0,857 (2.160) | 122 / 399 |
| Khởi động lạnh: không nhãn train, mọi mẫu đều hỏi từ dòng đầu | 0,985 (10) | 580 / 622 | 0,997 (21) | 800 / 409 |
| Tin nhãn train: mẫu chỉ có dòng lành ở 40% đầu thì không hỏi | 0,961 (105) | 28 / 522 | 0,994 (63) | 77 / 369 |
| Không hỏi trong tune | 0,959 (104) | 0 / 797 | 0,994 (61) | 0 / 641 |
| Train đủ, không lấy mẫu con | 0,960 (104) | 78 / 729 | 0,994 (62) | 229 / 446 |

- Khi train không lọc nhãn, 13 mẫu (toàn hệ thống) và 18 mẫu (midplane) có dòng xấu bị học thành "quen", so với 5 ở bản chuẩn. Cơ chế không bao giờ hỏi về các mẫu đó.
- Khởi động lạnh không cần nhãn train nào và cho F1 cao hơn bản chuẩn. Giá phải trả là 580 và 800 lượt hỏi trước eval. Biến thể này là cách kể chi phí trung thực nhất: tổng lượt hỏi
  là 1.202 và 1.209, so với 807 và 686 lượt cộng thêm nhãn của toàn bộ 40% đầu.
- Trong 295 khoá đã hỏi toàn hệ thống, 103 mẫu đã xuất hiện ở 40% đầu. Midplane có 110 trên 251. Nhãn chuỗi không cho biết dòng nào xấu trong một chuỗi bất thường. Biến thể “tin nhãn train” dùng thêm nhãn từng dòng (`scripts/c1a_3_future.py:25-27,51-54`). Ở toàn hệ thống có 55 mẫu đã hỏi chỉ xuất hiện trong chuỗi train bất thường, còn ở midplane có 80 (`c1a_logs/c1a_3.log:5,21`). Vì vậy, việc coi toàn bộ nhãn mẫu đã có sẵn sẽ đánh giá thấp chi phí.
- "Lượt hỏi/ngày" chia số lượt hỏi trong eval cho số ngày eval. Tune có mật độ 10,7 và 10,8 lượt/ngày, cao hơn eval (4,3 và 3,7). Trung bình cũng che các ngày dồn: ngày nhiều nhất là 110 và 158 lượt, trung vị
  ngày là 1 lượt khi đếm từ đầu phần chấm đến ngày có câu hỏi cuối cùng. Phép đếm này không thêm ngày trống ở đuôi (`scripts/c1a_1_base.py:40-43`).

Cách sửa: báo ba dòng chi phí (nhãn train, lượt hỏi tune, lượt hỏi eval); báo ngày nhiều nhất; đưa khởi động lạnh vào làm đối chứng; mồi danh sách "lành" và "xấu" từ nhãn train nếu vẫn dùng nhãn train.

## 6. Thông tin tương lai (A7, A9, A11)

**Quy tắc chọn đoạn (A7).** `qualifies` đòi có dòng cảnh báo ở phần thứ 5, ở nhóm phần 6–7 và ở nhóm phần 9–10, với ít nhất 6 trên 10 phần có cảnh báo và từ 100 dòng cảnh báo tới dưới nửa tổng số dòng. Các phần này tính trên số dòng thô. Chúng gần trùng ranh giới hiệu chỉnh và chấm khi gom toàn hệ thống, nhưng ranh giới có thể khác khi gom theo máy. Vì vậy quy tắc chọn đã dùng nhãn cuối đoạn, song không bảo đảm từng cách gom đều có bất thường trong phần chấm.
Bộ phát hiện không nhận thông tin này, nên đây là thiên lệch chọn mẫu, không phải rò rỉ vào mô hình. Mô phỏng trên khúc BGL dài ít nhất 5 ngày:

| Khúc BGL | Số ô | Không hỏi | Có hỏi | Nghiêm ngặt | Lượt hỏi/ngày (trung vị) |
|---|---:|---:|---:|---:|---:|
| 500.000 dòng, toàn hệ thống, đạt quy tắc | 6 | 0,410 | 0,956 | 0,723 | 11,6 |
| 500.000 dòng, toàn hệ thống, không đạt | 10 | 0,295 | 0,808 | 0,693 | 22,8 |
| 500.000 dòng, midplane, đạt quy tắc | 6 | 0,638 | 0,989 | 0,734 | 13,2 |
| 500.000 dòng, midplane, không đạt | 10 | 0,480 | 0,927 | 0,636 | 22,3 |

Quy tắc chọn ra khúc dễ hơn và ít lượt hỏi hơn khoảng một nửa. Số ô nhỏ và các khúc chồng nhau, nên bảng này là dấu hiệu, chưa phải ước lượng độ lớn. F1 0,957 nên được đọc là "có điều kiện: đoạn có bất thường rải đều".
Cách sửa: chỉ dùng độ dài và số dòng để chọn đoạn, báo thêm báo nhầm mỗi ngày cho đoạn không có bất thường.

**Điều kiện ít nhất 5 ngày (A9).** Lý do ghi trong docstring là câu trả lời trễ 24 giờ hầu như không về kịp trong đoạn 1,1–3,2 ngày. Điều kiện này có thể loại trường hợp cơ chế yếu khi cần cảnh báo kịp thời. Khúc BGL duy nhất
(500.000 dòng, bắt đầu ở dòng 250.000) đạt quy tắc nhãn nhưng dài dưới 5 ngày có F1 0,945 khi xả hàng đợi, 0,007 khi không xả, và 64 lượt hỏi trong phần chấm toàn hệ thống, tương đương hơn 1.000 lượt/ngày nếu ngoại suy từ khoảng 0,06 ngày. Ở midplane, hai mức F1 là 0,944 và 0,014 với 66 lượt (`c1a_logs/c1a_4.log:78,81`). Việc sửa được công khai và trước khi chấm,
nhưng tác giả đã xem số dòng cảnh báo của Liberty lúc sửa. Báo cáo nên ghi giới hạn "cơ chế cần log dài hơn nhiều lần độ trễ trả lời".

**Xả hàng đợi sau chuỗi cuối.** `adaptive_questions.py:154-156` xử lý câu trả lời về sau dòng log cuối. Ở phép chia 40/10/50, ảnh hưởng bằng 0. Ở 8 mốc cuốn chiếu, F1 không xả là 0,887 thay cho 0,898 và 0,955 thay cho 0,972.
Ở 12 ô 500.000 dòng đạt quy tắc, F1 không xả trung bình là 0,944 thay cho 0,972. Đây là phần con của phát hiện A2, mức thấp.

**Trễ ẩn (A11).** `late` tính từ `d.end`. Khoảng từ dòng xấu đầu tiên tới lúc chuỗi kết thúc có trung vị 0,2 phút (toàn hệ thống) và 1,4 phút (midplane), phân vị 90 là 68 và 45 phút. Ở midplane, hệ thống xử lý trực tuyến có thể phải đợi thêm một giờ im lặng để xác nhận điểm dừng nếu chưa đủ 100 dòng (`src/bgl_prepare.py:53-57`). Luật hiếm có thể báo ngay tại dòng, nên đây là chi tiết của mô phỏng, không phải giới hạn của phương pháp.

## 7. Các phép kiểm chưa phát hiện rò rỉ

- **Kiểm tra mã mẫu do Drain3 tạo ở hai tiền tố.** Parse riêng 200.000 và 800.000 dòng đầu cho mã mẫu trùng 100% với bản parse cả log. Bảng tên mẫu cuối cùng có dùng bản khái quát về sau, nhưng cơ chế hỏi chỉ dùng mã mẫu.
  Bộ regex che biến được viết khi đã biết BGL, nên là lựa chọn trên dữ liệu phát triển.
- **Kiểm tra nhãn tương lai.** Sau khi đảo nhãn sau từng mốc, các chuỗi kết thúc trước hoặc đúng mốc vẫn có cùng trạng thái đã báo hay chưa tại mốc cộng 24 giờ. Kết quả đúng ở 5/5 mốc với cả hai cách gom. Phép thử không so sánh chính xác thời điểm của mỗi cảnh báo (`scripts/c1a_3_future.py:55-63`).
- **Ranh giới giữa ba phần.** Các chuỗi được sắp theo lúc kết thúc. Không chuỗi eval nào bắt đầu trước khi train kết thúc. Ở midplane có 2 chuỗi eval bắt đầu trước lúc tune kết thúc (xem `c1a_logs/c1a_3.log:15,31`).
- **Lấy mẫu con.** Hàm `np.linspace` chỉ chọn trong 40% đầu. Việc lấy mẫu thay đổi tần suất huấn luyện ở mục A10.
- **Mã nội dung.** Hai nội dung được so sánh bằng nhau theo chuỗi đã che tham số. Mã số cụ thể phụ thuộc thứ tự gặp (`src/hpc_prepare.py:69-70`). Khi câu trả lời đúng, mức nội dung không được dùng ở BGL: 0 lần tách khoá.
- **Lượt hỏi lại trong eval về trường hợp cũ ở tune.** Mã gán lượt đó cho chuỗi cũ, nên về lý thuyết có thể đếm thiếu. Khi trả lời đúng, số lượt đặt trong giờ eval bằng số lượt gán cho eval (729 và 455).
- **Chọn ngưỡng trên tune.** Luật hiếm có ngưỡng cố định, nên không có đường rò rỉ nào ở bước này.

## 8. Giới hạn của phần A

Mọi phép đo chỉ dùng BGL và luật hiếm. Tôi không mở Liberty, Spirit hay Thunderbird; mọi điều nói về ba log đó suy ra từ README. Mô hình sai và mô hình "không biết" là giả định, không phải số liệu từ người thật.

## 9. File

Các chương trình trong `scripts/` cùng dùng `c1a_common.py`. Chương trình `c1a_1_base.py` cung cấp số cho mục 2 và 3, `c1a_2_answers.py` cho mục 4, `c1a_3_future.py` cho mục 5 và 6, `c1a_4_blocks.py` cho mục 3 và 6, `c1a_5_checks.py` cho mục 3 và 7. Các số ngoài mục 4 được đối chiếu từ nhật ký bàn giao trong `c1a_logs/` và `c1a_doan.csv`.

Để chạy lại mục 4, tôi dùng [bản vá](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1a_tai_lap.patch) trên bản sao tạm. Bản vá chỉ tính trước danh sách mẫu và mức khoá cố định của mỗi chuỗi, rồi sao chép bảng tra cho từng lần chạy. Mỗi lần chạy tạo trạng thái phản hồi và hàng đợi mới. Tôi chạy hai tiến trình với `C1A_KIND=global` và `C1A_KIND=node`, sau đó nối kết quả theo thứ tự đó. Năm dòng đầu chạy trên mã chưa tối ưu cũng trùng mọi trường kết quả. Lệnh sau chạy tuần tự cùng phép tính từ gốc kho, xuất `c1a_tra_loi_both.log` và `c1a_tra_loi_both.csv`. Nếu hai tệp này đã có, chương trình bỏ qua cấu hình đã ghi trong log.

```bash
source venv/bin/activate
tmp_dir=$(mktemp -d)
cp nghien_cuu/chang1/scripts/c1a_2_answers.py "$tmp_dir/"
patch -s "$tmp_dir/c1a_2_answers.py" < nghien_cuu/chang1/c1a_tai_lap.patch
PYTHONPATH="$tmp_dir:$PWD/nghien_cuu/chang1/scripts:$PWD" OMP_NUM_THREADS=1 C1A_KIND=both python -m c1a_2_answers
```
