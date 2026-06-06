# Chương 1. Cơ sở lý thuyết

## 1.1. Bài toán suy luận/nội suy chất lượng không khí

### 1.1.1. PM2.5 và ý nghĩa môi trường

Ô nhiễm không khí là một trong những vấn đề môi trường có ảnh hưởng trực tiếp đến sức khỏe cộng đồng, đặc biệt tại các khu vực đô thị và công nghiệp có mật độ dân cư cao. Trong các chất ô nhiễm thường được quan trắc, bụi mịn PM2.5 là một chỉ số quan trọng do khả năng xâm nhập sâu vào hệ hô hấp. PM2.5 được hiểu là các hạt bụi có đường kính khí động học nhỏ hơn hoặc bằng 2.5 micromet. Với kích thước rất nhỏ, các hạt này có thể vượt qua các cơ chế lọc tự nhiên ở đường hô hấp trên, đi vào phế nang và liên quan đến nhiều nguy cơ sức khỏe như bệnh hô hấp, bệnh tim mạch và tử vong sớm.

Nồng độ PM2.5 không phải là một đại lượng tĩnh. Nó biến đổi theo thời gian trong ngày, theo mùa, theo điều kiện khí tượng và theo phân bố nguồn phát thải. Các nguồn phát thải có thể bao gồm giao thông, hoạt động công nghiệp, đốt sinh khối, hoạt động dân sinh và quá trình vận chuyển ô nhiễm từ khu vực lân cận. Sau khi được phát thải, PM2.5 tiếp tục chịu ảnh hưởng của gió, mưa, nhiệt độ, độ ẩm, áp suất khí quyển, địa hình và các quá trình hóa học trong khí quyển. Do đó, giá trị PM2.5 tại một vị trí thường có quan hệ với các vị trí xung quanh và với bối cảnh khí tượng tại thời điểm quan sát.

Đặc tính này khiến bài toán ước lượng PM2.5 trở thành một bài toán không-thời gian. Một mô hình suy luận PM2.5 hiệu quả cần khai thác đồng thời cấu trúc không gian giữa các trạm quan trắc, tính liên tục theo thời gian và các biến ngoại sinh có liên quan đến quá trình hình thành hoặc lan truyền ô nhiễm. Đây là cơ sở để lựa chọn các phương pháp nội suy không gian, mô hình học máy và mô hình học sâu không-thời gian trong đồ án.

### 1.1.2. Hệ thống quan trắc mặt đất và vấn đề dữ liệu thưa

Hệ thống quan trắc mặt đất là nguồn dữ liệu quan trọng nhất để đánh giá trực tiếp chất lượng không khí tại bề mặt. So với dữ liệu vệ tinh hoặc dữ liệu mô phỏng, trạm mặt đất cung cấp giá trị đo tại vị trí cụ thể và thường có độ tin cậy cao hơn đối với nồng độ gần mặt đất. Tuy nhiên, mạng lưới quan trắc thường có mật độ không đồng đều. Ở các khu vực đô thị lớn, số lượng trạm có thể tương đối cao, trong khi tại ngoại ô, vùng nông thôn hoặc khu vực có địa hình phức tạp, số trạm thường ít hơn đáng kể.

Ngoài vấn đề phân bố không gian, dữ liệu trạm còn có thể bị thiếu theo thời gian. Sự thiếu hụt này có thể đến từ lỗi cảm biến, bảo trì thiết bị, gián đoạn truyền dữ liệu, thay đổi trạng thái hoạt động của trạm hoặc quá trình lọc dữ liệu bất thường. Khi một trạm không có đo đạc tại một thời điểm, hệ thống giám sát sẽ mất thông tin cục bộ tại khu vực đó. Nếu chỉ dùng giá trị từ trạm gần nhất, kết quả có thể sai lệch trong trường hợp ô nhiễm biến đổi mạnh theo hướng gió hoặc theo nguồn phát thải địa phương. Nếu dùng trung bình toàn cục, mô hình lại bỏ qua cấu trúc không gian tức thời của trường ô nhiễm.

Vì vậy, cần có các phương pháp suy luận nhằm khôi phục giá trị tại vị trí thiếu dữ liệu hoặc ước lượng chất lượng không khí tại vị trí chưa được quan trắc trực tiếp. Trong bối cảnh này, bài toán không chỉ mang ý nghĩa tính toán mà còn có giá trị thực tiễn đối với quản lý môi trường, cảnh báo ô nhiễm và hỗ trợ ra quyết định.

### 1.1.3. Bài toán spatial PM2.5 inference

Trong đồ án này, bài toán được xác định là suy luận PM2.5 theo không gian, cụ thể hơn là bài toán khôi phục trạm bị che theo thiết lập masked-station reconstruction. Giả sử tại thời điểm $t$, mạng lưới có $N$ trạm quan trắc. Một tập con các trạm được xem là quan sát được, trong khi phần còn lại bị che giá trị PM2.5. Mục tiêu là dự đoán PM2.5 tại các trạm bị che dựa trên giá trị của các trạm còn quan sát, thông tin vị trí, đặc trưng thời gian, khí tượng và các dữ liệu phụ trợ khác.

Có thể biểu diễn bài toán dưới dạng tổng quát như sau. Gọi $\mathcal{V}$ là tập các trạm, $\mathcal{V}_{obs}(t)$ là tập trạm có PM2.5 quan sát được tại thời điểm $t$, và $\mathcal{V}_{tar}(t)$ là tập trạm mục tiêu cần dự đoán. Với mỗi trạm mục tiêu $v \in \mathcal{V}_{tar}(t)$, mô hình cần ước lượng:

$$
\hat{y}_{v,t} = f\left(\{y_{u,t}, \mathbf{x}_{u,t}, \mathbf{s}_u\}_{u \in \mathcal{V}_{obs}(t)}, \mathbf{x}_{v,t}, \mathbf{s}_v, t\right),
$$

trong đó $y_{u,t}$ là PM2.5 tại trạm quan sát $u$, $\mathbf{x}_{u,t}$ là vector đặc trưng phụ trợ, $\mathbf{s}_u$ là tọa độ không gian của trạm và $\hat{y}_{v,t}$ là giá trị PM2.5 cần suy luận.

