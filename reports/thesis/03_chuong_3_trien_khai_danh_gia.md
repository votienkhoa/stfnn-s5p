# Chương 3. Triển Khai Và Đánh Giá

## 3.1. Môi Trường Triển Khai

### 3.1.1. Cấu Trúc Project

Chương này trình bày quá trình triển khai thực nghiệm và đánh giá mô hình cho bài toán suy luận PM2.5 theo không gian. Trong đồ án này, bài toán chính không được xem là dự báo chuỗi thời gian tương lai, mà là bài toán **masked-station spatial inference**: tại một thời điểm cho trước, một tập trạm được che giá trị PM2.5 và mô hình phải khôi phục các giá trị này từ các trạm lân cận cùng với các đặc trưng phụ trợ.

Các thí nghiệm hiện tại được tổ chức trong thư mục `STFNN/`, trong đó `STFNN/korea/` là workflow chính và `STFNN/thailand/` giữ các thí nghiệm đối chiếu trên Thailand. Các bảng kết quả được chuẩn hóa dưới `reports/tables/`, hình minh họa dưới `reports/figures/`, còn checkpoint và training log được lưu trong `STFNN/logs/`.

Dataset chính của báo cáo là Korea. Thailand được sử dụng như một dataset phụ nhằm kiểm tra xem các kết luận quan sát được trên Korea có lặp lại ở một vùng địa lý khác hay không. Cách trình bày này giúp tránh trộn lẫn hai bộ dữ liệu có đặc tính rất khác nhau vào cùng một leaderboard.

### 3.1.2. Phần Cứng Và Thư Viện

Các thí nghiệm được triển khai chủ yếu trong notebook Python. Huấn luyện local sử dụng môi trường `gpu_env` với PyTorch CUDA trên GPU RTX 3050 Laptop GPU; một số checkpoint residual được huấn luyện trên Kaggle để giảm thời gian chạy. Các thư viện chính gồm PyTorch cho mô hình học sâu, NumPy/Pandas cho xử lý dữ liệu, scikit-learn cho các baseline classical ML, Matplotlib cho trực quan hóa và Google Earth Engine cho trích xuất Sentinel-5P.

[LIMITATION] Phần cứng local có VRAM hạn chế nên một số thí nghiệm nặng, đặc biệt train-from-scratch ablation nhiều biến thể, không phù hợp để chạy đầy đủ trên máy local. Những run chính cần thời gian dài được ưu tiên chạy trên Kaggle.

### 3.1.3. Notebook, Checkpoint Và Experiment Registry

Các notebook chính được dùng trong chương này gồm:

| Nhóm | Notebook / nguồn | Vai trò |
|---|---|---|
| Benchmark chính | `STFNN/korea/baselines_comparison_korea.ipynb` | So sánh Global mean, Station mean, Spatial IDW, ST-IDW, Persistence và STFNN baseline |
| Baseline ML | `knn_baseline_korea.ipynb`, `rf_baseline_korea.ipynb` | So sánh với KNN và Random Forest |
| Deep baseline | `graphmae_baseline_korea.ipynb` | GraphMAE-style masked graph autoencoder |
| STFNN variants | `stfnn_variants_comparison_korea.ipynb` | So sánh STFNN baseline, Residual STFNN with/without S5P |
| Diagnostic | `probe_model_korea.ipynb`, `attention_viz_korea.ipynb`, `residual_feature_mask_eval_korea.ipynb` | Phân tích mode collapse, attention và độ nhạy feature |
| Registry | `reports/experiment_registry.md` | Nguồn tổng hợp checkpoint, config và kết luận |

[LIMITATION] Các kết quả chính hiện được báo cáo theo checkpoint/run đơn, chưa phải trung bình nhiều seed. Vì vậy các chênh lệch rất nhỏ, đặc biệt ở mức 0.001-0.005 MAE, được diễn giải thận trọng.

## 3.2. Thống Kê Dữ Liệu

### 3.2.1. Korea Dataset

Bộ dữ liệu Korea là dataset chính của đồ án. Tensor đầu vào có dạng `(T, N, C) = (8760, 612, 16)`, tương ứng với 8760 giờ trong năm 2025, 612 vị trí trạm và 16 kênh dữ liệu. Metadata được lưu tại `data/korea/stfnn/meta.json`.

Các kênh dữ liệu gồm:

