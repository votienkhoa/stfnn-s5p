# Cơ sở lý thuyết và các nghiên cứu liên quan

## Các phương pháp nền

Các phương pháp nội suy không gian kinh điển dựa trên Tobler's First Law of Geography [2]: các điểm gần nhau có giá trị tương đồng hơn các điểm ở xa. Hai dòng phương pháp đại diện cho hướng này là Inverse Distance Weighting (IDW) [3] và Kriging — bổ sung cấu trúc tương quan không gian qua variogram [4]. Cả hai có ưu điểm đơn giản và dễ giải thích, nhưng giới hạn ở giả định đẳng hướng và phụ thuộc tuyến tính vào khoảng cách. Phần dưới đây trình bày chi tiết IDW cùng các biến thể không-thời gian và phương pháp học máy truyền thống được dùng làm baseline trong đồ án.

### Spatial IDW

Inverse Distance Weighting (IDW), gắn với phương pháp Shepard [3] cho dữ liệu phân bố không đều, là một phương pháp nội suy không gian kinh điển. Phương pháp dựa trên giả định các điểm gần nhau trong không gian có giá trị tương đồng hơn các điểm ở xa. Với vị trí truy vấn $q$ và tập trạm lân cận $\mathcal{N}(q)$, dự đoán Spatial IDW có dạng:

$$
\hat{y}_q = \sum_{i \in \mathcal{N}(q)} w_i y_i, \tag{1.1}
$$

trong đó $y_i$ là giá trị PM2.5 tại trạm lân cận $i$, còn $w_i$ là trọng số đã chuẩn hóa. Cách xác định trọng số phổ biến là:

$$
w_i = \frac{(d_i + \epsilon)^{-p}}{\sum_{j \in \mathcal{N}(q)} (d_j + \epsilon)^{-p}}, \tag{1.2}
$$

với $d_i$ là khoảng cách từ trạm $i$ đến vị trí truy vấn, $p$ là hệ số điều chỉnh mức suy giảm theo khoảng cách và $\epsilon$ là hằng số nhỏ tránh chia cho 0.

IDW đơn giản, không cần huấn luyện và dễ giải thích. Trong bài toán suy luận PM2.5, IDW là baseline đặc biệt quan trọng vì nó phản ánh giả định nền của nội suy không gian: khi trường ô nhiễm tương đối mượt, các trạm gần vị trí cần dự đoán cung cấp thông tin đủ tốt. Vì vậy, so sánh một mô hình học sâu phức tạp với Spatial IDW là cần thiết. Nếu mô hình không vượt IDW, kiến trúc học sâu chưa chắc đã khai thác thông tin bổ sung mà có thể chỉ tái tạo trung bình có trọng số theo khoảng cách.

### Spatio-Temporal IDW

Spatial IDW chỉ sử dụng quan sát tại cùng thời điểm, trong khi dữ liệu PM2.5 có tính liên tục theo thời gian. Nồng độ PM2.5 tại một giờ liên quan đến các giờ trước đó, đặc biệt khi điều kiện khí tượng ổn định hoặc nguồn phát thải không thay đổi đột ngột. Spatio-Temporal IDW mở rộng IDW bằng cách kết hợp khoảng cách không gian và độ trễ thời gian.

Spatio-Temporal IDW mở rộng (1.1)–(1.2) bằng cách bổ sung tổng theo độ trễ thời gian: dự đoán tại vị trí truy vấn $q$ ở thời điểm $t$ là tổng có trọng số trên các neighbor trong cả không gian và các độ trễ thời gian, với trọng số gồm hai thành phần — suy giảm theo khoảng cách không gian và suy giảm theo độ trễ thời gian. Khi độ trễ lớn, quan sát xa thời điểm cần dự đoán nhận trọng số nhỏ hơn.

Phương pháp này đưa thông tin lịch sử vào nội suy mà vẫn giữ tính đơn giản của IDW. Tuy nhiên, dạng suy giảm theo thời gian thường được xác định thủ công. ST-IDW không tự học quan hệ phi tuyến giữa khí tượng, nguồn phát thải và PM2.5, cũng không học được neighbor nào đáng tin hơn trong từng bối cảnh cụ thể. Do đó, ST-IDW phù hợp làm baseline heuristic, nhưng có giới hạn khi trường ô nhiễm biến đổi phức tạp.

### KNN và Random Forest cho bài toán nội suy

K-nearest neighbors (KNN) là một baseline đơn giản khác cho bài toán nội suy. Với mỗi vị trí cần dự đoán, KNN chọn $k$ trạm gần nhất và tổng hợp giá trị từ các trạm này, thường bằng trung bình cộng hoặc một luật tổng hợp đơn giản. So với IDW, KNN nhấn mạnh bước lựa chọn neighbor hơn là thiết kế công thức trọng số liên tục theo khoảng cách. Khi KNN gán trọng số nghịch đảo khoảng cách, nó tiến gần dạng IDW bị giới hạn trong $k$ neighbor gần nhất. Vì vậy, báo cáo này diễn giải KNN chủ yếu như baseline lựa chọn neighbor, còn Spatial IDW là baseline nội suy theo trọng số khoảng cách.

Random Forest là mô hình học máy dạng ensemble, kết hợp nhiều cây quyết định để mô hình hóa quan hệ phi tuyến giữa đầu vào và đầu ra. Với bài toán PM2.5, đầu vào của Random Forest gồm tọa độ, khoảng cách đến neighbor, PM2.5 của neighbor, đặc trưng khí tượng, thời gian và dữ liệu phụ trợ. So với KNN và IDW, Random Forest học được tương tác phi tuyến giữa các biến. Tuy nhiên, mô hình này không tự nhiên biểu diễn mạng lưới trạm dưới dạng đồ thị; quan hệ không gian phải được mã hóa thủ công thành đặc trưng.

Trong đồ án, KNN và Random Forest đóng vai trò baseline học máy truyền thống. Chúng kiểm tra liệu STFNN có tạo cải thiện thực sự so với các phương pháp không dùng kiến trúc đồ thị phức tạp hay không.

### Hạn chế của các phương pháp truyền thống