Thiết lập này khác với bài toán forecasting theo nghĩa hẹp. Forecasting thường tập trung dự đoán giá trị tại các thời điểm tương lai dựa trên chuỗi lịch sử. Trong khi đó, đồ án tập trung vào việc suy luận trường PM2.5 tại một thời điểm khi quan sát không đầy đủ. Các thông tin lịch sử vẫn có thể được sử dụng thông qua cửa sổ thời gian, nhưng mục tiêu chính không phải là dự báo nhiều bước tương lai mà là khôi phục giá trị tại các vị trí bị thiếu. Do đó, các phương pháp nội suy và học máy như Spatial IDW, Spatio-Temporal IDW, KNN, Random Forest, cùng với mô hình STFNN là các hướng tiếp cận phù hợp hơn so với các mô hình dự báo chuỗi thời gian thuần túy.

## 1.2. Các phương pháp nền

### 1.2.1. Spatial IDW

Inverse Distance Weighting (IDW), thường được gắn với phương pháp Shepard cho dữ liệu phân bố không đều (Shepard, 1968), là một phương pháp nội suy không gian kinh điển dựa trên giả định rằng các điểm gần nhau trong không gian có xu hướng có giá trị tương đồng hơn các điểm ở xa. Với một vị trí truy vấn $q$ và tập các trạm lân cận $\mathcal{N}(q)$, dự đoán của Spatial IDW có thể được viết như sau:

$$
\hat{y}_q = \sum_{i \in \mathcal{N}(q)} w_i y_i,
$$

trong đó $y_i$ là giá trị PM2.5 tại trạm lân cận $i$, còn $w_i$ là trọng số đã chuẩn hóa. Một cách xác định trọng số phổ biến là:

$$
w_i = \frac{(d_i + \epsilon)^{-p}}{\sum_{j \in \mathcal{N}(q)} (d_j + \epsilon)^{-p}},
$$

với $d_i$ là khoảng cách từ trạm $i$ đến vị trí truy vấn, $p$ là hệ số điều chỉnh mức suy giảm theo khoảng cách và $\epsilon$ là hằng số nhỏ nhằm tránh chia cho 0.

Ưu điểm của IDW là đơn giản, không cần huấn luyện và dễ giải thích. Trong bài toán suy luận PM2.5, IDW là một baseline đặc biệt quan trọng vì nó phản ánh giả định nền của nội suy không gian: nếu trường ô nhiễm tương đối mượt, các trạm gần vị trí cần dự đoán sẽ cung cấp thông tin đủ tốt. Chính vì vậy, khi đánh giá một mô hình học sâu phức tạp, việc so sánh với Spatial IDW là cần thiết. Nếu mô hình không vượt được IDW, cần đặt câu hỏi liệu kiến trúc học sâu có thật sự khai thác được thông tin bổ sung hay chỉ tái tạo lại trung bình có trọng số theo khoảng cách.

### 1.2.2. Spatio-Temporal IDW

Spatial IDW chỉ sử dụng quan sát tại cùng thời điểm, trong khi dữ liệu PM2.5 thường có tính liên tục theo thời gian. Nồng độ PM2.5 tại một giờ thường liên quan đến các giờ trước đó, đặc biệt khi điều kiện khí tượng ổn định hoặc nguồn phát thải không thay đổi đột ngột. Spatio-Temporal IDW mở rộng IDW bằng cách kết hợp cả khoảng cách không gian và độ trễ thời gian.

Một dạng tổng quát của Spatio-Temporal IDW có thể được viết như sau:

$$
\hat{y}_{q,t} = \sum_{i \in \mathcal{N}(q)} \sum_{\ell \in \mathcal{L}} w_{i,\ell} y_{i,t-\ell},
$$

trong đó $\ell$ là độ trễ thời gian và $\mathcal{L}$ là tập các độ trễ được sử dụng. Trọng số $w_{i,\ell}$ thường được xây dựng từ hai thành phần: một thành phần suy giảm theo khoảng cách không gian và một thành phần suy giảm theo độ trễ thời gian. Khi độ trễ càng lớn, quan sát càng xa thời điểm cần dự đoán và thường được gán trọng số nhỏ hơn.

Phương pháp này có ưu điểm là đưa được thông tin lịch sử vào quá trình nội suy mà vẫn giữ tính đơn giản của IDW. Tuy nhiên, dạng suy giảm theo thời gian thường được xác định thủ công. ST-IDW không tự học được quan hệ phi tuyến giữa khí tượng, nguồn phát thải và PM2.5, cũng không học được neighbor nào đáng tin hơn trong từng bối cảnh cụ thể. Do đó, ST-IDW phù hợp làm baseline heuristic, nhưng có giới hạn khi trường ô nhiễm biến đổi phức tạp.

### 1.2.3. KNN và Random Forest cho bài toán nội suy

K-nearest neighbors (KNN) là một baseline đơn giản khác cho bài toán nội suy. Với mỗi vị trí cần dự đoán, KNN chọn $k$ trạm gần nhất và tổng hợp giá trị từ các trạm này, thường bằng trung bình cộng hoặc một luật tổng hợp đơn giản. So với IDW, KNN nhấn mạnh bước lựa chọn neighbor hơn là thiết kế công thức trọng số liên tục theo khoảng cách. Nếu KNN được gán trọng số nghịch đảo khoảng cách, nó sẽ tiến gần tới một dạng IDW bị giới hạn trong $k$ neighbor gần nhất. Vì vậy, trong báo cáo này, KNN được diễn giải chủ yếu như một neighbor-selection baseline, còn Spatial IDW là distance-weighted interpolation baseline.

Random Forest là một mô hình học máy dạng ensemble, kết hợp nhiều cây quyết định để mô hình hóa quan hệ phi tuyến giữa đầu vào và đầu ra. Đối với bài toán PM2.5, đầu vào của Random Forest có thể bao gồm tọa độ, khoảng cách đến neighbor, PM2.5 của neighbor, đặc trưng khí tượng, thời gian và dữ liệu phụ trợ. So với KNN và IDW, Random Forest có khả năng học tương tác phi tuyến giữa các biến. Tuy nhiên, mô hình này không tự nhiên biểu diễn mạng lưới trạm dưới dạng đồ thị; quan hệ không gian phải được mã hóa thủ công thành feature.

Trong đồ án, KNN và Random Forest đóng vai trò là các baseline học máy truyền thống. Chúng giúp kiểm tra xem mô hình STFNN có tạo ra cải thiện thực sự so với các phương pháp không dùng kiến trúc đồ thị phức tạp hay không.

### 1.2.4. Hạn chế của các phương pháp truyền thống

Các phương pháp truyền thống có điểm mạnh là đơn giản và dễ diễn giải, nhưng chúng thường dựa trên các giả định cố định. IDW giả định rằng ảnh hưởng của một trạm chỉ phụ thuộc vào khoảng cách đến vị trí truy vấn. Giả định này có thể phù hợp khi trường PM2.5 biến đổi mượt, nhưng trở nên hạn chế trong môi trường đô thị, nơi hướng gió, địa hình, nguồn phát thải và rào cản vật lý có thể làm ô nhiễm lan truyền không đẳng hướng.

