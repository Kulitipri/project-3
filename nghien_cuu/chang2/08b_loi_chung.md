# Khi nhiều người cùng mắc một lỗi

**Hui Wen Goh và Jonas Mueller, 2023**, [ActiveLab: Active Learning with Re-Labeling by Multiple Annotators](https://arxiv.org/abs/2301.11856), arXiv. Tôi đọc tóm tắt. Tác giả học cách chọn giữa gán nhãn điểm mới và gán lại điểm cũ khi có nhiều người không hoàn hảo. Tôi suy ra rằng thêm người có chi phí cơ hội vì cùng lượt đó có thể dùng để kiểm một mẫu chưa biết.

**Arseniy Shishaev và Nicolò Magnante, 2026**, [Superlog Photon 1.0: Matching Frontier LLM Accuracy in Log Anomaly Detection at 65,000× Lower Latency on CPU](https://arxiv.org/pdf/2612.04258), arXiv. Tôi đọc toàn văn. Mục 6.2 đảo ngẫu nhiên các phán quyết, gồm trường hợp hai chiều sai có xác suất khác nhau. Tôi suy ra rằng khi chỉ hỏi một lần và ghi nhớ, một lỗi ngẫu nhiên ban đầu cũng tạo lỗi kéo dài. Khi có hỏi lại, cần tách việc nhầm từng lần khỏi việc cả nhóm hiểu sai một loại log.

**Alexander Ratner, Stephen H. Bach, Henry Ehrenberg, Jason Fries, Sen Wu và Christopher Ré, 2017**, [Snorkel: Rapid Training Data Creation with Weak Supervision](https://arxiv.org/abs/1711.10160), arXiv. Tôi đọc tóm tắt. Tác giả mô hình hoá các nguồn quy tắc có thể phụ thuộc. Tôi dùng liên hệ này để lập phép thử lỗi chung, không coi bài là bằng chứng đo trực tiếp người vận hành BGL.

Cụ thể, nếu mỗi người sai độc lập với xác suất p và hỏi thêm người thứ ba khi hai người đầu bất đồng, xác suất đa số sai là 3p²(1 − p) + p³. Khi p bằng 0,05, xác suất này bằng 0,00725. Nếu cả nhóm luôn cùng sai với xác suất 0,05 theo mẫu, đa số vẫn sai với xác suất 0,05. Đây là tính xác suất cho một câu hỏi nhị phân, không dự đoán F1 vì mỗi mẫu ảnh hưởng tới số chuỗi khác nhau.
