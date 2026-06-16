# Triển khai và đánh giá

## Môi trường triển khai

Chương này trình bày quá trình triển khai thực nghiệm và đánh giá các phương pháp suy luận PM2.5 theo không gian. Bài toán và phương pháp đã được trình bày ở Chương 2; mục tiêu của chương này là kiểm chứng hai câu hỏi chính: STFNN có cải thiện so với baseline truyền thống hay không, và Sentinel-5P có đóng góp đáng kể vào suy luận PM2.5 hay không.

Korea là dataset chính của đồ án. Thailand được sử dụng làm dataset đối chiếu để kiểm tra xem các kết luận quan sát được trên Korea có lặp lại ở một vùng địa lý khác hay không. Cách trình bày này tránh trộn lẫn hai bộ dữ liệu có đặc tính rất khác nhau vào cùng một bảng xếp hạng. Korea giữ vai trò benchmark chính, Thailand xuất hiện trong phần so sánh chéo (3.6).

Về mặt kỹ thuật, các thí nghiệm được triển khai trong notebook Python. Huấn luyện cục bộ sử dụng PyTorch CUDA trên GPU RTX 3050 Laptop. Một số checkpoint của Residual STFNN được huấn luyện trên Kaggle để giảm thời gian chạy. Các thư viện chính gồm PyTorch cho mô hình học sâu, NumPy và Pandas cho xử lý dữ liệu, scikit-learn cho các baseline ML truyền thống, Matplotlib cho trực quan hóa, và Google Earth Engine [22] cho trích xuất Sentinel-5P. Phần cứng cục bộ có VRAM hạn chế nên một số thí nghiệm nặng — đặc biệt ablation huấn luyện lại từ đầu nhiều biến thể — không phù hợp để chạy đầy đủ trên máy cục bộ. Những run chính cần thời gian dài được ưu tiên chạy trên Kaggle.

Để bảo đảm tính tái lập, đồ án duy trì một sổ đăng ký thí nghiệm tổng hợp các run được dùng trong báo cáo, gồm tham số huấn luyện, đường dẫn checkpoint, kết quả validation/test và kết luận. Các thử nghiệm sanity check (smoke run) không được đưa vào bảng kết quả chính của chương này; chúng chỉ phục vụ kiểm tra pipeline. Các kết quả chính hiện được báo cáo theo checkpoint/run đơn, chưa phải trung bình nhiều seed. Vì vậy các chênh lệch rất nhỏ — đặc biệt ở mức 0.001–0.005 MAE — được diễn giải thận trọng. Đây là hạn chế đã được ghi nhận và sẽ được thảo luận lại ở 3.7.

## Thống kê dữ liệu

### Dataset Korea và Thailand

**Korea (dataset chính)**

Tensor đầu vào có shape `(T, N, C) = (8760, 612, 16)`, tương ứng với 8760 giờ trong năm 2025, 612 vị trí trạm và 16 kênh dữ liệu theo layout đã trình bày ở Bảng 2.2.

Thống kê PM2.5 của Korea được tóm tắt ở Bảng 3.1. Phân phối có median 13.00 μg/m³ và mean 16.51 μg/m³, cho thấy chất lượng không khí trung bình ở mức quan tâm. Giá trị max 985 cao hơn rất nhiều so với p99.9 = 94, nghĩa là tồn tại một số outlier rất hiếm nhưng có thể ảnh hưởng đáng kể đến RMSE. Trong đánh giá, MAE đóng vai trò chỉ số chính, RMSE bổ sung để phản ánh độ nhạy với lỗi lớn.

**Bảng 3.1.** Thống kê PM2.5 trên dataset Korea.

| Chỉ số | Giá trị |
|---|---:|
| Số giá trị hữu hạn | 5.027.282 |
| Missing PM2.5 | 6.23% |
| Mean | 16.51 |
| Std | 12.97 |
| Median | 13.00 |
| p95 | 41.00 |
| p99.9 | 94.00 |
| Max | 985.00 |

Coverage theo trạm có median khoảng 95.63%, phản ánh chất lượng dữ liệu khá tốt. Audit cũng phát hiện 1 trạm có coverage bằng 0 và 2 trạm có coverage không quá 50%. Đây là điểm caveat về chất lượng dữ liệu, dù ảnh hưởng tổng thể nhỏ do số trạm hợp lệ lớn.

**Thailand (dataset đối chiếu)**

Tensor có shape `(8784, 245, 16)`, tương ứng giai đoạn từ 2025-04-30 đến 2026-04-30. So với Korea, Thailand có số trạm ít hơn, coverage theo trạm thấp hơn và phân phối PM2.5 có đuôi nặng hơn (Bảng 3.2).

**Bảng 3.2.** Thống kê PM2.5 trên dataset Thailand.

| Chỉ số | Giá trị |
|---|---:|
| Số giá trị hữu hạn | 1.640.115 |
| Missing PM2.5 | 23.79% |
| Mean | 24.78 |
| Std | 27.78 |
| Median | 20.00 |
| p95 | 54.80 |
| p99.9 | 349.00 |
| Max | 1690.00 |

Các điểm PM2.5 ≥ 500 chiếm khoảng 0.0243% trên Thailand, cao hơn Korea. Đây là lý do RMSE cần diễn giải cẩn thận khi so sánh giữa hai dataset.

### So sánh hai dataset và phân bố trạm

Bảng 3.3 đặt cạnh nhau các chỉ số chính của hai dataset. Khác biệt rõ rệt nằm ở số trạm, coverage và đuôi phân phối: Korea có mạng trạm dày hơn, missing thấp hơn và outlier ít hơn.

**Bảng 3.3.** So sánh dataset Korea và Thailand.

| Khía cạnh | Korea | Thailand |
|---|---:|---:|
| Số giờ | 8.760 | 8.784 |
| Số trạm | 612 | 245 |
| Missing PM2.5 | 6.23% | 23.79% |
| PM2.5 mean | 16.51 | 24.78 |
| PM2.5 median | 13.00 | 20.00 |
| PM2.5 p99.9 | 94.00 | 349.00 |
| Vai trò trong báo cáo | Benchmark chính | Đối chiếu cross-dataset |

Korea phù hợp làm trục chính của báo cáo vì số trạm lớn, coverage tốt và quy trình xử lý dữ liệu sạch hơn. Thailand vẫn có giá trị vì là một bối cảnh khác: ít trạm hơn, missing cao hơn và phân phối có đuôi nặng hơn. Khi một kết luận xuất hiện trên cả hai dataset, kết luận đó đáng tin hơn so với khi chỉ quan sát trên một dataset duy nhất. Báo cáo không gộp hai dataset vào cùng một bảng xếp hạng.

