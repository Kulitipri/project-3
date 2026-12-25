# Nhật ký kiểm tra lặp của A và B

Tôi coi phát hiện là đáng kể nếu làm thay đổi kết luận về chi phí hoặc độ bền, làm đổi đơn vị hay tiêu chí cần chấm, hoặc cho thấy thành phần tưởng mới đã có tiền lệ cụ thể. Tôi kiểm theo các kết luận và nhánh trích dẫn liên quan trực tiếp. Việc không tìm thêm bằng chứng trong hai vòng chỉ áp dụng cho phạm vi này.

## Vòng phát hiện

Phần [phản biện độc lập](chang1/D_phan_bien.md) thay đổi kết luận về đợt bị bỏ sót khi yêu cầu đúng mẫu, chỉ ra độ nhạy với hạt giống và tách chi phí theo giờ gửi. [Tính lại trên 16 ô](chang1/E_kiem_tra_cheo.md) bác bỏ cách hiểu rằng mức tăng ở mọi ô vẫn giữ nếu đòi hỏi báo ngay. [Đọc bài và mã Photon](chang2/00_photon.md) xác nhận có bộ trọng số theo từng hệ thống được giữ lại, phán quyết dựa vào đa số cả tập và không có trễ phản hồi 24 giờ. [ScaleAD](chang2/06_mo_hinh_ngon_ngu.md) đã tính đường đánh đổi theo ngưỡng hỏi. [DeepCASE](chang2/07b_kiem_lai.md) đã xét gộp theo thời gian trong đối chứng. Những kết quả này giới hạn phát biểu về tính mới.

## Tiêu chí hai vòng kiểm sau khi có các phát hiện trên

Ở vòng kế tôi kiểm lại phép tính từ số đếm gốc, dấu tăng ở từng ô và sự khác nhau giữa phép chấm cả chuỗi và đúng mẫu. Tôi tìm tiền lệ sát về chờ xác nhận, trả lời sai, trùng lặp và xác nhận bổ sung. Ở vòng tiếp theo tôi kiểm độ nhạy theo hệ thống, ranh giới thông tin trong các chính sách và phân biệt lịch hỏi theo tần suất với bộ nhớ hết hạn, cụm nhãn lẫn và chuyển quyết định. Nếu thấy bằng chứng làm thay đổi kết luận, tôi bắt đầu đếm lại số vòng ổn định.

## Kiểm tra lại số đếm và phản hồi trễ

Tôi dựng lại F1 từ số báo đúng, báo nhầm và bỏ sót của cả 32 hàng luật hiếm ở bước 25, rồi tính lại F1 nghiêm ngặt từ từng số đếm. Cả 32 giá trị khớp và trung bình nghiêm ngặt vẫn là 0,925959. Bốn điểm F1 tính theo chính mẫu gây báo trong [log độc lập](chang1/c1d.log) khớp công thức hai lần số đợt phát hiện chia tổng số đợt thật, số đợt phát hiện và số đợt báo nhầm. Mỗi cách gom có 1.362 lượt mô phỏng ở mục 4 và không có cặp cấu hình trùng. Tôi cũng chạy 82 kiểm thử nền, tất cả đều đạt. Những kiểm thử này không đo độ tin cậy của nhãn người thật.

Tôi tìm theo cụm từ liên quan đến phản hồi chậm, người xác nhận nhiễu và gộp theo mẫu trong bài báo về log. Tôi đối chiếu lại mục 2.1 và 6.2 của Photon với mã nhận phán quyết, mục 3.3 và 4.4 của ScaleAD với hai bài về độ trễ ở [chủ đề luồng](chang2/02_luong.md). Cả hai công trình về log đều cho lý do phải tách số lần xử lý tự động khỏi thời gian chờ người trả lời. Tôi chưa tìm thấy phép kiểm trùng tổ hợp của dự án.

## Kiểm tra lại theo hệ thống và đơn vị hỏi

Tôi liệt kê cả 27 bộ ba có hoàn lại từ ba trung bình hệ thống chưa làm tròn. Lấy phân vị theo hàm phân phối rời rạc cho [0,027174 đến 0,536175]. Khi bỏ lần lượt Liberty, Spirit, Thunderbird, hai hệ còn lại cho mức tăng trung bình 0,3705, 0,1160, 0,2817. Kết luận về tính phụ thuộc giữa các ô giữ nguyên. Đối chiếu lại `src/feedback_novelty.py:91–97`, `src/adaptive_questions.py:79–111`, `chang1/scripts/c1b_run.py:134–162` xác nhận giới hạn của H1 cần nhãn dòng và việc chọn tập mẫu sau khi nhìn hết luồng. Tính lượt theo thời điểm gửi vẫn cần thiết khi trả lời sai.

