"""Data utilities — load Korea tensor, build sample for inference, find neighbors."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd


# =============================================================================
# Bounds for lat/lon ↔ normalized mapping
# =============================================================================
@dataclass
class CoordBounds:
    lng_mean: float
    lng_std: float
    lat_mean: float
    lat_std: float

    def to_norm(self, lat: float, lng: float) -> Tuple[float, float]:
        """Returns (lng_norm, lat_norm) matching stat_loc.csv ordering."""
        return ((lng - self.lng_mean) / self.lng_std,
                (lat - self.lat_mean) / self.lat_std)

    def to_real(self, lng_norm: float, lat_norm: float) -> Tuple[float, float]:
        return (lng_norm * self.lng_std + self.lng_mean,
                lat_norm * self.lat_std + self.lat_mean)


# =============================================================================
# Data loader for demo
# =============================================================================
@dataclass
class KoreaData:
    air_tensor: np.ndarray         # (T=8760, N=612, 16) raw
    stat_loc_norm: np.ndarray      # (612, 2) — [lng_norm, lat_norm]
    stations: pd.DataFrame         # 612 rows: location_id, latitude, longitude, location_name, idx
    bounds: CoordBounds
    timestamps: pd.DatetimeIndex   # (8760,) UTC
    # Pre-computed normalization stats (from training notebook logic)
    pm25_mean: float
    pm25_std: float
    cont_mean: np.ndarray          # (5,) for meteo cols [6..10]; PM10 col 1 skipped (all-NaN)
    cont_std: np.ndarray
    s5p_bin_edges: dict            # raw_idx → bin edges (np.ndarray or None)
    n_bins: int                    # 20


def load_korea_data(
    data_dir: str | Path = 'data/korea/stfnn',
    stations_csv: str | Path = 'demo/data/korea_stations_demo.csv',
) -> KoreaData:
    data_dir = Path(data_dir)
    air = np.load(data_dir / 'air.npy')  # (T, N, 16)
    stat_loc_df = pd.read_csv(data_dir / 'stat_loc.csv')
    stat_loc = stat_loc_df[['lng_norm', 'lat_norm']].values.astype(np.float32)
    with open(data_dir / 'meta.json', 'r', encoding='utf-8') as f:
        meta = json.load(f)
    ts_start = pd.Timestamp(meta['time_start_utc'])
    timestamps = pd.date_range(start=ts_start, periods=air.shape[0], freq='h')

    stations = pd.read_csv(stations_csv)
    assert len(stations) == air.shape[1], \
        f'Station count mismatch: stations={len(stations)} vs tensor N={air.shape[1]}'

    # Compute lat/lon bounds from these 612 stations
    lng = stations['longitude'].values.astype(np.float64)
    lat = stations['latitude'].values.astype(np.float64)
    bounds = CoordBounds(
        lng_mean=float(lng.mean()), lng_std=float(lng.std()),
        lat_mean=float(lat.mean()), lat_std=float(lat.std()),
    )

    # Compute training-time normalization stats (replicate get_air_loader_normalizer)
    # Train split: monthly round-robin (train, train, val, train, train, test) cycle
    # For demo we use simple month-based: train months = {1,2,4,5,7,8,10,11}
    months = pd.DatetimeIndex(timestamps).month
    train_months = {1, 2, 4, 5, 7, 8, 10, 11}
    train_t_idx = np.array([i for i, m in enumerate(months) if m in train_months])

    # Drop heavily-missing timesteps (same as training: drop_limit=0.5 on PM2.5)
    pm25 = air[:, :, 0]
    nan_ratio = np.isnan(pm25).sum(axis=1) / pm25.shape[1]
    keep = nan_ratio <= 0.5
    train_t_idx = np.intersect1d(train_t_idx, np.where(keep)[0])

    # PM2.5 normalization (z-score on train)
    train_pm = pm25[train_t_idx]
    pm25_mean = float(np.nanmean(train_pm))
    pm25_std = float(np.nanstd(train_pm, ddof=1))

    # Continuous features (cols 1..10 with skips). Layout in training:
    #   cont_raw_indices = [1, 6, 7, 8, 9, 10]  → PM10 + 5 meteo
    # We compute z-score on train slice
    cont_raw_indices = [1, 6, 7, 8, 9, 10]
    cont_means = []
    cont_stds = []
    for ri in cont_raw_indices:
        slc = air[train_t_idx, :, ri]
        m = np.nanmean(slc)
        s = np.nanstd(slc, ddof=1)
        if not np.isfinite(s) or s == 0:
            s = 1.0
        if not np.isfinite(m):
            m = 0.0
        cont_means.append(float(m))
        cont_stds.append(float(s))
    cont_mean = np.array(cont_means)
    cont_std = np.array(cont_stds)

    # S5P quantize (cols 2..5) — bin edges from train
    s5p_raw_indices = [2, 3, 4, 5]
    n_bins = 20
    s5p_bin_edges = {}
    for ri in s5p_raw_indices:
        vals = air[train_t_idx, :, ri]
        vals = vals[~np.isnan(vals)]
        if len(vals) < 100:
            s5p_bin_edges[ri] = None
        else:
            quantile_pts = np.linspace(100 / n_bins, 100 * (n_bins - 1) / n_bins, n_bins - 1)
            s5p_bin_edges[ri] = np.percentile(vals, quantile_pts)

    return KoreaData(
        air_tensor=air,
        stat_loc_norm=stat_loc,
        stations=stations,
        bounds=bounds,
        timestamps=timestamps,
        pm25_mean=pm25_mean,
        pm25_std=pm25_std,
        cont_mean=cont_mean,
        cont_std=cont_std,
        s5p_bin_edges=s5p_bin_edges,
        n_bins=n_bins,
    )


# =============================================================================
# Build inference sample for a single query
# =============================================================================
def find_nearest_station(query_lat: float, query_lng: float,
                        kd: KoreaData) -> int:
    """Snap arbitrary lat/lng click to nearest station idx (0..611)."""
    qlng_n, qlat_n = kd.bounds.to_norm(query_lat, query_lng)
    diff = kd.stat_loc_norm - np.array([qlng_n, qlat_n], dtype=np.float32)
    sqd = np.sum(diff * diff, axis=1)
    return int(np.argmin(sqd))


def find_k_neighbors(
    query_idx: int,
    timestamp_idx: int,
    kd: KoreaData,
    k_top: int = 6,
    window: int = 6,
    skip_step: int = 4,
) -> dict:
    """Find k_top nearest stations with valid PM2.5 across the lookback window.

    Replicates AQIDataset.__getitem__ logic but constrained to a single query.
    Returns dict with arrays needed for inference.
    """
    air = kd.air_tensor  # (T, N, 16)
    T, N, _ = air.shape

    # Build window+1 lookback indices (current + history)
    # reverse=True (eval mode): t, t-skip, t-2*skip, ...
    offsets = -np.arange(window + 1) * skip_step  # 0, -4, -8, ...
    ti = timestamp_idx + offsets
    if (ti < 0).any() or (ti >= T).any():
        raise ValueError(f'Timestamp {timestamp_idx} too close to boundary for window={window}, skip={skip_step}')

    # Get sample_data: (window+1, N, 16)
    # In training, time index is reversed at the end (flip) so order is [oldest, ..., current].
    # But generate_time_data flips back so current is last? Let me re-check...
    # From notebook cell 8 generate_time_data:
    #   flag = -1 if reverse else 1
    #   d = stack([data_norm[index + flag * i * skip_step, :, :] for i in range(window+1)])
    #   if not reverse: d = np.flip(d, axis=1)
    # For val/test (reverse=True), flag=-1, so order = [t, t-skip, t-2*skip, ..., t-window*skip]
    # No flip. So sample_data[0] = current hour, sample_data[w] = oldest.
    # AQIDataset uses sample_data[0] for current. ✓ matches.

    # Build z-normalized sample for our 612 stations across window+1 hours
    sample_norm = _build_normalized_sample(ti, kd)  # (window+1, N, 16)

    # Distance matrix (replicate AQIDataset logic).
    # IMPORTANT: nan_mask must come from RAW PM2.5 (col 0), because sample_norm[:, :, -1]
    # has been nan_to_num'd to 0 already → np.isnan would return all False.
    nan_mask = np.isnan(kd.air_tensor[ti, :, 0])  # PM2.5 NaN mask (window+1, N)
    dist_mtx_base = np.sum(
        (kd.stat_loc_norm[:, None, :] - kd.stat_loc_norm[None, :, :]) ** 2,
        axis=-1
    )  # (N, N) squared dist
    np.fill_diagonal(dist_mtx_base, np.inf)

    # Replicate per-hour mask (neighbor can't be NaN at that hour)
    dist_mtx = np.tile(dist_mtx_base[None, :, :], (window + 1, 1, 1))  # (W+1, N, N)
    nan_mask_expanded = nan_mask[:, None, :].repeat(N, axis=1)  # (W+1, N, N)
    dist_mtx[nan_mask_expanded] = np.inf

    # Mask out query itself (it's the "masked target")
    dist_mtx[:, :, query_idx] = np.inf

    # For our single query: get distances from query_idx to all others
    query_dists = dist_mtx[:, query_idx, :]  # (window+1, N)

    # Sanity: at each hour, must have at least k_top valid neighbors (non-inf dist)
    n_valid_per_hour = (np.isfinite(query_dists)).sum(axis=1)  # (window+1,)
    insufficient = n_valid_per_hour < k_top
    if insufficient.any():
        bad_hours = np.where(insufficient)[0].tolist()
        counts = n_valid_per_hour[insufficient].tolist()
        raise ValueError(
            f'Timestamp {timestamp_idx} không đủ neighbor hợp lệ. '
            f'Cần ≥ {k_top} trạm có PM2.5 tại các giờ lookback, '
            f'nhưng có giờ chỉ {counts} (offset hours {bad_hours} = {ti[insufficient].tolist()}). '
            f'Hãy chọn timestamp khác.'
        )

    # Top-k nearest for current hour (hour 0)
    # Use same neighbors across all window+1 hours (matches AQIDataset.argsort)
    ngb_index = np.argsort(query_dists, axis=1)[:, :k_top]  # (window+1, k_top)

    # Gather neighbor features
    ngb_feat = sample_norm[np.arange(window + 1)[:, None], ngb_index, :]  # (W+1, k_top, 16)
    ngb_xy = kd.stat_loc_norm[ngb_index]  # (W+1, k_top, 2)
    # Time index for neighbors: same as ti
    ngb_time = np.tile(ti.reshape(window + 1, 1, 1), (1, k_top, 1))  # (W+1, k_top, 1)

    # Concatenate: [xy(2), time(1), feat(16)] = 19 per neighbor
    ngb_data = np.concatenate([ngb_xy, ngb_time, ngb_feat], axis=-1)  # (W+1, k_top, 19)

    # Flatten (window+1, k_top) → (window+1 * k_top,)
    ngb_data_flat = ngb_data.reshape((window + 1) * k_top, 19)

    # Query info: [xy_norm(2), time(1)]
    query_xy = kd.stat_loc_norm[query_idx]  # (2,)
    query_info = np.concatenate([query_xy, [ti[0]]])  # (3,)

    # Distance from query to its k_top neighbors per hour
    query_dist_top = np.take_along_axis(query_dists, ngb_index, axis=1)  # (W+1, k_top)

    return {
        'query_info': query_info,
        'ngb_data': ngb_data_flat,
        'dist': query_dist_top,
        'ngb_index_current': ngb_index[0],  # (k_top,) — neighbor station indices at current hour
        'ngb_index_all': ngb_index,
        'true_pm25': float(kd.air_tensor[timestamp_idx, query_idx, 0]),
    }


def _build_normalized_sample(ti: np.ndarray, kd: KoreaData) -> np.ndarray:
    """Build normalized sample of shape (window+1, N, 16) following training transforms.

    Layout matches AQIDataset input:
      cols 0..5 (cont): z-scored PM10 + 5 meteo
      cols 6..9 (s5p): quantized bucket IDs (0..n_bins, n_bins=missing)
      cols 10..14 (discrete): raw +1
      col 15: z-scored PM2.5 label (NaN → 0)
    """
    air = kd.air_tensor  # (T, N, 16) raw
    raw_slice = air[ti, :, :]  # (window+1, N, 16) raw

    # Continuous: cols 1, 6, 7, 8, 9, 10
    cont_raw_indices = [1, 6, 7, 8, 9, 10]
    feat_cont = np.empty((len(ti), air.shape[1], 6), dtype=np.float32)
    for k, ri in enumerate(cont_raw_indices):
        x = (raw_slice[:, :, ri] - kd.cont_mean[k]) / kd.cont_std[k]
        feat_cont[:, :, k] = np.nan_to_num(x, nan=0)

    # S5P quantize: cols 2, 3, 4, 5
    feat_s5p = np.empty((len(ti), air.shape[1], 4), dtype=np.float32)
    for k, ri in enumerate([2, 3, 4, 5]):
        edges = kd.s5p_bin_edges.get(ri)
        if edges is None:
            feat_s5p[:, :, k] = kd.n_bins  # all-missing bucket
        else:
            vals = raw_slice[:, :, ri]
            bins = np.full(vals.shape, kd.n_bins, dtype=np.int64)
            valid = ~np.isnan(vals)
            bins[valid] = np.digitize(vals[valid], edges)
            feat_s5p[:, :, k] = bins.astype(np.float32)

    # Discrete: cols 11..15, shifted +1 (NaN → 0)
    feat_disc = np.empty((len(ti), air.shape[1], 5), dtype=np.float32)
    for k, ri in enumerate([11, 12, 13, 14, 15]):
        feat_disc[:, :, k] = np.nan_to_num(raw_slice[:, :, ri] + 1, nan=0)

    # Label (PM2.5): z-scored, NaN → 0
    label = raw_slice[:, :, 0]
    label_norm = (label - kd.pm25_mean) / kd.pm25_std
    label_norm = np.nan_to_num(label_norm, nan=0)

    # Stack: [cont(6), s5p(4), disc(5), label(1)] = 16
    out = np.concatenate([
        feat_cont, feat_s5p, feat_disc, label_norm[:, :, None]
    ], axis=-1).astype(np.float32)
    return out
