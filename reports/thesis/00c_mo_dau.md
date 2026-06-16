# Mở đầu

## 1. Tổng quan đề tài

Ô nhiễm không khí, đặc biệt là bụi mịn PM2.5, là một trong những yếu tố nguy cơ hàng đầu đối với sức khỏe cộng đồng và là mối quan tâm trọng tâm của công tác quản lý môi trường tại các đô thị lớn. Mặc dù các mạng lưới quan trắc mặt đất đã được triển khai rộng rãi, mật độ trạm thường không đồng đều và dữ liệu thu thập thường bị thiếu hụt do lỗi cảm biến, bảo trì thiết bị hoặc gián đoạn truyền tải. Thực tiễn này đặt ra yêu cầu cấp thiết về phương pháp suy luận có khả năng khôi phục giá trị PM2.5 tại các vị trí thiếu dữ liệu.

Các phương pháp suy luận PM2.5 truyền thống chủ yếu dựa trên nội suy không gian heuristic như Inverse Distance Weighting hoặc Kriging. Những phương pháp này đơn giản và dễ giải thích, nhưng dựa trên giả định ảnh hưởng giảm đơn điệu theo khoảng cách và không khai thác được cấu trúc không-thời gian phức tạp của trường ô nhiễm. Trong khi đó, các kiến trúc học sâu không-thời gian gần đây — đặc biệt là Spatio-Temporal Field Neural Network (STFNN) — biểu diễn chất lượng không khí như một trường liên tục, song chưa được kiểm chứng đầy đủ trên các bối cảnh dữ liệu ngoài bài báo gốc.

Song song với mạng quan trắc mặt đất, dữ liệu vệ tinh Sentinel-5P TROPOMI cung cấp các sản phẩm khí quyển (CO, NO2, AAI, SO2) với độ phủ không gian rộng, được kỳ vọng bổ sung thông tin cho bài toán suy luận PM2.5 tại các vùng thưa trạm. Tuy nhiên, đóng góp thực tế của Sentinel-5P khi đưa trực tiếp vào mô hình học sâu mà không qua bước retrieval chuyên biệt vẫn còn ít được phân tích kỹ.

Để giải quyết các hạn chế đó, đề tài đề xuất hướng tiếp cận học sâu cho bài toán khôi phục PM2.5 tại các trạm bị che, dựa trên kiến trúc Spatio-Temporal Field Neural Network kết hợp biến thể Residual STFNN — sử dụng Spatial IDW làm điểm tựa và cơ chế Quantize-Embed cho dữ liệu vệ tinh. Bên cạnh đó, đề tài xây dựng khung chẩn đoán mô hình đa góc gồm probe model, component ablation và attention visualization nhằm phân tích cơ chế hoạt động bên trong mô hình.

Mô hình đề xuất được đánh giá trên hai dataset PM2.5 tương phản (Korea là benchmark chính, Thailand là dataset đối chiếu) và đạt cải thiện rõ rệt so với các baseline truyền thống cũng như các phương pháp học máy/học sâu khác. Kết quả phân tích chỉ ra cách tích hợp Sentinel-5P dưới dạng đặc trưng điểm theo ngày chưa tạo đóng góp đáng kể, mở ra các hướng tích hợp giàu cấu trúc hơn cho công trình mở rộng trong tương lai.

## 2. Mục đích thực hiện đề tài

Mục tiêu chính của đề tài là nghiên cứu, tái lập và đánh giá kiến trúc Spatio-Temporal Field Neural Network (STFNN) cho bài toán suy luận PM2.5 theo không gian, đồng thời đề xuất biến thể Residual STFNN kết hợp dữ liệu vệ tinh Sentinel-5P nhằm cải thiện khả năng khôi phục giá trị tại các trạm thiếu dữ liệu. Đề tài cũng cung cấp khung chẩn đoán mô hình đa góc, hỗ trợ phân tích cơ chế hoạt động của các kiến trúc spatio-temporal thay vì chỉ dừng ở các chỉ số đánh giá tổng thể.

## 3. Mục tiêu đề tài

