# Kiểm toán mức tăng F1, thời gian và chi phí

## Giao thức khoá trước khi chạy lại

Đây là kiểm toán thăm dò trên số liệu cũ ở bước 25 và trên BGL, tập log máy tính Blue Gene/L dùng để phát triển. Người kiểm toán đã thấy số tóm tắt trong yêu cầu. Các giả thuyết dưới đây không phải kiểm định xác nhận trên dữ liệu mới. Các đoạn đã chấm của Liberty, Spirit, Thunderbird chỉ đóng góp qua bảng số đã làm tròn ở README. Chúng không được dùng để chọn cấu hình.

1. Tôi dự kiến mức tăng trung bình của F1 sẽ phụ thuộc vào đơn vị lấy mẫu. F1 là trung bình điều hoà giữa tỉ lệ cảnh báo đúng và tỉ lệ bất thường được phát hiện. Tôi lấy F1 có hỏi trừ F1 không hỏi theo từng ô, gộp hai cách gom của một đoạn trước, rồi lấy trung bình đều các đoạn trong từng hệ thống và trung bình đều ba hệ thống. Tôi báo cả khoảng 95% theo phân vị khi lấy mẫu lại có hoàn lại 20.000 lượt với hạt giống 0 ở cấp hệ thống, cấp hệ thống rồi đoạn, cấp đoạn và cấp ô. Hai cấp sau dùng để so độ nhạy. Tôi đối chiếu với kiểm định dấu hai phía ở cấp hệ thống và bỏ lần lượt từng hệ thống.
2. Tôi dự kiến mức phát hiện đợt lỗi khác mức phát hiện chuỗi. Một đợt lỗi đại diện gồm các dòng bất thường cùng mẫu, liên tiếp cách nhau tối đa một giờ. Đợt có ít nhất một chuỗi bị báo là đợt được phát hiện. Tôi tính F1 chính với báo giả gộp theo mẫu hiếm trong chuỗi lành bị báo và cùng ngưỡng một giờ. Tôi kiểm độ nhạy với cách gộp báo giả chỉ theo thời gian, với khoảng cách 10 phút, 6 giờ, 24 giờ, với gộp thêm cụm máy hoặc bỏ qua mẫu, và khi chỉ tính phát hiện đúng lúc kết thúc chuỗi. Tôi cũng kiểm mức chi phối của các mẫu lỗi phổ biến.
3. Tôi dự kiến đếm theo chuỗi và để phản hồi về sau khi hết log có thể che chi phí và độ trễ. Tôi đối chiếu số câu theo lúc hỏi và theo chuỗi, tải mỗi ngày, F1 sau khi chờ hết phản hồi và khi chỉ tính báo ngay, trên toàn BGL và các khối 250.000 hoặc 500.000 dòng theo các chỉ số sẵn có trong script. Tôi so cả các khối vượt và không vượt điều kiện chọn theo nhãn. Tôi dùng các tình huống nhân tạo có sẵn để phân biệt sai lệch có thể xảy ra và tác động thực đo.
4. Tôi dùng đúng cấu hình có sẵn tại `scripts/c1c_common.py`. Chuỗi toàn hệ thống có 100 dòng. Chuỗi theo midplane (một cụm máy) có tối đa 100 dòng, tách sau khoảng nghỉ trên một giờ. 40% chuỗi đầu là phần huấn luyện (train), 10% kế tiếp là phần hiệu chỉnh (tune) và 50% cuối là phần đánh giá (eval). Luật hiếm đếm tối đa 20.000 chuỗi lành trong train và kích hoạt khi mẫu có trong tối đa 5 chuỗi đó. Hai người trả lời sau 24 giờ, hệ thống hỏi lại khi số lần thấy đạt mốc tăng gấp 10. Tôi kiểm giả thuyết hỏi lại cải thiện độ bền so với tắt hỏi lại ở xác suất sai 5%, với 40 hạt giống 42–81, bằng trung bình, trung vị, phân vị 5 và mức thấp nhất của F1. Xác suất lặp lại trạng thái đúng hoặc sai của lần trả lời trước cho cùng trường hợp là 0 hoặc 0,5. Các biến thể khác giữ nguyên danh sách có sẵn tại `scripts/c1c_variants.py`.

