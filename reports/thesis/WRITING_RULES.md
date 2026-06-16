# Quy tắc viết báo cáo

> Cheat-sheet để giữ văn phong nhất quán trong các chương. Đọc trước khi viết, đọc lại khi review.
> Tham khảo: ĐATN Phan Minh Nhật (DUT, cùng specialty Data Science & AI).

---

## 1. Nguyên tắc tổng

1. **Active voice trước passive voice**. Câu chủ động ngắn và mạnh hơn.
2. **Số liệu trộn vào prose**, không chỉ ở bảng. Mỗi claim quan trọng phải có số kèm theo trong văn.
3. **Topic sentence ở đầu mỗi đoạn**. Câu đầu = claim chính. Các câu sau = evidence/chi tiết. Câu cuối = synthesis (nếu cần).
4. **Mỗi figure/table phải được mention trong text** trước khi xuất hiện. Không có hình "mồ côi".
5. **Citation [n] kiểu IEEE**, không dùng (Tác giả, năm). Bibliography format chuẩn cuối báo cáo.
6. **Honest về limitation**. Đánh dấu rõ chỗ "single seed", "chưa có statistical correction", "chưa replicate".
7. **Cross-reference rõ ràng**: "(xem Hình 3.2)", "(Bảng 1.4 trình bày...)".
8. **Một ý / một đoạn**. Đoạn không nên dài quá ~150 từ.

---

## 2. Văn phong câu

### 2.1. Active voice

- ❌ "Spatial IDW có thể được viết như sau"
- ✅ "Spatial IDW có dạng" / "Công thức Spatial IDW là"

- ❌ "Mô hình được huấn luyện bằng cách che ngẫu nhiên"
- ✅ "Quá trình huấn luyện che ngẫu nhiên một phần trạm"

### 2.2. Giảm hedging

Cấm bừa bãi `có thể`, `thường`, `có xu hướng`, `có lẽ`. Chỉ dùng khi tính chất thật sự không chắc chắn.

- ❌ "mạng lưới quan trắc **thường** có mật độ **có thể** không đồng đều"
- ✅ "mạng lưới quan trắc có mật độ không đồng đều"

Quy tắc: nếu mô tả định nghĩa hoặc công thức → bỏ hedging. Nếu mô tả kết quả thực nghiệm → giữ hedging hợp lý.

### 2.3. Câu ngắn

Tối đa **25-30 từ/câu**. Câu dài hơn → tách thành 2 câu.

### 2.4. Bỏ filler words

Cấm overuse: `Furthermore`, `Moreover`, `Additionally`, `In addition`. Mỗi từ này tối đa 1-2 lần/chương.

Đa dạng transition: "Bên cạnh đó", "Mặt khác", "Đáng chú ý là", "Nói cách khác", "Hệ quả là".

### 2.5. Bỏ defensive framing

- ❌ "FeatFusion **không nên được hiểu đơn thuần là** một MLP nối feature"
- ✅ "FeatFusion học ánh xạ từ bối cảnh không-thời gian sang gradient cục bộ, vượt trên vai trò của một MLP nối feature"

---

## 3. Số liệu trộn prose

### 3.1. Luôn nêu số chính trong text

- ❌ "STFNN baseline cải thiện so với các spatial baseline"
- ✅ "STFNN baseline đạt val MAE **3.547**, vượt Spatial IDW **3.914** một mức **9.4%**"

### 3.2. So sánh phải có context số

- ❌ "STFNN vượt RF và KNN"
- ✅ "STFNN val MAE 3.547 thấp hơn RF (3.957) và KNN (3.954) lần lượt 10.4% và 10.3%"

### 3.3. Quy ước số

- Số nguyên: 9.4%, 612 trạm, 8760 giờ
- Số thập phân: 3.547 (giữ 3 chữ số sau dấu phẩy cho MAE)
- p-value: p=0.043, p<0.001
- Với metric: ghi đơn vị nếu cần. PM2.5 đo theo μg/m³ (mặc định trong báo cáo).

---

## 4. Cấu trúc đoạn

### 4.1. Template đoạn chuẩn

```
[Topic sentence — claim chính của đoạn]
[Evidence 1 — số liệu / lý luận]
[Evidence 2 — context / so sánh]
[Synthesis — implication, nếu cần]
```

### 4.2. Ví dụ tốt từ reference

> "Transformer-based architectures have recently redefined the state-of-the-art in medical image segmentation. These models capitalize on self-attention mechanisms to capture long-range dependencies and contextual information that traditional CNNs often overlook. A prominent early example is TransUNet [61], which incorporates a transformer encoder into the bottleneck of the UNet architecture."

→ Câu 1: claim. Câu 2: cơ chế. Câu 3: ví dụ cụ thể + citation.

### 4.3. Pattern mở section

Mỗi section/sub-section mở bằng:
- Câu nêu vai trò của section
- Liên hệ với section trước (nếu có)
- Roadmap nhanh (nếu section dài)

