# Kiểm tra lại nguồn về gộp cảnh báo và chi phí xử lý

Tôi phân biệt một lần đọc chuỗi, một lượt hỏi một người và một sự cố cần xử lý. Các công trình sau dùng những đơn vị khác nhau. Tôi mở trực tiếp từng nguồn, kiểm tra tài liệu mà công trình gốc trích dẫn và tìm ngược các công trình xuất bản sau có dẫn chính công trình gốc. Đây là các nhánh có bằng chứng trực tiếp, chưa phải danh mục trích dẫn đầy đủ.

## DeepCASE và hai chiều trích dẫn

### DeepCASE

Thijs van Ede, Hojjat Aghakhani, Noah Spahn, Riccardo Bortolameotti, Marco Cova, Andrea Continella, Maarten van Steen, Andreas Peter, Christopher Kruegel và Giovanni Vigna công bố [DeepCASE: Semi-Supervised Contextual Analysis of Security Events](https://gangw.cs.illinois.edu/class/cs562/papers/DeepCASE-sp22.pdf) tại IEEE Symposium on Security and Privacy năm 2022. Tôi đọc toàn văn bản PDF 18 trang, bao gồm phụ lục A–H, và mở [kho mã của tác giả](https://github.com/Thijsvanede/DeepCASE). Kho chỉ dẫn dùng nhánh `sp` cho thí nghiệm gốc và cho biết không thể chia sẻ dữ liệu LASTLINE do thoả thuận bảo mật.

**Điều bài báo nói.** Theo mục III và phụ lục D, mô hình dùng tối đa mười sự kiện trước đó trên cùng thiết bị trong một ngày. Mạng nơ-ron gán trọng số cho các sự kiện ngữ cảnh. Thuật toán DBSCAN gom nhóm những điểm gần nhau đủ dày. Người vận hành lấy mẫu không hoàn lại, xác định mức rủi ro và dùng kết luận cho các chuỗi về sau. Mục III-D1 yêu cầu người xem toàn bộ cụm nếu mẫu đã xem cho kết luận khác nhau. Mục V-B3 cũng xét quy tắc thận trọng dựa trên mức rủi ro cao nhất quan sát được. Xác suất 84,52% khi lấy mười chuỗi là cho tiêu chí thận trọng ở cụm lẫn, gồm cả trường hợp tìm được mức cao nhất mà chưa phát hiện cụm lẫn. Bảng II ghi 238 trong 1.642 cụm có nhiều mức rủi ro. Bảng I ước lượng giảm 93,64% khối lượng xem ở tháng đầu theo định mức mười chuỗi mỗi cụm và cộng các chuỗi không gom được. Trong giai đoạn sau, 86,72% khớp cụm cũ, tổng mức giảm đạt 90,53%. Bảng V xét cập nhật ngày, tuần, tháng. Bảng X cho mức giảm thủ công 92,26% trên HDFS. Bảng IV đo dự đoán sự kiện kế tiếp, khác với phân loại mức rủi ro.

**Tôi suy ra gì.** Bài có tiền lệ cho việc đánh giá theo nhóm và xem lại khi nhãn khác nhau. Tôi không tìm thấy bước tự tách khoá do hai trường hợp vẫn mâu thuẫn sau xác nhận, hay mô phỏng người trả lời trễ 24 giờ hoặc trả lời sai. Một ngày ở mục III-A là độ dài ngữ cảnh. Đối chứng gộp cảnh báo theo thời gian ở mục V-B hiển thị cảnh báo đầu và bổ sung thông tin về các lần sau. Như vậy ý tưởng báo đầu và gộp tiếp đã có tiền lệ. Điểm cần đo riêng là số chuỗi còn chờ người trả lời và tác động của việc giải phóng chúng. Mức giảm ở Bảng I chưa cộng một khoản riêng cho việc xem hết mọi cụm được phát hiện là lẫn như mục III-D1 mô tả. Mục VI và VIII nêu các con số giảm thủ công không nhất quán với Bảng I, nên tôi ưu tiên Bảng I và phép tính tại V-B4. Không nên coi số đọc ước lượng là số câu hỏi thực hoặc thời gian lao động.

### Bài được DeepCASE dẫn ở tài liệu số 2

Saleema Amershi, Bongshin Lee, Ashish Kapoor, Ratul Mahajan và Blaine Christian công bố [Human-Guided Machine Learning for Fast and Accurate Network Alarm Triage](https://ijcai.org/proceedings/2011/427) tại IJCAI **2011**, tr. 2564–2568. Tôi đọc tóm tắt và các phần về mô hình, giao diện và thí nghiệm người dùng, nhất là mục 4.1. Năm trên kỷ yếu chính thức khác năm 2016 ghi trong danh mục của DeepCASE.

**Điều bài báo nói.** Hệ thống CueT học liên tục từ cách người vận hành gắn cảnh báo vào phiếu xử lý. Thử nghiệm cho thấy thời gian trung bình từ lúc hiện cảnh báo tới lúc phân loại giảm từ 277,8 xuống 107,7 giây. Khi giữ mọi trường hợp, chênh lệch độ chính xác chưa có ý nghĩa thống kê. Nhóm tác giả thấy lợi ích về độ chính xác sau khi bỏ 39 cảnh báo cần xử lý đặc biệt.

**Tôi suy ra gì.** Hai phương pháp có thể hỏi cùng số lượt và khác thời gian lao động. Trong thử nghiệm BGL hiện có, số câu hỏi chỉ là chỉ báo thay cho chi phí. Bài này cũng cho thấy vì sao phải báo kết quả trên cả các trường hợp khó.

### Bài dẫn và kiểm tra lại DeepCASE

Koen T. W. Teuwen, Sam Baggen, Emmanuele Zambon và Luca Allodi công bố [On the Effect of Ruleset Tuning and Data Imbalance on Explainable Network Security Alert Classifications: a Case-Study on DeepCASE](https://arxiv.org/pdf/2507.01571) tại [IEEE European Symposium on Security and Privacy Workshops năm 2025](https://zambo99.github.io/publication/worma2025/). Tôi đọc tóm tắt, các phần về mất cân bằng nhãn, so sánh dữ liệu gốc, phụ lục với Bảng 7 và mục tài liệu số 8 dẫn DeepCASE.

**Điều bài báo nói.** Trên tập cảnh báo chưa lọc ở trung tâm vận hành an ninh, mô hình từ chối tự phân loại 99,2% cảnh báo gắn nhãn sự cố và 0,5% cảnh báo còn lại. Khi mức mất cân bằng thấp trong biến thể đã điều chỉnh, hai tỉ lệ là 28,3% và 14,9%. Nhóm tác giả chấm nhị phân theo sự cố, khác các mức rủi ro trên LASTLINE.

**Tôi suy ra gì.** Việc chuyển một trường hợp cho người xử lý khác việc bỏ sót. Cần biết người xử lý có nhận và trả lời kịp hay không. Chỉ nhìn độ chính xác trên phần tự phân loại có thể che mất phần lớn trường hợp cần người xem. Kết quả trên dữ liệu an ninh không định lượng được mức suy giảm của BGL.

## Luận án Julisch và hai chiều trích dẫn

### Luận án của Klaus Julisch

Klaus Julisch bảo vệ luận án [Using Root Cause Analysis to Handle Intrusion Detection Alarms](https://eldorado.tu-dortmund.de/bitstream/2003/2561/2/julischunt.pdf) tại Khoa Tin học, Universität Dortmund, năm 2003. Tôi đọc toàn văn phần mở đầu và bảy chương đến hết trang in 118 qua văn bản trích xuất từ PDF 148 trang, gồm chú thích hình và bảng. Tôi tra các mục 37 và 143 trong thư mục tài liệu. Tôi không đo lại các điểm trên đồ thị.

**Điều luận án nói.** Mục 4.3 và Hình 4.7 mô tả cách thay các giá trị cụ thể bằng nhóm rộng hơn theo cây phân cấp do con người cung cấp. Thuật toán tách cụm đủ lớn khỏi tập đang xét rồi khôi phục chi tiết của phần còn lại. Người phân tích có thể lần ngược về từng cảnh báo và chỉnh ngưỡng gom nhóm (mục 5.3.2, 6.2.1). Trong 192 nhật ký tháng của 16 hệ thống phát hiện xâm nhập, mỗi nhật ký có trung bình 18 nhóm. Nhóm nghiên cứu tìm nguyên nhân thủ công cho 48 nhật ký, mất một đến hai giờ mỗi nhật ký. Đồng nghiệp kiểm tra độc lập 10 trong 48 nhật ký (tr. 105).

Mục 6.3 dùng bộ lọc tháng trước để mô phỏng xử lý cả nguyên nhân lành và độc hại. Với bốn hệ thống, số cảnh báo giảm trung bình 70%, nhưng gần 0% vào tháng 4 và 5 ở hệ thống 14. Bộ lọc mặc định trên 16 hệ thống cũng cho trung bình 70%. Trang 114 đề xuất phân tích lại ngay khi tốc độ cảnh báo tăng mạnh. Trang 116 khuyến nghị bỏ luật lỗi thời.

**Tôi suy ra gì.** Không thể tuyên bố mới cho ý tưởng xem lại sau đợt tăng cảnh báo, loại luật cũ hoặc xem chi tiết cụm quá rộng. Đề xuất trang 114 theo dõi tổng cảnh báo trên một đơn vị thời gian. Thí nghiệm dùng lịch tháng. Tôi chưa thấy phép thử hỏi lại đúng mẫu đã có nhãn khi tần suất mẫu tăng mười lần hoặc tự tách khoá hỏi khi các câu trả lời mâu thuẫn. Ngưỡng một phần mười số cảnh báo còn lại ở mục 6.2.1 quy định kích thước cụm tối thiểu, khác ngưỡng tăng tần suất.

Tôi giữ mức giảm 70% theo tác giả. Trang 113 nêu 48 tháng tính chung bốn hệ thống, nhưng trang 110 ghi thiếu mức giảm tháng 1 do không có luật tháng 12 năm trước. Tôi không coi 48 nhật ký đã phân tích là 48 phép đo mức giảm đầy đủ. Từ số cảnh báo bị lọc, không thể suy ra số câu hỏi tiết kiệm được, số sự cố bị bỏ sót hoặc mức an toàn khi người vận hành trả lời sai. Mục 6.4 và 7.2 cũng cho thấy rủi ro lọc nhầm vẫn cần được định lượng.

### Bài được luận án dẫn ở mục 2.3.2, tài liệu số 37

Chris Clifton và Gary Gengo công bố [Developing Custom Intrusion Detection Filters Using Data Mining](https://www.cerias.purdue.edu/assets/pdf/bibtex_archive/2001-92-report.pdf) tại IEEE Military Communications Conference (MILCOM), năm 2000, tr. 440–443. Tôi đọc toàn văn bốn trang. Bài này cũng dẫn Mannila và cộng sự ở mục MTV97 dưới đây.

**Điều bài báo nói.** Trong phần về khai thác liên kết theo chuỗi và kết quả sơ bộ, hai tác giả tìm chuỗi cảnh báo lặp trên bảy máy trong hai tuần. Họ chỉ đếm mỗi mẫu một lần trong mỗi cửa sổ một phút để hạn chế ảnh hưởng của các đợt dồn dập. Họ đề xuất ưu tiên các nhóm có nhiều cảnh báo để chuyên gia xem xét nguyên nhân và tạo luật lọc riêng cho nơi vận hành.

**Tôi suy ra gì.** Ưu tiên chuyên gia cho các mẫu xuất hiện nhiều đã có tiền lệ. Để chứng minh ích lợi của việc hỏi thêm người thứ hai, cần so phần giảm sai sót với số phiếu bổ sung và độ trễ phát sinh. Bài này chưa cung cấp phép đo đó.

### Bài được luận án dẫn ở mục 3.5, tài liệu số 143

Heikki Mannila, Hannu Toivonen và A. Inkeri Verkamo công bố [Discovery of Frequent Episodes in Event Sequences](https://aserebre.win.tue.nl/ks/dmkd97episodes.pdf) trên Data Mining and Knowledge Discovery 1, tr. 259–289, năm 1997. Tôi đọc tóm tắt và phần mở đầu.

**Điều bài báo nói.** Nhóm tác giả tìm những nhóm sự kiện hay xuất hiện gần nhau theo một trật tự bộ phận, nghĩa là chỉ một số cặp sự kiện cần tuân theo thứ tự. Họ mô tả ứng dụng cho quản lý cảnh báo viễn thông.

**Tôi suy ra gì.** Tần suất cùng xuất hiện có thể cho biết nên gộp trường hợp nào để người vận hành xem. Nó chưa cho biết các sự kiện có cùng mức rủi ro hay có thể dùng chung một nhãn.

### Bài dẫn đích danh luận án

Karim Hashim Al-Saedi, Selvakumar Manickam, Sureswaran Ramadass, Ammar ALmomani và Wafaa A.H. Ali Alsalihy công bố [Collection Mechanism and Reduction of IDS Alert](https://research.ijcaonline.org/volume58/number4/pxc3883530.pdf) trên International Journal of Computer Applications 58(4) năm 2012. Tôi đọc tóm tắt, phần liên quan đến Julisch ở trang thứ hai PDF và mục tài liệu số 10 ở trang thứ tám PDF. IDS là hệ thống phát hiện xâm nhập.

**Điều bài báo nói.** Nhóm tác giả mô tả cách Julisch gom cảnh báo để tìm nguyên nhân gốc và đề xuất quy trình riêng gồm loại bản trùng, dùng ngưỡng thời gian và áp dụng luật lọc liên quan đến lỗ hổng đã biết.

**Tôi suy ra gì.** Lược bản trùng và lọc theo thời gian đã có tiền lệ độc lập với học từ người vận hành. Nghiên cứu hiện tại phải tách riêng phần giảm số câu do dùng lại phán quyết và phần giảm số cảnh báo do gộp.