| Slot | Ý nghĩa |
|---:|---|
| 0 | PM2.5 label |
| 1 | `pm10_unused`, placeholder theo format STFNN gốc |
| 2-5 | Sentinel-5P: CO, NO2, absorbing aerosol index, SO2 |
| 6-10 | Khí tượng: rain, temperature, pressure, humidity, wind speed |
| 11-15 | Discrete/time: wind direction, weather, hour, weekday, holiday |

Điểm cần chú ý là slot `pm10_unused` không chứa PM10 thật trong dataset Korea. Slot này được giữ để tương thích với format input của source STFNN gốc, nhưng toàn bộ giá trị là NaN và không nên được diễn giải như một biến quan sát.

Thống kê PM2.5 của Korea cho thấy median PM2.5 là 13.0, mean khoảng 16.51 và p95 là 41.0. Tuy nhiên, max đạt 985, cao hơn rất nhiều so với p99.9 là 94. Điều này cho thấy tồn tại một số outlier rất hiếm nhưng có thể ảnh hưởng đáng kể đến RMSE. Vì vậy trong đánh giá, MAE được dùng làm chỉ số chính, còn RMSE được dùng để phản ánh độ nhạy với lỗi lớn.

| Chỉ số Korea PM2.5 | Giá trị |
|---|---:|
| Số giá trị hữu hạn | 5,027,282 |
| Missing PM2.5 | 6.23% |
| Mean | 16.51 |
| Std | 12.97 |
| Median | 13.00 |
| p95 | 41.00 |
| p99.9 | 94.00 |
| Max | 985.00 |

Coverage theo trạm có median khoảng 95.63%, phản ánh chất lượng dữ liệu tốt hơn Thailand. Tuy nhiên, audit cũng phát hiện 1 station có coverage bằng 0 và 2 station có coverage không quá 50%. Đây là điểm cần được ghi nhận như một caveat data quality, dù ảnh hưởng tổng thể nhỏ do số lượng trạm lớn.

Sentinel-5P có mức missing khác nhau theo từng sản phẩm. Absorbing aerosol index gần như đầy đủ, trong khi CO và SO2 thiếu nhiều hơn. Điều này phù hợp với bản chất retrieval vệ tinh: không phải mọi ngày/mọi vị trí đều có quan sát hợp lệ cho từng sản phẩm.

| S5P channel | Missing rate |
|---|---:|
| CO column | 41.03% |
| NO2 column | 14.86% |
| Absorbing aerosol index | 0.19% |
| SO2 column | 56.46% |

### 3.2.2. Thailand Dataset

Thailand được dùng làm dataset đối chiếu. Tensor Thailand có dạng `(8784, 245, 16)`, tương ứng với giai đoạn từ 2025-04-30 đến 2026-04-30. So với Korea, Thailand có số trạm ít hơn, coverage theo trạm thấp hơn và phân phối PM2.5 có đuôi nặng hơn.

| Chỉ số Thailand PM2.5 | Giá trị |
|---|---:|
| Số giá trị hữu hạn | 1,640,115 |
| Missing PM2.5 | 23.79% |
| Mean | 24.78 |
| Std | 27.78 |
| Median | 20.00 |
| p95 | 54.80 |
| p99.9 | 349.00 |
| Max | 1690.00 |

Thailand có outlier PM2.5 lớn hơn Korea. Các điểm PM2.5 >= 500 chiếm khoảng 0.0243%, cao hơn Korea. Điều này giải thích vì sao các metric nhạy với outlier như RMSE cần được diễn giải cẩn thận, đặc biệt khi so sánh giữa hai dataset.

### 3.2.3. Missing Rate, Coverage Và Phân Phối PM2.5

Korea là dataset phù hợp hơn để làm trục chính của báo cáo vì có số trạm lớn hơn, coverage tốt hơn và workflow xử lý dữ liệu hiện sạch hơn. Thailand vẫn có giá trị vì nó là một bối cảnh khác: ít trạm hơn, missing cao hơn và phân phối PM2.5 có đuôi nặng hơn. Nếu một kết luận xuất hiện trên cả hai dataset, kết luận đó đáng tin hơn so với khi chỉ quan sát trên Korea.

Tuy nhiên, báo cáo không nên gộp Thailand và Korea vào cùng một bảng leaderboard duy nhất. Hai dataset có phân phối, coverage và bối cảnh địa lý khác nhau. Vì vậy Korea được dùng cho benchmark chính, còn Thailand được dùng ở phần so sánh chéo.