---

## 5. Citation (IEEE-style)

### 5.1. In-text citation

- Single: "STFNN [1] được đề xuất cho..."
- Multiple: "Các phương pháp diffusion [1], [51], [52]..."
- With name: "Feng et al. [1] đề xuất STFNN..." (khi cần highlight tác giả)

### 5.2. Bibliography format

```
[1] Y. Feng, et al., "STFNN: Spatio-Temporal Field Neural Network for...", 
    in Proc. IJCAI, 2024.
```

### 5.3. Khi nào cần cite

- ✅ Phương pháp gốc / paper / dataset / library nổi tiếng
- ✅ Số liệu / benchmark từ paper khác
- ❌ Common knowledge (định nghĩa MAE, RMSE, công thức cơ bản)
- ❌ Code/library standard (PyTorch, NumPy — chỉ mention khi quan trọng)

---

## 6. Math / Equation

### 6.1. Equation numbering

Mọi equation hiển thị có số:
```latex
$$
\hat{y}_q = \sum_{i \in \mathcal{N}(q)} w_i y_i  \tag{1.1}
$$
```

### 6.2. Định nghĩa biến

Sau mỗi equation, **define mọi biến mới** xuất hiện:
> "trong đó $y_i$ là PM2.5 tại neighbor $i$, $w_i$ là trọng số chuẩn hóa, $\mathcal{N}(q)$ là tập neighbor của query $q$."

### 6.3. Notation nhất quán

- Vector: bold $\mathbf{s}, \mathbf{x}$
- Scalar: italic $y, t$
- Tập hợp: calligraphic $\mathcal{V}, \mathcal{N}$
- Index: subscript $y_i$, time superscript $y^{(t)}$ nếu cần

### 6.4. Inline vs display math

- Inline: $k_{top}$, $\mathbf{s}_i$, $\Delta_i$ — biến/ký hiệu đơn lẻ
- Display: công thức dài, định nghĩa quan trọng, equation cần ref

---

## 7. Figure / Table

### 7.1. Quy tắc bất di bất dịch

- **Mọi figure/table phải có số + caption** ngắn gọn ở dưới (Hình X.Y / Bảng X.Y)
- **Phải được mention trong text trước khi xuất hiện** ("như Hình 3.2 minh họa, ...")
- **Caption tự đứng được**: đọc caption đủ hiểu nội dung, không cần đọc text

### 7.2. Bảng

- Header rõ + đơn vị: `MAE (μg/m³)`, `Accuracy (%)`
- Bold dòng best result
- Số chỉ giữ độ chính xác có nghĩa (3.547 không phải 3.547283)
- Footnote bên dưới nếu cần giải thích viết tắt

### 7.3. Figure

- Title trong figure: ngắn
- Trục: có label + đơn vị
- Legend: rõ, không trùng màu khó phân biệt
- Caption: 1-2 câu mô tả what + key takeaway

---

## 8. Glossary thuật ngữ (Anh-Việt)

Giữ nhất quán trong toàn báo cáo:

| English | Việt hóa | Ghi chú |
|---|---|---|
| neighbor | trạm lân cận | Giữ "neighbor" trong công thức và tên biến |
| query | truy vấn | Cũng giữ "query" khi nói về "query node" |
| feature | đặc trưng | Có thể giữ "feature" trong context kỹ thuật như "feature vector" |
| feature path | nhánh đặc trưng | |
| mask / masked | che / bị che | |
| masked-station reconstruction | khôi phục trạm bị che | |
| mask ratio | tỷ lệ che | |
| mode collapse | mode collapse | **Giữ English** — không có dịch tốt |
| attention | attention | **Giữ English** |
| embedding | embedding | **Giữ English** |
| weighted interpolation | nội suy có trọng số | |
| atmospheric background | nền khí quyển | |
| ablation | ablation | **Giữ English** |
| baseline | baseline | **Giữ English** |
| checkpoint | checkpoint | **Giữ English** |
| training / inference | huấn luyện / suy luận | |
| dataset | bộ dữ liệu / dataset | Có thể dùng cả 2 |

### 8.1. Quy tắc chung

- Thuật ngữ kỹ thuật **không có dịch chuẩn** → giữ English
- Thuật ngữ thông dụng có dịch tốt → dùng Việt
- **Mỗi thuật ngữ chọn 1 dạng và stick với nó toàn báo cáo**

---

## 9. Anti-patterns (không làm)

### 9.1. Câu mở đoạn yếu

- ❌ "Có thể thấy rằng..."
- ❌ "Ngoài ra, một điểm cần lưu ý là..."
- ❌ "Như đã đề cập ở trên..."

### 9.2. Đoạn không topic sentence

Đoạn mở bằng evidence/chi tiết, claim chỉ ở câu cuối → sửa lại đặt claim lên đầu.

### 9.3. Passive cồng kềnh