Các phương pháp truyền thống đơn giản và dễ diễn giải, nhưng dựa trên các giả định cố định. IDW giả định ảnh hưởng của một trạm chỉ phụ thuộc vào khoảng cách đến vị trí truy vấn. Giả định này phù hợp khi trường PM2.5 biến đổi mượt, nhưng hạn chế trong môi trường đô thị, nơi hướng gió, địa hình, nguồn phát thải và rào cản vật lý làm ô nhiễm lan truyền không đẳng hướng.

ST-IDW bổ sung chiều thời gian nhưng vẫn yêu cầu lựa chọn trước dạng suy giảm theo thời gian. KNN không mô hình hóa mức độ tin cậy khác nhau của từng neighbor ngoài tiêu chí gần nhất. Random Forest học được phi tuyến, nhưng phụ thuộc vào feature engineering và không trực tiếp học attention giữa các trạm.

Những hạn chế này tạo động lực cho các mô hình học sâu không-thời gian. Thay vì cố định công thức trọng số, mô hình học sâu học cách tổng hợp neighbor theo ngữ cảnh, khai thác embedding vị trí-thời gian và kết hợp các biến ngoại sinh một cách linh hoạt. Đồ án lựa chọn STFNN vì kiến trúc này được thiết kế trực tiếp cho bài toán khôi phục trường không-thời gian từ các quan sát rời rạc.

## Học sâu cho dữ liệu không-thời gian

Trong thập kỷ vừa qua, các phương pháp học sâu cho suy luận chất lượng không khí đã phát triển theo hai hướng chính. Hướng thứ nhất là Spatio-Temporal Graph Neural Networks (STGNN), kết hợp graph neural networks với mô-đun chuỗi thời gian (RNN, TCN). Hai nghiên cứu tiêu biểu là MCAM [5] (Multi-channel Attention Model, IJCAI 2021) sử dụng multi-channel attention block để nắm bắt tương quan tĩnh và động giữa các trạm, và AirFormer [6] (AAAI 2023) áp dụng transformer cho dự đoán PM2.5 quy mô quốc gia trên dataset Trung Quốc. Các phương pháp STGNN biểu diễn dữ liệu dưới dạng đồ thị động và khai thác cấu trúc không gian qua message passing.

Hướng thứ hai là Neural Processes và các biến thể autoencoder. Sequential Neural Processes [7] (NeurIPS 2019) đặt nền móng cho việc kết hợp neural process với chuỗi quan sát; trên nền tảng này, STGNP [8] (Hu et al., 2023) mở rộng cho ngoại suy không-thời gian bằng Bayesian graph aggregator, cho phép ước lượng bất định ngoài giá trị trung bình. Trong khi đó, GraphMAE [9] và các biến thể masked graph autoencoder áp dụng paradigm masked modeling — phổ biến từ NLP và CV — cho dữ liệu đồ thị, học khôi phục thuộc tính node từ phần graph còn quan sát.

Gần đây, Feng et al. [10] đề xuất Spatio-Temporal Field Neural Network (STFNN) — kiến trúc trung tâm của đồ án — biểu diễn chất lượng không khí như một trường liên tục trong không gian-thời gian thay vì đồ thị rời rạc. STFNN sử dụng Implicit Neural Representation [11], [12] để học gradient của trường, kết hợp với ngữ cảnh cục bộ qua framework Pyramidal Inference. Các phần tiếp theo trình bày các nền tảng kỹ thuật của hướng học sâu cho dữ liệu không-thời gian, chuẩn bị cho mô tả chi tiết kiến trúc STFNN ở 1.3.

### Dữ liệu trạm dưới dạng đồ thị

Mạng lưới trạm quan trắc được biểu diễn dưới dạng đồ thị, trong đó mỗi node tương ứng với một trạm và cạnh biểu diễn quan hệ giữa các trạm. Quan hệ này được xác định bằng khoảng cách địa lý, tương quan lịch sử, cùng vùng hành chính hoặc các đặc trưng vật lý như hướng gió. Cách biểu diễn này phù hợp với dữ liệu trạm vì các trạm không nằm trên lưới đều và mật độ trạm thay đổi theo khu vực.

Tại mỗi thời điểm, mỗi node mang nhiều thuộc tính, gồm PM2.5, khí tượng, thời gian và các đặc trưng phụ trợ. Bài toán khôi phục trạm bị che trở thành bài toán dự đoán thuộc tính node dựa trên thuộc tính của các node lân cận. Khi xét thêm chiều thời gian, bài toán trở thành suy luận trên đồ thị động hoặc đồ thị có tín hiệu biến đổi theo thời gian.

Biểu diễn đồ thị cho phép mô hình khai thác cả cấu trúc không gian và quan hệ giữa các trạm. Thay vì xử lý từng trạm độc lập, mô hình truyền thông tin từ trạm quan sát đến trạm mục tiêu. Đây là nền tảng cho graph neural network và attention-based aggregation.

### Graph Neural Networks và attention

Graph Neural Networks (GNN) học biểu diễn node bằng cách tổng hợp thông tin từ các node lân cận theo quy trình message passing. Ở mỗi lớp, một node cập nhật representation hiện tại của nó bằng cách kết hợp với thông tin tổng hợp từ tập neighbor, qua hàm thông điệp (xử lý đặc trưng neighbor và đặc trưng cạnh) và phép tổng hợp (trung bình, max, hay attention). Cách chọn các hàm này quyết định khả năng biểu diễn quan hệ không gian của mô hình.

Trong bài toán PM2.5, GNN cho phép trạm mục tiêu nhận thông tin từ các trạm lân cận. Tuy nhiên, khi graph được xây dựng cố định theo khoảng cách, mô hình vẫn bị giới hạn bởi giả định không gian ban đầu. Attention khắc phục một phần hạn chế này bằng cách học trọng số tổng hợp neighbor. Thay vì xem mọi neighbor có vai trò như nhau, attention cho phép mô hình quyết định neighbor nào quan trọng hơn trong từng ngữ cảnh.