### 3.2.4. Trực Quan Hóa Vị Trí Trạm

Các notebook hiện có đã hỗ trợ đọc `stat_loc.csv` để phân tích vị trí trạm. Trong bản báo cáo cuối, phần này nên chèn bản đồ phân bố trạm Korea và Thailand để làm rõ khác biệt về mật độ quan trắc. Korea có số trạm lớn hơn và coverage tốt hơn, trong khi Thailand có số trạm ít hơn và missing cao hơn.

[TODO] Cần bổ sung hình bản đồ trạm chính thức vào `reports/figures/` trước khi xuất DOCX cuối. Nếu chưa tạo hình, phần này giữ vai trò mô tả và sẽ được hoàn thiện sau.

### 3.2.5. Thống Kê S5P Missing

S5P missing đã được thống kê riêng theo từng sản phẩm ở phần Korea dataset. Đây là thông tin quan trọng vì mức thiếu dữ liệu của CO và SO2 khá cao. Trong báo cáo cuối, bảng S5P missing nên được đặt cạnh mô tả tích hợp S5P để người đọc thấy rõ hạn chế của dữ liệu vệ tinh trước khi đi vào kết quả with/without S5P.

## 3.3. Kết Quả Chính Trên Korea

### 3.3.1. Bảng So Sánh Baseline

Bảng benchmark chính được tổng hợp tại `reports/tables/final_korea_benchmark.csv`. Các phương pháp được chia thành bốn nhóm: heuristic, classical ML, deep graph baseline và STFNN variants.

| Model | Role | Val MAE | Test MAE | Ghi chú |
|---|---|---:|---:|---|
| Global mean | Reference | 10.9927 | 8.6221 | Mean PM2.5 từ train split |
| Station mean | Reference | 10.7698 | 8.4014 | Per-station historical mean |
| Spatial IDW (k=6) | Main spatial baseline | 3.9145 | 4.1598 | [CHECK] canonical baseline table |
| ST-IDW (window=6, skip=4) | Spatial-temporal baseline | 4.6761 | 5.1498 | Temporal extension of IDW |
| Persistence (last hour) | Autoregressive reference | 2.9164 | 3.1397 | Không apples-to-apples với arbitrary-location inference |
| KNN(k=6) | Classical baseline | 3.9542 | 4.1924 | Best tested KNN |
| RandomForestRegressor | Classical ML baseline | 3.9575 | 4.1225 | RF over neighbor/covariate features |
| GraphMAE-style | Deep graph baseline | 4.0133 | 4.1770 | Self-contained masked autoencoder |
| STFNN baseline | Main STFNN baseline | 3.5469 | 3.8258 | Original STFNN objective |
| Residual STFNN + QE (no S5P) | Main proposed variant | 3.5030 | 3.7884 | Best current STFNN variant |
| Residual STFNN + QE + S5P | S5P variant | 3.5037 | 3.7893 | S5P enabled, slightly worse than no-S5P |

Kết quả cho thấy các baseline đơn giản như Global mean và Station mean không đủ tốt cho bài toán masked-station inference. Spatial IDW là baseline không học mạnh nhất trong nhóm heuristic hiện tại, với test MAE 4.1598. KNN và Random Forest có kết quả gần Spatial IDW nhưng không vượt rõ ràng. GraphMAE-style baseline cũng chưa đạt được hiệu quả của STFNN.

STFNN baseline đạt test MAE 3.8258, tốt hơn Spatial IDW trong bảng benchmark chính. Residual STFNN tiếp tục cải thiện nhẹ, đạt test MAE 3.7884 khi không dùng S5P và 3.7893 khi dùng S5P.

Persistence đạt test MAE 3.1397, thấp hơn tất cả các phương pháp spatial inference. Tuy nhiên, Persistence dùng PM2.5 quá khứ của chính trạm cần dự đoán. Với bài toán chọn một vị trí bất kỳ hoặc suy luận tại trạm không quan sát, giả định này không còn công bằng. Do đó Persistence được giữ như autoregressive reference, không phải baseline chính để kết luận về spatial inference.