Phân bố không gian của trạm quan trắc ảnh hưởng trực tiếp đến chất lượng nội suy: mật độ trạm cao giúp neighbor set gần hơn, mật độ thấp buộc mô hình phải nội suy qua khoảng cách lớn. Hình 3.1 và 3.2 minh họa phân bố trạm trên Korea và Thailand.

![Hình 3.1. Phân bố 612 trạm PM2.5 Korea trong không gian tọa độ chuẩn hóa.](../figures/korea_station_map.png)

![Hình 3.2. Phân bố 245 trạm PM2.5 Thailand trong không gian tọa độ chuẩn hóa.](../figures/thailand_station_map.png)

Korea có số trạm lớn (612) và Thailand có số trạm ít hơn (245); mật độ tổng thể Korea cao hơn Thailand một cách rõ ràng. Hình 3.1 và 3.2 sử dụng tọa độ đã chuẩn hóa trong tensor STFNN, không phải bản đồ nền địa lý. Vì vậy, hai hình này dùng để quan sát cấu trúc phân bố tương đối của trạm và mức độ thưa/dày, không dùng để suy luận vị trí địa lý tuyệt đối.

### Mức độ thiếu của Sentinel-5P

Sentinel-5P có mức missing khác nhau theo từng sản phẩm (Bảng 3.4). Absorbing aerosol index gần như đầy đủ, trong khi CO và SO2 thiếu nhiều hơn — phù hợp với bản chất retrieval vệ tinh: không phải mọi ngày/vị trí đều có quan sát hợp lệ cho từng sản phẩm. Mức missing cao của CO và SO2 là một trong những lý do cần Quantize-Embed (2.4.2) để mô hình học bucket "missing" riêng thay vì coi missing là giá trị 0.

**Bảng 3.4.** Tỉ lệ missing của các sản phẩm Sentinel-5P trên dataset Korea.

| Sản phẩm S5P | Missing rate |
|---|---:|
| CO column | 41.03% |
| NO2 column | 14.86% |
| Absorbing aerosol index | 0.19% |
| SO2 column | 56.46% |

## Kết quả chính trên Korea

### Bảng so sánh baseline

Bảng 3.5 trình bày toàn bộ baseline và STFNN variants trên dataset Korea, dưới cùng giao thức monthly round-robin split (xem 2.3), `mask_ratio = 0.5` và `k_top = 6`. Các phương pháp được phân thành bốn nhóm: reference, heuristic spatial, classical/deep ML baseline và STFNN variants.

**Bảng 3.5.** So sánh các phương pháp trên dataset Korea. MAE/RMSE đơn vị μg/m³. Tất cả số liệu báo cáo trên cùng monthly round-robin split, mask_ratio = 0.5, k_top = 6. Số **in đậm** là kết quả tốt nhất theo từng cột (loại Persistence vì là tham chiếu autoregressive, không apples-to-apples với suy luận không gian).

| Phương pháp | Nhóm | Val MAE | Val RMSE | Test MAE | Test RMSE |
|---|---|---:|---:|---:|---:|
| Global mean | Reference | 10.9927 | 15.7770 | 8.6221 | 11.8404 |
| Station mean | Reference | 10.7698 | 15.5094 | 8.4014 | 11.5822 |
| Persistence (last hour) | Autoregressive reference | 2.9164 | 5.3714 | 3.1397 | 4.7247 |
| Spatial IDW (k=6) | Heuristic spatial | 3.9145 | 7.3404 | 4.1598 | 5.8469 |
| ST-IDW (window=6, skip=4) | Heuristic spatio-temporal | 4.6761 | 8.2576 | 5.1498 | 7.2320 |
| KNN (k=6) | Classical ML | 3.9542 | 7.6317 | 4.1924 | 5.8978 |
| Random Forest | Classical ML | 3.9575 | 7.7336 | 4.1225 | 5.7188 |
| GraphMAE-style | Deep graph | 4.0133 | 7.7213 | 4.1770 | 5.8807 |
| STFNN baseline | STFNN | 3.5477 | 7.2484 | 3.8260 | 5.4265 |
| Residual STFNN + QE (no S5P) | STFNN — đề xuất | **3.5034** | 6.9812 | **3.7886** | **5.3855** |
| Residual STFNN + QE + S5P | STFNN — S5P variant | 3.5039 | **6.9809** | 3.7891 | 5.3859 |

Kết quả cho thấy hai điểm chính. Thứ nhất, Global mean và Station mean kém xa các phương pháp khai thác cấu trúc không gian, xác nhận cấu trúc không gian tại từng timestamp là thông tin quan trọng. Thứ hai, STFNN baseline đạt test MAE 3.8260, cải thiện rõ so với Spatial IDW (4.1598), KNN (4.1924), Random Forest (4.1225) và GraphMAE-style (4.1770). Residual STFNN + QE không dùng S5P là biến thể tốt nhất với test MAE 3.7886.

Persistence đạt test MAE 3.1397 — thấp hơn mọi phương pháp không gian. Tuy nhiên, Persistence dùng PM2.5 quá khứ của chính target station (xem 2.6), nên không apples-to-apples với bài toán suy luận tại vị trí mới. Trong báo cáo, Persistence được giữ ở vai trò tham chiếu autoregressive, không phải baseline chính.

### STFNN baseline và Residual STFNN

**STFNN baseline**

STFNN baseline là mô hình STFNN gốc [10] được điều chỉnh để dùng với schema tensor 16 kênh của Korea (xem 2.3). Mô hình nhận neighbor set không-thời gian và dự đoán giá trị PM2.5 tại các trạm bị mask. Trên Korea, STFNN baseline cải thiện 0.3337 MAE so với Spatial IDW trên test (3.8260 vs 4.1598), tương đương khoảng 8.0% cải thiện tương đối.

Tuy nhiên, phân tích probe (3.5) cho thấy nhánh đặc trưng của STFNN không đóng góp nhiều như kỳ vọng. Tỉ lệ $|\text{est\_labels}| / |\text{ngb\_label}|$ rất nhỏ, tương quan giữa đầu ra từ feature path và target thấp, trong khi phần dự đoán từ neighbor label quyết định phần lớn đầu ra. STFNN có xu hướng dựa vào neighbor PM2.5 và learned attention hơn là khai thác các đặc trưng ngoại sinh — phù hợp với rủi ro mode collapse được dự đoán lý thuyết ở 1.3.2.2.