- ❌ "Phương pháp này có thể được sử dụng để có thể được áp dụng cho..."
- ✅ "Phương pháp này áp dụng cho..."

### 9.4. Filler phrases

Cấm:
- "trong nghiên cứu này" (lặp với "trong đồ án")
- "như chúng ta đã biết"
- "rõ ràng là"
- "không cần phải nói"

### 9.5. Inconsistent terminology

Không dùng 2-3 cách gọi cho cùng 1 thứ trong 1 chương. Chọn 1 (theo Glossary mục 8).

### 9.6. Số liệu mà không có context

- ❌ "MAE bằng 3.547"
- ✅ "STFNN baseline đạt val MAE = 3.547, thấp hơn Spatial IDW (3.914) một mức 9.4%"

### 9.7. Defensive framing

Đã nói ở 2.5. Không lặp "không nên hiểu là...", "đừng nhầm với...".

### 9.8. Em-dash / dấu gạch ngang lạm dụng

Tiếng Việt chuẩn: dùng dấu phẩy hoặc dấu chấm, không quen em-dash. Hạn chế.

---

## 10. Cấu trúc chương

### 10.1. Mỗi chapter

```
## CHƯƠNG X. Tên chương

[Đoạn opening 3-5 dòng giới thiệu chapter]

## X.1. Section 1
### X.1.1. Sub-section
### X.1.2. Sub-section

## X.2. Section 2
...

## X.Y. Kết luận chương
[Đoạn 2-3 paragraph tóm tắt]
[Bridge sang chapter tiếp]
```

### 10.2. Phân cấp tối đa

- 3 cấp số: 1.4.4 — luôn cần
- 4 cấp số: 1.4.4.3 — chỉ khi sub-section thực sự dài
- 5 cấp: tránh

### 10.3. Mỗi section nên có

- Mở: 1 câu nêu chủ đề section
- Thân: 2-5 đoạn nội dung
- Nếu có sub-section: liệt kê trước "Section này được tổ chức như sau: ..."

---

## 11. Honesty / Limitation

### 11.1. Đánh dấu rõ chỗ chưa chắc chắn

Cụm từ chuẩn:
- "Kết quả hiện tại dựa trên single run, các chênh lệch nhỏ cần diễn giải thận trọng"
- "Chưa áp dụng Bonferroni correction, p-value raw cần xem là exploratory"
- "Kết luận này dựa trên 2 dataset, chưa khẳng định generalize"

### 11.2. Phân biệt evidence vs hypothesis

- Evidence: số liệu thực nghiệm cụ thể
- Hypothesis: giải thích/suy luận

Không trộn lẫn. Khi đưa hypothesis, đánh dấu "Một giả thuyết là...", "Cần kiểm chứng thêm bằng...".

### 11.3. Negative findings cũng có giá trị

S5P không đóng góp → kết quả negative nhưng **replicated cross-dataset**. Trình bày tự tin:
> "Trong thiết lập point-feature daily-broadcast hiện tại, Sentinel-5P không tạo cải thiện đáng kể. Kết luận này được xác nhận trên cả Korea và Thailand."

---

## 12. Checklist trước khi nộp 1 chương

- [ ] Mọi figure/table đã được mention trong text trước khi xuất hiện
- [ ] Mọi equation đã có số (1.1), (1.2)...
- [ ] Mọi biến mới trong equation đã được define
- [ ] Mọi citation đã có entry trong bibliography
- [ ] Đếm số lần "có thể": < 2 lần/section
- [ ] Đếm số lần "Furthermore"/"Moreover"/"Ngoài ra": < 3 lần/chương
- [ ] Đếm số lần "được X": rà passive, chuyển active nếu thừa
- [ ] Glossary nhất quán: 1 thuật ngữ = 1 cách gọi
- [ ] Câu nào > 30 từ: tách 2 câu
- [ ] Đoạn nào > 200 từ: tách 2 đoạn
- [ ] Mọi section có Kết luận chương / bridge sang chương sau
- [ ] Honest về limitation, không over-claim

---

## 13. Footer / Format export (cho lần xuất DOCX cuối)

- Footer: "Sinh viên: Võ Tiến Khoa | GVHD: TS. Phạm Minh Tuấn"
- Header: tên đề tài (rút gọn)
- Font: Times New Roman 13pt (theo template DUT)
- Line spacing: 1.5
- Margin: 3.5cm trái, 2cm phải/trên/dưới (theo template DUT)
- Mỗi chapter bắt đầu trang mới

(Chi tiết format áp dụng khi export, không cần lo trong giai đoạn viết markdown.)

---

## 14. Tham khảo

- ĐATN Phan Minh Nhật `reports/references/4.TI.25.1474.PhanMinhNhat.pdf` — văn phong + cấu trúc
- Outline 3 chương đã chốt (tham khảo trong các file `01_*.md`, `02_*.md`, `03_*.md`)