[CHECK] Một điểm quan trọng cần audit thêm là Spatial IDW trong `korea_baselines_comparison.csv` khác R0 Spatial IDW trong `korea_residual_feature_mask_eval.csv`. Bảng benchmark chính hiện dùng số từ `korea_baselines_comparison.csv` làm canonical spatial baseline, còn R0 trong feature-mask eval chỉ dùng để so sánh nội bộ trong cùng residual checkpoint/protocol.

### 3.3.2. STFNN Baseline

STFNN baseline là mô hình STFNN gốc được điều chỉnh để dùng với tensor Korea. Mô hình nhận neighbor set theo không gian-thời gian và dự đoán giá trị PM2.5 tại các trạm bị mask. Trong thiết lập Korea hiện tại, STFNN baseline cải thiện so với Spatial IDW trong bảng benchmark chính.

Tuy vậy, phân tích probe cho thấy phần feature path của STFNN không đóng góp nhiều như kỳ vọng. Các kết quả trước đó cho thấy tỉ lệ `|est_labels| / |ngb_label|` rất nhỏ, correlation giữa phần estimate từ feature và target thấp, trong khi phần dự đoán từ neighbor label quyết định phần lớn output. Điều này cho thấy STFNN có xu hướng dựa vào neighbor PM2.5 và learned attention hơn là khai thác mạnh các feature ngoại sinh.

### 3.3.3. Residual STFNN

Residual STFNN được triển khai để xử lý hiện tượng này. Thay vì buộc mô hình học toàn bộ giá trị PM2.5 từ đầu, residual formulation dùng Spatial IDW như anchor rồi học phần correction:

```text
prediction = spatial_idw_anchor(neighbor_pm25) + learned_correction(features, attention)
```

Cách này giúp mô hình bắt đầu từ một baseline không gian hợp lý, sau đó chỉ cần học phần sai lệch còn lại. Trên Korea, Residual STFNN giảm test MAE từ 3.8258 xuống khoảng 3.7884-3.7893. Mức cải thiện này không lớn, nhưng nhất quán với quan sát trên Thailand: residual target có ích hơn so với việc chỉ ghép thêm S5P vào feature vector.

| STFNN variant | Val MAE | Test MAE | Nhận xét |
|---|---:|---:|---|
| STFNN baseline | 3.5469 | 3.8258 | Original objective |
| Residual STFNN + QE (no S5P) | 3.5030 | 3.7884 | Tốt nhất hiện tại |
| Residual STFNN + QE + S5P | 3.5037 | 3.7893 | S5P không cải thiện |

Mức cải thiện của residual variant so với STFNN baseline là khoảng 0.044 MAE trên validation và 0.037 MAE trên test. Đây là cải thiện nhỏ nhưng có ý nghĩa thực nghiệm hơn so với chênh lệch S5P on/off, vốn chỉ ở mức khoảng 0.001 MAE.

### 3.3.4. So Sánh Với KNN, RF, GraphMAE-style

KNN, Random Forest và GraphMAE-style được dùng để đảm bảo STFNN không chỉ được so với các heuristic đơn giản. KNN(k=6) đạt test MAE 4.1924, Random Forest đạt 4.1225 và GraphMAE-style đạt 4.1770. Các kết quả này đều thấp hơn STFNN baseline và Residual STFNN trong bảng benchmark hiện tại.

Điều này cho thấy lợi thế của STFNN trong thiết lập Korea không chỉ đến từ việc dùng neighbor PM2.5 đơn giản, mà còn đến từ cơ chế học trọng số tổng hợp neighbor. Tuy vậy, GraphMAE-style ở đây là baseline tự triển khai, không phải reproduction chính thức của GraphMAE paper, nên chỉ nên xem như một deep graph reference.

### 3.3.5. Nhận Xét Về Persistence Baseline

Persistence đạt test MAE thấp nhất trong bảng benchmark nhưng sử dụng PM2.5 quá khứ của chính trạm cần dự đoán. Do đó nó không cùng giả định với bài toán chọn điểm bất kỳ hoặc suy luận tại trạm không quan sát. Trong báo cáo, Persistence nên được giữ như autoregressive reference để cho thấy temporal signal rất mạnh, nhưng kết luận chính về spatial inference nên dựa trên Spatial IDW, ST-IDW, KNN, RF, GraphMAE-style và STFNN.

## 3.4. Phân Tích Đóng Góp Của Sentinel-5P

### 3.4.1. With S5P Vs Without S5P