**Residual STFNN**

Residual STFNN (xem 2.5) được đề xuất để giảm vấn đề mode collapse. Thay vì buộc mô hình học toàn bộ giá trị PM2.5 từ đầu, residual formulation dùng Spatial IDW làm anchor và học phần correction còn lại theo công thức (2.4). Kết quả Korea được tóm tắt ở Bảng 3.6.

**Bảng 3.6.** So sánh các biến thể STFNN trên Korea. Số **in đậm** là kết quả tốt nhất theo từng cột.

| Variant | Val MAE | Test MAE | Δ vs baseline (val) | Δ vs baseline (test) |
|---|---:|---:|---:|---:|
| STFNN baseline | 3.5477 | 3.8260 | — | — |
| Residual STFNN + QE (no S5P) | **3.5034** | **3.7886** | **−0.0443** | **−0.0374** |
| Residual STFNN + QE + S5P | 3.5039 | 3.7891 | −0.0438 | −0.0370 |

Mức cải thiện của Residual STFNN không dùng S5P so với STFNN baseline là 0.0443 MAE trên validation và 0.0374 MAE trên test — tương đương khoảng 1.0% cải thiện tương đối trên test. Paired bootstrap theo station cho khoảng tin cậy 95% của delta test là [−0.0475, −0.0264], tức cải thiện này có bằng chứng thống kê trong cache per-query hiện tại. Ngược lại, biến thể có S5P chỉ khác biến thể không S5P khoảng +0.0006 MAE trên val và +0.0004 MAE trên test; khoảng tin cậy chứa 0, nên không có bằng chứng S5P tạo cải thiện. Phân tích chi tiết về đóng góp của S5P được trình bày ở 3.4.

Per-query cache cũng cho phép xem sai số theo tầng (strata). Trên test Korea, residual không dùng S5P cải thiện so với STFNN baseline ở hầu hết nhóm coverage và nhóm khoảng cách neighbor; theo PM2.5 bin, residual tốt hơn rõ ở nhóm `<=10` (Δ = −0.1316 MAE) và `>50` (Δ = −0.4719 MAE), nhưng kém nhẹ ở nhóm `10-25` (Δ = +0.0497 MAE). Điều này gợi ý residual formulation không chỉ giảm sai số trung bình, mà còn giúp một phần ở vùng PM2.5 rất thấp/rất cao, dù chưa cải thiện đồng đều trên mọi khoảng nồng độ.

### So sánh với các baseline bổ sung

**KNN, Random Forest và GraphMAE-style**

Ba baseline này được đưa vào để đảm bảo STFNN không chỉ được so với các heuristic đơn giản. KNN(k=6) đạt test MAE 4.1924, Random Forest 4.1225 và GraphMAE-style 4.1770. Tất cả các phương pháp này kém STFNN baseline (3.8260) và Residual STFNN (3.7886). Khoảng cách giữa STFNN và các baseline truyền thống/học sâu cho thấy lợi thế của STFNN trên Korea không chỉ đến từ việc sử dụng neighbor PM2.5 đơn giản, mà còn đến từ cơ chế học trọng số tổng hợp neighbor (xem 1.3.3.4 Neighbor Aggregation). Cần lưu ý rằng GraphMAE-style ở đây là baseline tự triển khai, không phải bản tái triển khai chính thức của GraphMAE [9]; vai trò của nó là tham chiếu deep graph.

**Persistence**

Persistence đạt test MAE 3.1397, thấp nhất trong Bảng 3.5. Kết quả này phản ánh tín hiệu thời gian của PM2.5 rất mạnh: giá trị PM2.5 tại thời điểm $t-1$ là dự đoán rất tốt cho thời điểm $t$ trên cùng trạm. Tuy nhiên, Persistence không apples-to-apples với bài toán suy luận không gian (xem 2.6). Khi mục tiêu là suy luận tại vị trí bất kỳ — bao gồm trạm chưa từng quan sát — Persistence không áp dụng được vì cần lịch sử của chính target. Vì vậy, kết luận chính về suy luận không gian dựa trên Spatial IDW, ST-IDW, KNN, Random Forest, GraphMAE-style và STFNN. Persistence được giữ làm tham chiếu autoregressive, cho thấy tín hiệu thời gian mạnh đến mức nào.

## Phân tích đóng góp của Sentinel-5P

### Paired checkpoint và feature masking

**Paired checkpoint**

Một mục tiêu chính của đồ án là đánh giá Sentinel-5P có giúp cải thiện suy luận PM2.5 hay không. S5P được tích hợp dưới dạng nền khí quyển theo ngày (2.4) và đưa vào mô hình qua Quantize-Embed (2.4.2). Để kiểm tra đóng góp của S5P, đồ án huấn luyện hai checkpoint Residual STFNN paired: một với `use_s5p = True` (KR-R02), một với `use_s5p = False` (KR-R03), giữ nguyên mọi tham số khác.

Trên paired checkpoint, biến thể có S5P hơi tệ hơn biến thể không có S5P: Δ val MAE = +0.0006 và Δ test MAE = +0.0004 (Bảng 3.7). Paired bootstrap theo station cho khoảng tin cậy 95% lần lượt là [−0.0005, 0.0016] trên validation và [−0.0007, 0.0016] trên test. Cả hai khoảng đều chứa 0, do đó chưa có bằng chứng thống kê rằng S5P tạo cải thiện trong cấu hình hiện tại.

**Bảng 3.7.** Phân tích đóng góp của Sentinel-5P theo nhiều góc đo. Delta dương nghĩa là biến thể có S5P kém hơn biến thể tham chiếu.

| Dataset | Phân tích | So sánh | Δ Val MAE | Δ Test MAE |
|---|---|---|---:|---:|
| Korea | Paired residual checkpoint | có S5P − không S5P | +0.0006 | +0.0004 |
| Korea | Feature masking tại suy luận | bỏ S5P vs đầy đủ | +0.0009 | +0.0023 |
| Korea | Feature masking tại suy luận | chỉ S5P vs đầy đủ | +0.0507 | +0.0372 |
| Thailand | Paired residual checkpoint | có S5P − không S5P | +0.0016 | −0.0130 |

**Feature masking**