ST-IDW bổ sung chiều thời gian nhưng vẫn yêu cầu lựa chọn trước dạng suy giảm theo thời gian. KNN không mô hình hóa mức độ tin cậy khác nhau của từng neighbor ngoài tiêu chí gần nhất. Random Forest có khả năng học phi tuyến, nhưng phụ thuộc nhiều vào feature engineering và không trực tiếp học attention giữa các trạm.

Những hạn chế này tạo động lực cho các mô hình học sâu không-thời gian. Thay vì cố định công thức trọng số, mô hình học sâu có thể học cách tổng hợp neighbor theo ngữ cảnh, khai thác embedding vị trí-thời gian và kết hợp các biến ngoại sinh một cách linh hoạt. STFNN được lựa chọn trong đồ án vì nó được thiết kế trực tiếp cho bài toán khôi phục trường không-thời gian từ các quan sát rời rạc.

## 1.3. Học sâu cho dữ liệu không-thời gian

### 1.3.1. Dữ liệu trạm dưới dạng đồ thị

Mạng lưới trạm quan trắc có thể được biểu diễn như một đồ thị, trong đó mỗi node tương ứng với một trạm và cạnh biểu diễn quan hệ giữa các trạm. Quan hệ này có thể được xác định bằng khoảng cách địa lý, tương quan lịch sử, cùng vùng hành chính hoặc các đặc trưng vật lý như hướng gió. Cách biểu diễn dạng đồ thị phù hợp với dữ liệu trạm vì các trạm thường không nằm trên một lưới đều và mật độ trạm thay đổi theo khu vực.

Tại mỗi thời điểm, mỗi node có thể mang nhiều thuộc tính, bao gồm PM2.5, khí tượng, thời gian và các feature phụ trợ. Bài toán khôi phục trạm bị mask có thể được xem là bài toán dự đoán thuộc tính node dựa trên thuộc tính của các node lân cận. Khi xét thêm chiều thời gian, bài toán trở thành suy luận trên đồ thị động hoặc đồ thị có tín hiệu biến đổi theo thời gian.

Biểu diễn đồ thị cho phép mô hình khai thác cả cấu trúc không gian và quan hệ giữa các trạm. Thay vì xử lý từng trạm độc lập, mô hình có thể truyền thông tin từ trạm quan sát đến trạm mục tiêu. Đây là nền tảng cho các phương pháp graph neural network và attention-based aggregation.

### 1.3.2. Graph Neural Networks và attention

Graph Neural Networks (GNN) là nhóm mô hình học biểu diễn node bằng cách tổng hợp thông tin từ các node lân cận. Ở mỗi lớp, một node cập nhật representation của nó dựa trên representation của neighbor và cấu trúc cạnh. Dạng tổng quát của quá trình này có thể viết là:

$$
\mathbf{h}_v^{(l+1)} = \phi\left(\mathbf{h}_v^{(l)}, \bigoplus_{u \in \mathcal{N}(v)} \psi(\mathbf{h}_u^{(l)}, \mathbf{e}_{uv})\right),
$$

trong đó $\mathbf{h}_v^{(l)}$ là representation của node $v$ tại lớp $l$, $\mathcal{N}(v)$ là tập neighbor, $\mathbf{e}_{uv}$ là thông tin cạnh, còn $\phi$, $\psi$ và $\bigoplus$ lần lượt biểu diễn hàm cập nhật, hàm thông điệp và phép tổng hợp.

Trong bài toán PM2.5, GNN cho phép trạm mục tiêu nhận thông tin từ các trạm lân cận. Tuy nhiên, nếu graph được xây dựng cố định theo khoảng cách, mô hình vẫn có thể bị giới hạn bởi giả định không gian ban đầu. Attention giải quyết một phần hạn chế này bằng cách học trọng số tổng hợp neighbor. Thay vì xem mọi neighbor trong graph có vai trò như nhau, attention cho phép mô hình quyết định neighbor nào quan trọng hơn trong từng ngữ cảnh.

Cơ chế attention được giới thiệu rộng rãi trong Transformer (Vaswani et al., 2017) và sau đó được mở rộng cho dữ liệu đồ thị thông qua các mô hình như Graph Attention Network (Veličković et al., 2018). Cơ chế này đặc biệt phù hợp với dữ liệu không-thời gian vì mức độ liên quan giữa hai trạm có thể thay đổi theo thời điểm. Hai trạm gần nhau có thể tương quan mạnh trong điều kiện gió ổn định, nhưng tương quan yếu hơn khi có nguồn phát thải cục bộ hoặc biến động khí tượng. Do đó, attention-based aggregation là một hướng tiếp cận tự nhiên cho bài toán suy luận PM2.5.

### 1.3.3. Masked modeling và GraphMAE-style baseline

Masked modeling là chiến lược huấn luyện trong đó một phần dữ liệu đầu vào bị che và mô hình được yêu cầu khôi phục phần bị che. Ý tưởng này được sử dụng rộng rãi trong xử lý ngôn ngữ tự nhiên, thị giác máy tính và gần đây là học biểu diễn đồ thị. Trong bối cảnh đồ thị, GraphMAE (Hou et al., 2022) là một đại diện tiêu biểu của hướng masked graph autoencoder, trong đó thuộc tính của một số node được che và mô hình được huấn luyện để tái tạo thuộc tính đó từ cấu trúc graph và các node còn lại.

Thiết lập masked modeling phù hợp với bài toán chất lượng không khí vì sự thiếu dữ liệu tại trạm là hiện tượng phổ biến. Khi mô hình được huấn luyện bằng cách che ngẫu nhiên một phần trạm, nó học cách suy luận giá trị bị thiếu từ bối cảnh lân cận. Điều này gần với mục tiêu thực tế hơn so với việc chỉ tối ưu trên các quan sát đầy đủ.

Trong đồ án, GraphMAE-style được sử dụng như một baseline học sâu. Mục tiêu không phải là tái lập đầy đủ một mô hình GraphMAE chuẩn, mà là xây dựng một đối chứng hợp lý cho câu hỏi: liệu một masked graph autoencoder đơn giản có thể cạnh tranh với STFNN trên cùng bài toán khôi phục PM2.5 hay không. Baseline này giúp đặt STFNN trong bối cảnh rộng hơn của các phương pháp masked graph learning.

## 1.4. Spatio-Temporal Field Neural Network

### 1.4.1. Mục tiêu và biểu diễn trường không-thời gian

