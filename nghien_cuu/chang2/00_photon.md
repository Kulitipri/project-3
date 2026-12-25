# Đối chứng gần nhất và khả năng tái lập

Tôi đã mở và đọc toàn văn tám trang [Superlog Photon 1.0: Matching Frontier LLM Accuracy in Log Anomaly Detection at 65,000× Lower Latency on CPU](https://arxiv.org/pdf/2612.04258) của Arseniy Shishaev và Nicolò Magnante, bản thảo arXiv v1 ngày 02/12/2026. Tôi cũng kiểm mã chấm, kho trọng số và [bài giới thiệu của nhóm tác giả](https://superlog.sh/blog/introducing-photon). Tôi chưa chạy Photon.

## Bài báo kết luận gì?

Mục 2.1 chấm từng cửa sổ 100 dòng ngay từ đầu. Hệ thống báo trước, chỉ hỏi về mẫu đáng ngờ chưa có phán quyết và ghi nhớ câu trả lời. Điều này khác với đối chứng hỏi tất cả mẫu mới. Mục 4 dùng bộ mã hoá văn bản huấn luyện trên ba hệ thống còn lại, cập nhật bộ phân loại tuyến tính từ phản hồi, so sánh với các mẫu gần và tăng điểm khi có lặp dồn. Tín hiệu lặp tác động lên quyết định báo, không kích hoạt lịch xác nhận theo cấp số nhân.

Bảng 2–3 ghi tổng số lượt trên bốn hệ thống giảm từ 6.011 xuống 152, F1 trung bình tương ứng xấp xỉ 0,999 và 0,9894. Chỉ riêng BGL có 74 lượt và F1 0,9751. Tỉ lệ bắt ở lần đầu có trọng số trên Thunderbird chỉ 0,0016 dù F1 là 0,9956. Bảng 5 cho F1 trung bình 0,8598 khi đảo độc lập 5% câu trả lời qua năm hạt giống. Mục 6.2 cho riêng BGL là 0,8078 ± 0,2281. Tác giả đề nghị giới hạn thời gian ghi nhớ hoặc đòi nhiều xác nhận cho mẫu có lưu lượng lớn. Bài chưa chứng minh hiệu quả của đề nghị đó.

## Tôi kiểm được gì từ mã?

[Kho GitHub](https://github.com/superloglabs/photon) công bố mã chạy và mã tái lập. [Thẻ mô hình](https://huggingface.co/superloglabs/photon-1.0) liệt kê bốn bộ trọng số `reproduction/loo_target_*.safetensors`, mỗi bộ loại một hệ thống khi huấn luyện. Mô hình mặc định đã học cả bốn hệ thống. Nếu so trên BGL cần dùng bộ loại BGL và xem đây là đối chứng có thêm dữ liệu nguồn. Theo ràng buộc nghiên cứu này, không dùng các trọng số đã học từ ba hệ kia để chọn chính sách.

[verify_loo.py](https://github.com/superloglabs/photon/blob/main/reproduction/verify_loo.py#L60-L80) gọi bộ chấm theo luồng. [evaluator.py, dòng 48–56](https://github.com/superloglabs/photon/blob/main/reproduction/photon_repro/evaluator.py#L48-L56) gán nhãn mẫu theo đa số nghiêm ngặt trên **toàn tập**. [Dòng 119–168](https://github.com/superloglabs/photon/blob/main/reproduction/photon_repro/evaluator.py#L119-L168) lấy dự đoán trước, cập nhật ngay trong vòng xử lý cùng cửa sổ. Giao thức này không mô phỏng trả lời chậm 24 giờ. Thời gian trên CPU đo chi phí tính toán. Với mẫu lẫn nhãn, người trả lời giả lập có thể biết cả phần tương lai, dù mô hình chỉ nhận câu trả lời sau dự đoán. Tôi chưa định lượng tác động này.

## Hệ quả cho thí nghiệm

Con số 152 không phải số lượt mỗi ngày. Bảng 1 và bảng 3 cũng dùng cách che số khác nhau, vì thế không nên cộng số mẫu ở bảng 1 để suy ra mẫu số bảng 3. Muốn so trực tiếp, cần đồng nhất phân đoạn, cách tách mẫu, thời điểm chấm, thông tin được phép trả lời và đồng hồ trả lời, rồi đo lại cả hai bên. Có thể giữ nguyên điểm Photon và thay bộ chấm bằng hàng đợi nhận nhãn của chính trường hợp được hỏi sau 24 giờ. Việc so hai F1 đã công bố không đủ để xếp hạng.