Một mục tiêu quan trọng của đồ án là đánh giá liệu Sentinel-5P có giúp cải thiện suy luận PM2.5 hay không. Dữ liệu S5P được tích hợp dưới dạng daily atmospheric background: mỗi ngày một giá trị tại từng trạm, sau đó broadcast cho các giờ trong ngày. Cách làm này không phải interpolation tùy tiện theo giờ, mà xem S5P như đặc trưng nền khí quyển trong ngày.

Tuy nhiên, kết quả hiện tại không cho thấy S5P tạo cải thiện rõ ràng. Bảng `reports/tables/s5p_contribution_summary.csv` tổng hợp các bằng chứng chính.

| Dataset | Phân tích | So sánh | Delta Val MAE | Delta Test MAE | Diễn giải |
|---|---|---|---:|---:|---|
| Korea | Paired residual checkpoint | with S5P - without S5P | 0.0006 | 0.0009 | S5P run hơi tệ hơn, khác biệt gần như noise |
| Korea | Eval-time masking | mask S5P vs full | 0.0009 | 0.0023 | Bỏ S5P chỉ làm MAE tăng rất nhỏ |
| Korea | Eval-time masking | S5P only vs full | 0.0507 | 0.0372 | S5P không đủ làm standalone correction |
| Thailand | Paired residual checkpoint | with S5P - without S5P | 0.0016 | -0.0130 | Khác biệt nhỏ và không ổn định giữa split |

### 3.4.2. Feature Masking

Feature masking được dùng để đánh giá độ nhạy của checkpoint với từng nhóm feature sau khi đã train. Đây không phải train-from-scratch ablation, nhưng rất hữu ích để kiểm tra checkpoint đang phụ thuộc vào nhóm feature nào.

Kết quả masking trên Korea cho thấy bỏ S5P chỉ làm test MAE tăng khoảng 0.0023 so với full meaningful features. Trong khi đó, bỏ discrete/time làm test MAE tăng khoảng 0.0539. Điều này cho thấy checkpoint nhạy hơn với discrete/time features so với S5P.

### 3.4.3. Kết Quả S5P Không Cải Thiện Đáng Kể

Kết luận an toàn là: **Sentinel-5P dạng daily point-feature chưa tạo cải thiện đáng kể trong thiết lập hiện tại**. Điều này không có nghĩa Sentinel-5P hoàn toàn vô ích cho PM2.5, mà chỉ cho thấy cách tích hợp hiện tại chưa khai thác được tín hiệu đủ mạnh.

### 3.4.4. Giải Thích Nguyên Nhân Có Thể

Có một số nguyên nhân hợp lý:

- Sentinel-5P đo column density hoặc aerosol index, trong khi PM2.5 mặt đất là nồng độ gần bề mặt.
- Overpass time của vệ tinh không khớp hoàn toàn với biến động theo giờ của PM2.5.
- Missing rate của CO và SO2 khá cao, lần lượt khoảng 41% và 56% trên Korea.
- Daily broadcast làm mất biến động trong ngày.
- Mô hình STFNN hiện có feature path yếu; ngay cả khi S5P có signal, kiến trúc hiện tại có thể chưa buộc mô hình dùng signal đó.

Do đó, kết quả âm về S5P vẫn có giá trị: nó chỉ ra rằng việc ghép trực tiếp retrieval products của Sentinel-5P vào feature vector không đủ để đảm bảo cải thiện PM2.5 inference. Các hướng tương lai có thể cần field encoder riêng, fusion có gating hoặc cơ chế học spatial prior từ ảnh vệ tinh thay vì chỉ lấy giá trị tại vị trí trạm.

## 3.5. Chẩn Đoán STFNN

### 3.5.1. Mode Collapse Của Feature Path

Các thí nghiệm diagnostic cho thấy STFNN không khai thác feature ngoại sinh mạnh như kỳ vọng ban đầu. Trong baseline checkpoint Korea, phần contribution từ feature-estimation path rất nhỏ so với phần neighbor-label path. Nói cách khác, mô hình chủ yếu dựa vào giá trị PM2.5 của các trạm lân cận, sau đó dùng attention để tổng hợp.

Kết quả feature masking trên residual checkpoint giúp nhìn rõ hơn độ nhạy của mô hình đối với từng nhóm feature:

| Variant | Ý nghĩa | Test MAE | Delta vs full |
|---|---|---:|---:|
| M1 full no pm10 | Full meaningful features, bỏ placeholder | 3.7891 | 0.0000 |
| M2 mask S5P | Bỏ S5P | 3.7914 | 0.0023 |
| M3 mask meteo | Bỏ meteo | 3.7909 | 0.0019 |
| M4 mask discrete | Bỏ discrete/time | 3.8429 | 0.0539 |
| M8 no external | Bỏ toàn bộ external features | 3.7949 | 0.0059 |

Kết quả này có hai ý nghĩa. Thứ nhất, `pm10_unused` không ảnh hưởng, vì M0 as-trained và M1 full no-pm10 cho kết quả giống nhau. Thứ hai, checkpoint nhạy với discrete/time features hơn S5P và meteo. Tuy nhiên, cần diễn giải cẩn thận: đây là eval-time masking, không phải train-from-scratch ablation. Khi bỏ một nhóm feature ở inference time, input distribution có thể khác với lúc train, nên không thể xem delta MAE là marginal gain tuyệt đối.

Một điểm đáng chú ý là bỏ discrete làm kết quả tệ hơn nhiều, trong khi bỏ toàn bộ external features lại chỉ làm xấu nhẹ. Điều này cho thấy mô hình đã học cách dùng discrete/time features để điều khiển correction path; nếu giữ meteo/S5P nhưng bỏ discrete, correction có thể trở nên lệch. Vì vậy kết luận an toàn là checkpoint phụ thuộc nhiều nhất vào nhóm discrete/time, còn S5P và meteo có tác động rất nhỏ trong checkpoint hiện tại.

### 3.5.2. Vai Trò Của Attention Path

Về attention path, các notebook probe và attention visualization cho thấy learned attention là thành phần có giá trị hơn feature path. Trên Korea, STFNN baseline vượt Spatial IDW trong bảng benchmark chính, nhưng probe lại cho thấy phần feature-estimation path gần như không mang signal độc lập. Điều này dẫn đến nhận định: giá trị chính của STFNN trong thiết lập hiện tại nằm ở cách học trọng số tổng hợp neighbor, không nằm ở việc khai thác S5P hay meteo.

### 3.5.3. Component Ablation

Component ablation V0-V4 được dùng để tách vai trò của feature path và attention path. Kết quả tổng quát từ các notebook ablation cho thấy khi tắt feature path, chất lượng dự đoán thay đổi rất nhỏ; trong khi thay learned attention bằng uniform hoặc IDW-style attention làm hiệu năng giảm rõ hơn. Điều này củng cố nhận định rằng attention path quan trọng hơn feature-estimation path trong checkpoint hiện tại.

### 3.5.4. Attention Visualization

Attention visualization giúp diễn giải mô hình ở mức trực quan hơn: mô hình chọn neighbor nào, trọng số có giống IDW không, và attention có thiên về thời điểm hiện tại hay lịch sử. Các kết quả hiện có cho thấy learned attention không hoàn toàn trùng với IDW, đặc biệt trên Korea. Tuy nhiên, phần này nên được trình bày như phân tích hỗ trợ, không phải kết luận định lượng chính.

[LIMITATION] Các kết luận diagnostic cần được hiểu trong phạm vi checkpoint đã huấn luyện. Để chứng minh marginal gain của từng nhóm feature một cách mạnh hơn, cần train-from-scratch ablation như R1/R4/R5. Hiện tại feature-mask eval đủ để phân tích độ nhạy, nhưng chưa đủ để kết luận nhân quả hoàn toàn.

## 3.6. So Sánh Chéo Với Thailand

### 3.6.1. Tóm Tắt Setup Thailand

Thailand được dùng như dataset đối chiếu nhằm kiểm tra xem các kết luận trên Korea có lặp lại trong một bối cảnh khác hay không. Hai dataset khác nhau rõ rệt: Korea có nhiều trạm hơn, coverage cao hơn và PM2.5 trung bình thấp hơn; Thailand có missing cao hơn và phân phối PM2.5 đuôi nặng hơn.

| Khía cạnh | Korea | Thailand |
|---|---:|---:|
| Số giờ | 8760 | 8784 |
| Số trạm | 612 | 245 |
| Missing PM2.5 | 6.23% | 23.79% |
| PM2.5 mean | 16.51 | 24.78 |
| PM2.5 median | 13.00 | 20.00 |
| PM2.5 p99.9 | 94.00 | 349.00 |