Spatio-Temporal Field Neural Network (STFNN) được đề xuất bởi Feng et al. (2024) cho bài toán suy luận chất lượng không khí từ các quan sát rời rạc trong không gian-thời gian. Khác với các phương pháp dựa trên lưới đều, STFNN làm việc trực tiếp với các điểm quan trắc rời rạc trong không gian. Mỗi trạm được xem là một điểm lấy mẫu của một trường không-thời gian, và mô hình cần suy luận giá trị tại target dựa trên các neighbor quan sát được.

Mục tiêu của STFNN không chỉ là học một hàm hồi quy từ feature sang PM2.5. Mô hình khai thác quan điểm rằng đại lượng cần dự đoán tồn tại như một trường liên tục cục bộ. Nếu biết giá trị tại các neighbor và biết trường này thay đổi như thế nào khi di chuyển từ neighbor đến target, ta có thể ước lượng giá trị tại target. Do đó, STFNN kết hợp hai cơ chế: tổng hợp thông tin từ neighbor và ước lượng phần thay đổi cục bộ của trường không-thời gian.

Cách tiếp cận này tạo ra sự khác biệt so với IDW. IDW chỉ gán trọng số cho neighbor theo khoảng cách, trong khi STFNN học cả trọng số neighbor và phần hiệu chỉnh từ neighbor đến target. Nếu các thành phần này hoạt động hiệu quả, mô hình có khả năng biểu diễn quan hệ không gian phức tạp hơn công thức khoảng cách cố định.

Giả sử PM2.5 được biểu diễn bởi một trường vô hướng $G(\mathbf{s}, t)$, trong đó $\mathbf{s}$ là tọa độ không gian và $t$ là thời gian. Trường này không được quan sát liên tục trên toàn miền, mà chỉ được lấy mẫu tại các trạm quan trắc. STFNN tiếp cận bài toán bằng cách học một trường vector liên quan đến gradient của $G$:

$$
\mathbf{F}(\mathbf{s}, t) \approx \nabla G(\mathbf{s}, t).
$$

Gradient mô tả hướng và tốc độ thay đổi cục bộ của trường PM2.5. Nếu một neighbor $i$ có giá trị $y_i$ tại vị trí $\mathbf{s}_i$, và target nằm tại $\mathbf{s}_q$, thì sự khác biệt giữa $y_i$ và giá trị tại target có thể được xấp xỉ thông qua việc tích lũy gradient trên đường nối từ neighbor đến target. Về trực giác, dự đoán từ neighbor $i$ có dạng:

$$
\hat{y}_{q}^{(i)} = y_i + \Delta_i,
$$

trong đó $\Delta_i$ là phần hiệu chỉnh được suy ra từ trường gradient học được. Thành phần này cho phép mô hình không chỉ sao chép hoặc trung bình hóa PM2.5 của neighbor, mà còn ước lượng sự thay đổi khi di chuyển trong không gian-thời gian.

Nếu ký hiệu $\mathbf{z}=(\mathbf{s},t)$ là tọa độ không-thời gian, phần hiệu chỉnh từ neighbor đến query có thể được diễn giải như phép tích lũy rời rạc của trường vector trên một đường đi cục bộ:

$$
\Delta_i \approx \sum_{r=1}^{S_{max}} \mathbf{F}(\mathbf{z}_{i,r})^{\top}\Delta \mathbf{z}_{i,r},
$$

trong đó $S_{max}$ là số bước suy luận trung gian, $\mathbf{z}_{i,r}$ là điểm trung gian thứ $r$ trên đường từ neighbor $i$ đến query, và $\Delta \mathbf{z}_{i,r}$ là vector dịch chuyển cục bộ. Công thức này không nhằm khẳng định mô hình tính tích phân đường một cách chính xác như trong giải tích liên tục, mà cung cấp cách diễn giải cho vai trò của chuỗi gradient do STFNN học được.

Tư tưởng học gradient có ý nghĩa quan trọng đối với bài toán ô nhiễm không khí. PM2.5 có thể biến đổi không đều do nguồn phát thải cục bộ, hướng gió hoặc điều kiện khí tượng. Nếu mô hình học được gradient cục bộ, nó có thể biểu diễn các biến thiên này tốt hơn so với một công thức nội suy chỉ dựa vào khoảng cách. Tuy nhiên, lợi ích này phụ thuộc vào việc feature path thật sự học được tín hiệu hữu ích; nếu phần hiệu chỉnh suy biến về 0, mô hình sẽ gần với weighted interpolation.

### 1.4.2. Masked reconstruction và neighbor aggregation

#### 1.4.2.1. Query node và neighbor node

Trong STFNN, mỗi mẫu suy luận được tổ chức quanh một query node, tức là vị trí-thời gian cần dự đoán. Các trạm quan sát xung quanh query node tạo thành neighbor set. Với mỗi neighbor, mô hình sử dụng vị trí-thời gian, feature phụ trợ và PM2.5 quan sát được. Khoảng cách từ neighbor đến query cung cấp thông tin hình học quan trọng cho quá trình suy luận từ neighbor về target.

Tham số $k$ hoặc $k_{top}$ xác định số neighbor được dùng cho mỗi query. Việc giới hạn số neighbor giúp mô hình tập trung vào vùng cục bộ quanh target và giảm chi phí tính toán. Trong bối cảnh PM2.5, điều này cũng phù hợp với giả định rằng các trạm gần hơn thường có liên quan mạnh hơn, dù mối liên quan thực tế có thể phụ thuộc thêm vào thời gian và điều kiện khí tượng.

#### 1.4.2.2. Mask reconstruction

Quá trình huấn luyện STFNN dựa trên cơ chế mask reconstruction. Một phần node được chọn làm target và giá trị PM2.5 của chúng bị che khỏi input. Mô hình phải khôi phục các giá trị này từ neighbor quan sát được. Thiết lập này mô phỏng tình huống thực tế khi một số trạm bị thiếu dữ liệu hoặc khi cần ước lượng tại vị trí không có quan trắc trực tiếp.

Mask ratio là tham số quan trọng vì nó quyết định mức độ thiếu dữ liệu trong quá trình huấn luyện. Nếu mask ratio thấp, mô hình được cung cấp nhiều quan sát hơn và bài toán dễ hơn. Nếu mask ratio cao, mô hình phải suy luận trong điều kiện ít thông tin hơn, từ đó kiểm tra tốt hơn khả năng khai thác cấu trúc không gian. Trong đánh giá mô hình, cần đảm bảo cùng một protocol mask được áp dụng công bằng cho các phương pháp so sánh.