**Kiểm tra bổ sung sau khi chạy thống kê.** Bảng README làm tròn hai điểm ở Liberty 9 thành 1,000. Tôi phát hiện máy có sẵn bảng chi tiết `outputs/results/hpc4/hybrid.csv` (dòng 2–3 còn đủ chữ số). Tôi đối chiếu lại dấu và độ lớn của hiệu trên toàn bộ 16 ô bằng bảng kết quả cũ, không chạy lại mô hình trên ba hệ thống này và không dùng số này để chọn phương pháp. Phần đối chiếu này bổ sung cho giao thức trên.

## 1. Ba hệ thống cho ba mức tăng rất khác nhau

Ở bước 25, **F1 tăng trong cả 16 ô**. Số liệu chưa làm tròn cho mức tăng nhỏ nhất là 0,000140 ở Liberty 9 khi gom toàn hệ thống và mức tăng lớn nhất là 0,839635 ở Spirit 12 khi gom theo máy. F1 trung bình tăng từ 0,672681 lên 0,957330. Phép tính trong kho đã lấy mẫu lại theo **tám đoạn**, giữ hai cách gom của một đoạn đi cùng nhau. Kiểm toán tái lập mức tăng 0,284649 với khoảng 95% từ 0,127604 đến 0,469095 qua 5.000 lần lấy mẫu lại. Bản thân con số 16/16 là mô tả chính xác, nhưng hai cách gom chia sẻ dòng log và mức tăng của chúng có hệ số tương quan tuyến tính 0,843 trên tám đoạn. Nguồn là `README.md:837–859`, `src/hybrid_compare.py:79–88`, `c1c_logs/exact.log:1–29` và `c1c_logs/stats.log:41`.

| Đơn vị được lấy mẫu lại từ bảng README | Mức tăng trung bình | Khoảng phân vị 95% |
|---|---:|---:|
| 16 ô, giả sử độc lập để minh họa | 0,285 | 0,160 đến 0,421 |
| 8 đoạn, mỗi đoạn có hai cách gom | 0,285 | 0,126 đến 0,472 |
| 3 hệ thống, trọng số theo số đoạn | 0,285 | 0,027 đến 0,536 |
| 3 hệ thống, trọng số bằng nhau | 0,256 | 0,027 đến 0,536 |
| Hệ thống rồi đoạn, các hệ thống có trọng số bằng nhau | 0,256 | 0,027 đến 0,536 |

Khoảng theo hệ thống cho biết kết quả nhạy tới đâu với ba hệ đã quan sát. Với ba cụm, lấy mẫu lại ở một tầng chỉ có 27 bộ ba có thứ tự. Xác suất chọn lặp ba lần hệ thấp nhất là 1/27 và với hệ cao nhất cũng vậy. Mỗi xác suất đều lớn hơn 2,5%, nên hai đầu khoảng trùng đúng hai cực trị. **Không thể dựa vào khoảng dương này để bảo đảm hiệu quả trên hệ mới.** Ngay cả nếu coi các dấu độc lập và có xác suất hai chiều bằng nhau khi không có lợi ích, kiểm định dấu hai phía cho ba mức tăng dương có xác suất 2/8 = 0,25. Khoảng 95% theo phân phối Student cho ba trung bình hệ thống là −0,385 đến 0,898, cũng phụ thuộc vào giả định phân phối khó kiểm với ba hệ. Các số lấy từ `scripts/c1c_stats.py:15–35`, `c1c_logs/stats.log:18–37`. Dòng 25 của log dùng công thức dấu giả sử cả 16 chênh lệch khác 0 và độc lập, nên không dùng làm bằng chứng với bảng đã làm tròn.

