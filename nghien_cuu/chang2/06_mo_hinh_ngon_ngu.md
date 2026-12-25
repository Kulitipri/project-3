# Mô hình ngôn ngữ lớn trong phân tích log và người trả lời

Mô hình ngôn ngữ lớn (LLM) có thể đóng vai trò bộ phát hiện, nguồn nhãn hoặc người điều tra. Ba vai trò này đòi hỏi cách tính chi phí khác nhau. Tôi đọc [Photon](00_photon.md) trước và dùng hai chiều trích dẫn để đối chiếu với các công trình sau.

## Một tiền lệ gần về hỏi chuyên gia

**Jinyang Liu, Junjie Huang, Yintong Huo, Zhihan Jiang, Jiazhen Gu, Zhuangbin Chen, Cong Feng, Minzhi Yan và Michael R. Lyu (2023)**, [Log-based Anomaly Detection based on EVT Theory with feedback](https://arxiv.org/pdf/2306.05032), arXiv v2. Tôi đọc toàn văn. [Trang tóm tắt](https://arxiv.org/abs/2306.05032) dùng tên SeaLog. Nội dung PDF dùng ScaleAD và một số hình vẫn ghi SeaLog. Tôi tính là một nguồn.

Tác giả gom dòng vào cụm trên cây tiền tố, dùng lý thuyết giá trị cực trị để phát hiện tần suất thấp, rồi hỏi nếu điểm vượt ngưỡng. Mục 3.3 lưu nhãn và độ tin cậy trong cụm, phối hợp với điểm máy và chia sẻ qua kho tri thức giữa các máy. Mục 4.2 dùng nhãn lúc huấn luyện và dừng hỏi lúc chấm. Mục 4.3 đánh giá các đoạn nối tiếp. Mục 4.4 thay ngưỡng và đo số lượt cùng F1, dùng cửa sổ một giờ trên BGL. Phần văn bản vừa nói tăng ngưỡng sẽ hỏi ít hơn, vừa gán trường hợp không hỏi cho ngưỡng 0, trái với bất đẳng thức mục 3.3. Vì thế tôi không lấy mốc này làm tham số. Mục 4.6 so ChatGPT với nhãn kỹ sư trên 200 dòng công nghiệp, F1 là 0,816.

Tôi suy ra rằng dùng độ hiếm để chọn mẫu hỏi, nhớ phán quyết và vẽ F1 theo chi phí đều đã có tiền lệ. Thí nghiệm 200 dòng không chứng minh tác dụng của việc thay toàn bộ phản hồi BGL bằng ChatGPT. Tôi chưa thấy thử nghiệm hẹn trả lời sau 24 giờ và tính số bất thường muộn trong bài này.

## Trích dẫn đi và đến

**Qingwei Lin, Hongyu Zhang, Jian-Guang Lou, Yu Zhang và Xuewei Chen (2016)**, [Log Clustering based Problem Identification for Online Service Systems](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/07/ICSE-2016-2-Log-Clustering-based-Problem-Identification-for-Online-Service-Systems.pdf), ICSE Companion. Tôi đọc tóm tắt và phần mở đầu của nguồn số 19 trong ScaleAD. LogCluster chọn chuỗi đại diện chưa có trong kho tri thức để kỹ sư xem. Tôi suy ra đây là tiền lệ của giảm số lần xem bằng trí nhớ nhóm, với đơn vị là chuỗi đại diện.

**Ali Habibzadeh, Farid Feyzi và Reza Ebrahimi Atani (2025)**, [Large Language Models for Security Operations Centers: A Comprehensive Survey](https://arxiv.org/abs/2509.10858), arXiv. Tôi đọc tóm tắt và kiểm [trang 55](https://arxiv.org/pdf/2509.10858#page=55) có dẫn 2306.05032. Bài tổng thuật phân tích log và phân luồng cảnh báo khi chuyên gia có hạn. Đây là dấu vết trích dẫn sau ScaleAD, không phải lần tái lập độc lập.

**Wei Guan, Jian Cao, Shiyou Qian, Jianqi Gao và Chun Ouyang (2024)**, [LogLLM: Log-based Anomaly Detection Using Large Language Models](https://arxiv.org/abs/2411.08561), bản thảo arXiv, bản cập nhật 2026. Tôi đọc tóm tắt của nguồn số 8 trong Photon. Nhóm tác giả phối hợp bộ mã hoá dòng với bộ giải mã chuỗi và dùng biểu thức chính quy tiền xử lý. Tôi suy ra rằng thay cách che số có thể thay luôn số mẫu phải hỏi, nên phải cố định bộ tách mẫu trong phép so sánh chính sách.

**Chiming Duan, Minghua He, Pei Xiao, Tong Jia, Xin Zhang, Zhewei Zhong, Xiang Luo, Yan Niu, Lingzhe Zhang, Yifan Wu, Siyu Yu, Weijie Hong, Ying Li và Gang Huang (2025)**, [LogAction: Consistent Cross-system Anomaly Detection through Logs via Active Domain Adaptation](https://arxiv.org/abs/2510.03288), ASE. Tôi đọc tóm tắt của nguồn số 10 trong Photon. Tác giả lấy mẫu dựa trên năng lượng tự do và độ bất định để xin nhãn ở hệ thống đích. Tôi suy ra rằng tỉ lệ cửa sổ có nhãn và số phán quyết về mẫu chưa thể đổi trực tiếp cho nhau.

Tôi tìm chiều trích dẫn đến Photon qua tiêu đề, mã 2612.04258 và tên tác giả. Các kết quả kiểm được gồm kho mã, thẻ mô hình và giới thiệu của chính tác giả. Tôi chưa xác minh được bài độc lập nào dẫn Photon. Không thể kết luận rằng không tồn tại bài như vậy.