#### 1.4.2.3. Spatial aggregation

Dự đoán cuối của STFNN có thể được diễn giải bằng công thức tổng hợp neighbor:

$$
\hat{y}_q = \sum_{i \in \mathcal{N}(q)} w_i \left(y_i + \Delta_i\right),
$$

trong đó $w_i$ là trọng số của neighbor $i$, $y_i$ là PM2.5 quan sát tại neighbor, và $\Delta_i$ là phần hiệu chỉnh từ neighbor đến query được ước lượng bởi trường gradient. Công thức này cho thấy STFNN gồm hai đường thông tin. Đường thứ nhất sử dụng trực tiếp PM2.5 của neighbor; đường thứ hai học phần thay đổi cục bộ từ feature và embedding không-thời gian.

Nếu $\Delta_i$ mang thông tin hữu ích, STFNN có thể vượt các phương pháp nội suy truyền thống bằng cách điều chỉnh giá trị neighbor theo bối cảnh. Ngược lại, nếu $\Delta_i$ nhỏ hoặc nhiễu, mô hình sẽ tiến gần đến dạng:

$$
\hat{y}_q \approx \sum_{i \in \mathcal{N}(q)} w_i y_i.
$$

Trong trường hợp này, phần đóng góp chính của STFNN nằm ở việc học trọng số $w_i$ thay vì học trường gradient. Đây là cơ sở lý thuyết cho các phân tích mode collapse trong Chương 3.

### 1.4.3. Kiến trúc STFNN

#### 1.4.3.1. FeatFusion

FeatFusion là module hợp nhất các nguồn thông tin tại neighbor để tạo biểu diễn gradient cục bộ. Đầu vào của module bao gồm embedding vị trí-thời gian, các feature liên tục và các feature rời rạc. Feature liên tục có thể bao gồm khí tượng, dữ liệu vệ tinh hoặc các biến numeric khác; feature rời rạc có thể bao gồm giờ trong ngày, thứ trong tuần, ngày nghỉ, hướng gió rời rạc hoặc loại thời tiết.

Về mặt chức năng, FeatFusion đóng vai trò chuyển đổi bối cảnh quan sát tại neighbor thành một vector biểu diễn sự thay đổi cục bộ của trường PM2.5. Nếu các biến ngoại sinh như khí tượng hoặc Sentinel-5P có liên quan đến sự biến thiên của PM2.5, tín hiệu đó phải đi qua FeatFusion để ảnh hưởng đến phần hiệu chỉnh $\Delta_i$. Do đó, FeatFusion là thành phần quan trọng để kiểm tra liệu mô hình có thật sự sử dụng feature phụ trợ hay không.

Trong diễn giải của đồ án, FeatFusion không nên được hiểu đơn thuần là một MLP nối feature. Ý nghĩa của nó là học ánh xạ từ bối cảnh không-thời gian sang gradient cục bộ của trường ô nhiễm. Đây là điểm làm cho STFNN khác với mô hình hồi quy thông thường.

#### 1.4.3.2. RingEstimation

RingEstimation được thiết kế để ước lượng sự biến đổi của trường khi di chuyển từ neighbor đến target qua nhiều bước trung gian. Thay vì giả định gradient ban đầu tại neighbor đủ để mô tả toàn bộ đường đi đến target, module này cho phép mô hình cập nhật gradient theo từng bước. Cách tiếp cận này phù hợp với giả định rằng trường PM2.5 có thể biến đổi dần trong vùng cục bộ quanh target.

Trong kiến trúc STFNN, RingEstimation sử dụng thông tin về bước suy luận, vị trí-thời gian đích và memory từ các gradient trước đó để tạo gradient mới. Số bước trung gian được điều khiển bởi tham số $S_{max}$. Khi $S_{max}$ tăng, mô hình có khả năng biểu diễn quá trình biến đổi phức tạp hơn, nhưng đồng thời chi phí tính toán cũng tăng. Vì vậy, tham số này cần được lựa chọn cân bằng giữa năng lực biểu diễn và hiệu quả huấn luyện.

Ý nghĩa của RingEstimation nằm ở việc tránh ước lượng target bằng một phép nhảy trực tiếp từ neighbor. Thay vào đó, mô hình xây dựng một chuỗi suy luận cục bộ, cho phép phần hiệu chỉnh $\Delta_i$ được hình thành từ nhiều gradient thành phần. Đây là một cơ chế quan trọng trong quan điểm field-based inference của STFNN.

#### 1.4.3.3. STAttention

STAttention là module học trọng số tổng hợp neighbor. Trong các phương pháp như IDW, trọng số được xác định hoàn toàn bởi khoảng cách. STFNN thay thế giả định này bằng một cơ chế học trọng số dựa trên thông tin không-thời gian của query và neighbor. Sau khi tính score cho từng neighbor, mô hình chuẩn hóa score bằng softmax để thu được các trọng số có tổng bằng 1:

$$
\sum_{i \in \mathcal{N}(q)} w_i = 1.
$$

Cơ chế này cho phép mô hình đánh giá neighbor theo ngữ cảnh. Một neighbor gần chưa chắc luôn là neighbor tốt nhất nếu điều kiện khí tượng, hướng gió hoặc đặc điểm địa phương làm quan hệ không gian thay đổi. Ngược lại, một neighbor xa hơn có thể hữu ích nếu nó nằm trong cùng vùng ô nhiễm hoặc có pattern lịch sử tương đồng.

Về mặt lý thuyết, STAttention là cơ chế thay thế trọng số cố định bằng trọng số học được. Các biến thể sử dụng trọng số khoảng cách có thể được xem như đối chứng để phân tích vai trò của attention, nhưng phần đánh giá đối chứng này thuộc về giao thức thực nghiệm thay vì phần cơ sở lý thuyết.

#### 1.4.3.4. PyramidalInference

PyramidalInference là module kết hợp các thành phần trên để tạo dự đoán cuối. Trước hết, FeatFusion tạo gradient ban đầu tại các neighbor. Sau đó, RingEstimation sinh thêm các gradient trung gian dọc theo hướng từ neighbor đến query. Các gradient này được cộng dồn và chiếu lên hướng di chuyển để tạo phần hiệu chỉnh $\Delta_i$. Cuối cùng, STAttention tạo trọng số $w_i$ để tổng hợp các ước lượng từ neighbor.

Quá trình này có thể được hiểu như một phép suy luận nhiều tầng. Ở tầng thấp, mô hình học gradient cục bộ từ feature. Ở tầng trung gian, mô hình tích lũy gradient qua các bước. Ở tầng cuối, mô hình tổng hợp các neighbor để tạo ra giá trị PM2.5 tại query. Cấu trúc này giúp STFNN vừa giữ được nền tảng nội suy neighbor, vừa bổ sung khả năng học biến thiên không-thời gian.

