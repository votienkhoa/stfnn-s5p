# Kết luận và hướng phát triển

## 1. Kết luận chính

Đồ án đã hoàn thành ba mục tiêu chính đặt ra ban đầu: (i) tái lập kiến trúc Spatio-Temporal Field Neural Network và kiểm chứng trên hai dataset PM2.5 tương phản về quy mô và chất lượng; (ii) đề xuất biến thể Residual STFNN với Spatial IDW làm điểm tựa và cơ chế Quantize-Embed cho dữ liệu Sentinel-5P; và (iii) xây dựng khung chẩn đoán mô hình spatio-temporal đa góc gồm probe model, component ablation và attention visualization.

Kết quả thực nghiệm trên Korea cho thấy STFNN baseline cải thiện rõ rệt so với Spatial IDW và các baseline học máy/học sâu khác, đồng thời Residual STFNN tiếp tục cải thiện thêm với khoảng tin cậy paired bootstrap thống kê. Tuy nhiên, phân tích đa góc trên cả Korea và Thailand đều cho thấy Sentinel-5P dưới dạng đặc trưng điểm theo ngày chưa tạo đóng góp đáng kể cho mô hình. Khung chẩn đoán xác nhận hiện tượng mode collapse của nhánh đặc trưng: lợi thế của STFNN chủ yếu đến từ cơ chế attention học được trên các trạm lân cận chứ không phải từ tín hiệu vệ tinh hay các biến ngoại sinh khác.

Việc kết luận về S5P được lặp lại nhất quán trên cả hai dataset Korea và Thailand làm cho phát hiện này đáng tin cậy hơn so với chỉ quan sát trên một dataset duy nhất. Đồng thời, kết luận này có giá trị phương pháp luận: nó chỉ ra rằng việc ghép trực tiếp retrieval products của vệ tinh vào feature vector không đủ để đảm bảo cải thiện suy luận PM2.5 mặt đất, mở ra các hướng tích hợp giàu cấu trúc hơn cho công trình mở rộng.

## 2. Đóng góp đạt được

Đồ án có năm đóng góp chính:

1. **Pipeline dữ liệu Korea/Thailand**: thu thập, đồng bộ và đóng gói PM2.5 từ OpenAQ, khí tượng từ Open-Meteo và bốn sản phẩm Sentinel-5P từ Google Earth Engine thành tensor không-thời gian dùng được cho kiến trúc STFNN.

2. **Tái triển khai STFNN và biến thể Residual**: tái lập kiến trúc STFNN của bài báo gốc cho schema dữ liệu mới, đồng thời đề xuất biến thể Residual STFNN với Spatial IDW làm điểm tựa và cơ chế Quantize-Embed cho dữ liệu vệ tinh nhằm giảm rủi ro mode collapse của nhánh đặc trưng.

3. **Khung chẩn đoán mô hình**: probe model với năm phép đo định lượng, component ablation V0–V4 can thiệp trực tiếp vào kiến trúc và attention visualization theo từng query. Khung được thiết kế bám vào kiến trúc STFNN nhưng các nguyên lý chung — đo magnitude của nhánh đặc trưng, can thiệp attention, so với baseline nội suy — có tiềm năng áp dụng cho các mô hình spatio-temporal khác có cấu trúc neighbor aggregation tương tự.

4. **Bằng chứng đa dataset**: đánh giá đồng thời STFNN, đóng góp Sentinel-5P và mode collapse trên hai dataset Korea và Thailand. Khi một kết luận lặp lại trên cả hai dataset, độ tin cậy cao hơn so với chỉ quan sát trên một dataset duy nhất.

5. **Kết luận không cải thiện của S5P daily point-feature**: chứng minh bằng nhiều góc đo (paired checkpoint, feature masking tại suy luận, S5P-only) rằng cách tích hợp Sentinel-5P đơn giản hiện nay không tạo đóng góp đáng kể cho suy luận PM2.5. Kết quả này có giá trị phương pháp luận, gợi mở rằng việc ghép trực tiếp retrieval products của vệ tinh vào feature vector không đủ và cần các hướng tích hợp giàu cấu trúc hơn.

## 3. Hạn chế

Đồ án vẫn còn một số hạn chế cần được lưu ý:

Thứ nhất, các kết quả chính dựa trên run/checkpoint đơn lẻ. Đồ án đã bổ sung per-query prediction/error cache và paired bootstrap theo station cho các so sánh neural chính trên Korea, nhưng chưa có multi-seed và chưa có paired CI đầy đủ cho Thailand. Vì vậy, các delta rất nhỏ — đặc biệt có/không có S5P — vẫn cần được diễn giải thận trọng; khoảng tin cậy hiện tại giúp bác bỏ tuyên bố S5P cải thiện rõ, nhưng không thay thế được kiểm định nhiều seed.

