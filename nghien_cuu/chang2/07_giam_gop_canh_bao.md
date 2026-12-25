# 07. Giảm và gộp cảnh báo trong vận hành (agent l7)

Quy ước: "Bài báo nói" là điều đọc được trong bài. "Suy luận của tôi" là phần diễn giải hoặc tính thêm, chưa ai kiểm.
Thuật ngữ: *alert* là cảnh báo; *SOC* là trung tâm giám sát an ninh; *alert storm* là đợt cảnh báo dồn dập trong thời gian ngắn;
*false positive* là báo nhầm; *cụm* là nhóm cảnh báo giống nhau được xử lý như một.

## A. Các bài đọc toàn văn

### A1. DeepCASE — công trình gần nhất trong mảng này
- Thijs van Ede, Hojjat Aghakhani, Noah Spahn, Riccardo Bortolameotti, Marco Cova, Andrea Continella, Maarten van Steen, Andreas Peter,
  Christopher Kruegel, Giovanni Vigna. "DEEPCASE: Semi-Supervised Contextual Analysis of Security Events". IEEE S&P 2022.
- Link đã mở: https://gangw.cs.illinois.edu/class/cs562/papers/DeepCASE-sp22.pdf. Mức đọc: toàn văn.

**Bài báo nói**
- Cơ chế (mục III): lấy 10 sự kiện đứng trước trên cùng máy làm ngữ cảnh, tính trọng số chú ý, gom cụm bằng DBSCAN (ε = 0,1, cụm tối thiểu
  5 chuỗi). Người vận hành xem một số chuỗi mẫu của mỗi cụm rồi gán mức rủi ro cho cả cụm. Chuỗi mới khớp cụm lành thì bị bỏ, khớp cụm xấu
  thì báo, không khớp cụm nào thì chuyển cho người xem.
- Khi các chuỗi được lấy mẫu trong một cụm có mức rủi ro khác nhau, cụm đó là "ambiguous" và "will need to be inspected completely by a human
  operator" (mục III-D1). Bài không tách cụm tự động.
- Quy mô (Bảng I, II): tháng đầu có 2 triệu sự kiện, 94,46% rơi vào 1.642 cụm; xem 10 chuỗi mỗi cụm tức 16.420 chuỗi; giảm tổng công việc
  93,64%. Bốn tháng sau: 86,72% sự kiện được xử lý tự động, tổng công việc giảm 90,53%.
- 14,5% số cụm (238/1.642) chứa nhiều mức rủi ro, và các cụm này chiếm 619,8 nghìn trên 1,881 triệu chuỗi (Bảng II). Xem 10 mẫu mỗi cụm cho độ tin cậy
  84,52% trên cụm lẫn; muốn 95% cần 95 mẫu, muốn 99% cần 262 mẫu (mục V-B3).
- Đối chứng đơn giản (Bảng I): gộp cảnh báo cùng loại trong 15 phút, 30 phút, 60 phút, 1 ngày giảm 49,77%, 58,92%, 66,84%, 87,83%.
- Trên HDFS: 393 cụm, giảm 92,26% (Phụ lục E). Tác giả không đo độ chính xác trên HDFS ở phần này vì thiếu mức rủi ro (mục IV).
- Câu trả lời của người vận hành được lấy từ nhãn có sẵn: "We simulated this manual mode scenario" (mục V-B).
- Giới hạn tác giả nêu (mục VI): ngữ cảnh chỉ trong một máy; kẻ tấn công biết cụm có thể né ở 6,32% số cụm.

**Suy luận của tôi**
- Số lần dùng lại: 1,881 triệu chuỗi / 16.420 chuỗi được xem ≈ 115 chuỗi cho một câu trả lời, hoặc ≈ 1.146 chuỗi cho một cụm. Phân bố rất lệch
  (độ lệch chuẩn 17,6 nghìn), nên con số trung bình do vài cụm lớn quyết định.
- Tải còn lại không nhỏ: 127,3 nghìn chuỗi phải xem trong một tháng / 20 tổ chức / 30 ngày ≈ 212 chuỗi mỗi tổ chức mỗi ngày. Mức này nằm
  trong khoảng 22–393 của dự án. Riêng 16.420 chuỗi mẫu thì ≈ 27 chuỗi mỗi tổ chức mỗi ngày; phần lớn tải đến từ chuỗi không gom được.
- Khác với dự án: DeepCASE hỏi theo cụm chuỗi, làm theo lô trong tháng đầu; bài không mô phỏng độ trễ trả lời, không giữ cảnh báo lúc chờ, không mô
  phỏng câu trả lời sai và không tự tách khoá. Giống: một câu trả lời áp cho cả nhóm về sau; gặp mẫu lạ thì hỏi; nhãn mô phỏng từ nhãn chấm.