Điểm cần nhấn mạnh là output của STFNN được neo vào giá trị PM2.5 của neighbor. Mô hình không dự đoán target hoàn toàn độc lập từ feature, mà dự đoán dựa trên dạng $y_i + \Delta_i$. Cách thiết kế này có lợi vì neighbor PM2.5 thường là tín hiệu mạnh trong bài toán nội suy. Tuy nhiên, nó cũng làm xuất hiện rủi ro mô hình phụ thuộc quá nhiều vào neighbor label và bỏ qua feature path.

#### 1.4.3.5. STNeVF wrapper

STNeVF là lớp bao bên ngoài dùng để tổ chức input trước khi đưa vào PyramidalInference. Module này tách thông tin query, neighbor, feature và label theo đúng định dạng mà backbone STFNN yêu cầu, nhờ đó các thành phần bên trong có thể xử lý thống nhất bài toán suy luận từ neighbor đến target.

### 1.4.4. Hàm mục tiêu, curl regularization và mode collapse

#### 1.4.4.1. Reconstruction loss

STFNN được tối ưu chủ yếu bằng reconstruction loss giữa giá trị PM2.5 dự đoán và giá trị thật tại các target bị mask. Nếu sử dụng sai số bình phương trung bình, loss có dạng:

$$
\mathcal{L}_{rec} = \frac{1}{M}\sum_{m=1}^{M}(\hat{y}_m - y_m)^2,
$$

trong đó $M$ là số target trong batch, $\hat{y}_m$ là giá trị dự đoán và $y_m$ là giá trị thật. Trong quá trình huấn luyện, log có thể tách loss thành phần mask và non-mask. Loss trên mask phản ánh trực tiếp khả năng khôi phục phần bị che, trong khi non-mask cung cấp thêm thông tin về hành vi của mô hình trên các phần không bị che hoặc các thành phần phụ trợ của batch.

Mặc dù reconstruction loss thường dùng MSE để tối ưu, đánh giá cuối cùng trong đồ án chủ yếu dựa trên MAE và RMSE. Lý do là MAE dễ diễn giải theo đơn vị PM2.5, còn RMSE cho biết mức độ nhạy với sai số lớn.

#### 1.4.4.2. Curl regularization

Ngoài reconstruction loss, STFNN sử dụng curl regularization để ràng buộc trường vector học được. Trong giải tích vector, nếu một trường vector đúng bằng gradient của một trường vô hướng đủ trơn, curl của nó bằng 0 theo đẳng thức $\nabla \times \nabla G = \mathbf{0}$. Tuy nhiên, trường vector $\mathbf{F}$ trong STFNN được học từ dữ liệu và feature, nên không tự động thỏa mãn tính chất này. Vì vậy, curl regularization được dùng để phạt thành phần xoáy của trường vector học được, qua đó khuyến khích $\mathbf{F}$ tiến gần hơn đến một trường có thể diễn giải như gradient.

Có thể hiểu trực giác như sau: nếu các vector gradient cục bộ thay đổi quá hỗn loạn hoặc tạo thành các vòng xoáy không phù hợp, quá trình tích lũy gradient từ neighbor đến target sẽ thiếu ổn định. Curl regularization phạt các biến thiên như vậy, từ đó giúp trường học được mượt hơn và phù hợp hơn với giả định field-based inference.

#### 1.4.4.3. Ý nghĩa thực nghiệm của curl

Trong đánh giá thực nghiệm, curl loss không được dùng làm metric chính để xếp hạng mô hình, vì nó không trực tiếp đo sai số PM2.5. Một mô hình có curl nhỏ chưa chắc có MAE tốt nếu attention hoặc neighbor aggregation hoạt động kém. Tuy nhiên, curl vẫn có giá trị chẩn đoán. Nếu curl loss không giảm trong huấn luyện, có thể mô hình đang học trường gradient không ổn định. Ngược lại, nếu curl giảm nhưng MAE không cải thiện, điều đó gợi ý rằng regularization hoạt động nhưng phần gradient chưa đóng góp đáng kể vào dự đoán cuối.

Do đó, curl nên được xem là chỉ số nội bộ hỗ trợ hiểu mô hình, không phải tiêu chí chính để kết luận hiệu quả. Cách diễn giải này phù hợp với mục tiêu của đồ án: đánh giá không chỉ kết quả cuối cùng mà còn phân tích cơ chế mà STFNN sử dụng để tạo dự đoán.

#### 1.4.4.4. Rủi ro mode collapse

Về mặt lý thuyết, STFNN có thể cải thiện so với các baseline truyền thống nhờ hai yếu tố. Thứ nhất, mô hình học trọng số neighbor thay vì dùng trọng số cố định theo khoảng cách. Thứ hai, mô hình học phần hiệu chỉnh gradient để ước lượng sự thay đổi từ neighbor đến target. Nếu cả hai yếu tố này hoạt động, STFNN có thể biểu diễn quan hệ không gian phức tạp hơn IDW.

Tuy nhiên, kiến trúc này cũng có rủi ro mode collapse về neighbor interpolation. Khi phần hiệu chỉnh $\Delta_i$ gần bằng 0 hoặc không mang tín hiệu đáng kể, công thức dự đoán của STFNN suy biến thành trung bình có trọng số của PM2.5 neighbor:

$$
\hat{y}_q \approx \sum_{i \in \mathcal{N}(q)} w_i y_i.
$$

Trong trường hợp này, mô hình vẫn có thể đạt kết quả tốt nếu attention học được trọng số neighbor hiệu quả. Tuy nhiên, đóng góp của các feature phụ trợ như khí tượng hoặc Sentinel-5P sẽ trở nên yếu. Điều này đặc biệt quan trọng đối với đồ án vì một trong các mục tiêu là kiểm tra liệu dữ liệu vệ tinh có cải thiện suy luận PM2.5 hay không. Nếu feature path bị collapse, việc thêm S5P dưới dạng feature có thể không tạo ra khác biệt rõ rệt dù dữ liệu vệ tinh có chứa một phần tín hiệu vật lý.

Vì vậy, đánh giá STFNN không nên dừng ở bảng MAE/RMSE. Về mặt phương pháp luận, cần có các phân tích thực nghiệm bổ sung để xác định mô hình cải thiện nhờ học cấu trúc không-thời gian thật sự hay chủ yếu nhờ một dạng learned interpolation. Các kỹ thuật chẩn đoán cụ thể sẽ được trình bày trong Chương 2 và đánh giá trong Chương 3.

