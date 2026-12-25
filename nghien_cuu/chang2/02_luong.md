# Chọn câu hỏi trên luồng khi nhãn đến trễ

Trong học chủ động trên luồng, hệ thống quyết định có xin nhãn khi dữ liệu lần lượt đến. Nếu thời gian chờ dài, các nhãn đang về có thể làm câu hỏi mới trở nên thừa.

**Tuan Pham, Daniel Kottke, Georg Krempl và Bernhard Sick (2022)**, [Stream-based active learning for sliding windows under the influence of verification latency](https://research-portal.uu.nl/ws/files/134657017/s10994_021_06099_z.pdf), Machine Learning 111, 2011–2036. Tôi đọc tóm tắt, phần đặt vấn đề và Hình 1. Tác giả định giá câu hỏi tại thời điểm nhãn có thể về, bỏ dữ liệu sắp rời cửa sổ và mô phỏng những nhãn chưa nhận để tránh hỏi trùng. Tôi suy ra rằng khi chọn người xác nhận, phải tính cả các phiếu đang chờ. Các nhãn dự đoán trong phương pháp này không phải lời xác nhận thật.

**Andrea Castellani, Sebastian Schmitt và Barbara Hammer (2022)**, [Stream-based Active Learning with Verification Latency in Non-stationary Environments](https://arxiv.org/pdf/2204.06822), ICANN. Tôi đọc tóm tắt, phần phương pháp liên quan tới nhãn trễ và mục tài liệu tham khảo. Tác giả dùng nhãn lân cận để ước lượng phản hồi chưa về và phân bổ lại ngân sách khi phân bố thay đổi. Họ dẫn Pham ở tài liệu số 18 và dùng làm mốc. Tôi suy ra rằng nên phân biệt tổng số lượt với trần tải từng ngày. Chính sách có tổng nhỏ vẫn có thể dồn tải vào một ca trực.

Bằng chứng trên đề cập tới quyết định hỏi khi đang chờ nhãn. Trong dự án còn có quyết định riêng về việc phát cảnh báo cho những chuỗi xuất hiện trong thời gian chờ.