- Tái lập kiến trúc STFNN của bài báo gốc và kiểm chứng trên hai dataset PM2.5 tương phản (Korea là benchmark chính, Thailand là dataset đối chiếu), so sánh với các baseline truyền thống và học sâu khác.
- Đề xuất biến thể Residual STFNN với Spatial IDW làm điểm tựa và cơ chế Quantize-Embed cho dữ liệu Sentinel-5P, giảm rủi ro mode collapse của nhánh đặc trưng.
- Xây dựng khung chẩn đoán mô hình đa góc gồm probe model, component ablation và attention visualization, phân tích cơ chế hoạt động và vai trò thực sự của từng thành phần.

## 4. Đối tượng và phạm vi đề tài

**Đối tượng**: Đề tài tập trung vào các phương pháp suy luận PM2.5 theo không gian từ mạng lưới trạm quan trắc mặt đất, với mục tiêu khôi phục giá trị tại các trạm bị thiếu dữ liệu. Nội dung nghiên cứu gồm tái lập kiến trúc STFNN, đề xuất biến thể mới, tích hợp dữ liệu vệ tinh và xây dựng khung chẩn đoán mô hình.

**Phạm vi**: Nghiên cứu tập trung vào bài toán masked-station reconstruction tại một thời điểm cụ thể; không bao gồm forecasting tương lai nhiều bước hay xây dựng pipeline retrieval PM2.5 chuyên biệt từ vệ tinh. Dữ liệu sử dụng gồm hai dataset PM2.5 hourly trong giai đoạn 2025–2026: Korea (612 trạm, năm 2025) làm benchmark chính và Thailand (245 trạm, giai đoạn 2025-04-30 đến 2026-04-30) làm dataset đối chiếu, đều được làm giàu bằng dữ liệu khí tượng từ Open-Meteo và bốn sản phẩm Sentinel-5P qua Google Earth Engine. Đánh giá được thực hiện đồng thời trên cả hai dataset nhằm kiểm tra tính tổng quát của kết luận.

## 5. Phương pháp nghiên cứu

- **Tổng quan tài liệu**: Phân tích các nghiên cứu liên quan đến suy luận PM2.5 theo không gian, các kiến trúc học sâu không-thời gian (STGNN, Neural Processes, STFNN) và phương pháp tích hợp dữ liệu vệ tinh cho giám sát chất lượng không khí.
- **Thu thập và xây dựng dữ liệu**: Thu thập PM2.5 từ OpenAQ, khí tượng từ Open-Meteo và Sentinel-5P từ Google Earth Engine; đóng gói thành tensor không-thời gian theo schema phù hợp với kiến trúc STFNN.
- **Triển khai mô hình**: Tái lập STFNN cho schema dữ liệu mới và đề xuất biến thể Residual STFNN với cơ chế Quantize-Embed cho dữ liệu vệ tinh.
- **Thực nghiệm và chẩn đoán**: Đánh giá trên hai dataset Korea/Thailand với monthly round-robin split; áp dụng khung chẩn đoán đa góc để phân tích cơ chế hoạt động và so sánh với các baseline.

## 6. Cấu trúc đồ án tốt nghiệp

Đồ án được triển khai theo các chương mục chính như sau:

- **Mở đầu**: Bối cảnh nghiên cứu, lý do chọn đề tài, mục tiêu, đối tượng, phạm vi và phương pháp thực hiện.
- **Chương 1 — Cơ sở lý thuyết và các nghiên cứu liên quan**: Cơ sở lý thuyết về các phương pháp nội suy không gian truyền thống, học sâu cho dữ liệu không-thời gian, kiến trúc STFNN, dữ liệu Sentinel-5P TROPOMI và các chỉ số đánh giá; đồng thời tổng hợp các công trình nghiên cứu liên quan.
- **Chương 2 — Phương pháp đề xuất**: Quy trình thu thập và xây dựng dữ liệu, tái lập và điều chỉnh STFNN cho dữ liệu Korea/Thailand, biến thể Residual STFNN với Quantize-Embed, hệ baseline so sánh, khung chẩn đoán mô hình và giao thức đánh giá.
- **Chương 3 — Triển khai và đánh giá**: Môi trường triển khai, thống kê dữ liệu, kết quả thực nghiệm trên Korea, phân tích đóng góp Sentinel-5P, chẩn đoán STFNN qua probe model và component ablation, so sánh chéo với Thailand và thảo luận hạn chế.
- **Kết luận và hướng phát triển**: Tổng kết các kết quả đạt được, đóng góp chính, hạn chế và đề xuất các hướng nghiên cứu tiếp theo.
