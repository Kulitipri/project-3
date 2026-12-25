# Phản biện độc lập đối với nhãn, đối chứng và đơn vị chấm

Tôi xem lại mã nguồn ở commit `37af1a7`, các bảng đã chạy và các log ở chặng 1. Các đường dẫn bắt đầu bằng `src/` hoặc `outputs/` tính từ gốc kho. Đường dẫn còn lại tính từ thư mục chứa tài liệu này. F1 là trung bình điều hoà của tỷ lệ cảnh báo đúng và tỷ lệ phát hiện bất thường. Phần hiệu chỉnh (tune) đứng trước phần chấm (eval). Mỗi mẫu là một khuôn dòng log mà bộ tách Drain3 nhận diện. Một midplane là nửa tủ máy của hệ thống Blue Gene/L (BGL).

## Kiểm tra bổ sung đã định trước khi tính

Tôi biết điểm tổng hợp của A, B và C. Tôi cố bác bỏ hai diễn giải bằng phép kiểm thăm dò ngay trên BGL ở cấu hình chuẩn 40% huấn luyện, 10% hiệu chỉnh, 50% chấm, luật hiếm, trễ 24 giờ, trả lời đúng. Thứ nhất, tôi so từng phần tử của hai mảng cảnh báo và độ trễ giữa hỏi một lần có gộp và hỏi tự điều chỉnh. Tôi tách riêng hai phần của luồng, báo số chuỗi khác nhau và chênh lệch độ trễ lớn nhất. Thứ hai, tôi kiểm liệu thay đổi cách đếm có đảo chiều hiệu F1 sự cố. Tôi yêu cầu đợt lỗi được phát hiện nhờ chính mẫu xấu, đồng thời chỉ đếm đợt báo giả ở mẫu có thể gây báo. Tôi dùng khoảng cách tối đa một giờ như phần C, trên cả hai cách gom. Khi không hỏi, mọi mẫu hiếm là lý do. Khi hỏi, nếu không có lần đổi kết luận hoặc tách khoá, mẫu có thể gây báo khi mới được hỏi lần đầu hoặc khi câu trả lời đầu là xấu. Phép kiểm này cho phép nhiều lý do cùng giải thích một chuỗi được báo sau khi nhận hết phản hồi. Nó chưa định danh sự cố theo nguyên nhân kỹ thuật. Tôi kiểm điều kiện không đổi kết luận trước khi áp dụng.

## Điều thay đổi sau khi phản biện

**Không thể suy ra rằng cơ chế hỏi làm bỏ sót thêm hàng chục nguyên nhân lỗi.** Ở phần C, một đợt được tính là phát hiện khi bất cứ mẫu nào làm chuỗi chứa nó bị báo. Phép chấm đó phù hợp với người trực đọc lại cả chuỗi. Tôi thay điều kiện bằng việc chính mẫu mang dòng xấu phải có khả năng gây báo. Kết quả thay đổi rõ nhất ở đối chứng không hỏi, vì cách này báo nhiều chuỗi có cả mẫu hiếm lành và mẫu quen xấu. Xem `scripts/c1c_extra.py:11–17`, `c1c_logs/incident.log:9,16,26,33`, [mã kiểm tra](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1d.patch) dòng 27–53 và [kết quả](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1d.log) dòng 3–4, 8–9.

| Phạm vi và cách hỏi | Bỏ sót khi chỉ cần báo cùng chuỗi | Bỏ sót khi yêu cầu đúng mẫu | Đợt báo giả theo mẫu có thể gây báo | F1 khi yêu cầu đúng mẫu |
|---|---:|---:|---:|---:|
| Toàn hệ thống, không hỏi | 3/816 | 134/816 | 2.769 | 0,320 |
| Toàn hệ thống, tự điều chỉnh | 74/816 | 135/816 | 81 | 0,863 |
| Midplane, không hỏi | 2/575 | 94/575 | 2.161 | 0,299 |
| Midplane, tự điều chỉnh | 37/575 | 94/575 | 58 | 0,864 |

Với cách chấm thứ hai, phần tăng F1 đến từ giảm báo giả. Số đợt bỏ sót chỉ tăng một ở toàn hệ thống và giữ nguyên ở midplane. Cả hai cách vẫn đếm đợt báo giả trên chuỗi lành, nên có thể bỏ qua lý do sai đi kèm lỗi thật trong cùng chuỗi. Phép kiểm đã xác nhận hợp của các lý do khớp với toàn bộ mảng cảnh báo eval. Việc gán lý do bằng kết luận đầu chỉ hợp lệ ở hai luồng kiểm tra này, khi không có trường hợp thay đổi kết luận. Khi có nhiễu cần lưu lý do có hiệu lực theo từng thời điểm.