Feature masking (xem 2.7) đánh giá độ nhạy của checkpoint với từng nhóm feature tại thời điểm suy luận. Đây không tương đương ablation huấn luyện lại từ đầu, nhưng cho biết checkpoint đang phụ thuộc vào nhóm feature nào (xem 3.5 để diễn giải kỹ hơn). Trên checkpoint Residual STFNN + QE + S5P (KR-R02), bỏ S5P chỉ làm test MAE tăng 0.0023; bỏ meteo tăng 0.0019. Để so sánh, bỏ toàn bộ nhóm discrete/time làm test MAE tăng 0.0539, lớn hơn một bậc.

Khi giữ duy nhất S5P (S5P only, M7 trong Bảng 3.8), test MAE tăng 0.0372 so với tập đặc trưng đầy đủ — S5P một mình không thể làm correction tốt. Tổng hợp các con số trong Bảng 3.7 và 3.8: S5P là tín hiệu yếu trong checkpoint Korea hiện tại, dù được huấn luyện cùng tất cả đặc trưng.

### Kết luận và nguyên nhân

Kết luận có cơ sở: **Sentinel-5P dạng daily point-feature chưa tạo cải thiện đáng kể trong cấu hình hiện tại của đồ án**. Kết luận này được củng cố bởi:

- Paired checkpoint Korea (KR-R02 vs KR-R03): Δ ≈ 0, khoảng tin cậy paired bootstrap chứa 0.
- Feature masking tại suy luận: bỏ S5P chỉ tăng MAE ~0.002.
- Chỉ giữ S5P: không đủ tín hiệu, tệ hơn tập đặc trưng đầy đủ ~0.04.
- Paired Thailand (TH-R01 vs TH-R02): val Δ +0.0016, test Δ −0.0130 — nhỏ và không nhất quán giữa split.

Kết luận không cải thiện trên cả Korea và Thailand đáng tin hơn kết luận chỉ trên một dataset (xem 3.6 để thảo luận chéo). Cần phân biệt rõ: kết luận này không có nghĩa "Sentinel-5P vô ích cho PM2.5", mà là "cách tích hợp daily point-feature + Quantize-Embed của đồ án chưa khai thác được tín hiệu đủ mạnh".

Có một số nguyên nhân hợp lý cho kết quả không cải thiện:

- Sentinel-5P đo column density hoặc aerosol index, trong khi PM2.5 mặt đất là nồng độ gần bề mặt; quan hệ giữa hai đại lượng gián tiếp (xem 1.4.4).
- Thời điểm vệ tinh bay qua không khớp với biến động theo giờ của PM2.5; daily broadcast (2.4) làm mất biến động trong ngày.
- Tỉ lệ missing của CO và SO2 cao (41.03% và 56.46% trên Korea, Bảng 3.4); tín hiệu của hai channel này bị suy giảm.
- Mode collapse của nhánh đặc trưng STFNN (xem 1.3.2.2 và 3.5): kể cả khi S5P có tín hiệu, kiến trúc hiện tại có thể chưa buộc mô hình dùng tín hiệu đó.

Vì vậy, kết quả không cải thiện vẫn có giá trị khoa học: nó chỉ ra rằng việc ghép trực tiếp retrieval products của Sentinel-5P vào feature vector không đủ để đảm bảo cải thiện suy luận PM2.5. Các hướng tích hợp khác — field encoder riêng, fusion có gating, hoặc spatial prior từ trường vệ tinh — có thể được xem xét trong nghiên cứu mở rộng (xem 3.7).

## Chẩn đoán STFNN

### Mode collapse và vai trò attention

**Mode collapse của nhánh đặc trưng**

Các phép đo probe (xem 2.7) trên checkpoint STFNN baseline (KR-B01) cho thấy nhánh đặc trưng đóng góp yếu hơn nhánh neighbor. Tỉ lệ magnitude $|\text{est\_labels}| / |\text{ngb\_label}|$ rất nhỏ, và tương quan Pearson giữa đầu ra từ feature-estimation path và PM2.5 target gần 0. Phần dự đoán từ neighbor label, sau khi nhân với trọng số attention, quyết định phần lớn đầu ra cuối. Đây là biểu hiện thực nghiệm của mode collapse được dự đoán lý thuyết ở 1.3.2.2.

Feature masking trên checkpoint Residual + QE (KR-R02) cho phép quan sát chi tiết hơn về độ nhạy của mô hình (Bảng 3.8). Kết quả M1 cho thấy slot `pm10_unused` thật sự là placeholder: bỏ nó không thay đổi MAE so với M0 as-trained. Kết quả M2, M3, M5 cho thấy S5P và meteo có Δ MAE rất nhỏ (≤ 0.0023 trên test). Trái lại, M4 (bỏ discrete) làm Δ MAE tăng 0.0539 — checkpoint phụ thuộc mạnh vào nhóm discrete/time.

**Bảng 3.8.** Feature masking trên checkpoint Residual STFNN + QE + S5P (KR-R02). Test MAE và Δ vs M1 full no-pm10. Số **in đậm** là kết quả tốt nhất (MAE thấp nhất / Δ gần 0 nhất).

| Variant | Mô tả | Test MAE | Δ vs M1 |
|---|---|---:|---:|
| R0 spatial_idw | Spatial IDW reference theo protocol residual | 3.7936 | +0.0045 |
| M0 as_trained | Checkpoint nguyên gốc | **3.7891** | **0.0000** |
| M1 full_no_pm10 | Full feature, bỏ placeholder | **3.7891** | **0.0000** |
| M2 mask_s5p | Bỏ S5P | 3.7914 | +0.0023 |
| M3 mask_meteo | Bỏ meteo | 3.7909 | +0.0019 |
| M4 mask_discrete | Bỏ discrete/time | 3.8429 | +0.0539 |
| M5 meteo_only | Chỉ giữ meteo | 3.8038 | +0.0147 |
| M6 discrete_only | Chỉ giữ discrete | 3.7928 | +0.0037 |
| M7 s5p_only | Chỉ giữ S5P | 3.8262 | +0.0372 |
| M8 no_external | Bỏ toàn bộ external feature | 3.7949 | +0.0059 |

Audit protocol ở `reports/tables/spatial_idw_protocol_audit.csv` cho thấy R0 trong Bảng 3.8 không phải canonical raw Spatial IDW của Bảng 3.5. Hai protocol dùng cùng số query (`val_n = 406178`, `test_n = 412074`) nhưng khác không gian tính toán: canonical benchmark tính IDW trực tiếp trên PM2.5 thô, còn R0 tính IDW trên PM2.5 đã station-normalize rồi denormalize theo target station. Do đó R0 được xem là **residual anchor reference**, không phải baseline chính để so sánh bảng xếp hạng.

