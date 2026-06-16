# Lời nói đầu

Trong bối cảnh trí tuệ nhân tạo (AI) và học sâu (deep learning) đang phát triển mạnh mẽ, các phương pháp học máy ngày càng được ứng dụng rộng rãi trong nhiều lĩnh vực thực tiễn, trong đó có giám sát môi trường và quản lý chất lượng không khí. Tuy nhiên, việc suy luận PM2.5 từ mạng lưới trạm quan trắc mặt đất vẫn còn nhiều thách thức do mật độ trạm không đồng đều, dữ liệu thường xuyên bị thiếu hụt và các phương pháp nội suy truyền thống chưa khai thác được cấu trúc không-thời gian phức tạp của trường ô nhiễm.

Xuất phát từ thực tiễn đó, tôi lựa chọn thực hiện đề tài **"Suy luận PM2.5 theo không gian dùng Spatio-Temporal Field Neural Network kết hợp dữ liệu Sentinel-5P"** nhằm xây dựng một mô hình học sâu có khả năng khôi phục giá trị PM2.5 tại các vị trí thiếu dữ liệu. Đề tài ứng dụng kiến trúc **Spatio-Temporal Field Neural Network (STFNN)** — biểu diễn chất lượng không khí như một trường liên tục trong không gian-thời gian — kết hợp với biến thể **Residual STFNN** sử dụng Spatial IDW làm điểm tựa và cơ chế **Quantize-Embed** cho dữ liệu vệ tinh **Sentinel-5P TROPOMI**. Bên cạnh đó, đề tài xây dựng một khung chẩn đoán mô hình đa góc nhằm phân tích cơ chế hoạt động và xác định vai trò thực sự của từng thành phần trong kiến trúc.

Thông qua quá trình thực hiện đề tài, tôi đã có cơ hội củng cố kiến thức chuyên môn về học sâu và các kiến trúc spatio-temporal, nâng cao kỹ năng triển khai mô hình và phân tích thực nghiệm, đồng thời tích lũy thêm nhiều kinh nghiệm quý báu trong lĩnh vực nghiên cứu khoa học và viễn thám môi trường.

Tôi xin bày tỏ lòng biết ơn sâu sắc đến **TS. Phạm Minh Tuấn**, người đã tận tình hướng dẫn, hỗ trợ và định hướng chuyên môn trong suốt quá trình thực hiện đề tài. Sự đồng hành và chỉ dẫn tận tâm của thầy là nguồn động lực to lớn giúp tôi vượt qua những khó khăn trong quá trình nghiên cứu và hoàn thiện sản phẩm.

Tôi cũng xin ghi nhận sự hỗ trợ của các công cụ **trí tuệ nhân tạo** trong quá trình thực hiện đề tài. Mọi quyết định chuyên môn, định hướng nghiên cứu và nội dung chính của đồ án đều do tôi tự chịu trách nhiệm.

Mặc dù đã nỗ lực hết mình để hoàn thành đề tài một cách tốt nhất, tôi hiểu rằng vẫn còn tồn tại những thiếu sót nhất định. Kính mong nhận được những ý kiến đóng góp quý báu từ quý thầy cô và hội đồng để tôi có thể hoàn thiện hơn trong các công trình nghiên cứu sau này.

Trân trọng cảm ơn.