Cơ chế attention được giới thiệu trong Transformer [15] và sau đó mở rộng cho dữ liệu đồ thị qua các mô hình như Graph Attention Network [16]. Cơ chế này phù hợp với dữ liệu không-thời gian vì mức độ liên quan giữa hai trạm thay đổi theo thời điểm. Hai trạm gần nhau tương quan mạnh trong điều kiện gió ổn định, nhưng tương quan yếu hơn khi có nguồn phát thải cục bộ hoặc biến động khí tượng. Do đó, attention-based aggregation là hướng tiếp cận tự nhiên cho bài toán suy luận PM2.5.

### Masked modeling và GraphMAE-style baseline

Masked modeling là chiến lược huấn luyện trong đó một phần dữ liệu đầu vào bị che và mô hình khôi phục phần bị che. Ý tưởng này được áp dụng rộng rãi trong xử lý ngôn ngữ tự nhiên, thị giác máy tính và gần đây là học biểu diễn đồ thị. Trong bối cảnh đồ thị, GraphMAE [9] là đại diện tiêu biểu của hướng masked graph autoencoder. Phương pháp che thuộc tính của một số node và huấn luyện encoder-decoder để tái tạo thuộc tính đó từ cấu trúc graph và các node còn lại.

Thiết lập masked modeling phù hợp với bài toán chất lượng không khí vì sự thiếu dữ liệu tại trạm là hiện tượng phổ biến. Khi mô hình huấn luyện bằng cách che ngẫu nhiên một phần trạm, nó học cách suy luận giá trị bị thiếu từ bối cảnh lân cận. Cách thiết lập này gần với mục tiêu thực tế hơn việc chỉ tối ưu trên các quan sát đầy đủ.

Trong đồ án, GraphMAE-style đóng vai trò baseline học sâu. Mục tiêu không phải tái lập đầy đủ một mô hình GraphMAE chuẩn, mà xây dựng một đối chứng hợp lý cho câu hỏi: một masked graph autoencoder đơn giản có cạnh tranh được với STFNN trên cùng bài toán khôi phục PM2.5 hay không. Baseline này đặt STFNN trong bối cảnh rộng hơn của các phương pháp masked graph learning.

## Spatio-Temporal Field Neural Network

### Mục tiêu và biểu diễn STFNN

#### STFNN trong khung Implicit Neural Representation

Spatio-Temporal Field Neural Network (STFNN) được Feng et al. [10] đề xuất cho bài toán suy luận chất lượng không khí từ các quan sát rời rạc. Khác với phương pháp dựa trên lưới đều hoặc trên đồ thị tĩnh thuần túy, STFNN sử dụng kiến trúc Implicit Neural Representation (INR) [11], [12]. INR là dòng coordinate-based neural network: mạng nhận tọa độ không-thời gian làm đầu vào và xuất giá trị trường tại điểm đó, qua đó biểu diễn ngầm một hàm liên tục trên miền tọa độ. Mỗi trạm quan trắc vì vậy được xem không chỉ là node rời rạc, mà còn là điểm lấy mẫu của một trường liên tục.

#### Hai góc nhìn: STF (global) và STG (local)

Bài báo STFNN [10] định vị mô hình qua hai góc nhìn bổ sung lẫn nhau.

**Spatio-Temporal Field (STF)** — góc nhìn toàn cục. Trường PM2.5 được biểu diễn bởi một hàm vô hướng $G : \mathbb{R}^3 \to \mathbb{R}$ ánh xạ tọa độ $(\text{lng}, \text{lat}, t)$ sang nồng độ. STF nhấn mạnh tính liên tục và đồng nhất giữa không gian và thời gian. Khung INR phù hợp với góc nhìn này vì cho phép biểu diễn ngầm một trường liên tục, truy vấn được tại bất kỳ tọa độ nào. Tuy nhiên, fit trực tiếp $G$ là bài toán khó; lý do và hướng giải quyết qua trường gradient được trình bày ở 1.3.1.3.

**Spatio-Temporal Graph (STG)** — góc nhìn cục bộ. Mỗi truy vấn được vây quanh bởi một tập neighbor gồm các trạm quan sát được trong vùng. Tập neighbor cấu thành một đồ thị cục bộ, cung cấp thông tin chi tiết về biến thiên gần target.

Hai góc nhìn không thay thế nhau. STF cho biểu diễn toàn cục, STG cho biểu diễn cục bộ chi tiết. STFNN kết hợp cả hai trong một framework gọi là Pyramidal Inference, được trình bày ở 1.3.2.

Hình 1.1 minh họa luồng dữ liệu ở mức khái niệm của STFNN. Query station và neighbor set được mã hóa theo không-thời gian, sau đó đi qua các thành phần Readout, Ring Estimation và Neighbor Aggregation để tạo dự đoán PM2.5 tại target.

![Hình 1.1. Luồng dữ liệu khái niệm của STFNN.](../figures/stfnn_architecture_concept.png)

#### Hai thách thức và lý do học gradient

Bài báo gốc [10] xác định hai khó khăn khi mô hình hóa STF của không khí bằng INR.

**Thách thức 1**: hàm $G$ rất phức tạp vì quá trình phát thải và lan truyền PM2.5 phụ thuộc vào nhiều yếu tố (khí tượng, địa hình, nguồn). Học trực tiếp $G$ khó. **Giải pháp**: học gradient $\mathbf{F} \approx \nabla G$ thay vì $G$. Cách tiếp cận này lấy cảm hứng từ residual learning trong ResNet [17]: học phần biến thiên dễ hơn học giá trị tuyệt đối. Trường vector $\mathbf{F}$ vừa mô tả mức độ thay đổi, vừa cho biết hướng khuếch tán của chất ô nhiễm.

**Thách thức 2**: INR có spectral bias, ưu tiên học hàm tần số thấp [18], [11], dễ bỏ qua biến thiên cục bộ tần số cao. **Giải pháp**: bổ sung ngữ cảnh cục bộ qua STG. Khi suy luận target, mô hình không chỉ dựa vào trường toàn cục mà còn dựa vào các neighbor gần — tổ chức theo Pyramidal Inference (1.3.2).

#### Biểu diễn trường và path integral

Giả sử $G(\mathbf{s}, t)$ là trường vô hướng PM2.5, $\mathbf{s} = (\text{lng}, \text{lat})$. STFNN học trường vector $\mathbf{F}$ xấp xỉ gradient của $G$:

$$
\mathbf{F}(\mathbf{s}, t) \approx \nabla G(\mathbf{s}, t). \tag{1.3}
$$

Nếu neighbor $i$ có tọa độ $\mathbf{c}_i$ và giá trị quan sát $y_i$, target có tọa độ $\mathbf{c}_q$, thì giá trị tại target được khôi phục bằng curve integral của $\mathbf{F}$ trên đường $l$ nối $\mathbf{c}_i$ đến $\mathbf{c}_q$:

$$
y_q = y_i + \int_{l} \mathbf{F}(\mathbf{r}) \cdot d\mathbf{r}. \tag{1.4}
$$

trong đó $y_q$ là giá trị PM2.5 cần khôi phục tại target, $\mathbf{r}$ là vector vị trí không-thời gian chạy dọc theo đường tích phân $l$, và $d\mathbf{r}$ là vi phân vector dịch chuyển dọc $l$.

Đây là dạng liên tục, phù hợp với khung INR. Ký hiệu phần hiệu chỉnh là $\Delta_i = \int_{l} \mathbf{F} \cdot d\mathbf{r}$, ta có dự đoán per-neighbor:

$$
\hat{y}_q^{(i)} = y_i + \Delta_i. \tag{1.5}
$$

Do giới hạn của tính toán số, curve integral được rời rạc hóa. Ký hiệu $\mathbf{z}=(\mathbf{s},t)$ là tọa độ không-thời gian, $\mathbf{z}_{i,r}$ là điểm trung gian thứ $r$ trên đường từ $\mathbf{c}_i$ đến $\mathbf{c}_q$, và $\Delta\mathbf{z}_{i,r}$ là vector dịch chuyển cục bộ. Phần hiệu chỉnh trở thành:

$$
\Delta_i \approx \sum_{r=1}^{m} \mathbf{F}(\mathbf{z}_{i,r})^{\top} \Delta \mathbf{z}_{i,r}, \tag{1.6}
$$

trong đó $m$ là số bước suy luận trung gian. Module RingEstimation (1.3.3.3) chịu trách nhiệm thực hiện phép rời rạc này. Trường gradient cho phép mô hình biểu diễn biến thiên không đều của PM2.5 do nguồn phát thải cục bộ, hướng gió và điều kiện khí tượng — nhưng chỉ khi nhánh đặc trưng thật sự học được tín hiệu hữu ích. Khi $\Delta_i$ suy biến về 0, mô hình suy biến về dạng nội suy có trọng số; điều này được phân tích chi tiết ở 1.3.2.2.

### Pyramidal Inference: framework hợp nhất STF và STG

Pyramidal Inference là framework chính của STFNN, kết hợp góc nhìn STF và góc nhìn STG thành một quy trình suy luận hai bước.

**Bước 1 — Suy luận trường theo từng neighbor (STF)**: với mỗi neighbor $i$ trong tập $\mathcal{N}(q)$, mô hình ước lượng $\hat{y}_q^{(i)} = y_i + \Delta_i$ qua path integral (1.4)–(1.6). Bước này khai thác STF: trường liên tục cho phép suy luận từ bất kỳ neighbor nào về target.

**Bước 2 — Tổng hợp neighbor (STG)**: tổng hợp các ước lượng bằng trọng số học được $w_i$, với $\sum_i w_i = 1$:

$$
\hat{y}_q = \sum_{i \in \mathcal{N}(q)} w_i \left(y_i + \Delta_i\right). \tag{1.7}
$$

Bước này khai thác STG: trọng số phản ánh mức độ tin cậy của từng neighbor trong bối cảnh không-thời gian cụ thể. Tổ hợp hai bước cho phép STFNN vừa khai thác tính liên tục toàn cục của trường (bước 1), vừa dùng cấu trúc cục bộ của đồ thị để bổ sung ngữ cảnh tần số cao và giảm spectral bias của INR (bước 2). Pyramidal Inference vì vậy là **framework lai**, không phải chuỗi suy luận tuần tự nhiều tầng.

#### Mask reconstruction

Quá trình huấn luyện STFNN dựa trên cơ chế mask reconstruction. Tại mỗi epoch, một phần các trạm được chọn ngẫu nhiên làm target, giá trị PM2.5 của chúng bị che khỏi input. Mô hình phải khôi phục các giá trị này từ neighbor quan sát được. Cách thiết lập mô phỏng tình huống thực tế khi một số trạm thiếu dữ liệu hoặc khi cần ước lượng tại vị trí không có quan trắc trực tiếp.

Hình 1.2 mô tả trực quan thiết lập masked-station reconstruction. Target bị che không được đưa vào neighbor set; dự đoán tại target phải được suy luận từ các trạm quan sát được xung quanh.

![Hình 1.2. Thiết lập khôi phục trạm bị che.](../figures/masked_station_reconstruction_concept.png)

Mask ratio quyết định mức độ thiếu dữ liệu trong huấn luyện. Mask ratio thấp cung cấp nhiều quan sát hơn và làm bài toán dễ hơn. Mask ratio cao buộc mô hình suy luận trong điều kiện ít thông tin, kiểm tra tốt hơn khả năng khai thác cấu trúc không gian. Trong đánh giá, cùng protocol mask phải được áp dụng công bằng cho mọi phương pháp so sánh.

#### Rủi ro mode collapse

Pyramidal Inference cải thiện được so với baseline truyền thống nhờ hai yếu tố: trọng số neighbor học được và phần hiệu chỉnh gradient $\Delta_i$. Khi cả hai hoạt động, mô hình biểu diễn được quan hệ không gian phức tạp hơn IDW.

Tuy nhiên, kiến trúc có rủi ro mode collapse về neighbor interpolation. Khi $\Delta_i$ gần bằng 0 hoặc không mang tín hiệu đáng kể, (1.7) suy biến thành trung bình có trọng số:

$$
\hat{y}_q \approx \sum_{i \in \mathcal{N}(q)} w_i y_i. \tag{1.8}
$$