## 1.5. Sentinel-5P TROPOMI

### 1.5.1. Tổng quan Sentinel-5P

Sentinel-5P là vệ tinh thuộc chương trình Copernicus, mang cảm biến TROPOMI nhằm quan sát thành phần khí quyển trên phạm vi toàn cầu (Veefkind et al., 2012). Các sản phẩm của Sentinel-5P được sử dụng trong nhiều nghiên cứu về chất lượng không khí, bao gồm theo dõi NO2, CO, SO2, ozone, methane và các chỉ số liên quan đến aerosol. So với trạm mặt đất, vệ tinh cung cấp góc nhìn không gian rộng hơn, đặc biệt hữu ích tại những khu vực mạng lưới quan trắc thưa.

Tuy nhiên, các sản phẩm Sentinel-5P được sử dụng trong đồ án chủ yếu là mật độ cột khí quyển và chỉ số aerosol, không phải PM2.5 mặt đất trực tiếp. Trong các nghiên cứu viễn thám, PM2.5 bề mặt có thể được ước lượng gián tiếp từ các sản phẩm vệ tinh thông qua mô hình retrieval hoặc mô hình thống kê/học máy kết hợp thêm khí tượng và dữ liệu mặt đất. Đồ án này không xây dựng pipeline retrieval PM2.5 riêng; thay vào đó, các sản phẩm S5P được đưa trực tiếp vào STFNN như feature đầu vào để mô hình tự học mối liên hệ với PM2.5 mặt đất.

Trong đồ án, Sentinel-5P được sử dụng như nguồn thông tin phụ trợ nhằm cung cấp bối cảnh khí quyển nền cho mô hình. Việc đưa dữ liệu vệ tinh vào STFNN được xem là một giả thuyết thực nghiệm: nếu các sản phẩm cột khí quyển phản ánh một phần điều kiện ô nhiễm, chúng có thể hỗ trợ mô hình suy luận PM2.5 tại các trạm bị mask.

### 1.5.2. Các sản phẩm sử dụng: CO, NO2, aerosol index, SO2

Bốn sản phẩm Sentinel-5P được sử dụng trong đồ án bao gồm CO column, NO2 column, absorbing aerosol index và SO2 column. Thứ tự này nhất quán với schema dữ liệu được trình bày ở Chương 3. CO thường liên quan đến quá trình đốt cháy và có thể phản ánh vận chuyển khối khí ô nhiễm. NO2 liên quan đến giao thông, công nghiệp và đốt nhiên liệu. Absorbing aerosol index (AAI) phản ánh đặc tính hấp thụ bức xạ của các hạt aerosol trong khí quyển, có thể liên quan đến bụi, khói hoặc các lớp aerosol hấp thụ. SO2 thường gắn với nguồn công nghiệp, đốt nhiên liệu chứa lưu huỳnh hoặc các nguồn phát thải đặc thù.

Các sản phẩm này không phải là PM2.5, nhưng có thể mang thông tin về trạng thái khí quyển và nguồn ô nhiễm. Về mặt kỳ vọng, chúng có thể giúp mô hình phân biệt các bối cảnh mà chỉ dùng neighbor PM2.5 và khí tượng chưa đủ. Chẳng hạn, khi aerosol index cao hoặc NO2 tăng, mô hình có thể có thêm dấu hiệu về nền ô nhiễm trong ngày.

Tuy nhiên, do các sản phẩm này là quan sát cột và có độ phân giải thời gian thấp hơn dữ liệu PM2.5 hourly, đóng góp của chúng không được đảm bảo. Do đó, đồ án không giả định trước rằng Sentinel-5P chắc chắn cải thiện kết quả; vai trò của nguồn dữ liệu này cần được kiểm chứng bằng thực nghiệm.

### 1.5.3. Cách sử dụng dữ liệu daily làm atmospheric background

Dữ liệu PM2.5 trong đồ án được tổ chức theo độ phân giải giờ, trong khi Sentinel-5P phù hợp hơn với đặc trưng theo ngày do thời điểm vệ tinh bay qua và quá trình tổng hợp dữ liệu. Để kết hợp hai nguồn dữ liệu này, đồ án sử dụng Sentinel-5P như đặc trưng nền khí quyển theo ngày. Cụ thể, mỗi trạm và mỗi ngày có một giá trị cho từng sản phẩm S5P; giá trị đó được broadcast cho các giờ trong cùng ngày.

Cách làm này không nhằm nội suy biến động S5P theo từng giờ. Thay vào đó, nó thể hiện giả định rằng dữ liệu vệ tinh cung cấp bối cảnh khí quyển nền của ngày, còn biến động hourly được mô hình khai thác từ PM2.5 trạm, khí tượng và embedding thời gian. Đây là một thiết kế thực dụng khi cần kết hợp dữ liệu vệ tinh daily với bài toán suy luận hourly.

Về mặt mô hình hóa, S5P daily background có thể được xem là một nhóm covariate chậm biến thiên. Nó không thay thế quan trắc mặt đất, nhưng có thể bổ sung thông tin về trạng thái khí quyển trên diện rộng. Hiệu quả của cách tích hợp này cần được đánh giá thực nghiệm thay vì suy luận thuần lý thuyết.

### 1.5.4. Hạn chế: missing, mây, column-vs-surface, độ lệch thời gian

Việc sử dụng Sentinel-5P cho PM2.5 mặt đất đối mặt với một số hạn chế. Trước hết, dữ liệu vệ tinh có thể thiếu do mây, điều kiện quan sát không thuận lợi hoặc quá trình lọc chất lượng. Missing rate cao làm giảm khả năng sử dụng ổn định của feature, đặc biệt khi missing không ngẫu nhiên mà liên quan đến điều kiện thời tiết.

Thứ hai, sản phẩm column density không trực tiếp phản ánh nồng độ tại mặt đất. Một giá trị cột cao có thể đến từ chất ô nhiễm ở tầng cao, trong khi PM2.5 mặt đất phụ thuộc nhiều vào lớp biên khí quyển và điều kiện khuếch tán gần bề mặt. Thứ ba, thời điểm vệ tinh quan sát không khớp với mọi giờ trong ngày, nên việc broadcast theo ngày có thể làm mất thông tin biến động ngắn hạn. Thứ tư, độ phân giải không gian của Sentinel-5P có thể chưa đủ để phản ánh biến động cục bộ quanh từng trạm.

