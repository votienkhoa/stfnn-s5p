# Crawl Pipeline (4 notebooks)

End-to-end crawl + assemble cho STFNN. Thay thế pipeline 10-bước cũ trong `scripts/`.

## Cấu trúc

```
pipeline/
├── 01_crawl_stations.ipynb       # OpenAQ → stations.parquet
├── 02_crawl_measurements.ipynb   # PM2.5 (OpenAQ) + meteo (Open-Meteo)
├── 03_add_satellite.ipynb        # S5P qua Google Earth Engine
├── 04_build_dataset.ipynb        # assemble → STFNN tensor (T,N,F)
└── README.md
```

Mỗi notebook **self-contained**: imports + helpers + main logic đều ở trong, không cần import module bên ngoài. Mở notebook → sửa cell **Parameters** → Run All.

## Setup (1 lần)

```bash
pip install requests pandas pyarrow earthengine-api numpy
earthengine authenticate                   # GEE one-time auth (cho notebook 03)
```

OpenAQ API key đã hardcode vào notebook 01 và 02. Nếu cần đổi key, sửa trực tiếp trong cell **Parameters** của 2 notebook đó.

## Workflow per region

Mở từng notebook trong Jupyter/VS Code, sửa cell `Parameters`, Run All:

1. **01_crawl_stations.ipynb** — set `REGION="korea"`, `COUNTRY_ID=25`, period, optional `EXCLUDE_BBOX` cho Seoul → output `stations.parquet`
2. **02_crawl_measurements.ipynb** — set `REGION="korea"` → output `pm25_hourly.parquet`, `meteo_hourly.parquet` (multi-thread, resume-friendly)
3. **03_add_satellite.ipynb** — set `REGION="korea"`, products → output `s5p_daily.parquet`
4. **04_build_dataset.ipynb** — set `REGION="korea"` → output `data/<region>/stfnn/{air.npy, stat_loc.csv, meta.json}`

## Output layout (matches STFNN)

`data/<region>/stfnn/air.npy` shape `(T, N, 16)`. Slot map:

| Slot | Tên | Mô tả |
|------|-----|-------|
| 0 | pm25 | label (µg/m³, raw) |
| 1 | pm10_unused | NaN placeholder |
| 2-5 | s5p_co/no2/aai/so2 | TROPOMI daily mean, broadcast → hour |
| 6-10 | rain/temp/press/hum/ws | meteo continuous |
| 11 | wind_dir | bin 1..25, 0 = NaN |
| 12 | weather | placeholder = 0 |
| 13 | hour | 1..24, 0 = NaN |
| 14 | weekday | 1..7, 0 = NaN |
| 15 | holiday | placeholder = 0 |

## Country IDs (OpenAQ v3 — verified)

| Country | ID |
|---|---|
| Thailand | 111 |
| **China** | **10** |
| Indonesia | 63 |
| Vietnam | 127 |
| India | 56 |

Verify thêm qua `https://api.openaq.org/v3/countries`.

## Resume

Notebook 02 lưu per-sensor checkpoint vào `data/<region>/_tmp/`. Re-run sẽ skip
sensors đã có. Xóa `_tmp/` nếu muốn re-crawl. Sau khi merge thành công vào
`pm25_hourly.parquet` thì có thể xóa `_tmp/` thủ công.

## So với pipeline cũ

| Cũ | Mới |
|-----|-----|
| 10 file (notebooks + scripts) | 4 notebook |
| ~15 file trung gian | 4 parquet + 3 file final |
| ~4.5 GB intermediate | ~200 MB (parquet snappy) |
| API key hard-coded ở 2 nơi (duplicate) | hard-coded ở 2 notebook, dễ tìm/đổi |
| Per-sensor CSV vĩnh viễn | per-sensor parquet trong `_tmp/` (xóa được) |
| Format conversion 2 bước (final_csv + convert_merged) | 1 bước trong 04 |
| Merge / reindex / join coords riêng | inline trong từng step |
| Mỗi notebook ~vài trăm dòng + mixed concerns | mỗi notebook 7-9 cells, focused |

## Notes

- **Open-Meteo** free, không cần key, archive hourly toàn cầu.
- **OpenAQ v3** rate limit ~60 req/min — `WORKERS=4` ổn, đừng > 8.
- **S5P từ GEE**: chunk theo ngày, mỗi station 1 point. Có thể chậm cho >500 stations.
- Nếu fail giữa chừng (network, etc.), chỉ cần re-run notebook 02 — sẽ resume từ checkpoint.