Mức tăng bình quân riêng của Liberty, Spirit và Thunderbird lần lượt là 0,0272, 0,5362 và 0,2048. Spirit đóng góp 70,6% tổng chênh lệch ở bảng đã làm tròn. Khi bỏ từng hệ thống theo thứ tự trên, mức tăng trung bình đều theo hệ thống còn 0,371, 0,116 và 0,282. Trung vị 82 lượt hỏi/ngày là trung vị của **16 tỉ số** đã làm tròn, mỗi tỉ số là số lượt gắn với chuỗi eval chia cho độ dài eval tính bằng ngày. Nếu gộp hai cách gom bằng trung bình trước, trung vị của tám đoạn là 108,75. Cả hai con số đều chưa mô tả đỉnh tải của một ngày trực. Nguồn là `c1c_logs/stats.log:33–36,45–46`, `c1c_logs/exact.log:23–29` và `src/hybrid_compare.py:52–64`.

## 2. Khi đếm theo đợt lỗi, cơ chế hỏi giảm báo giả nhưng bỏ sót nhiều đợt hơn

BGL không có mã sự cố đã được người vận hành xác nhận trong dữ liệu dùng ở đây. Tôi dùng đợt lỗi đại diện đã định nghĩa ở trên. Một chuỗi có thể góp vào nhiều đợt. Đợt được tính là phát hiện khi có bất kỳ chuỗi chứa nó bị báo, dù lý do cảnh báo có thể là một mẫu khác. Tương tự, phép đếm báo giả theo mẫu quy cho **mọi mẫu hiếm** trong chuỗi lành bị báo một lần xuất hiện trước khi gộp thành đợt. Vì thế 54 chuỗi báo giả có thể đóng góp tới 347 đợt theo mẫu. Đây là một cách chấm độ nhạy theo đơn vị sự kiện, không đo trực tiếp số sự cố hoặc phiếu xử lý. Mã nguồn nằm ở `scripts/c1c_extra.py:7–17` và `scripts/c1c_incident.py:40–56`.

| Phạm vi BGL | Chính sách | Số đợt lỗi | Bỏ sót | Tỉ lệ phát hiện | Tỉ lệ phát hiện ngay | Đợt báo giả theo mẫu | F1 đợt |
|---|---|---:|---:|---:|---:|---:|---:|
| Toàn hệ thống | Không hỏi | 816 | 3 | 0,996 | 0,996 | 2.769 | 0,370 |
| Toàn hệ thống | Tự điều chỉnh | 816 | 74 | 0,909 | 0,907 | 347 | 0,779 |
| Midplane | Không hỏi | 575 | 2 | 0,997 | 0,997 | 2.161 | 0,346 |
| Midplane | Tự điều chỉnh | 575 | 37 | 0,936 | 0,929 | 154 | 0,849 |

Một đợt được tính là phát hiện ngay nếu ít nhất một chuỗi trong đợt được báo khi chuỗi đó kết thúc. Thước đo này không buộc báo ở dòng đầu của đợt. Với cơ chế tự điều chỉnh, riêng mẫu 21 (`machine check <*>`) chiếm 71/74 và 35/37 đợt bị bỏ sót. Ở cấp chuỗi toàn hệ thống, 77/104 lần bỏ sót có mẫu hiếm lành xuất hiện cạnh mẫu xấu không hiếm và 27 lần không có mẫu hiếm. Ở midplane, hai số tương ứng là 40 và 22. Hỏi đúng về một mẫu hiếm lành chưa đủ để kết luận cả chuỗi lành. Khi loại khỏi phép tính các chuỗi bất thường có mẫu lỗi chủ đạo thuộc năm mẫu phổ biến nhất và giữ nguyên dự đoán, F1 có hỏi còn 0,849 và 0,921. Như vậy lợi ích vẫn còn nhưng độ lớn phụ thuộc vào cơ cấu mẫu. Nguồn là `c1c_logs/extra.log:1–6` và `c1c_logs/incident.log:1–34`.