### A2. Oliner và Stearley 2007 — nguồn nhãn của BGL, Liberty, Spirit, Thunderbird
- Adam Oliner, Jon Stearley. "What Supercomputers Say: A Study of Five System Logs". DSN 2007.
- Link đã mở: https://typeset.io/pdf/what-supercomputers-say-a-study-of-five-system-logs-1rwf6iuf3m.pdf. Mức đọc: toàn văn.

**Bài báo nói**
- Nhãn do luật của quản trị viên sinh ra: "The heuristics provided by the administrators were often in the form of regular expressions [...] We performed
  the tagging through a combination of regular expression matching and manual intervention" (mục 3.2). Ví dụ luật: `/kernel: EXT3-fs error/` (Spirit),
  `($5 ~ /KERNEL/ && /kernel panic/)` (BG/L).
- "Two alerts are in the same category if they were tagged by the same expert rule" (chú thích Bảng 2). Số loại cảnh báo: BG/L 41, Thunderbird 10,
  Spirit 8, Liberty 6.
- Tập nhãn không đầy đủ: "the set is (necessarily) not exhaustive" (mục 3.2).
- Nghĩa của một dòng có thể đổi theo ngữ cảnh vận hành: dòng `ciodb exited normally with exit code 0` vô hại khi bảo trì nhưng nghiêm trọng khi chạy thật
  (mục 3.2.1).
- Bộ lọc: bỏ một cảnh báo nếu bất kỳ nguồn nào đã phát cùng loại trong T = 5 giây (mục 3.3.2). Kết quả (Bảng 4): BG/L 348.460 → 1.202;
  Thunderbird 3.248.239 → 2.088; Spirit 172.816.564 → 4.875; Liberty 2.452 → 1.050.
- Hai điểm yếu của bộ lọc: không biết hai loại khác nhau có liên quan hay không, và một ngưỡng chung không hợp cho mọi loại (mục 4).
- Log đổi bản chất theo thời gian vì nâng cấp phần mềm, nên mẫu đã học có thể hết hiệu lực (mục 3.2.1).

**Suy luận của tôi**
- Nhãn gần như là hàm của nội dung dòng log, vì luật khớp trên từng dòng. Người trả lời giả lập theo mẫu Drain3 do đó gần như đọc lại luật gán nhãn. F1 rất
  cao của "một câu hỏi cho một mẫu" là hệ quả của cách gán nhãn, không chỉ của cơ chế.
- Mỗi log chỉ có 6–10 luật (BG/L: 41). Số câu hỏi tối thiểu về mặt lý thuyết để biết hết mẫu xấu vì vậy rất nhỏ; gần như mọi lượt hỏi đang tiêu vào mẫu lành.

### A3. Oliner, Aiken, Stearley 2008 — nhãn gốc có thiếu và có sai
- Adam J. Oliner, Alex Aiken, Jon Stearley. "Alert Detection in System Logs". ICDM 2008.
- Link đã mở: https://theory.stanford.edu/~aiken/publications/papers/icdm08.pdf. Mức đọc: toàn văn.

**Bài báo nói**
- Tác giả tìm thêm 10 loại cảnh báo mà nhãn 2007 bỏ sót, gồm 7.552.458 dòng trong 6.325 nodehour (mục 5.1, Bảng 1). *Nodehour* là mọi dòng của một máy trong một giờ.
- Với BG/L, hai loại thêm là `ddr: Unable to steer [...] consider replacing the card` (243 dòng) và `ddr: excessive soft failures, consider
  replacing the card` (41 dòng). Với ba máy còn lại có tám loại, ví dụ `hda: drive not ready for command`, `Unknown error 15009`.
- 80 dòng bị gán nhầm là cảnh báo trong dữ liệu 2007: 2 dòng ở Spirit, 78 dòng ở Thunderbird do lỗi script (mục 5.1).
- Gán nhãn theo từng dòng bằng biểu thức chính quy không diễn tả được cảnh báo phụ thuộc tần suất hoặc ngữ cảnh; tác giả phải loại các trường hợp đó (mục 5.2).
- Tác giả khuyên chấm theo nodehour kiểu nhị phân, vì chấm theo dòng thưởng quá mức cho loại cảnh báo nổ hàng loạt (mục 3.2).

**Kiểm tra của tôi trên BGL (dữ liệu phát triển, chạy thật bằng `grep` và `lines.npz`)**
- Bản BGL đang dùng giữ nhãn 2007: cả 243 dòng `Unable to steer` và cả 284 dòng chứa `consider replacing the card` đều mang nhãn "-" (lành). Con số 243 trùng với Bảng 1 của bài 2008.
- 397 mẫu Drain3: 342 mẫu thuần lành, 45 mẫu thuần xấu, 10 mẫu lẫn. Các mẫu lẫn chứa 89.378 dòng.
- 7 mẫu phủ 90% số dòng xấu và 15 mẫu phủ 99%.
- Trung bình 1,85 mẫu mới mỗi ngày trong 215 ngày, nhưng dồn cục: mẫu mới chỉ xuất hiện trong 74 ngày, có ngày 56 mẫu.
- Áp bộ lọc của bài 2007 theo từng mẫu Drain3: 348.460 dòng xấu còn 1.714 (T = 5 giây, ≈ 8 mỗi ngày), 960 (T = 1 giờ), 486 (T = 1 ngày, ≈ 2,3 mỗi ngày).