Trong trường hợp này, đóng góp chính của STFNN nằm ở trọng số $w_i$ thay vì trường gradient. Hệ quả đặc biệt quan trọng đối với mục tiêu của đồ án: kiểm tra dữ liệu vệ tinh có cải thiện suy luận PM2.5 hay không. Khi nhánh đặc trưng collapse, việc thêm S5P dưới dạng đặc trưng không tạo khác biệt rõ dù vệ tinh chứa một phần tín hiệu vật lý.

Vì vậy, đánh giá STFNN không dừng ở bảng MAE/RMSE. Các kỹ thuật chẩn đoán cụ thể (feature masking, component ablation, attention visualization, probe model) được trình bày trong Chương 2 và kiểm chứng trong Chương 3.

### Kiến trúc STFNN

Bài báo STFNN [10] mô tả ba component trọng tâm: Spatio-Temporal Encoding, Ring Estimation và Neighbor Aggregation. Trong sơ đồ kiến trúc của bài báo, khối Readout xuất hiện như bước biến đổi đặc trưng quan sát thành biểu diễn gradient trước khi Ring Estimation suy luận qua các ring zone. Vì Readout là nơi các đặc trưng phụ trợ như khí tượng và Sentinel-5P đi vào nhánh gradient, đồ án tách khối này thành một tiểu mục riêng để phục vụ phần chẩn đoán feature path ở Chương 3.

#### Spatio-Temporal Encoding

Tọa độ $\mathbf{c} = [\text{lng}, \text{lat}, t]$ được mã hóa thành vector $\mathbf{p} \in \mathbb{R}^{10}$ với hai thành phần $\mathbf{p} = [\mathbf{p}_S, \mathbf{p}_T]$. Phần không gian $\mathbf{p}_S = [\text{lng}_z, \text{lat}_z] \in \mathbb{R}^2$ sử dụng tọa độ z-normalized. Phần thời gian $\mathbf{p}_T \in \mathbb{R}^8$ dùng hàm sin/cos với bốn chu kỳ tương ứng ngày, tuần, tháng, năm $\mathcal{T} = \{1, 7, 30.5, 365\}$ ngày:

$$
\mathbf{p}_{T,i} = \begin{cases} \sin\left(2\pi t / T_{\lfloor i/2 \rfloor + 1}\right) & i \mod 2 = 0 \\ \cos\left(2\pi t / T_{\lfloor i/2 \rfloor + 1}\right) & i \mod 2 \neq 0 \end{cases} \tag{1.9}
$$

trong đó $i \in \{0, 1, \ldots, 7\}$ là chỉ số chiều của vector $\mathbf{p}_T$, $t$ là thời điểm cần mã hóa (đơn vị ngày), và $T_k$ với $k = \lfloor i/2 \rfloor + 1 \in \{1, 2, 3, 4\}$ là chu kỳ thứ $k$ trong $\mathcal{T} = \{1, 7, 30.5, 365\}$ (lần lượt là ngày, tuần, tháng, năm).

Cách mã hóa phản ánh tính chu kỳ tự nhiên của dữ liệu thời gian và được sử dụng làm đầu vào cho các module phía sau. Mã hóa Spatio-Temporal cũng giải quyết vấn đề các node ở các thời điểm khác nhau bị "trộn" vào cùng một STG cục bộ: nhờ mã hóa vị trí, mỗi node giữ được dấu thời gian riêng.

#### Readout

Readout tạo biểu diễn gradient khởi đầu tại mỗi neighbor. Module nhận đầu vào gồm Spatio-Temporal Encoding $\mathbf{p}_i$ và các đặc trưng phụ trợ tại neighbor: đặc trưng liên tục (khí tượng, dữ liệu vệ tinh) và đặc trưng rời rạc (giờ, thứ, ngày nghỉ, hướng gió, loại thời tiết). Tất cả được hợp nhất qua MLP để tạo biểu diễn cục bộ cho nhánh Ring Estimation.

Vai trò của Readout: chuyển đổi bối cảnh quan sát tại neighbor thành vector biểu diễn sự thay đổi cục bộ. Nếu các biến ngoại sinh (khí tượng, Sentinel-5P) liên quan đến biến thiên PM2.5, tín hiệu đó phải đi qua Readout để ảnh hưởng đến $\Delta_i$. Readout vì vậy là thành phần then chốt để kiểm tra mô hình có thật sự sử dụng đặc trưng phụ trợ hay không.

#### RingEstimation

RingEstimation thực hiện rời rạc hóa path integral trong (1.6). Đường tích phân được chọn là đoạn thẳng từ neighbor đến target để đơn giản hóa tính toán. Bài báo gốc [10] chia vùng đa giác bao quanh target thành $m$ ring zone từ ngoài vào trong, với các transition node phân bố đều dọc theo đường suy luận. Mỗi ring zone tương ứng một bước rời rạc của tích phân. Tại bước $r$, mô hình ước lượng $\mathbf{F}(\mathbf{z}_{i,r})$ dựa trên bước trung gian, vị trí-thời gian đích và bộ nhớ từ các gradient trước đó.

Trong triển khai gốc của bài báo STFNN [10], RingEstimation sử dụng kiến trúc Transformer Decoder với $m = 16$ bước. Tham số $m$ điều khiển cân bằng giữa năng lực biểu diễn và chi phí tính toán.

Ý nghĩa của RingEstimation: tránh ước lượng target bằng một phép nhảy trực tiếp từ neighbor. Mô hình xây dựng chuỗi suy luận cục bộ, cho phép $\Delta_i$ hình thành từ nhiều gradient thành phần — phù hợp với giả định trường PM2.5 biến đổi dần khi di chuyển trong không gian-thời gian.

#### Neighbor Aggregation

Neighbor Aggregation học trọng số tổng hợp $w_i$. Module nhận encoding của neighbor $\{\mathbf{p}_i\}$ và query $\mathbf{p}_q$, đưa qua Transformer Decoder, rồi chuẩn hóa bằng softmax:

$$
\mathbf{w} = \text{Softmax}\bigl(\mathbf{W}_N \cdot \text{Decoder}(\mathbf{P}_{src}, \mathbf{P}_{tar})\bigr), \quad \sum_{i \in \mathcal{N}(q)} w_i = 1. \tag{1.10}
$$