Tôi tra thêm các cụm về hỏi lại theo mức tăng tần suất, tách mẫu khi nhãn xung đột, ngân sách chuyển ca và nhiều người gán nhãn. [Hai bài về chuyển ca dưới ngân sách](chang2/04_chuyen_quyet_dinh.md) cùng [bài về cây phân cụm](chang2/01_ngan_sach.md) không thay đổi ranh giới đã nhận diện. Đặc biệt, trang 114 của [luận án Julisch](chang2/07b_kiem_lai.md) nói về tốc độ chung, không trực tiếp mô tả mốc tích luỹ riêng theo mẫu.

## Đối chiếu bổ sung về nhãn lẫn

Tôi quay lại [bảng 72 cấu hình](chang1/c1a_tra_loi.csv) và [hạt giống khác](chang1/c1c_logs/recheck.log). Nhãn sai chung, sao chép cùng ca và đảo ngẫu nhiên từng phiếu là ba giả định riêng. Tôi đối chiếu các mục 3.4 của Dasgupta và Hsu, III-D1 của DeepCASE, thao tác gộp và tách của Wang, phần chọn nhãn cũ hoặc mới trong ActiveLab và mã `src/adaptive_questions.py:113–141`. Việc đánh dấu cụm lẫn, hỏi tiếp đúng ca và tự tạo khoá con là ba thao tác khác nhau. Không có kết quả nào trong phép kiểm này cho phép tuyên bố một thuật toán đầu tiên. Các mốc phát hiện và các đối chứng cần giữ không đổi.

## Hai vòng cuối sau khi thấy SPINE

SPINE ở [ghi chú về cụm](chang2/03_gom_mau.md) làm rõ một tiền lệ kết hợp kích thước nhóm với trần số vòng tương tác. Tôi dùng nó làm điểm xuất phát mới.

1. Tôi đối chiếu lại nhóm C và D ở `chang1/scripts/c1b_run.py:134–152` với `src/adaptive_questions.py:103–107`. Chỉ số đếm khi chuỗi tới mới dùng được trực tuyến. Tôi mở lại mục 3.7 của [SPINE](https://www.microsoft.com/en-us/research/wp-content/uploads/2022/07/SPINE_Camera_Ready_FSE.pdf#page=6) và tìm thêm theo hướng phản hồi khi chia cụm. Tôi đọc tóm tắt [Hue: A User-Adaptive Parser for Hybrid Logs](https://arxiv.org/abs/2308.07085) của Junjielong Xu, Qiuai Fu, Zhouruixing Zhu, Yutong Cheng, Zhijing Li, Yuchi Ma và Pinjia He, arXiv 2023. Tác giả dùng phản hồi về gộp mẫu trên log nhiều định dạng. Tôi kết luận độ chính xác phân nhóm của các bài này vẫn chưa trả lời câu hỏi về độ bền của nhãn bất thường. Không có thay đổi đáng kể.
2. Tôi đối chiếu định nghĩa mẫu và chi phí ở `src/hpc_prepare.py:74–99`, `src/adaptive_questions.py:65–87` và `chang1/c1c_logs/test_bugs.log:1–10` với hướng phân cấp có điều chỉnh chi tiết. Tôi đọc tóm tắt [Adaptive and Efficient Log Parsing as a Cloud Service](https://arxiv.org/abs/2504.09113) của Zeyan Li, Jie Song, Tieying Zhang, Tao Yang, Xiongjun Ou, Yingjie Ye, Pengfei Duan, Muchen Lin và Jianjun Chen, SIGMOD Industry 2025. Bài điều chỉnh độ chi tiết phân cụm và loại lặp. Tôi kiểm lại cả chiều trích dẫn tới SPINE và Wang từ [LogParser-LLM](chang2/03_gom_mau.md), rồi so với thử nghiệm sai theo mẫu của phần A. Các nguồn này không làm thay đổi kết luận về tách khoá sau xác nhận hay đơn vị đo. Tôi dừng sau hai vòng kế tiếp không làm đổi đối chứng, giả thuyết hoặc phạm vi tuyên bố. Đây là rà soát có chủ đích, chưa phải tổng quan hệ thống bao phủ mọi cơ sở dữ liệu.