**Suy luận của tôi**
- Một người vận hành thật có thể trả lời "xấu" cho hai mẫu `ddr` trong khi nhãn chấm nói "lành". Câu trả lời đúng theo chuyên môn sẽ bị tính là sai.
- Cần kiểm cùng lỗi này ở Liberty, Spirit, Thunderbird bản đang dùng, nhưng tôi không mở các log đó vì ràng buộc của dự án.

### A4. Julisch 2003 — tiền lệ của "một câu trả lời, dùng lại cho cả nhóm"
- Klaus Julisch. "Using Root Cause Analysis to Handle Intrusion Detection Alarms". Luận án, Đại học Dortmund, 2003.
- Link đã mở: https://eldorado.tu-dortmund.de/bitstream/2003/2561/2/julischunt.pdf. Mức đọc: tóm tắt, mục 6.2–6.4 và chương 7 (không đọc phần thuật toán).

**Bài báo nói**
- Vài chục nguyên nhân gốc sinh hơn 90% số cảnh báo, và các nguyên nhân đó kéo dài tới khi có người xử lý (tóm tắt).
- Thuật toán gom cảnh báo thành "cảnh báo tổng quát"; chuyên gia diễn giải rồi viết luật lọc. Trung bình 18 cảnh báo tổng quát cho một log một tháng, mất 1–2 giờ (mục 6.2).
- Luật viết từ tháng trước giảm trung bình 70% lượng cảnh báo tháng sau (mục 6.3). Mức giảm rơi về 18% hoặc gần 0% khi có sự cố mới.
- Bốn khuyến nghị an toàn khi lọc: luật càng cụ thể càng tốt, giữ bí mật luật, xoá luật hết hạn, chỉ lọc khi máy đích không dễ tổn thương (mục 6.4.1).

**Suy luận của tôi**
- Ý tưởng "nhóm cảnh báo, hỏi người một lần, bỏ qua về sau" đã có từ 2003, và không phải đóng góp mới của dự án.
- Làm theo lô mỗi tháng chỉ tốn khoảng 18 lượt đọc, thấp hơn hẳn hỏi từng mẫu ngay khi gặp. Đổi lại, sự cố mới không được xử lý kịp.

### A5. Vaarandi và Guerra-Manzanares 2024 — học chủ động cho cảnh báo mạng
- Risto Vaarandi, Alejandro Guerra-Manzanares. "Network IDS Alert Classification with Active Learning Techniques". J. of Information Security and Applications 81, 2024.
- Link đã mở: https://ristov.github.io/publications/nids-al-23-web.pdf. Mức đọc: toàn văn tới hết phần kết quả uncertainty sampling và query-by-committee.

**Bài báo nói**
- Dữ liệu công khai từ SOC thật: 60 ngày, 1.395.324 điểm, 1,5% quan trọng (mục III-A).
- Chữ ký nào khớp thường xuyên trong thời gian dài (ví dụ ít nhất mỗi giờ một lần trong 10 ngày) thì tự thành cụm và bị coi là ít quan trọng, không cần hỏi. Chỉ
  195/1.322.652 điểm trong cụm là quan trọng (0,01%); 99,1% điểm quan trọng nằm ở phần ngoại lai (mục III-A).
- Chọn điểm hỏi theo độ bất định vượt hỏi ngẫu nhiên (Hình 2, 3). Khi kho ứng viên giàu điểm ngoại lai (Outlier-90), 300–500 câu hỏi đạt F1 khoảng 0,95, cao
  hơn học có giám sát trên toàn bộ 278.385 nhãn (0,915–0,927).
- Hỏi toàn điểm ngoại lai (Outlier-100) kém và không ổn định vì mô hình không học được điểm lành (Hình 8).
- Người trả lời được giả lập bằng nhãn có sẵn (mục IV-B).

**Suy luận của tôi**
- Quy tắc "xuất hiện đều đặn đủ lâu thì tự coi là lành" có thể bỏ câu hỏi mà không cần nhãn. Rủi ro trên log HPC là mẫu xấu cũng nổ hàng loạt (Spirit có 172 triệu dòng xấu), nên
  quy tắc phải đòi hỏi *đều đặn trên nhiều ngày và nhiều máy*, không chỉ đòi hỏi nhiều.
- Đối chứng hỏi ngẫu nhiên có cùng ngân sách là yêu cầu tối thiểu; bài dẫn yêu cầu này từ Apruzzese và cộng sự (mục II-C, công thức 7).