**Hai chính sách cho cùng cảnh báo nhưng thời điểm có thể khác.** Hỏi một lần có gộp (A3 trong phần B) và tự điều chỉnh (A4 trong phần B) có cùng từng quyết định trên cả hai luồng và cả tune lẫn eval. Duy nhất chuỗi midplane số 78.733, đánh số từ 0, khác độ trễ. Sau khi khoá 348 được xác nhận lành, cơ chế tự điều chỉnh đợi khoá 350 đến giây 84.301 dù khoá 352 đã trả lời xấu ở giây 82.087. Chuỗi này bị chậm thêm 2.214 giây, tức 36 phút 54 giây. Cả hai cách đều báo muộn nên chỉ số đúng hạn theo mốc 0 giờ cũng không phân biệt được. Xem `c1d.log:1–2,5–7`, `src/adaptive_questions.py:108–111,135–141` và `src/feedback_novelty.py:230–264`.

## Đối chiếu từng nhận định về nhãn và thời gian

Các mã A1 đến A11 dưới đây chỉ các dòng trong bảng phát hiện của [phần nhãn](A_nhan_va_tuong_lai.md), không phải tên chính sách trong phần B. Tôi đối chiếu đủ 72 hàng dữ liệu ở `c1a_tra_loi.csv:2–73` với mục 4, gồm F1, phân vị 5 khi có nhiễu, F1 nghiêm ngặt và lượt hỏi. Bảng khớp sau làm tròn, tổng số lần mô phỏng là 2.724. Tôi kiểm tra đầu ra và mã tính, không chạy lại toàn bộ 2.724 lượt.