Hai điểm đáng chú ý. Thứ nhất, bỏ discrete (M4) làm kết quả tệ hơn nhiều so với bỏ toàn bộ đặc trưng ngoại sinh (M8, Δ +0.0059). Điều này gợi ý mô hình đã học dùng đặc trưng discrete/time để điều khiển correction path; giữ meteo/S5P nhưng bỏ discrete có thể làm correction lệch sang vùng mà trong huấn luyện chưa thấy. Thứ hai, các kết quả mask đều là feature masking tại thời điểm suy luận, không phải ablation huấn luyện lại từ đầu — Δ MAE phản ánh độ nhạy của checkpoint, không phải lợi ích biên tuyệt đối của feature.

**Vai trò của nhánh attention**

Khi nhánh đặc trưng đóng góp yếu, lợi thế của STFNN so với Spatial IDW chủ yếu đến từ nhánh attention. Nhánh attention học trọng số $w_i$ theo bối cảnh không-thời gian của query và neighbor (xem 1.3.3.4), trong khi Spatial IDW dùng trọng số cố định theo khoảng cách. Trên Korea, STFNN baseline vượt Spatial IDW 0.34 MAE (test), gợi ý attention học được pattern hữu ích hơn heuristic khoảng cách.

Tuy nhiên, lợi thế từ attention không đồng đều giữa các dataset. Phần 3.6 sẽ cho thấy trên Thailand, STFNN baseline có hiệu năng validation gần Spatial IDW (val MAE 7.9625 vs 7.9682), mặc dù component ablation Thailand (Bảng 3.10) cho thấy learned attention không trùng cơ chế với IDW-style attention. Đây là dạng "hiệu năng gần IDW" về kết quả cuối, không phải attention sụp đổ hoàn toàn về cơ chế IDW.

### Component ablation và attention visualization

**Component ablation**

Component ablation (xem 2.7) can thiệp vào kiến trúc mô hình thay vì chỉ tắt feature đầu vào. Đồ án thử nghiệm năm biến thể V0–V4 trên cùng checkpoint STFNN baseline, thay đổi hai trục: nhánh đặc trưng (on/off) và nhánh attention (learned/uniform/idw-style). Kết quả trên Korea được tóm tắt ở Bảng 3.9.

**Bảng 3.9.** Component ablation V0–V4 trên STFNN baseline Korea, val MAE. Số **in đậm** là kết quả tốt nhất theo từng cột.

| Variant | Feature path | Attention | Val MAE | Δ vs V0 |
|---|---|---|---:|---:|
| V0 baseline | on | learned | 3.5469 | 0.0000 |
| V1 no_feature | off | learned | **3.5466** | **−0.0003** |
| V2 uniform_attn | on | uniform (1/L) | 5.6841 | +2.1372 |
| V3 idw_attn | on | IDW-style | 4.0784 | +0.5315 |
| V4 idw_only_labels | off | IDW-style | 4.0731 | +0.5262 |

Hai quan sát chính. Thứ nhất, V1 ≈ V0 (Δ = −0.0003): khi tắt nhánh đặc trưng nhưng giữ learned attention, MAE gần như không đổi — củng cố kết luận ở phần đầu mục 3.5 rằng nhánh đặc trưng đóng góp yếu. Thứ hai, V2 và V3 đều tệ hơn V0 rõ rệt: thay learned attention bằng uniform làm MAE tăng 2.14, thay bằng IDW-style làm MAE tăng 0.53. Đáng chú ý, V3 (val MAE 4.0784) còn **kém hơn cả Spatial IDW thuần** (val MAE 3.9145 ở cùng protocol) — tức ép STFNN dùng IDW-style attention làm kết quả tệ hơn dùng trực tiếp Spatial IDW. Điều này gợi ý learned attention học pattern khác hẳn IDW-style attention; khi attention bị thay bằng IDW, các thành phần còn lại của STFNN không bù được phần mất đi.

Cùng kết hợp với kết quả mode collapse, kết luận có cơ sở: trong checkpoint Korea hiện tại, **nhánh attention là thành phần đóng góp chính của STFNN**, còn nhánh đặc trưng thực tế chưa khai thác được tín hiệu ngoại sinh đáng kể. Trên Thailand, kết quả tương ứng được trình bày ở Bảng 3.10.

**Bảng 3.10.** Component ablation trên STFNN baseline Thailand, val MAE. Số **in đậm** là kết quả tốt nhất theo từng cột.

| Variant | Feature path | Attention | Val MAE | Δ vs V0 |
|---|---|---|---:|---:|
| V0 baseline | on | learned | 7.9625 | 0.0000 |
| V1 no_feature | off | learned | **7.9277** | **−0.0348** |
| V2 uniform_attn | on | uniform (1/L) | 9.0794 | +1.1169 |
| V3 idw_attn | on | IDW-style | 8.4564 | +0.4939 |
| V4 idw_only_labels | off | IDW-style | 8.3979 | +0.4354 |

Pattern Thailand giống Korea ở khía cạnh cơ chế: V1 ≈ V0 (nhánh đặc trưng đóng góp yếu), V3 ≫ V0 (learned attention khác IDW-style attention). Mặc dù V0 Thailand chỉ hơn Spatial IDW validation (7.9682) khoảng 0.0057 MAE, learned attention vẫn vận hành khác cơ chế so với IDW-style. Đây là điểm cần phân biệt: "hiệu năng gần IDW" không đồng nghĩa với "attention sụp đổ về cơ chế IDW".

**Attention visualization**

Attention visualization giúp diễn giải mô hình ở mức trực quan: mô hình chọn neighbor nào, trọng số attention có giống IDW không, và có thiên về thời điểm hiện tại hay lịch sử. Artifact hiện tại đã xuất attention per-query từ checkpoint STFNN baseline Korea, vì vậy Hình 3.3 được dùng để so sánh trực tiếp learned attention với IDW-SES và Spatial IDW trên một số query minh họa.

![Hình 3.3. Ví dụ attention per-query của STFNN baseline Korea so với IDW-SES và Spatial IDW.](../figures/korea_attention_query_vs_idw_examples.png)

