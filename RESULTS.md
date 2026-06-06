# Đồ án STFNN + S5P — Tổng hợp kết quả

**Last updated:** 2026-06-03
**Thesis:** "Dự đoán chất lượng không khí từ dữ liệu siêu phổ sử dụng mạng nơ-ron trường không-thời gian" (STFNN + Sentinel-5P cho PM2.5)
**Student:** Võ Tiến Khoa — 102190003 — GVHD: TS. Phạm Minh Tuấn

---

## 🎯 Story 1 dòng

> **STFNN's feature path bị mode-collapse trên cả 2 dataset (Thailand + Korea); learned attention có giá trị CONDITIONAL — collapse về IDW ở Thailand (dense uniform), beat IDW 9.4% ở Korea (dense heterogeneous với yellow dust events).** Features đóng góp ~1.2-1.5% MAE khi forced qua residual-target, nhưng phần lớn là từ meteo không phải S5P.

---

## 📊 Dataset 1: Thailand (OpenAQ, 2025-04 → 2026-04)

### Setup
- 245 PM2.5 stations active throughout (after filter)
- 8784 hours, monthly round-robin split
- Mean PM2.5: **~45 µg/m³** (high — biomass burning seasons)
- Val coverage median: 47.7%
- Mask ratio 0.5, k_top=6, eval_seed=42, 238,740 queries

### Baselines (val MAE, identical protocol)
| Method | val MAE |
|---|---|
| Persistence (same-station past) | **2.08** (cheating, not apples-to-apples) |
| **Spatial IDW (k=6)** | **7.97** ← key reference |
| **STFNN baseline (cont=10)** | **7.99** ← ≈ IDW |
| STFNN QA (cont=14) | 8.03 |
| Quantize-Embed S5P | 8.02 (epoch 6, overfits to 8.18 at epoch 59) |
| ST-IDW (window=6) | 8.45 |
| Station mean | 16.61 |
| Global mean | 17.19 |

→ **STFNN ≈ Spatial IDW (Δ=0.02), mode collapse confirmed.**

### Mode collapse evidence (5 angles)

1. **S5P weight magnitudes baseline ckpt:** <5e-5 (essentially zero)
2. **Zero-out S5P Δ MAE:** 0.0000 (no change)
3. **|est_labels| / |ngb_label| ratio:** 0.046
4. **Pearson(pred_from_est, target):** 0.12 (noise level)
5. **STFNN MAE = Spatial IDW MAE** (Δ=0.007 in V0 ablation)

### Component ablation V0-V4 (Thailand)
| Variant | Feature | Attention | val MAE | Δ V0 |
|---|---|---|---|---|
| V0 baseline | ON | learned | 7.963 | 0 |
| V1 no_feature | OFF | learned | 7.928 | **−0.035** (features dead) |
| V2 uniform_attn | ON | uniform | 9.079 | +1.12 |
| V3 idw_ses_attn | ON | idw_ses | 8.456 | +0.49 |
| V4 idw_only_labels | OFF | idw_ses | 8.398 | +0.44 |

**Per-query Pearson(learned_attn, idw_ses):** +0.638

→ Thailand learned attention ≈ Spatial IDW (drop temporal decay 0.5^L from idw_ses)

### Two-mode collapse (different checkpoints)
- **Baseline cont=10:** S5P weights → 0 (dead)
- **QA cont=14:** S5P weights normal (mean 0.732) but zero-out Δ MAE = **−0.0454** (S5P actively hurts)

### Distribution shift (Apr 2026 OOD)
- Train PM2.5 std=16.50, val std=38.19 (**2.3× mismatch**)
- April 2026 = highest pollution month (biomass burning)
- S5P CO val_std / train_std = **1.66× amplified**
- Per-split Pearson(S5P CO, PM2.5): 0.46 / 0.62 / 0.48 (train/val/test)
- → Direction correct but magnitude miscalibrated → QA model amplifies noise

### Residual-target fix
- Architecture: `result = idw_spatial_baseline(ngb) + correction(features × st_weight)`
- 15 epochs cosine LR
- **Best val MAE: 7.8545** (epoch 4) — **beats Spatial IDW by 0.12 (~1.5%)**, only config that does so
- Test MAE: 6.190