Nếu chỉ gộp báo giả theo thời điểm kết thúc chuỗi, không phân biệt mẫu báo giả, kết quả thay đổi như sau. Cách này gộp bất đối xứng vì đợt lỗi vẫn chia theo mẫu. Cột trái mỗi cặp cho F1 không hỏi, cột phải cho F1 có hỏi.

| Khoảng ngắt giữa các dòng lỗi cùng mẫu | Toàn hệ thống, không hỏi | Toàn hệ thống, có hỏi | Midplane, không hỏi | Midplane, có hỏi |
|---|---:|---:|---:|---:|
| 10 phút | 0,710 | 0,938 | 0,528 | 0,946 |
| 1 giờ | 0,754 | 0,930 | 0,669 | 0,941 |
| 6 giờ | 0,869 | 0,933 | 0,894 | 0,946 |
| 24 giờ | 0,969 | 0,947 | 0,973 | 0,950 |

Ở khoảng 24 giờ, gộp các báo giả liên tiếp khiến số đợt báo giả của phương pháp không hỏi chỉ còn 24 và 13. Kết quả đổi chiều khi thay đổi quy ước đếm này. Ở một giờ, nếu chia đợt thật theo cả mẫu và midplane thì F1 có hỏi là 0,987 và 0,995. Nếu bỏ qua mẫu ở cả hai vế thì F1 có hỏi là 0,921 và 0,912. Các cách đếm đó dùng các mẫu số khác nhau. Chúng chưa chứng minh có lợi ích trên sự cố thực. Xem `c1c_logs/incident.log:8–14,25–31`. Dù phần mở đầu `scripts/c1c_extra.py` nhắc đến lấy mẫu lại theo ngày, thân script không có phép tính ấy nên ở đây chỉ có ước lượng điểm cho F1 đợt.

## 3. Chi phí dồn vào một số ngày và phản hồi có thể về sau khi log kết thúc

| Phạm vi | Số chuỗi eval | F1 không hỏi | F1 có hỏi | F1 chỉ báo ngay | Báo đúng muộn / tổng báo đúng | Lượt tune + eval | Đỉnh lượt/ngày |
|---|---:|---:|---:|---:|---:|---:|---:|
| Toàn hệ thống | 23.740 | 0,210470 | 0,960181 | 0,933023 | 101 / 1.905 | 78 + 729 | 110 |
| Midplane | 49.266 | 0,449836 | 0,993984 | 0,984382 | 165 / 8.674 | 231 + 455 | 158 |

F1 0,210470 làm tròn bốn chữ số thành 0,2105, còn cắt ở bốn chữ số thì được 0,2104 như mốc bàn giao. Báo ngay ở đây có nghĩa là ngay khi chuỗi kết thúc theo dấu thời gian trong log. Ở các lần bắt đúng muộn, trung vị độ trễ là 22,93 giờ và 23,30 giờ. Năm ngày nhiều câu nhất chiếm 47% và 58% số lượt eval. Một ngày là một khoảng 24 giờ tính từ đầu eval. Đỉnh mỗi giờ là 94 ở cả hai cách gom. Đỉnh giờ và ngày không bị ảnh hưởng bởi việc `scripts/c1c_base.py:22–29` có thể đệm một ngày trống cuối eval hoặc thiếu ngày trống cuối tune. Vì vậy tôi không dùng trung bình trên số ô thời gian do đoạn đó in ra. Nguồn là `c1c_logs/base.log:1–22`.

Các khối BGL dài 250.000 dòng vượt bộ lọc nhãn đạt F1 có hỏi trung bình 0,949 và 0,986, so với 0,696 và 0,856 ở nhóm không vượt bộ lọc nhưng có bất thường trong eval. Tuy nhiên, mức tăng tương ứng chỉ là 0,435 và 0,305 so với 0,472 và 0,489. Với khối 500.000 dòng, kết quả cũng theo hướng này. Mức tăng ở nhóm vượt bộ lọc là 0,523 và 0,373, thấp hơn 0,532 và 0,531. Không có cơ sở nói bộ lọc luôn làm tăng **chênh lệch** F1, dù nó chọn theo nhãn của cả phần sẽ chấm. Mã chọn đoạn là `src/hpc_prepare.py:27–30,47–66`. Phép thử dùng lại mã mẫu từ BGL, thay kích thước khối, bỏ đuôi lẻ và bỏ hai ô không có bất thường trong eval. Vì vậy đây là kiểm tra độ nhạy trên BGL. Xem `scripts/c1c_blocks.py:6–30` và `c1c_logs/blocks.log:56–75`.