trong đó $\mathbf{P}_{src}$ là ma trận tập hợp encoding của các neighbor $\{\mathbf{p}_i\}_{i \in \mathcal{N}(q)}$, $\mathbf{P}_{tar}$ là encoding của query $\mathbf{p}_q$, $\mathbf{W}_N$ là ma trận trọng số học được để chiếu đầu ra Decoder về điểm số trên từng neighbor, và $\mathbf{w} = [w_i]_{i \in \mathcal{N}(q)}$ là vector trọng số neighbor đã chuẩn hóa qua softmax.

Cơ chế này cho phép mô hình đánh giá neighbor theo bối cảnh không-thời gian, thay vì trọng số cố định theo khoảng cách như IDW. Đầu vào của Neighbor Aggregation chỉ gồm encoding tọa độ không-thời gian, do đó attention học quan hệ hình học-thời gian giữa query và neighbor. Các tín hiệu ngoại sinh như khí tượng và Sentinel-5P không đi qua module này; ảnh hưởng của chúng chủ yếu nằm ở nhánh Readout (1.3.3.2) khi sinh gradient $\mathbf{F}$.

Các biến thể sử dụng trọng số khoảng cách (IDW-style) đóng vai trò đối chứng để phân tích vai trò của attention; phần đánh giá đối chứng này thuộc về giao thức thực nghiệm trong Chương 2.

### Hàm mục tiêu và chẩn đoán curl

#### Reconstruction loss

STFNN được tối ưu bằng reconstruction loss giữa giá trị PM2.5 dự đoán và giá trị thật tại các target bị che. Khi dùng sai số bình phương trung bình:

$$
\mathcal{L}_{rec} = \frac{1}{M}\sum_{m=1}^{M}(\hat{y}_m - y_m)^2, \tag{1.11}
$$

trong đó $M$ là số target trong batch, $\hat{y}_m$ là giá trị dự đoán và $y_m$ là giá trị thật. Log huấn luyện tách loss thành phần mask và non-mask để theo dõi hành vi mô hình trên hai phần. Mặc dù tối ưu bằng MSE, đánh giá cuối cùng trong đồ án dựa trên MAE và RMSE: MAE dễ diễn giải theo đơn vị PM2.5, RMSE cho biết mức nhạy với sai số lớn.

#### Curl như chẩn đoán gradient-like

Trong giải tích vector, gradient của một trường vô hướng đủ trơn thỏa mãn đẳng thức $\nabla \times \nabla G = \mathbf{0}$. Tính chất này là điều kiện cần (không phải đủ) để một trường vector là gradient của một trường vô hướng. Trường vector $\mathbf{F}$ trong STFNN được học từ dữ liệu, không có ràng buộc cứng phải là gradient. Đo curl của $\mathbf{F}$ vì vậy là cách kiểm tra mức độ gradient-like của trường học được.

Bài báo gốc STFNN [10] sử dụng phương pháp của Yang et al. [19] để định lượng curl trong quá trình huấn luyện (xem [10, §5.7, RQ4]). Quan sát chính trong [10]: giá trị curl của $\mathbf{F}$ giảm dần qua các epoch, cho thấy mạng học được trường gần với trường gradient. Trong bài báo, curl đóng vai trò **interpretability metric** để chứng minh tính gradient-like của trường học được, không phải hạng tử trong hàm mục tiêu được tối ưu trực tiếp.

Vì lý do trên, đồ án này giữ curl ở vai trò chẩn đoán theo đúng cách bài báo gốc trình bày, không xem nó là "regularization đang được tối ưu". Cách diễn giải khi phân tích thực nghiệm: nếu curl giảm trong huấn luyện và đồng thời MAE cải thiện, trường vector học được vừa gần gradient vừa có ý nghĩa cho dự đoán; nếu curl giảm nhưng MAE không cải thiện, tính gradient-like xuất hiện nhưng phần hiệu chỉnh $\Delta_i$ chưa đóng góp đáng kể. Diễn giải này được sử dụng trong Chương 3.

## Sentinel-5P TROPOMI

### Tổng quan Sentinel-5P

Vệ tinh quan sát Trái Đất cung cấp độ phủ không gian rộng hơn nhiều so với mạng trạm mặt đất, là nguồn dữ liệu hấp dẫn cho giám sát chất lượng không khí tại các vùng thưa trạm. Có hai hướng tích hợp chính: hướng thứ nhất xây dựng pipeline retrieval riêng để ước lượng PM2.5 mặt đất từ các sản phẩm vệ tinh kết hợp với khí tượng và dữ liệu mặt đất, thường qua mô hình thống kê hoặc học máy chuyên biệt [13]; hướng thứ hai đưa các sản phẩm vệ tinh trực tiếp vào mô hình suy luận chất lượng không khí như đặc trưng đầu vào, để mô hình tự học mối liên hệ với PM2.5. Đồ án theo hướng thứ hai và sử dụng Sentinel-5P TROPOMI [14] làm nguồn dữ liệu vệ tinh chính.

Sentinel-5P là vệ tinh thuộc chương trình Copernicus, mang cảm biến TROPOMI để quan sát thành phần khí quyển trên phạm vi toàn cầu [14]. TROPOMI đo các đại lượng như NO2, CO, SO2, ozone, methane và các chỉ số liên quan đến aerosol. So với mạng lưới trạm mặt đất, vệ tinh cung cấp độ phủ không gian rộng và liên tục hơn — đặc điểm được nhiều nghiên cứu chất lượng không khí khai thác.

Tuy nhiên, các sản phẩm Sentinel-5P chủ yếu là mật độ cột khí quyển và chỉ số aerosol, không phải nồng độ PM2.5 mặt đất. Trong tài liệu viễn thám, PM2.5 bề mặt được ước lượng gián tiếp từ các sản phẩm vệ tinh thông qua mô hình retrieval hoặc mô hình thống kê/học máy kết hợp thêm khí tượng và dữ liệu mặt đất. Đây là một hướng tiếp cận chuyên biệt nằm ngoài phạm vi đồ án.