Những hạn chế này cần được phản ánh trong cách diễn giải kết quả. Nếu S5P không cải thiện đáng kể mô hình trong thiết lập point-feature daily-broadcast, kết luận hợp lý không phải là dữ liệu vệ tinh vô ích, mà là cách tích hợp hiện tại chưa khai thác được tín hiệu vệ tinh cho bài toán PM2.5 mặt đất. Các hướng tích hợp khác, chẳng hạn mô hình hóa S5P như spatial field hoặc sử dụng encoder riêng cho dữ liệu vệ tinh, có thể được xem xét trong hướng phát triển.

## 1.6. Chỉ số đánh giá

### 1.6.1. MAE

Mean Absolute Error (MAE) đo trung bình trị tuyệt đối của sai số dự đoán:

$$
MAE = \frac{1}{n}\sum_{i=1}^{n}|\hat{y}_i - y_i|.
$$

MAE có cùng đơn vị với PM2.5, vì vậy dễ diễn giải trong bối cảnh thực tế. Chẳng hạn, MAE bằng 4 có nghĩa là sai số tuyệt đối trung bình khoảng 4 đơn vị PM2.5. So với RMSE, MAE ít bị chi phối bởi một số outlier rất lớn, nên phù hợp làm metric chính khi đánh giá chất lượng dự đoán tổng thể.

Trong đồ án, MAE được xem là chỉ số chính để so sánh các mô hình. Khi hai mô hình có MAE chênh lệch rất nhỏ, cần diễn giải thận trọng vì chênh lệch đó có thể phụ thuộc vào split, seed hoặc protocol mask.

### 1.6.2. RMSE

Root Mean Squared Error (RMSE) là căn bậc hai của sai số bình phương trung bình:

$$
RMSE = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(\hat{y}_i - y_i)^2}.
$$

RMSE phạt các sai số lớn mạnh hơn MAE. Điều này hữu ích khi quan tâm đến khả năng mô hình xử lý các đợt ô nhiễm cao hoặc các trường hợp bất thường. Tuy nhiên, trong dữ liệu PM2.5, phân phối thường có đuôi dài và có thể chứa outlier. Vì vậy, RMSE có thể bị ảnh hưởng mạnh bởi một số mẫu cực trị.

Do đó, RMSE được báo cáo cùng MAE để cung cấp góc nhìn bổ sung. Nếu một mô hình có MAE tốt nhưng RMSE kém, điều đó cho thấy mô hình hoạt động tốt trên phần lớn mẫu nhưng có thể sai lớn ở các tình huống khó. Ngược lại, nếu cả MAE và RMSE đều cải thiện, kết quả đáng tin cậy hơn.

### 1.6.3. MAPE và hạn chế với PM2.5 thấp

Mean Absolute Percentage Error (MAPE) đo sai số tương đối theo phần trăm:

$$
MAPE = \frac{1}{n}\sum_{i=1}^{n}\frac{|\hat{y}_i-y_i|}{|y_i|}.
$$

MAPE trực quan trong các bài toán mà giá trị thật luôn dương và không quá nhỏ. Tuy nhiên, PM2.5 có thể bằng 0 hoặc rất thấp. Khi $y_i$ gần 0, mẫu số nhỏ làm MAPE tăng rất mạnh, thậm chí trở thành vô hạn nếu không thêm hằng số ổn định. Vì vậy, MAPE có thể gây hiểu nhầm trong đánh giá PM2.5, đặc biệt ở những giai đoạn chất lượng không khí tốt.

Trong đồ án, MAPE chỉ được xem là metric phụ. Các kết luận chính không dựa vào MAPE nếu MAE và RMSE cho thấy xu hướng khác. Khi báo cáo MAPE, cần nêu rõ cách xử lý mẫu số gần 0 hoặc lý do không sử dụng MAPE làm tiêu chí chính.

### 1.6.4. Phân tích sai số theo cặp và bootstrap nếu dùng

Khi so sánh hai mô hình trên cùng tập query, phân tích sai số theo cặp cung cấp thông tin chi tiết hơn so với việc chỉ so sánh MAE tổng. Với mỗi mẫu $i$, có thể tính chênh lệch sai số tuyệt đối giữa hai mô hình:

$$
\delta_i = |\hat{y}_i^{(A)} - y_i| - |\hat{y}_i^{(B)} - y_i|.
$$

Nếu trung bình của $\delta_i$ nhỏ hơn 0, mô hình $A$ có sai số tuyệt đối trung bình thấp hơn mô hình $B$ trên cùng tập mẫu. Cách phân tích này hữu ích khi chênh lệch MAE tổng rất nhỏ, chẳng hạn trong so sánh with/without Sentinel-5P.

Bootstrap có thể được sử dụng để ước lượng độ bất định của chênh lệch metric. Bằng cách lấy mẫu lại tập query nhiều lần và tính lại chênh lệch MAE, có thể thu được khoảng tin cậy cho mức cải thiện. Nếu khoảng tin cậy chứa 0, cần thận trọng khi kết luận mô hình này tốt hơn mô hình kia. Trong bản hiện tại của đồ án, phần lớn kết quả là single run, do đó các chênh lệch nhỏ cần được diễn giải như bằng chứng thực nghiệm ban đầu hơn là kết luận thống kê mạnh.

## 1.7. Kết luận chương

Chương này đã trình bày các nền tảng lý thuyết cần thiết cho bài toán suy luận PM2.5 theo không gian. Trước hết, PM2.5 được giới thiệu như một đại lượng ô nhiễm quan trọng, có biến thiên phức tạp theo không gian, thời gian và điều kiện khí tượng. Tiếp theo, bài toán được xác định dưới dạng masked-station spatial inference, trong đó mục tiêu là khôi phục giá trị PM2.5 tại các trạm bị che dựa trên mạng lưới quan trắc còn lại.

Chương cũng đã trình bày các phương pháp nền như Spatial IDW, Spatio-Temporal IDW, KNN và Random Forest, qua đó làm rõ vai trò của các baseline trong đánh giá mô hình. Các khái niệm về dữ liệu trạm dạng đồ thị, attention và masked modeling cung cấp cơ sở cho việc sử dụng các mô hình học sâu không-thời gian. Trọng tâm của chương là STFNN, được phân tích như một mô hình suy luận trường không-thời gian dựa trên neighbor aggregation và gradient-based correction. Cuối cùng, chương giới thiệu Sentinel-5P TROPOMI và các chỉ số đánh giá được sử dụng trong đồ án.

Các nội dung lý thuyết này là nền tảng cho Chương 2, nơi quy trình xây dựng dữ liệu, điều chỉnh STFNN, tích hợp Sentinel-5P và thiết kế giao thức đánh giá được trình bày chi tiết hơn.