Hình 3.3 cho thấy learned attention không trùng hoàn toàn với IDW-SES hoặc Spatial IDW. Spatial IDW chỉ dùng các neighbor ở current hour nên trọng số tập trung vào 6 vị trí đầu. IDW-SES phân bổ thêm trọng số cho các lát thời gian lịch sử theo hệ số suy giảm thời gian cố định. Learned attention của STFNN cũng ưu tiên current hour rất mạnh, nhưng cách phân bổ giữa các neighbor không phải bản sao của IDW: có query mà mô hình chọn neighbor gần nhất, có query lại giảm trọng số của neighbor gần để tăng trọng số cho neighbor khác phù hợp hơn theo embedding không-thời gian.

**Bảng 3.11.** Tóm tắt chẩn đoán attention trên STFNN baseline Korea. Số liệu lấy từ 30 batch validation đầu tiên của `attention_viz_korea.ipynb`.

| Chỉ số | Giá trị | Diễn giải |
|---|---:|---|
| Số query-position thu thập | 272.392 | Mỗi target có nhiều position neighbor-thời gian |
| Số masked target dùng phân tích | 136.075 | Tập con validation dùng chẩn đoán |
| Current-hour share của learned attention | 0.9487 | Mô hình gần như tập trung vào neighbor cùng giờ |
| Current-hour share của IDW-SES | 0.5039 | Baseline thời gian cố định dùng nhiều lịch sử hơn |
| Top learned weight trung bình | 0.1608 | Learned attention phân tán hơn Spatial IDW |
| Top Spatial IDW weight trung bình | 0.4685 | Spatial IDW thường bị chi phối bởi neighbor gần nhất |
| Tỉ lệ $|\text{feature path}| / |\text{neighbor path}|$ | 0.0219 | Feature path rất nhỏ so với neighbor label path |
| Correlation(feature path, target) | 0.0479 | Feature path gần như không dự đoán target độc lập |
| Lệch hướng Δlat trung bình | −0.0002 | Không có lệch lat đáng kể (p = 0.205) |
| Lệch hướng Δlon trung bình | −0.0013 | Có lệch lon nhỏ nhưng có ý nghĩa thống kê (p ≈ 4.03e−20) |

Quan sát định lượng trên Korea củng cố kết luận từ component ablation. Learned attention không đơn thuần là IDW theo khoảng cách; nó học thêm bias theo vị trí, theo ưu tiên current-hour và theo thứ tự neighbor. Tuy nhiên, feature path vẫn rất yếu: tỉ lệ magnitude chỉ 0.0219 và tương quan với target gần 0. Vì vậy, lợi thế của STFNN trong checkpoint này đến chủ yếu từ cơ chế attention trên neighbor PM2.5, không phải từ việc khai thác mạnh các đặc trưng ngoại sinh.

Các kết luận chẩn đoán ở 3.5 cần được hiểu trong phạm vi checkpoint đã huấn luyện. Để chứng minh lợi ích biên của từng nhóm feature mạnh hơn, cần thực hiện ablation theo lối huấn luyện lại từ đầu (train-from-scratch) tách riêng meteo, discrete và S5P; hiện feature-mask eval đủ cho phân tích độ nhạy nhưng chưa đủ kết luận nhân quả tuyệt đối. Đây là hạn chế đã ghi nhận và là hướng mở rộng tự nhiên.

## So sánh chéo với Thailand

### Setup và kết quả STFNN trên Thailand

Thailand được dùng làm dataset đối chiếu (xem 2.3 và 3.2). Kích thước dữ liệu nhỏ hơn Korea: 245 trạm và 8784 giờ (Bảng 3.3). Pipeline thu thập Thailand là phiên bản giai đoạn đầu trước khi đồ án chuyển trọng tâm sang Korea; thứ tự slot S5P khác với Korea (NO2, CO, AAI, SO2 thay vì CO, NO2, AAI, SO2). Notebook đánh giá Thailand đọc metadata riêng để tránh nhầm thứ tự.

Phân phối PM2.5 Thailand có mean và đuôi lớn hơn Korea. Coverage thấp hơn (missing 23.79% so với 6.23%) làm tăng độ khó của bài toán suy luận không gian.

Với setup trên, Bảng 3.12 tóm tắt các phương pháp chính trên Thailand. Khác với Korea, STFNN baseline Thailand **không vượt Spatial IDW** một cách rõ ràng trên validation: val MAE của STFNN baseline là 7.9625, gần như bằng Spatial IDW 7.9682 (Δ chỉ −0.0057). Trên test, STFNN baseline có MAE thấp hơn Spatial IDW (6.1768 vs 6.5876). Bảng 3.12 chỉ báo cáo MAE; RMSE Thailand chưa được tổng hợp đầy đủ trong artifact hiện có, nên các nhận xét về độ nhạy với outlier trên Thailand được phát biểu thận trọng. Vì vậy Thailand được dùng như bằng chứng đối chiếu, không phải bảng xếp hạng chính.

Residual STFNN cải thiện validation so với baseline, đạt val MAE 7.8529 (không S5P) và 7.8545 (có S5P). Tuy nhiên trên test, hai checkpoint residual hiện có MAE 6.2030 và 6.1900, hơi kém STFNN baseline 6.1768. Do đó bằng chứng Thailand cho residual là **không đồng nhất giữa val và test**; kết luận residual mạnh nhất vẫn dựa chủ yếu trên Korea, nơi paired bootstrap đã được tính từ per-query cache.

**Bảng 3.12.** Kết quả Thailand. Thailand là dataset đối chiếu, không dùng làm bảng xếp hạng chính. Số **in đậm** là kết quả tốt nhất theo từng cột.

| Phương pháp | Val MAE | Test MAE |
|---|---:|---:|
| Spatial IDW (k=6) | 7.9682 | 6.5876 |
| STFNN baseline | 7.9625 | **6.1768** |
| Residual STFNN + S5P | 7.8545 | 6.1900 |
| Residual STFNN (không S5P) | **7.8529** | 6.2030 |
| Quantize-Embed (thăm dò) | 8.0169 | 6.2239 |

Dòng Quantize-Embed được giữ với vai trò thăm dò: best validation MAE là 8.0169 theo log huấn luyện, nhưng run này không được dùng làm kết luận chính vì hiệu năng validation kém hơn STFNN baseline và các biến thể residual.

Khoảng cách giữa STFNN baseline và Spatial IDW trên Thailand validation chỉ 0.0057 MAE — gần như nhiễu. Trên test, baseline STFNN có lợi thế MAE rõ hơn. Cần phân biệt: component ablation Thailand (Bảng 3.10) cho thấy learned attention vẫn khác IDW-style attention về cơ chế (V3 idw_attn = 8.4564 ≫ V0 = 7.9625). Như vậy, đây không phải attention sụp đổ hoàn toàn về cơ chế IDW, mà là tổ hợp các thành phần STFNN trên dữ liệu Thailand tạo biên không ổn định hơn Korea.