Ngay cả khi chỉ giữ các khối BGL dài ít nhất năm ngày và có bất thường trong eval, trung bình của 38 ô là 0,884 nếu chờ hết phản hồi và 0,801 nếu dừng chấm lúc hết log. Tại khối 250.000 dòng đầu tiên, F1 toàn hệ thống giảm từ 0,988 xuống 0,097. Cắt hẳn 24 giờ cuối cho trung bình 0,870 trên 34 ô còn đủ bất thường, nên không thể so trực tiếp với trung bình của 38 ô. Những khối 500.000 dòng dùng lại các dòng của khối 250.000, và hai cách gom dùng chung dòng log. Bộ 38 ô khác bộ 12 ô ở phần kiểm toán nhãn. Dừng ở cuối log vẫn cho phép báo muộn trước thời điểm đó, còn chấm ngay thì loại tất cả cảnh báo muộn. Nguồn là `c1c_logs/extra.log:7–48` và `scripts/c1c_extra.py:21–35`.

## 4. Hỏi lại có lợi khi sai lặp, còn lợi ích khi sai độc lập không đồng đều

Khi mọi câu trả lời đúng, cơ chế hiện tại không tách khoá nào ở cả hai phạm vi. Tắt hỏi lại định kỳ nhưng giữ hai người ở lần đầu bảo toàn F1 và giảm số lượt eval từ 729 xuống 516, từ 455 xuống 298. Khi câu trả lời sai 5%, bảng sau trình bày 40 lần mô phỏng ở mỗi hàng. Phân vị 5 là mức F1 ở khoảng 5% thấp nhất của phân phối thực nghiệm. Cột cuối là số lượt eval trung bình đã làm tròn. Các số nằm trong `c1c_logs/recheck.log:1–8`, `c1c_logs/variants.log:1–21` và `c1c_logs/incident.log:1,17–18,34`.

| Phạm vi | Sai lặp cùng trường hợp | Hỏi lại gấp 10 | F1 trung bình | Trung vị | Phân vị 5 | Thấp nhất | Lượt |
|---|---:|---|---:|---:|---:|---:|---:|
| Toàn hệ thống | 0 | Có | 0,942 | 0,957 | 0,915 | 0,570 | 791 |
| Toàn hệ thống | 0 | Tắt | 0,945 | 0,958 | 0,887 | 0,856 | 541 |
| Toàn hệ thống | 0,5 | Có | 0,864 | 0,925 | 0,561 | 0,502 | 823 |
| Toàn hệ thống | 0,5 | Tắt | 0,809 | 0,893 | 0,388 | 0,293 | 527 |
| Midplane | 0 | Có | 0,982 | 0,994 | 0,853 | 0,843 | 493 |
| Midplane | 0 | Tắt | 0,974 | 0,994 | 0,890 | 0,756 | 312 |
| Midplane | 0,5 | Có | 0,977 | 0,989 | 0,906 | 0,827 | 518 |
| Midplane | 0,5 | Tắt | 0,922 | 0,973 | 0,721 | 0,677 | 305 |