| Điểm | Kết quả cố bác bỏ |
|---|---|
| A1. Nguồn nhãn | Cùng một cột nhãn được gộp theo mẫu để trả lời và theo chuỗi để chấm. Hai phép gộp có thể khác nhau. Việc này tạo điều kiện thuận lợi cho mô phỏng, nhưng mã vẫn chờ đến hạn mới nhận phản hồi. Tỷ lệ 99,932% dùng đa số của toàn log, trong khi dùng lần đầu chỉ khớp 99,779%. Xem `src/bgl_prepare.py:58`, `src/adaptive_questions.py:79–87,145–149`, `c1a_logs/c1a_1.log:2–12`. |
| A2. Báo muộn | Phép tính F1 sau khi nhận hết phản hồi hợp lệ nếu mục tiêu là phân loại hồi cứu. Để đo trực ca phải coi chuỗi xấu báo muộn là bỏ sót và giữ báo giả muộn như `scripts/c1a_common.py:104–114`. Phần C ở `scripts/c1c_base.py:34–35` bỏ cả báo giả muộn. Hai số trùng với đáp án chuẩn ở đây, không bảo đảm trùng khi có nhiễu. Tập 12 ô chỉ phản ánh các đoạn ngắn chồng nhau đã qua lọc, xem `scripts/c1a_4_blocks.py:8–20` và `c1a_logs/c1a_5.log:4–5`. |
| A3. Mất phiếu | Mã gốc luôn lập lịch phản hồi, nên treo khoá chỉ xảy ra khi chủ động mô phỏng mất phiếu. Nếu mất lúc hỏi lại, khoá có thể tiếp tục dùng kết luận cũ, còn bộ đếm mở chặn các lần hỏi sau. Nếu mất lúc đầu, chuỗi chờ có thể treo. Con số 3.569,5 là trung vị số chuỗi còn giữ trên cả tune và eval, gồm cả chuỗi lành. Hỏi lại không giới hạn chỉ thích hợp khi xác suất nhận được phản hồi vẫn dương. Xem `src/adaptive_questions.py:84–87,103–118`, `scripts/c1a_common.py:46–76`, `scripts/c1a_2_answers.py:26–34`, `c1a_tra_loi_day_du.log:15–16`. |
| A4. Sai theo mẫu | Lặp sai trên cùng trường hợp khác với cả nhóm hiểu sai một mẫu. Khi mọi người sai giống nhau, hỏi thêm cùng nguồn không khắc phục được lỗi. Phân vị 5 là mức ở đuôi thấp của các lần chạy. Với sai độc lập 5%, thay 40 hạt giống từ 0–39 sang 42–81 làm phân vị này đổi từ 0,954 sang 0,915 và từ 0,970 sang 0,853. Xem `scripts/c1a_common.py:87–101`, `c1a_tra_loi_day_du.log:3–6,39–42`, `c1c_logs/recheck.log:1,5`. |
| A5. Chi phí lọc train | Mã cần nhãn để chọn chuỗi huấn luyện lành. Việc đã có nhãn tự động hoặc nhãn nghiệp vụ có thể khiến chi phí bổ sung thấp. Không thể quy mỗi chuỗi thành một lượt người trả lời. Hai số midplane 0,857 và 0,8513 khi bỏ lọc đều đúng vì A giới hạn 20.000 chuỗi, C lấy toàn bộ. Xem `src/feedback_novelty.py:91–97`, `scripts/c1a_3_future.py:39–45`, `scripts/c1c_variants.py:43–48`, `c1a_logs/c1a_3.log:23`, `c1c_logs/variants.log:17`. |
| A6. Chi phí tune | Số lượt mỗi ngày eval phản ánh giai đoạn sau khởi động. Với trả lời đúng, không có chênh lệch giữa thời điểm và chuỗi tính phí ở hai luồng này. Tổng vòng đời vẫn phải cộng 78 hoặc 231 lượt. Khi có nhiễu, phát sinh lượt làm rõ liên quan tới chuỗi đã qua. Xem `c1c_logs/base.log:1–4,12–15` và `scripts/c1c_test_bugs.py:65–72`. |
| A7. Chọn đoạn qua nhãn | Mã chọn đoạn nhìn nhãn cuối đoạn. Không có bằng chứng quyết định trong luồng nhìn trước nhãn qua đường này. Các khối được chọn có F1 tuyệt đối cao hơn, trong khi chênh lệch so với không hỏi có thể nhỏ hơn. Xem `src/hpc_prepare.py:27–30,47–66`, `c1a_logs/c1a_4.log:77–82`, `c1c_logs/blocks.log:56–75`. |
| A8. Tận dụng nhãn sẵn có | Bỏ qua mẫu chỉ từng có dòng lành cần cả nhãn dòng trong chuỗi xấu. Chính sách chỉ dựa vào chuỗi lành có thể coi nhầm mẫu lẫn nhãn là lành. Việc bỏ hẳn một mẫu còn tước cơ hội phát hiện khi nó đổi nghĩa. Xem `scripts/c1a_3_future.py:25–27,51–54`, `scripts/c1b_cuon_chieu.py:13–22,45–53` và `c1a_logs/c1a_3.log:13,29`. |
| A9. Điều kiện năm ngày | Nhóm đã công bố việc sửa trước khi chấm. Khoảng năm ngày tính cho cả đoạn, nên không bảo đảm thời gian chấm đủ dài. Ngay khối 500.000 dòng số 7 có phần chấm toàn hệ thống chỉ 0,944 ngày. Một khối bị loại chưa đủ để quy toàn bộ mức tăng cho thay đổi này. Xem `src/hybrid_compare.py:6–9`, `scripts/c1c_extra.py:22–33`, `c1c_logs/extra.log:42`. |
| A10. Lấy mẫu con | Chỉ midplane chạm giới hạn 20.000 chuỗi trong phép chia chính. Bỏ giới hạn giảm chín lượt chấm và hai lượt hiệu chỉnh, nhưng chỉ đổi F1 từ 0,9940 lên 0,9942. Lấy mẫu con là đánh đổi chi phí với độ phủ, chưa thấy dùng tương lai ở bước này. Xem `c1a_logs/c1a_3.log:3–5,19–22,26`, `c1c_logs/variants.log:11–16`. |
| A11. Trễ ẩn | Thời gian từ dòng xấu đầu tới cuối chuỗi và thời gian xác nhận đã hết phiên là hai khoảng khác nhau. Phiên đủ 100 dòng không đợi khoảng nghỉ. Phiên cuối luồng có thể đóng theo quy tắc dừng thu. Không thể cộng mặc định một giờ cho mọi chuỗi. Xem `src/bgl_prepare.py:45–59`, `scripts/c1a_3_future.py:65–69`, `c1a_logs/c1a_3.log:16,32`. |

## Những giới hạn còn lại của phần đối chứng và thống kê

**Phản hồi và gộp có tương tác.** Bốn ô luôn báo, im sau lần đầu, hỏi không gộp và hỏi có gộp cho phép phân rã số học ở đáp án hoàn hảo. Cơ chế hoán đổi nhãn giữ số lượt hỏi nhưng không khống chế số chuỗi phát cảnh báo. Nó không xác định được mức sai tối đa để gộp vẫn có lợi. Mốc “không nhận phản hồi” cũng khác trường hợp chỉ mất ngẫu nhiên một số phiếu. Xem `scripts/c1b_run.py:57–68,170–177` và `scripts/c1b_common.py:95–135`.