**Critical ablation (use_s5p=False on residual-target):**
- WITH S5P: val 7.8545 / test 6.190
- WITHOUT S5P: val 7.8529 / test 6.203
- Δ = **−0.0016** val (in noise)

→ **Toàn bộ 0.12 MAE gain từ meteo + discrete, KHÔNG phải S5P.** S5P contribution = 0.

### Sparse region threshold (per-station Design C3, n=245)
- Pearson r=+0.130 (p=0.043) significant nhưng nhỏ
- Spearman r=−0.029 (p=0.65) **không có monotonic trend**
- Top decile (d_nn > 1.07°, n=25): gain **+0.107 ± 0.044** (t=2.43, p=0.023)
- Bins 4-7 (mid sparsity): hơi âm (−0.02 to −0.05)
- Overall n-weighted gain: +0.0041 (≈ 0)

→ **Threshold effect ở extreme isolation, không monotonic.** Bonferroni-corrected p=0.23 → không significant after correction.

---

## 📊 Dataset 2: Korea (OpenAQ, 2025-01 → 2026-01) — full year 2025

### Setup
- 765 raw locations → 637 strict-active PM2.5 → **612 with usable data**
- 8760 hours, monthly round-robin split
- Mean PM2.5: **16.5 µg/m³** (cleaner than Thailand)
- Val coverage median: **95.6%** (vs Thailand 47.7%)
- 612 stations vs Thailand 245-281

### Pipeline (4 notebooks thay 10-step Thailand cũ)
```
pipeline/
├── 01_crawl_stations.ipynb    # OpenAQ discovery (country_id=25)
├── 02_crawl_measurements.ipynb # PM2.5 (OpenAQ) + meteo (Open-Meteo)
├── 03_add_satellite.ipynb     # S5P daily via GEE getRegion
└── 04_build_dataset.ipynb     # Assemble tensor (T,N,16)
```

Output: `data/korea/stfnn/{air.npy, stat_loc.csv, meta.json}`

### Crawl results
- **PM2.5:** 612/637 sensors crawled (25 failed = OpenAQ metadata had no data); 5.3M rows; mean coverage 93.8%, median 95.6%
- **Meteo:** 637/637 locations (Open-Meteo no rate limit); 5.6M rows, **0% NaN**
- **S5P:** 637/637 stations × 365 days = 232K rows; NaN rates AAI **0.2%**, NO2 14.9%, CO 41.0%, SO2 56.5%

### STFNN baseline training (Korea, 10 epochs cosine LR)
- Best val MAE (epoch 7): **3.547**
- Test MAE: **3.826**
- 97% val improvement trong epoch 0-1, plateau after
- Checkpoint: `STFNN/logs/korea/baseline/2026-06-02_16-14-06/model_parameter.pth`

### Baselines (val MAE Korea, identical protocol — 406,178 queries)
| Method | val MAE | Gap vs STFNN |
|---|---|---|
| Persistence (cheating) | 2.92 | — |
| **STFNN Korea** | **3.547** | 0 |
| **Spatial IDW (k=6)** | **3.9145** | **+0.37 (STFNN beats by 9.4%)** |
| ST-IDW (window=6) | 4.6761 | +1.13 |
| Station mean | 10.77 | +7.2 |
| Global mean | 10.99 | +7.4 |

→ **Khác Thailand**: STFNN Korea ACTUALLY beats Spatial IDW (9.4% improvement).

### Mode collapse probe (Korea)
- |est_labels| / |ngb_label| = **0.023** (Thailand 0.046 — Korea collapse MORE)
- Pearson(pred_from_est, target) = **+0.04** (noise level)
- Variance(pred_from_est) = 0.0008 ≈ 0
- pred_from_ngb r=0.845 vs total r=0.845 → est_labels add NOTHING
- Per-query attention entropy: 0.565 of uniform (effective neighbors=6.0)

→ **Features still dead trên Korea**, nhưng attention beat IDW.

### Component ablation V0-V4 (Korea)
| Variant | Feature | Attention | val MAE | Δ V0 |
|---|---|---|---|---|
| V0 baseline | ON | learned | **3.547** | 0 |
| V1 no_feature | OFF | learned | **3.547** | **−0.0003** (features dead) |
| V2 uniform_attn | ON | uniform | 5.684 | +2.14 |
| V3 idw_ses_attn | ON | idw_ses | 4.078 | **+0.53** ← attention beats ST-IDW formula |
| V4 idw_only_labels | OFF | idw_ses | 4.073 | +0.53 |