Xác suất 0,5 ở đây là xác suất sao chép trạng thái đúng hoặc sai của lần trước khi gặp lại chính cặp khoá và chuỗi. Cơ chế này vẫn cho phép hai người cùng sai do ngẫu nhiên. Nó khác với tình huống mọi người cùng hiểu sai cố định một mẫu. Khi có sao chép, hỏi lại định kỳ làm phân vị 5 cao hơn 0,173 và 0,185. Khi sai độc lập, phân vị 5 cao hơn 0,028 ở toàn hệ thống nhưng thấp hơn 0,037 ở midplane. Cách phát sinh lỗi theo thứ tự gọi thay đổi khi thêm hoặc bớt câu hỏi, nên cùng hạt giống không bảo đảm mọi trường hợp chung nhận cùng lỗi. Phân vị 5 ở 40 lần chạy rất nhạy với vài lần xấu. Chẳng hạn, 40 hạt 42–81 cho phân vị 5 toàn hệ thống 0,915 khi sai độc lập, trong khi 40 hạt 0–39 ở phần 1A cho 0,954. Không được chọn dãy hạt cho kết quả đẹp hơn. Xem `src/adaptive_questions.py:23–34,84–87`, `scripts/c1c_recheck.py:6–12`, `scripts/c1a_2_answers.py` và `c1a_tra_loi.log`.

Chi phí nhãn train cũng quan trọng. Phần train của hai cách gom gồm lần lượt 16.236 và 35.419 chuỗi lành, cộng thêm 2.756 và 3.993 chuỗi bất thường bị loại trước khi lấy mẫu. Nếu đếm mọi chuỗi train và bỏ lọc nhãn, F1 có hỏi còn 0,9102 và 0,8513. Ở midplane, biến thể này cũng tăng số chuỗi được đếm do bỏ giới hạn 20.000. Đối chứng đếm mọi chuỗi **lành** cho F1 0,9942. Vậy việc lọc có ảnh hưởng đáng kể trong các ca này. Chưa có số liệu quy đổi nhãn đã có thành phút lao động. Tỉ lệ 80,5% chuỗi midplane eval có ít hơn 100 dòng chỉ là chỉ báo gián tiếp về đóng phiên sau khoảng nghỉ, vì đuôi cuối log cũng có thể ngắn. Nguồn là `src/feedback_novelty.py:84–97`, `src/bgl_prepare.py:45–59`, `scripts/c1c_variants.py:43–52` và `c1c_logs/variants.log:3–8,13–19`.

## 5. Tám kiểm thử tái hiện hành vi gì?

Cả tám kiểm thử có sẵn đều đạt. Sáu kiểm thử đầu xác nhận hành vi hiện tại, kể cả hành vi bất lợi. Hai kiểm thử còn lại đặt giới hạn cho kết luận. Xem `c1c_logs/test_bugs.log:1–21`.

| Hành vi đã tái hiện | Bằng chứng và giới hạn |
|---|---|
| Một chuỗi chỉ đợi khoá chưa biết đầu tiên. | `src/adaptive_questions.py:108–111,135–153` và `scripts/c1c_test_bugs.py:17–25` cho thấy chuỗi có hai lý do chờ 23,5 giờ dù 0,5 giờ sau đã đủ thông tin báo. Biến thể xét nhiều khoá trên BGL cho cùng F1 và số chuỗi muộn, tổng số giờ muộn làm tròn ở midplane chỉ giảm từ 3.662 xuống 3.661. |
| Kết luận lành cũ có thể che mất chính trường hợp mới được xác nhận xấu. | `src/adaptive_questions.py:103–111,131–141` chỉ xét lại chuỗi đang giữ. `scripts/c1c_test_bugs.py:27–39` tạo tình huống đổi trạng thái và bỏ sót trên 20 chuỗi. Trong 20 hạt của `scripts/c1c_variants.py:53–61`, trung bình có 0,1 đến 0,8 chuỗi xấu mỗi lần chạy có đa số ít nhất hai phiếu xấu mà vẫn không báo, tính chung tune và eval. |
| Sau khi tách, khoá con khởi đầu với lịch sử rỗng. | `src/adaptive_questions.py:95–102,131–134` và `scripts/c1c_test_bugs.py:41–50` cho thấy bốn lượt mới cho hai nội dung đã gặp. Tự động chuyển phiếu cũ xuống từng nội dung có thể sai nếu một câu cũ nói về cả nhóm. |
| Số khoá con có thể tăng theo số tập con của nội dung. | `src/adaptive_questions.py:71–74` dùng tập mã nội dung, nên bốn nội dung cho tối đa 15 tập khác rỗng. `scripts/c1c_test_bugs.py:52–63` tái hiện ít nhất 14 khoá. Trên BGL khi luôn đúng, cơ chế không tách khoá. |
| Thời điểm phát câu hỏi có thể khác phần dữ liệu được tính phí. | `src/adaptive_questions.py:84–87,126–130` và `scripts/c1c_test_bugs.py:65–72` cho thấy lượt làm rõ gắn với chỉ số chuỗi cũ. BGL trả lời đúng không lệch. Với nhiễu, chênh lệch trung bình là 0,0 đến 0,5 lượt, nhưng `scripts/c1c_variants.py:58–60` tính cả các lượt sau khi hết log vào số lượt kể từ đầu eval. |
| Hệ thống dùng cả phản hồi đến sau khi kết thúc log. | `src/adaptive_questions.py:154–156` và `scripts/c1c_test_bugs.py:74–78` tái hiện trường hợp này. Cách tính hợp lệ nếu chủ động theo dõi thêm sau khi dừng thu log. Nếu dùng cho trực ca, phải công bố riêng kết quả đúng hạn. |
| Khi tất cả phản hồi đều về, các ca đã thử kết thúc. | `scripts/c1c_test_bugs.py:80–101` kiểm 200 luồng ngẫu nhiên và một trường hợp hai người luôn trái nhau. Ba phiếu giải quyết trường hợp sau. Các ca này không kiểm tra mất phản hồi và không bảo đảm mọi luồng đều kết thúc. |