**Ngân sách bằng nhau chưa đồng nghĩa công sức như nhau.** R1 chọn ngẫu nhiên lần xuất hiện của mẫu hiếm, R2 chọn chuỗi rồi tính một lượt dù biết nhiều nhãn. R2b còn dùng nhãn cho mẫu quen. Kết quả khoảng phân vị ở `c1b_ci.patch:141–159` và `c1b_ci.log:1–4` khắc phục việc chỉ lấy một lần ngẫu nhiên gần trung vị. Khoảng này điều kiện trên một lịch sử cụ thể với các ngày được lấy lại độc lập. Hệ thống thực có thể giữ ký ức xuyên ngày. Mã R2b cập nhật mảng cảnh báo nhưng vẫn giữ độ trễ R2, nên có thể ghi nhận muộn dù một lý do khác đã đủ để báo sớm. Điều này không ảnh hưởng F1 cuối cùng ở phần B, nhưng cần tính lại trước khi dùng R2b cho F1 đúng hạn. Xem `scripts/c1b_run.py:91–133`.

**Các phương án giảm hỏi vẫn là thăm dò.** Đợi lần thứ hai vẫn báo ở lần đầu và khi thực sự hỏi. Cách này có thể sinh thêm cảnh báo giả. Chính sách H1 dùng nhãn dòng lịch sử, còn H1c chỉ dùng các chuỗi lành. Đây là hai mức thông tin khác nhau. Lấy một tập mẫu ngẫu nhiên cần biết tập mẫu toàn luồng trong bản cũ. Kết quả hồi cứu không chứng minh một chính sách trực tuyến tuân thủ ngân sách theo ngày. Xem `scripts/c1b_common.py:99–112`, `scripts/c1b_run.py:134–162` và `scripts/c1b_cuon_chieu.py:13–22,67–80`.

**Có đủ bằng chứng cho 16 ô tăng, chưa đủ cho mọi hệ thống.** Điểm chưa làm tròn của Liberty 9 bác bỏ nghi ngờ có một ô hoà. Mã gốc đã lấy mẫu lại theo đoạn. Tuy nhiên, ở cấp hệ thống, chọn ba lần cùng một hệ có xác suất 1/27 cho mỗi hệ nên hai đầu khoảng 95% chỉ tái hiện hai cực trị. Kiểm định dấu hai phía trên ba hệ cho 0,25 nếu coi dấu độc lập và đồng xác suất. Tách các cách gom thành 16 thử nghiệm độc lập sẽ phóng đại mức chắc chắn. Xem `src/hybrid_compare.py:79–88`, `c1c_logs/exact.log:3–29`, `c1c_logs/stats.log:19–27,36`.

**Các kiểm thử tình huống xác nhận khả năng xảy ra, không cho biết tần suất.** Hai thử nghiệm về tách khoá dùng hệ số 2 để kích hoạt sớm. Việc phải hỏi lại nội dung và tạo nhiều khoá con là rủi ro chi phí. Chuyển nguyên nhãn nhóm xuống mọi khoá con có thể lan truyền sai. Việc không xét lại trường hợp mới bị kết luận cũ che đi là rủi ro phát hiện thực sự. Các kiểm thử kết thúc khi đủ phiếu chưa bao quát mất phản hồi. Xem `scripts/c1c_test_bugs.py:27–63,80–101` và `c1c_logs/test_bugs.log:1–21`.

**Đề xuất kỹ thuật.** Mỗi lượt hỏi nên lưu thời điểm gửi, thời điểm trả lời và các lý do đang chờ. Mỗi lần phát cảnh báo nên lưu cả lý do có hiệu lực khi phát. Hệ thống có thể đánh thức mọi chuỗi đang chờ một lý do vừa được xác nhận xấu và đặt hạn cho phiếu không đến. Cách này cần bộ nhớ theo số liên kết giữa chuỗi và lý do. Nếu cho phép hỏi lại, cần giới hạn số lần để tránh tăng tải khi cả nhóm không biết. Có thể đánh giá bằng số lượt theo giờ gửi, số chuỗi chờ quá hạn, số đợt đúng mẫu và độ trễ từ dòng lỗi đầu tiên. Các phép kiểm ở đây chưa triển khai thay đổi đó.

## Tái lập

Tôi đã chạy mã dưới dạng module tạm và kiểm tra bản vá bằng `git apply --check`. Từ gốc một bản sao có cả thư mục nghiên cứu và dữ liệu BGL đã chuẩn bị, có thể chạy lại như sau.

```bash
source venv/bin/activate
git apply nghien_cuu/chang1/c1d.patch
python -m nghien_cuu.chang1.scripts.c1d
```