### 3.6.2. STFNN Vs Spatial IDW Trên Thailand

Bảng Thailand summary hiện được lưu tại `reports/tables/final_thailand_summary.csv`.

| Model | Val MAE | Test MAE | Nhận xét |
|---|---:|---:|---|
| Spatial IDW (k=6) | 7.9700 |  | Secondary spatial baseline |
| STFNN baseline | 7.9625 |  | Gần như bằng Spatial IDW |
| Residual STFNN + S5P | 7.8545 | 6.1900 | Residual target cải thiện |
| Residual STFNN (no S5P) | 7.8529 | 6.2030 | Validation hơi tốt hơn with-S5P |
| Quantize-Embed / exploratory |  | 6.2239 | Không dùng làm core claim |

### 3.6.3. S5P Contribution Trên Thailand

So sánh chéo cho thấy một pattern quan trọng: S5P không tạo đóng góp rõ ràng trên cả Korea và Thailand. Residual target có cải thiện nhẹ ở cả hai dataset, nhưng cải thiện này không đến từ S5P. Điều này làm cho kết luận về S5P mạnh hơn so với khi chỉ quan sát trên một dataset.

### 3.6.4. Điểm Giống Và Khác Giữa Korea Và Thailand

Điểm khác biệt lớn nằm ở attention path. Trên Thailand, STFNN baseline gần như tương đương Spatial IDW, cho thấy mô hình dễ collapse về nội suy không gian đơn giản. Trên Korea, STFNN baseline vượt Spatial IDW trong bảng benchmark chính, gợi ý learned attention học được pattern hữu ích hơn. Sự khác biệt này có thể đến từ mật độ trạm, coverage, phân phối PM2.5 và cấu trúc không gian của từng vùng.

Từ đó, kết luận cross-dataset là: **STFNN không phải lúc nào cũng vượt IDW; hiệu quả của attention phụ thuộc vào cấu trúc dữ liệu. Ngược lại, việc S5P point-feature không tạo gain đáng kể lại là kết luận lặp lại ở cả hai dataset.**

## 3.7. Thảo Luận

### 3.7.1. STFNN Hữu Ích Trong Điều Kiện Nào

Từ kết quả Korea và Thailand, STFNN hữu ích nhất khi learned attention có thể khai thác cấu trúc không gian tốt hơn IDW cố định. Điều này có vẻ rõ hơn ở Korea, nơi số trạm nhiều hơn và coverage tốt hơn. Ngược lại, trên Thailand, STFNN baseline gần Spatial IDW hơn, cho thấy khi dữ liệu thiếu nhiều hoặc cấu trúc không gian không thuận lợi, attention có thể collapse về một dạng nội suy đơn giản.

### 3.7.2. Vì Sao S5P Point-feature Chưa Hiệu Quả

S5P point-feature chưa hiệu quả vì nó không đồng nhất trực tiếp với PM2.5 mặt đất, có missing đáng kể ở một số channel, và chỉ được broadcast daily sang dữ liệu hourly. Ngoài ra, feature path hiện tại của STFNN không đủ mạnh để buộc mô hình khai thác S5P nếu neighbor PM2.5 đã cung cấp tín hiệu tốt hơn.

### 3.7.3. Ý Nghĩa Của Residual Formulation

Residual formulation có ý nghĩa thực dụng: thay vì học lại toàn bộ phép nội suy, mô hình bắt đầu từ Spatial IDW anchor rồi học phần correction. Cách này làm bài toán học dễ hơn và giảm rủi ro mô hình phá vỡ baseline không gian đã hợp lý. Kết quả residual tốt hơn STFNN baseline nhẹ trên Korea và Thailand, dù chưa chứng minh được S5P là nguồn cải thiện.

### 3.7.4. Hạn Chế Của Đồ Án

Thứ nhất, kết quả hiện tại chủ yếu dựa trên single run/checkpoint. Điều này đủ để quan sát các effect size lớn, nhưng chưa đủ để khẳng định các chênh lệch rất nhỏ. Các delta ở mức 0.001-0.005 MAE, đặc biệt trong so sánh with/without S5P, nên được xem là noise nếu chưa có bootstrap hoặc multi-seed.

