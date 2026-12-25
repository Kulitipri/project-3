# Nhãn gián tiếp và giới hạn của việc dùng lại nhãn

Giám sát yếu (weak supervision) dùng các nguồn nhãn không hoàn hảo hoặc ở mức tổng hợp để học quyết định chi tiết hơn.

**Alexander Ratner, Stephen H. Bach, Henry Ehrenberg, Jason Fries, Sen Wu và Christopher Ré (2017)**, [Snorkel: Rapid Training Data Creation with Weak Supervision](https://arxiv.org/abs/1711.10160), bản thảo arXiv. Tôi đọc tóm tắt. Tác giả mô tả các hàm gán nhãn theo luật, có độ chính xác và độ phụ thuộc chưa biết, rồi kết hợp đầu ra để giảm nhiễu. Tôi suy ra rằng nhiều người cùng dựa vào một quy tắc có thể mắc cùng lỗi. Biểu quyết nhiều lần khi đó không tương đương với thêm nhiều bằng chứng độc lập.

**Thorsten Wittkopp, Philipp Wiesner, Dominik Scheinert và Alexander Acker (2021)**, [LogLAB: Attention-Based Labeling of Log Data Anomalies via Weak Supervision](https://arxiv.org/abs/2111.01657), ICSOC. Tôi đọc tóm tắt. Nhóm tác giả dùng khoảng thời gian ước lượng có sự cố để tạo nhãn dòng sau sự kiện qua mô hình chú ý, tức mô hình học trọng số của các phần tử. Tôi suy ra rằng biết một chuỗi chứa lỗi chưa đủ xác định dòng nào gây lỗi. Ngược lại, theo định nghĩa nhãn của kho, một chuỗi lành xác nhận mọi dòng của chính chuỗi đó đều lành. Suy rộng sang những lần xuất hiện mới vẫn cần kiểm tra vì một mẫu có thể lẫn nhãn.