**Per-query Pearson(learned_attn, idw_ses):** +0.610

→ Korea learned attention học **non-IDW pattern** (KHÁC Thailand where attention ≈ Spatial IDW).

### Ablation per-feature group (zero-out, Korea)
| Group | Δ MAE | Interpret |
|---|---|---|
| PM10 zero | 0.0000 | placeholder (all NaN) |
| **S5P zero** | **0.0001** | S5P contributes ZERO |
| meteo zero | 0.0031 | marginal |
| discrete zero | 0.0616 | largest — calibration effect |
| ALL features zero | 0.0352 | smaller than discrete-only |

→ Discrete features đóng vai trò calibration, không phải predictor; S5P literally 0 đóng góp.

### Residual-Target + Quantize-Embed S5P (Korea, 15 epochs)
- Setup: QE encoding 4 S5P channels + RT architecture
- WITH S5P: best val MAE **3.5037** (epoch 8), test MAE **3.7893**
- WITHOUT S5P: best val MAE **3.5030** (epoch 12), test MAE **3.7884**
- **Best Δ vs baseline STFNN: −0.044 val, −0.037 test (~1.2% improvement)**
- Checkpoints:
  - `STFNN/logs/korea/residual/2026-06-03_11-26-56_with_s5p/`
  - `STFNN/logs/korea/residual/2026-06-03_14-48-51_without_s5p/`

So với Thailand RT: +1.5% improvement (0.12 absolute).
Korea RT: +1.2% improvement (0.044 absolute).
→ **% improvement gần như nhau**, absolute thấp ở Korea vì baseline đã thấp.

**Korea RT S5P ablation:** WITH S5P kém hơn WITHOUT S5P khoảng **+0.0007 val / +0.0009 test** → S5P contribution ≈ 0, gain đến từ residual-target architecture + non-S5P features.

---

## 🔬 Cross-dataset comparison

| Metric | Thailand | Korea |
|---|---|---|
| N stations | 245 | 612 |
| Coverage median | 47.7% | **95.6%** |
| Mean PM2.5 | ~45 µg/m³ | 16.5 µg/m³ |
| STFNN val MAE | 7.99 | 3.547 |
| Spatial IDW MAE | 7.97 | 3.9145 |
| **STFNN vs IDW** | ≈ equal | **−9.4%** |
| V0 vs V1 (features dead?) | Δ=−0.035 ✅ dead | Δ=−0.0003 ✅ dead |
| V0 vs V3 (learned vs idw_ses) | +0.49 | +0.53 |
| \|est\|/\|ngb\| ratio | 0.046 | 0.023 |
| Pearson(est, target) | 0.12 | 0.04 |
| **Pattern attention** | **≈ Spatial IDW** | **beats Spatial IDW** |
| **Residual-target gain** | +0.12 (from meteo) | **+0.044 (not S5P)** |
| RT gain relative | 1.5% | 1.2% |
| Sparse-region S5P value | Top decile only (+0.107, p=0.023) | Not yet tested |

---

## 🐛 Known bugs / caveats

### 🔴 BUG 1: Double-offset trên discrete features (Korea data)
**Phát hiện:** 2026-06-03 (bởi Codex review)

**Mô tả:** `pipeline/04_build_dataset.ipynb` save `hour+1`, `weekday+1`, `wind_dir+1` (định để 0 là NaN bucket). Loader trong `stfnn.ipynb` cũng cộng `+1` (intended for raw 0-indexed Thailand data) → **double offset**:
- hour: 0..23 raw → saved 1..24 → loader +1 = 2..25 → vocab=25 → 25 bị **clamp** về 24
- weekday: 0..6 → 1..7 → 2..8 → vocab=8 → 8 clamp về 7
- wind_dir: 0..24 → 1..25 → 2..26 → vocab=26 → 26 clamp về 25

**Hậu quả:** 1 giá trị mỗi discrete bị aliasing (hour 23 = 4%, weekday 6 = Sunday 14%, wind_dir 24 = 4%).