Đồ án không xây dựng pipeline retrieval PM2.5 từ vệ tinh. Thay vào đó, các sản phẩm S5P được đưa trực tiếp vào STFNN như đặc trưng đầu vào, với giả thuyết rằng mô hình có thể tự học mối liên hệ giữa các chỉ số khí quyển và PM2.5 mặt đất. Giả thuyết này có thành lập hay không là câu hỏi thực nghiệm, được kiểm chứng ở Chương 3.

### Các sản phẩm sử dụng: CO, NO2, aerosol index, SO2

Bốn sản phẩm Sentinel-5P được sử dụng trong đồ án gồm CO column, NO2 column, absorbing aerosol index và SO2 column. Thứ tự này nhất quán với schema dữ liệu được trình bày ở Chương 3. CO liên quan đến quá trình đốt cháy và phản ánh vận chuyển khối khí ô nhiễm. NO2 liên quan đến giao thông, công nghiệp và đốt nhiên liệu. Absorbing aerosol index (AAI) phản ánh đặc tính hấp thụ bức xạ của các hạt aerosol trong khí quyển, liên quan đến bụi, khói hoặc các lớp aerosol hấp thụ. SO2 gắn với nguồn công nghiệp, đốt nhiên liệu chứa lưu huỳnh hoặc các nguồn phát thải đặc thù.

Các sản phẩm này không đo PM2.5 nhưng phản ánh một số khía cạnh của trạng thái khí quyển và nguồn ô nhiễm. Giả thuyết mà đồ án đặt ra là khi đưa các chỉ số này vào mô hình, chúng có thể bổ sung dấu hiệu mà neighbor PM2.5 và khí tượng chưa cung cấp đủ — ví dụ, khi aerosol index cao hoặc NO2 tăng, mô hình lý thuyết có thêm ngữ cảnh về nền ô nhiễm trong ngày. Đây là một giả thuyết, không phải kết luận đã được xác thực.

Do các sản phẩm này là quan sát cột và có độ phân giải thời gian thấp hơn dữ liệu PM2.5 hourly, đóng góp của chúng không được đảm bảo. Đồ án không giả định trước rằng Sentinel-5P chắc chắn cải thiện kết quả; vai trò của nguồn dữ liệu này được kiểm chứng bằng thực nghiệm.

### Cách sử dụng dữ liệu daily làm nền khí quyển

Dữ liệu PM2.5 trong đồ án được tổ chức theo độ phân giải giờ, trong khi Sentinel-5P phù hợp hơn với đặc trưng theo ngày do thời điểm vệ tinh bay qua và quá trình tổng hợp dữ liệu. Để kết hợp hai nguồn này, đồ án sử dụng Sentinel-5P như đặc trưng nền khí quyển theo ngày. Cụ thể, mỗi trạm và mỗi ngày có một giá trị cho từng sản phẩm S5P; giá trị đó được broadcast cho các giờ trong cùng ngày.

Cách làm này không nội suy biến động S5P theo từng giờ. Nó thể hiện giả định dữ liệu vệ tinh cung cấp bối cảnh khí quyển nền của ngày, còn biến động theo giờ được mô hình khai thác từ PM2.5 trạm, khí tượng và embedding thời gian. Đây là thiết kế thực dụng khi cần kết hợp dữ liệu vệ tinh daily với bài toán suy luận hourly.

Về mặt mô hình hóa, S5P daily background được xem như một nhóm biến phụ trợ chậm biến thiên. Nó không thay thế quan trắc mặt đất; vai trò bổ sung thông tin về trạng thái khí quyển diện rộng chỉ là kỳ vọng lý thuyết. Liệu cách tích hợp này có thật sự đóng góp cho bài toán PM2.5 mặt đất hay không được đánh giá thực nghiệm trong Chương 3, không phải suy luận thuần lý thuyết.

### Hạn chế: missing, mây, column-vs-surface, độ lệch thời gian

Việc sử dụng Sentinel-5P cho PM2.5 mặt đất đối mặt với một số hạn chế. Trước hết, dữ liệu vệ tinh bị thiếu do mây, điều kiện quan sát không thuận lợi hoặc quá trình lọc chất lượng. Tỉ lệ missing cao làm giảm khả năng sử dụng ổn định của đặc trưng, đặc biệt khi missing không ngẫu nhiên mà liên quan đến điều kiện thời tiết.

Thứ hai, sản phẩm column density không trực tiếp phản ánh nồng độ tại mặt đất. Một giá trị cột cao có thể đến từ chất ô nhiễm ở tầng cao, trong khi PM2.5 mặt đất phụ thuộc nhiều vào lớp biên khí quyển và điều kiện khuếch tán gần bề mặt. Thứ ba, thời điểm vệ tinh quan sát không khớp với mọi giờ trong ngày, nên việc broadcast theo ngày làm mất thông tin biến động ngắn hạn. Thứ tư, độ phân giải không gian của Sentinel-5P chưa đủ để phản ánh biến động cục bộ quanh từng trạm.

Những hạn chế này cần được phản ánh trong cách diễn giải kết quả. Nếu S5P không cải thiện đáng kể mô hình trong thiết lập point-feature daily-broadcast, kết luận hợp lý không phải là dữ liệu vệ tinh vô ích, mà là cách tích hợp hiện tại chưa khai thác được tín hiệu vệ tinh cho bài toán PM2.5 mặt đất. Các hướng tích hợp khác như mô hình hóa S5P như trường không gian (spatial field) hoặc sử dụng encoder riêng cho dữ liệu vệ tinh sẽ được xem xét trong hướng phát triển.

## Chỉ số đánh giá

### MAE

Mean Absolute Error (MAE) đo trung bình trị tuyệt đối của sai số dự đoán:

$$
MAE = \frac{1}{n}\sum_{i=1}^{n}|\hat{y}_i - y_i|. \tag{1.12}
$$

trong đó $n$ là số mẫu trong tập đánh giá, $\hat{y}_i$ là giá trị PM2.5 dự đoán của mẫu thứ $i$ và $y_i$ là giá trị thật tương ứng.

MAE có cùng đơn vị với PM2.5, vì vậy dễ diễn giải trong bối cảnh thực tế. MAE bằng 4 có nghĩa là sai số tuyệt đối trung bình khoảng 4 đơn vị PM2.5. So với RMSE, MAE ít bị chi phối bởi outlier lớn, phù hợp làm metric chính khi đánh giá chất lượng dự đoán tổng thể.