Thứ hai, Spatial IDW xuất hiện ở hai vai trò khác nhau trong báo cáo: baseline chính trong bảng so sánh và residual anchor reference trong đánh giá feature-mask. Hai protocol có không gian tính toán khác nhau (PM2.5 thô so với PM2.5 đã station-normalize rồi denormalize), nên metric thu được không đồng nhất; báo cáo đã ghi rõ vai trò của từng protocol để tránh trộn lẫn.

Thứ ba, Sentinel-5P được tích hợp dưới dạng daily point-feature tại vị trí trạm. Đây là cách tiếp cận đơn giản và hợp lý cho bước đầu nhưng chưa khai thác cấu trúc không gian đầy đủ của trường vệ tinh. Việc chỉ lấy giá trị tại điểm trạm có thể làm mất tín hiệu gradient hoặc tín hiệu ở quy mô plume.

Thứ tư, GraphMAE-style baseline là phiên bản tự triển khai gọn, không phải bản tái triển khai chính thức của GraphMAE. Vai trò của nó là tham chiếu deep graph; không nên xem đó là so sánh đầy đủ với state-of-the-art GraphMAE.

Thứ năm, đánh giá chỉ thực hiện trên hai dataset Korea và Thailand. Mặc dù hai dataset đã đại diện cho hai bối cảnh tương phản về quy mô và chất lượng dữ liệu, việc mở rộng sang các vùng địa lý khác (châu Âu, Bắc Mỹ) hay các giai đoạn thời gian dài hơn sẽ giúp củng cố thêm tính tổng quát của kết luận.

## 4. Hướng phát triển

Trên cơ sở những kết quả đạt được và hạn chế đã ghi nhận, đồ án đề xuất một số hướng phát triển tiếp theo:

**Củng cố độ tin cậy thống kê**: bổ sung kiểm định multi-seed cho các checkpoint chính nhằm xác định mức biến thiên do khởi tạo ngẫu nhiên, đặc biệt với các delta nhỏ giữa các biến thể STFNN. Mở rộng paired bootstrap và per-query cache sang dataset Thailand để có khoảng tin cậy đầy đủ cho các so sánh chéo dataset.

**Ablation huấn luyện lại từ đầu**: hiện tại khung chẩn đoán dựa chủ yếu trên feature masking và component ablation tại thời điểm suy luận, vốn chỉ phản ánh độ nhạy của checkpoint đã huấn luyện. Triển khai ablation theo lối huấn luyện lại từ đầu (train-from-scratch), tách riêng meteo, discrete và S5P, sẽ cho phép kết luận nhân quả mạnh hơn về vai trò thực sự của từng nhóm đặc trưng.

**Tích hợp Sentinel-5P giàu cấu trúc**: kết quả null của S5P daily point-feature gợi mở rằng cách tích hợp đơn giản chưa khai thác đủ tín hiệu vệ tinh. Các hướng cải tiến tự nhiên gồm: (a) chuyển S5P từ point-feature sang field/raster encoder để khai thác cấu trúc không gian liên tục của trường vệ tinh; (b) sử dụng cơ chế fusion có gating để mô hình quyết định khi nào dùng S5P; (c) huấn luyện với hàm mục tiêu ép feature path phải đóng góp, ngoài cách residual target hiện tại.

**Mở rộng dataset và bối cảnh**: triển khai trên các vùng địa lý khác (ví dụ châu Âu, Bắc Mỹ, Đông Nam Á) và các giai đoạn thời gian dài hơn để kiểm tra tính tổng quát của kết luận về STFNN gain và S5P null result. Việc đánh giá trên nhiều bối cảnh dữ liệu sẽ giúp xác định rõ hơn các điều kiện trong đó STFNN thực sự hữu ích.

**Phát triển hệ thống demo**: hiện tại đồ án mới đề xuất thiết kế demo dự kiến chứ chưa triển khai hoàn chỉnh. Xây dựng demo web tương tác cho phép người dùng chọn vị trí và xem kết quả suy luận PM2.5 cùng phân tách thành phần (anchor và correction) sẽ giúp minh họa mô hình một cách rõ ràng và mở ra khả năng ứng dụng thực tế.

Những hướng phát triển trên không chỉ khắc phục các hạn chế hiện tại mà còn mở rộng phạm vi ứng dụng của các phương pháp suy luận PM2.5 theo không gian, hướng đến mục tiêu cuối cùng là cung cấp một công cụ giám sát chất lượng không khí đáng tin cậy cho công tác quản lý môi trường tại Việt Nam và các khu vực có đặc điểm tương tự.