**Đề xuất cho cả lớp lỗi quản lý phản hồi.** Hệ thống nên ghi riêng thời điểm gửi, hạn chờ, thời điểm nhận và quan hệ giữa câu hỏi với mọi chuỗi còn chờ. Khi một kết luận thay đổi, hệ thống có thể đánh giá lại các chuỗi liên quan trong một khoảng lưu đã khoá trước, xử lý phản hồi quá hạn một lần và đếm riêng cảnh báo hồi tố. Bộ nhớ tăng theo số liên kết đang giữ. Lưu ngắn có thể bỏ mất trường hợp đổi trạng thái, lưu dài có thể tăng tải và số cảnh báo hồi tố. Có thể đo đánh đổi bằng số liên kết cực đại, số lượt gửi thực, số đợt bỏ sót và F1 đúng hạn. Đây là đề xuất. Các phép chạy 1C mới kiểm biến thể xét nhiều khoá, chưa triển khai toàn bộ cơ chế này.

## Tái lập

Từ gốc kho `37af1a7`, tôi dùng Python 3.12.14 trong `venv` và hai tệp BGL đã chuẩn bị. Nhật ký `c1c_logs/protocol.log` lưu mã kiểm tra SHA-256 của mười dòng giao thức đầu và các script cũ. Hai module `common` và `incident_fn` chỉ định nghĩa hàm, nên nhật ký của chúng rỗng. Mười module đều kết thúc với mã thoát 0. Có thể chạy lại bằng lệnh dưới đây. Lệnh sau vòng lặp kiểm tra bản vá đối chiếu bổ sung mà không sửa kho.

```bash
source venv/bin/activate
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/nghien_cuu/chang1/scripts:$PWD" OMP_NUM_THREADS=1
for m in common incident_fn stats test_bugs base incident blocks extra recheck variants
do
    python -u -m "c1c_$m" || exit 1
done
git apply --check nghien_cuu/chang1/c1c_exact.patch
```

Nếu có sẵn `outputs/results/hpc4/hybrid.csv`, có thể áp dụng `git apply nghien_cuu/chang1/c1c_exact.patch` trong bản sao làm việc rồi chạy `python -m c1c_exact` với môi trường trên. Tôi đã kiểm tra bản vá bằng `git apply --check` và chạy phần mã bổ sung từ tệp tạm, đối chiếu đầu ra trùng `c1c_logs/exact.log`.