Trong đồ án, MAE là chỉ số chính để so sánh các mô hình. Khi hai mô hình có MAE chênh lệch rất nhỏ, cần diễn giải thận trọng vì chênh lệch phụ thuộc vào split, seed hoặc protocol mask.

### RMSE

Root Mean Squared Error (RMSE) là căn bậc hai của sai số bình phương trung bình:

$$
RMSE = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(\hat{y}_i - y_i)^2}. \tag{1.13}
$$

với các ký hiệu $n$, $\hat{y}_i$, $y_i$ được giải thích như ở (1.12).

RMSE phạt các sai số lớn mạnh hơn MAE. Đặc tính này hữu ích khi quan tâm đến khả năng mô hình xử lý các đợt ô nhiễm cao hoặc các trường hợp bất thường. Tuy nhiên, trong dữ liệu PM2.5 có phân phối đuôi dài và outlier, RMSE bị ảnh hưởng mạnh bởi một số mẫu cực trị.

Do đó, RMSE được báo cáo cùng MAE để cung cấp góc nhìn bổ sung. Mô hình có MAE tốt nhưng RMSE kém hoạt động tốt trên phần lớn mẫu nhưng sai lớn ở các tình huống khó. Khi cả MAE và RMSE đều cải thiện, kết quả đáng tin cậy hơn.

### MAPE và hạn chế với PM2.5 thấp

Mean Absolute Percentage Error (MAPE) tính trung bình tỷ lệ sai số tuyệt đối trên giá trị thật, biểu diễn dưới dạng phần trăm. MAPE trực quan trong các bài toán mà giá trị thật luôn dương và không quá nhỏ. Tuy nhiên, PM2.5 có thể bằng 0 hoặc rất thấp. Khi $y_i$ gần 0, mẫu số nhỏ làm MAPE tăng rất mạnh, thậm chí trở thành vô hạn nếu không thêm hằng số ổn định. Vì vậy, MAPE gây hiểu nhầm trong đánh giá PM2.5, đặc biệt ở giai đoạn chất lượng không khí tốt.

Trong đồ án, MAPE chỉ là metric phụ. Các kết luận chính không dựa vào MAPE khi MAE và RMSE cho thấy xu hướng khác. Khi báo cáo MAPE, cần nêu rõ cách xử lý mẫu số gần 0 hoặc lý do không sử dụng MAPE làm tiêu chí chính.

### Phân tích sai số theo cặp và bootstrap

Khi so sánh hai mô hình trên cùng tập query, phân tích sai số theo cặp cung cấp thông tin chi tiết hơn việc chỉ so sánh MAE tổng. Với mỗi mẫu $i$, chênh lệch sai số tuyệt đối giữa hai mô hình là:

$$
\delta_i = |\hat{y}_i^{(A)} - y_i| - |\hat{y}_i^{(B)} - y_i|. \tag{1.14}
$$

trong đó $\hat{y}_i^{(A)}$ và $\hat{y}_i^{(B)}$ lần lượt là dự đoán của mô hình $A$ và mô hình $B$ trên mẫu thứ $i$, $y_i$ là giá trị thật của mẫu đó.

Khi trung bình của $\delta_i$ nhỏ hơn 0, mô hình $A$ có sai số tuyệt đối trung bình thấp hơn mô hình $B$ trên cùng tập mẫu. Phân tích này hữu ích khi chênh lệch MAE tổng rất nhỏ, ví dụ so sánh có/không có Sentinel-5P.

Bootstrap được sử dụng để ước lượng độ bất định của chênh lệch metric. Bằng cách lấy mẫu lại tập query nhiều lần và tính lại chênh lệch MAE, ta thu được khoảng tin cậy cho mức cải thiện. Khi khoảng tin cậy chứa 0, cần thận trọng trước khi kết luận mô hình này tốt hơn mô hình kia. Trong bản hiện tại của đồ án, phần lớn kết quả vẫn là run/checkpoint đơn lẻ. Một số so sánh chính trên Korea được bổ sung per-query cache và paired bootstrap; các so sánh chưa có khoảng tin cậy, đặc biệt trên Thailand hoặc các biến thể thăm dò, vẫn được diễn giải thận trọng.

## Kết luận chương

Chương này đã trình bày cơ sở lý thuyết cho các phương pháp được sử dụng trong đồ án và tổng hợp các nghiên cứu liên quan. Các phương pháp nền IDW, ST-IDW, KNN và Random Forest đóng vai trò baseline truyền thống — đơn giản, dễ giải thích nhưng giới hạn ở giả định cố định. Các mô hình học sâu không-thời gian như STGNN (MCAM, AirFormer), Neural Processes (SNP, STGNP), và masked graph autoencoder (GraphMAE) mở rộng khả năng biểu diễn quan hệ phức tạp giữa các trạm, song mỗi hướng có ưu nhược điểm riêng.

Trọng tâm của chương là STFNN, một kiến trúc Implicit Neural Representation kết hợp hai góc nhìn STF (toàn cục) và STG (cục bộ) qua framework Pyramidal Inference. STFNN học gradient của trường PM2.5 thay vì học trực tiếp giá trị, tránh độ phức tạp của hàm vô hướng $G$. Tuy nhiên, kiến trúc cũng có rủi ro mode collapse khi nhánh đặc trưng không khai thác được tín hiệu hữu ích — đây là điểm sẽ được kiểm chứng thực nghiệm.

Sentinel-5P TROPOMI cung cấp các chỉ số khí quyển mà đồ án đưa trực tiếp vào mô hình như đặc trưng đầu vào, với giả thuyết về vai trò nền khí quyển. Cuối cùng, các chỉ số đánh giá (MAE, RMSE, MAPE, phân tích sai số theo cặp) được lựa chọn để phản ánh đúng đặc tính phân phối PM2.5 và mục tiêu của bài toán.

Các nội dung lý thuyết này là nền tảng cho Chương 2, nơi quy trình xây dựng dữ liệu, điều chỉnh STFNN, tích hợp Sentinel-5P và thiết kế giao thức đánh giá được trình bày chi tiết.