### Đóng góp S5P và so sánh hai dataset

Paired checkpoint Thailand (TH-R01 vs TH-R02) cho Δ val MAE = +0.0016 (có S5P hơi tệ hơn) và Δ test MAE = −0.0130 (có S5P hơi tốt hơn). Hai chiều khác nhau giữa val và test, độ lớn nhỏ — không có bằng chứng vững chắc rằng S5P là nguồn của cải thiện.

Kết luận trên Thailand giống Korea ở khía cạnh quan trọng: S5P không tạo đóng góp rõ ràng và ổn định. Việc S5P không tạo cải thiện rõ ràng xuất hiện trên cả hai dataset làm kết luận không cải thiện đáng tin hơn so với khi chỉ quan sát trên một dataset duy nhất.

Tổng kết các quan sát chung và khác biệt giữa hai dataset:

- **Giống nhau**: (i) S5P không tạo đóng góp đáng kể trên cả hai dataset; (ii) nhánh đặc trưng đóng góp yếu trong probe/ablation; (iii) learned attention khác IDW-style attention về cơ chế.
- **Khác nhau**: trên Korea, STFNN baseline vượt Spatial IDW 0.3337 MAE trên test và Residual STFNN tiếp tục cải thiện với CI paired rõ ràng; trên Thailand, STFNN baseline gần Spatial IDW trên validation, tốt hơn về MAE trên test, còn residual chỉ cải thiện validation nhưng không cải thiện test trong checkpoint hiện tại. Nói cách khác, lợi thế của learned attention và residual formulation phụ thuộc vào đặc tính dữ liệu — mạng trạm dày, missing thấp và phân phối ổn định của Korea tạo điều kiện cho mô hình học pattern hữu ích hơn IDW; mạng trạm thưa và missing cao của Thailand làm biên kém ổn định hơn.

Kết luận đa dataset: **STFNN không phải lúc nào cũng tạo biên ổn định so với IDW; hiệu quả của attention phụ thuộc vào cấu trúc dữ liệu và cách đo lỗi. Ngược lại, kết luận về S5P không tạo cải thiện đáng kể lặp lại ở cả hai dataset, đáng tin hơn so với chỉ quan sát trên một dataset.**

## Thảo luận

### STFNN, S5P và residual formulation

**Khi nào STFNN hữu ích**

Từ kết quả Korea và Thailand, STFNN hữu ích nhất khi learned attention có thể khai thác cấu trúc không gian tốt hơn IDW cố định. Điều kiện thuận lợi xuất hiện rõ trên Korea: số trạm lớn (612), coverage cao (median 95.63%), và phân phối PM2.5 tương đối ổn định. Trong điều kiện này, STFNN baseline vượt Spatial IDW khoảng 8.0% tương đối trên test, và Residual STFNN tiếp tục cải thiện thêm.

Ngược lại, trên Thailand với 245 trạm và missing 23.79%, STFNN baseline có hiệu năng validation gần Spatial IDW, dù MAE test tốt hơn Spatial IDW. Lưu ý điều này không có nghĩa attention sụp đổ hoàn toàn về cơ chế IDW: component ablation Thailand (Bảng 3.10) cho thấy thay learned attention bằng IDW-style attention làm MAE xấu thêm 0.4939. Như vậy, learned attention vẫn vận hành khác IDW; tuy nhiên trên dữ liệu Thailand, biên hiệu năng không ổn định như Korea. Đây là dạng "hiệu năng gần IDW" trên một số split/metric, phù hợp một phần với rủi ro mode collapse được dự đoán lý thuyết ở 1.3.2.2.

**Vì sao S5P point-feature chưa hiệu quả**

Có ba lý do chính. Thứ nhất, column density không tương đương trực tiếp với PM2.5 mặt đất; tín hiệu vệ tinh và tín hiệu bề mặt khác bản chất vật lý (1.4.4). Thứ hai, daily broadcast làm mất biến động theo giờ của PM2.5 và một số sản phẩm S5P (CO 41%, SO2 56% missing) cung cấp tín hiệu yếu. Thứ ba, nhánh đặc trưng của STFNN hiện tại bị mode collapse (3.5), không buộc mô hình khai thác S5P khi neighbor PM2.5 đã đủ tín hiệu.

Các hướng cải thiện tự nhiên là (a) chuyển S5P từ point-feature sang field/raster encoder để khai thác cấu trúc không gian liên tục của vệ tinh; (b) dùng cơ chế fusion có gating để mô hình quyết định khi nào dùng S5P; (c) huấn luyện với hàm mục tiêu ép feature path phải đóng góp (residual target là một bước, có thể mạnh hơn với regularization riêng).

**Ý nghĩa của residual formulation**

Residual formulation (xem 2.5) có ý nghĩa thực dụng: thay vì học toàn bộ phép nội suy từ đầu, mô hình bắt đầu từ Spatial IDW anchor và học phần correction. Cách này làm bài toán học dễ hơn và giảm rủi ro mô hình phá vỡ baseline không gian đã hợp lý. Trên Korea, Residual STFNN không dùng S5P cải thiện 0.0374 MAE test so với STFNN baseline, với khoảng tin cậy paired bootstrap 95% [−0.0475, −0.0264]. Trên Thailand, residual cải thiện khoảng 0.110 val MAE so với baseline (7.8529 vs 7.9625), nhưng test MAE của residual lại hơi kém STFNN baseline trong checkpoint hiện tại (6.2030/6.1900 vs 6.1768). Vì vậy, residual formulation là kết quả mạnh trên Korea và là tín hiệu phụ nhưng không nhất quán trên Thailand.

Hạn chế của residual formulation đã thảo luận ở 2.5: khi IDW anchor yếu (vùng thưa), gánh nặng học chuyển hoàn toàn sang neural network; mô hình có thể bị bias về dạng "luôn gần IDW", giảm khả năng học pattern khác biệt rõ. Trong dữ liệu hiện tại, residual + neighbor attention vẫn là biến thể tốt nhất của đồ án.

### Hạn chế của đồ án