Thứ hai, benchmark hiện còn một điểm cần audit: Spatial IDW trong baseline table khác R0 Spatial IDW trong feature-mask eval. Trong báo cáo, hai con số này được tách vai trò: baseline table dùng làm canonical benchmark, còn R0 trong feature-mask chỉ dùng để so sánh nội bộ với residual checkpoint. Trước khi nộp bản cuối, nên kiểm tra lại sự khác biệt này để đảm bảo mọi kết luận apples-to-apples.

Thứ ba, Sentinel-5P được dùng dưới dạng daily point-feature tại vị trí trạm. Đây là cách tích hợp đơn giản và hợp lý cho bước đầu, nhưng chưa khai thác cấu trúc không gian đầy đủ của dữ liệu vệ tinh. Sentinel-5P vốn có thông tin trên trường không gian rộng hơn; việc chỉ lấy giá trị tại điểm trạm có thể làm mất signal gradient hoặc plume-scale.

Thứ tư, GraphMAE-style baseline trong đồ án là một baseline tự triển khai đơn giản, không phải reproduction chính thức của GraphMAE paper. Vì vậy nó chỉ đóng vai trò deep graph reference, không nên được diễn giải như so sánh đầy đủ với state-of-the-art GraphMAE.

Thứ năm, MAPE không ổn định trong bài toán này vì PM2.5 có nhiều giá trị nhỏ hoặc bằng 0. Do đó MAE được xem là metric chính. RMSE được báo cáo để phản ánh lỗi lớn và outlier, nhưng không dùng làm cơ sở duy nhất để xếp hạng mô hình.

## 3.8. Demo Hệ Thống Nếu Có

### 3.8.1. Mục Tiêu Demo

Demo hệ thống, nếu triển khai, nên phục vụ mục tiêu minh họa quy trình suy luận thay vì thay thế phần đánh giá định lượng. Người dùng chọn một vị trí hoặc trạm, hệ thống tìm các neighbor phù hợp, tính Spatial IDW anchor, chạy mô hình STFNN/residual và hiển thị kết quả cuối.

### 3.8.2. Luồng Suy Luận Tại Một Điểm Chọn

Luồng demo hợp lý gồm: chọn timestamp, chọn điểm cần dự đoán, xác định neighbor set, lấy PM2.5 của neighbor, lấy feature khí tượng/S5P tương ứng, tính spatial anchor, chạy correction của mô hình và xuất PM2.5 dự đoán. Nếu điểm chọn không phải trạm có sẵn, cần nội suy hoặc lấy feature theo tọa độ từ nguồn dữ liệu phù hợp.

### 3.8.3. Trực Quan Hóa Neighbor, IDW, STFNN Correction

Phần trực quan nên hiển thị bản đồ trạm lân cận, khoảng cách, trọng số IDW, giá trị PM2.5 neighbor, correction của mô hình và final prediction. Đây là cách giúp hội đồng thấy rõ mô hình không phải một hộp đen hoàn toàn: output cuối được tách thành phần baseline không gian và phần hiệu chỉnh học được.

## 3.9. Kết Luận Chương

Chương này đã trình bày quá trình triển khai và đánh giá các phương pháp suy luận PM2.5 trên Korea và Thailand. Kết quả chính trên Korea cho thấy STFNN baseline cải thiện so với các spatial baselines trong bảng benchmark chính, và Residual STFNN tiếp tục cải thiện nhẹ so với STFNN baseline. Tuy nhiên, so sánh with/without S5P và feature-mask eval đều cho thấy Sentinel-5P dạng daily point-feature chưa tạo đóng góp đáng kể.

Các phân tích chẩn đoán chỉ ra rằng feature path của STFNN có xu hướng yếu hoặc mode-collapsed, trong khi attention path và residual formulation mang lại giá trị thực tế hơn. Thailand củng cố kết luận này ở vai trò dataset đối chiếu: residual target có ích nhẹ, nhưng S5P không phải nguồn cải thiện chính.

Từ các kết quả này, định hướng hợp lý cho các bước tiếp theo là chuẩn hóa lại protocol Spatial IDW, bổ sung kiểm định độ tin cậy cho các delta nhỏ, và nếu tiếp tục khai thác Sentinel-5P thì cần chuyển từ point-feature đơn giản sang cơ chế fusion giàu cấu trúc hơn như field encoder, gated feature path hoặc spatial prior từ trường vệ tinh.