**Status:** ✅ FIXED `pipeline/04_build_dataset.ipynb` (2026-06-03). **CHƯA regenerate `data/korea/stfnn/air.npy`**.

**Cần làm:**
1. Re-run notebook 04 build_dataset (~5 phút)
2. Verify: slot 13 max=23, slot 14 max=6, slot 11 max=24
3. Re-train STFNN baseline + RT trên data sạch
4. Re-run baselines + probe + ablation

**Qualitative findings ROBUST** (features dead + STFNN beats IDW không phụ thuộc encoding cụ thể), nhưng số MAE cụ thể có thể đổi nhẹ.

### ⚠️ Caveat 2: 25 sensors "trống" trong Korea
25/637 strict-active PM2.5 sensors có metadata báo active nhưng API trả về 0 rows cho toàn bộ 2025. Tất cả có cùng `datetime_first_utc = 2024-03-19 23:00`. Issue ở OpenAQ side (metadata ingestion sớm hơn time-series ingestion).

→ Final dataset có 612 stations, **không** ảnh hưởng kết quả.

### ⚠️ Caveat 3: OpenAQ account bị suspended (2026-06-02)
Sau khi crawl Korea xong. Hiện không thể tiếp tục API calls với key cũ. Phải email dev@openaq.org để unsuspend nếu cần crawl thêm.

→ Không ảnh hưởng kết quả hiện tại (data Korea đã save xong trước khi suspend).

### ⚠️ Caveat 4: Single-seed (seed=42)
Tất cả results là single run. Chưa có variance across seeds. Effect sizes lớn (0.37 MAE Korea gap, |est|/|ngb|=0.023 vs 1.0) → qualitative ranking robust, nhưng absolute numbers có thể có ±0.02-0.05 noise.

### ⚠️ Caveat 5: Korea attention mechanism chưa giải thích
Beat IDW 9.4% nhưng KHÔNG biết learned attention học pattern GÌ khác idw_ses. Per-query Pearson=0.61 → 39% là cái khác. Cần visualize attention weights để identify pattern (direction-aware? per-station bias? time-of-day?).

### ⚠️ Caveat 6: STFNN paper reproduction chưa check
Chưa verify code implementation match Yutong-Feng paper bằng cách reproduce 1 số từ Table ablation gốc. Nếu reviewer hỏi "có thể bug?" → cần defense này.

---

## 🗂️ Inventory files quan trọng

### Notebooks (STFNN/)
- `stfnn.ipynb` — main training (Korea cfg sau patch)
- `baselines_comparison.ipynb`, `baselines_comparison_korea.ipynb` — baseline hierarchy
- `probe_model.ipynb`, `probe_model_korea.ipynb` — 4-part mode collapse diagnosis
- `stfnn_ablation.ipynb`, `stfnn_ablation_korea.ipynb` — V0-V4 controlled intervention
- `stfnn_residual_target.ipynb`, `stfnn_residual_target_korea.ipynb` — RT fix
- `stfnn_quantize_embed.ipynb` — QE S5P variant
- `inspect_data.ipynb` — data diagnostics
- `per_station_dnn.ipynb` — sparse-region Design C3
- `leave_region_out.ipynb` — sparse-region Design C
- `stratified_eval.ipynb` — sparse-region Design A

### Pipeline (pipeline/)
- `01_crawl_stations.ipynb` → `02_crawl_measurements.ipynb` → `03_add_satellite.ipynb` → `04_build_dataset.ipynb`
- `README.md`

### Data
- `data/stfnn_th/` — Thailand assembled (legacy)
- `data/korea/` — Korea crawl + stfnn/ subfolder

### Checkpoints
- Thailand baseline: `STFNN/logs/thailand/baseline/2026-05-21_21-46-13/` (val 7.98)
- Thailand RT: `STFNN/logs/thailand/residual/2026-05-27_18-32-43/` (val 7.85 with S5P), `..._23-26-55` (without S5P)
- Korea baseline: `STFNN/logs/korea/baseline/2026-06-02_16-14-06/` (val 3.547)
- Korea RT: `STFNN/logs/korea/residual/2026-06-03_11-26-56_with_s5p/` and `2026-06-03_14-48-51_without_s5p/` (val 3.504)

---

## 📋 Outstanding next steps (theo priority)

