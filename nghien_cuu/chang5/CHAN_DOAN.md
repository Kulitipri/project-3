# Chẩn đoán sau khi đã xem kết quả

Ở mốc 512 đã khoá, trung vị F1 toàn hệ thống khi sai độc lập giảm xuống 0,5443, trong khi mốc thăm dò 768 cho 0,9551. Tôi kiểm tra giả thuyết sau khi biết hai số này. Khi phiếu giải quyết bất đồng tiêu hết trần, mẫu hiếm chưa kịp hỏi có thể gây nhiều báo giả lặp. Tôi sẽ so các cặp cùng hạt giống ở 512 và 768, đếm mẫu chưa được hỏi lần nào, số chuỗi lành bị báo có ít nhất một mẫu đó và số chuỗi lành được gỡ khi tăng trần. Tôi kiểm hai cách gom trên toàn bộ 200 hạt. Đây là phép giải thích kết quả, không điều chỉnh phương pháp hoặc thay tiêu chí.

## Kết quả kiểm trên cả hai cách gom

Tôi chạy lại 800 tổ hợp (hai trần, hai cách gom, 200 hạt). Bản vá chính có module `src.review_audit` đối chiếu số báo nhầm từng lần với thí nghiệm gốc. Tất cả khớp. [Bảng chi tiết](bgl/diagnosis.csv) và [tổng hợp](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang5/chan_doan.log) cho thấy sự khác biệt nằm ở cách cấp lượt khi luồng kéo dài.

* Với toàn hệ thống, cả 200 lần đều chạm 512 và còn mẫu chưa từng hỏi. Trung vị là 13 mẫu. Trong 384.335 lượt báo giả cộng trên các lần mô phỏng, 322.800 lượt (84,0%) có ít nhất một mẫu như vậy. Khi nâng trần lên 768, cả 200 lần đều còn dư và không còn mẫu chưa hỏi. Trong 350.529 lượt báo giả biến mất, 315.015 (89,9%) từng có mẫu chưa hỏi. Tôi đếm từng chuỗi một lần trong mỗi lần chạy, kể cả khi nhiều mẫu cùng xuất hiện. Đây không phải 350.529 chuỗi khác nhau trong BGL.
* Với midplane, không lần nào chạm 512. Cả hai trần đều cho trung vị 469 phiếu, 47 báo giả và không có mẫu chưa hỏi. Không báo giả nào biến mất khi nâng trần.

Vì mẫu chưa hỏi mặc định luôn gây báo, một mẫu lành lặp nhiều sau khi hết lượt đủ gây ra nhiều báo nhầm. Một chuỗi cũng có thể chứa lý do khác gây báo. Tỉ lệ trên mô tả sự cùng xuất hiện, chưa xác định đóng góp nhân quả độc lập của mỗi mẫu. Trung vị báo giả là 3.086 ở trần 512 và 71 ở trần 768 toàn hệ thống. Việc các trung vị theo cột không cộng lại đúng là bình thường vì chúng có thể đến từ những hạt khác nhau.

## Đề xuất cần kiểm tiếp

Tôi đề xuất tách một quỹ cho phiếu đầu với một quỹ cho xác nhận thay vì mọi lượt cùng tiêu từ một trần theo thứ tự đến. Hệ thống chỉ giải phóng quỹ dành trước theo thời gian đã qua, không dựa trên tần suất hoặc nhãn tương lai. Chi phí thêm gồm hai bộ đếm và hàng đợi xác nhận. Rủi ro là mẫu nguy hiểm phải đợi lâu nếu quỹ xác nhận hết sớm. Phép so nên giữ nguyên trần, ghi số mẫu chưa được hỏi, báo giả lặp trên chúng, số trường hợp chờ xác nhận, F1 đúng hạn và P5 của F1. Cần khoá tỷ lệ chia trước trên dữ liệu phát triển. Tôi chưa thực hiện phép thử này.