Thứ nhất, các kết quả chính dựa trên run/checkpoint đơn lẻ. Đồ án đã bổ sung per-query prediction/error cache và paired bootstrap theo station cho các so sánh neural chính trên Korea, nhưng chưa có multi-seed và chưa có paired CI đầy đủ cho Thailand. Vì vậy, các delta rất nhỏ — đặc biệt có/không có S5P — vẫn cần được diễn giải thận trọng; CI hiện tại giúp bác bỏ tuyên bố S5P cải thiện rõ, nhưng không thay thế kiểm định nhiều seed.

Thứ hai, Spatial IDW xuất hiện ở hai vai trò khác nhau trong báo cáo: baseline trong Bảng 3.5 (val MAE 3.9145, test MAE 4.1598) và R0 reference trong đánh giá feature-mask (test MAE 3.7936, Bảng 3.8). Audit P0 cho thấy khác biệt không đến từ số query hay mask seed, mà chủ yếu đến từ cách residual anchor tính IDW trong không gian PM2.5 đã station-normalize rồi denormalize theo target station. Vì vậy Bảng 3.5 dùng làm benchmark thô chính tắc; R0 trong Bảng 3.8 chỉ dùng để so sánh nội bộ với residual checkpoint.

Thứ ba, Sentinel-5P được tích hợp dưới dạng daily point-feature tại vị trí trạm. Đây là cách tiếp cận đơn giản và hợp lý cho bước đầu nhưng chưa khai thác cấu trúc không gian đầy đủ của trường vệ tinh. Việc chỉ lấy giá trị tại điểm trạm có thể làm mất tín hiệu gradient hoặc tín hiệu ở quy mô plume.

Thứ tư, GraphMAE-style baseline là phiên bản tự triển khai gọn, không phải bản tái triển khai chính thức của GraphMAE [9]. Vai trò của nó là tham chiếu deep graph; không nên xem đó là so sánh đầy đủ với state-of-the-art GraphMAE.

Thứ năm, MAPE không ổn định trong bài toán này vì PM2.5 có nhiều giá trị nhỏ hoặc bằng 0. MAE đóng vai trò metric chính; RMSE bổ sung để phản ánh độ nhạy với outlier; MAPE không dùng làm cơ sở xếp hạng (xem 1.5).

## Đề xuất demo hệ thống (hướng mở rộng)

**Phạm vi**: trong báo cáo này, đồ án chưa triển khai demo hoàn chỉnh. Phần dưới đây mô tả thiết kế demo dự kiến để minh họa quy trình suy luận, không phải kết quả đã hoàn thành; phần đánh giá định lượng của báo cáo dựa hoàn toàn vào các thí nghiệm offline ở 3.3–3.6.

Demo hệ thống đóng vai trò minh họa quy trình suy luận thay vì thay thế phần đánh giá định lượng. Người dùng chọn một vị trí hoặc trạm, hệ thống tìm các neighbor phù hợp, tính Spatial IDW anchor, chạy mô hình Residual STFNN và hiển thị kết quả PM2.5 dự đoán cùng phân tách thành phần (anchor và correction). Mục tiêu là giúp hội đồng thấy rõ mô hình không phải hộp đen hoàn toàn.

Luồng demo dự kiến gồm năm bước: (i) chọn timestamp, (ii) chọn điểm cần dự đoán, (iii) xác định neighbor set theo `k_top` và `window`, (iv) lấy PM2.5 quan sát và đặc trưng phụ trợ (khí tượng, S5P daily) cho neighbor, (v) chạy mô hình để xuất `idw_anchor`, `correction` và dự đoán cuối. Khi điểm chọn không phải trạm có sẵn, cần xây dựng đặc trưng riêng từ nguồn dữ liệu phù hợp (Open-Meteo theo tọa độ, S5P theo khung bao quanh điểm).

Giao diện trực quan dự kiến hiển thị bản đồ trạm lân cận, khoảng cách, trọng số IDW, giá trị PM2.5 của neighbor, correction học được và dự đoán cuối. Cách trình bày này tách đầu ra cuối thành phần baseline không gian (Spatial IDW anchor) và phần hiệu chỉnh học được (neural network correction).

![Hình 3.4. Luồng demo dự kiến cho suy luận PM2.5 tại một điểm chọn.](../figures/demo_workflow_schematic.png)

## Kết luận chương

Chương này đã trình bày kết quả thực nghiệm và phân tích chẩn đoán cho các phương pháp suy luận PM2.5 trên hai dataset Korea và Thailand. Trên Korea, STFNN baseline cải thiện khoảng 8.0% tương đối so với Spatial IDW (test MAE 3.8260 vs 4.1598), và Residual STFNN + Quantize-Embed không dùng S5P tiếp tục cải thiện 0.0374 MAE so với STFNN baseline (test MAE 3.7886). Paired bootstrap trên per-query cache cho thấy cải thiện residual-vs-baseline có CI 95% [−0.0475, −0.0264] trên test. Các baseline truyền thống (KNN 4.1924, Random Forest 4.1225) và deep graph (GraphMAE-style 4.1770) đều kém STFNN, ủng hộ việc dùng kiến trúc neural field/attention chuyên biệt.

Phân tích Sentinel-5P qua paired checkpoint, paired bootstrap và feature masking tại suy luận trên cả Korea và Thailand đều cho thấy S5P daily point-feature không tạo đóng góp đáng kể: paired Δ ≈ 0 trên Korea với CI chứa 0, và kết quả không nhất quán trên Thailand; bỏ S5P khi suy luận chỉ làm test MAE tăng 0.0023. Kết luận không cải thiện lặp lại trên hai dataset, đáng tin hơn so với chỉ quan sát trên một dataset.

Chẩn đoán mô hình cho thấy nhánh đặc trưng của STFNN bị mode collapse: tín hiệu ngoại sinh (S5P, meteo) không được khai thác đáng kể, lợi thế của STFNN chủ yếu đến từ nhánh attention. Trên Thailand với mạng trạm thưa, STFNN baseline gần Spatial IDW trên validation, mặc dù component ablation cho thấy learned attention vẫn khác IDW-style attention về cơ chế (Bảng 3.10).

Hướng phát triển tự nhiên gồm: (i) bổ sung kiểm định độ tin cậy multi-seed cho các delta nhỏ; (ii) mở rộng per-query cache sang Thailand và các biến thể ablation huấn luyện lại từ đầu; (iii) khai thác Sentinel-5P qua field encoder, gated fusion hoặc spatial prior thay vì daily point-feature. Các hướng này được trình bày chi tiết ở phần Kết luận chung của báo cáo.