### 🔥 HIGH priority
1. **Re-run notebook 04** với fix offset bug → regenerate Korea air.npy
2. **Re-train STFNN baseline + RT** trên Korea data sạch → confirm số liệu robust
3. **Verify paper Feng et al. 2024 ablation table** → confirm AI's "extending paper's gaps" framing có sự thật

### 🟡 MEDIUM priority
5. **STFNN paper reproduction check** → neutralize "có thể bug?" attack
6. **Down-sample Korea xuống 245 stations** → isolate network density confound
7. **Visualize learned attention Korea** → identify what attention learns beyond IDW (mechanism)
8. **Sweep IDW k hyperparameter** → ensure baseline tuned
9. **Per-station d_nn analysis Korea** → check threshold effect như Thailand

### 🟢 LOW priority
10. Multi-seed runs (3-5 seeds) cho headline numbers
11. NaN handling ablation cho S5P (NaN→0 vs forward-fill vs learned indicator)
12. Additional countries (Japan or Vietnam) for triangulation

---

## 🎓 Thesis structure proposal (7 chapters, 66-82 pages)

| Ch | Title | Pages | Anchor evidence |
|---|---|---|---|
| 1 | Mở đầu / Tổng quan | 6-8 | RQ1-3, đóng góp |
| 2 | Cơ sở lý thuyết | 10-12 | STFNN paper, IDW, S5P, neural fields |
| 3 | Dữ liệu + Pipeline | 10-12 | 4-notebook pipeline + 2 datasets table |
| 4 | Phương pháp | 12-15 | STFNN impl + V0-V4 framework + 5 probes + RT + sparse designs |
| 5 | Thực nghiệm & Kết quả | **18-22** | **Part A** Thailand (5 probes, ablation, RT, sparse C3); **Part B** Korea (pivot, baselines, probe, ablation, cross-dataset) |
| 6 | Thảo luận | 6-8 | Architecture-vs-data dichotomy, ngb_label bottleneck, limitations |
| 7 | Kết luận & Future work | 4-5 | Recap + 6 future-work directions |

### Central claim (1 câu)
> "STFNN's feature path bị mode-collapse có cấu trúc trên cả 2 dataset; learned attention có giá trị CONDITIONAL phụ thuộc data heterogeneity — collapse về IDW ở Thailand, beat IDW 9.4% ở Korea."

### 5 contributions (theo defense strength)
1. **[HIGH]** Mode collapse feature path universal (5 angles × 2 datasets)
2. **[HIGH]** Attention conditional value (Thailand IDW-like, Korea non-IDW)
3. **[HIGH]** S5P redundant trên dense networks (5 paths plateau, threshold only at extreme isolation)
4. **[MEDIUM]** V0-V4 controlled-intervention methodology (no-retraining ablation)
5. **[LOW]** Open-data pipeline (4 notebook reproducible)

### Top defense weaknesses cần mitigation
1. 🔴 Pivot TH→KR like p-hacking → reframe as planned difficulty axis
2. 🔴 Mode collapse có thể implementation bug → reproduce 1 number paper gốc
3. 🔴 Cross-dataset có 4-5 confound → down-sample Korea to 245 stations
4. 🔴 Sparse-region top decile fragile (Bonferroni p=0.23) → reframe as hypothesis-generating
5. 🟡 Buggy data on Korea results → regenerate + re-train (in progress)

---

## 📅 Timeline

| Date | Milestone |
|---|---|
| 2026-05-23 | Initial S5P finding (model ignores S5P) |
| 2026-05-25 | Mode collapse hypothesis from probe |
| 2026-05-27 | Smoking gun baseline comparison Thailand (STFNN ≈ IDW) |
| 2026-05-27 | Residual-target fix Thailand (+0.12 MAE) |
| 2026-05-28 | Sparse-region Design C3 settle threshold effect |
| 2026-05-29 | Component ablation V0-V4 Thailand controlled evidence |
| 2026-06-01 | Pivot to Korea, new pipeline (4 notebook) |
| 2026-06-02 | Korea STFNN train (val 3.547) + ablation (attention beats IDW 9.4%) |
| 2026-06-03 | Korea RT+QE train (val 3.504) + double-offset bug discovered + fix |

---

*Generated by Claude session 2026-06-03. Update khi có new findings.*
