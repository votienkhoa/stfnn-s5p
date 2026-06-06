from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd


def _normalize_zscore(values: np.ndarray) -> np.ndarray:
    mean = np.nanmean(values, axis=0)
    std = np.nanstd(values, axis=0, ddof=1)
    std = np.where(std == 0, 1.0, std)
    return (values - mean) / std


def _ensure_coords(df: pd.DataFrame, sensors_csv: Path | None) -> pd.DataFrame:
    if {"latitude", "longitude"}.issubset(df.columns):
        return df
    if sensors_csv is None:
        raise ValueError(
            "Input merged CSV has no latitude/longitude columns. "
            "Provide --sensors_csv to join coordinates by sensor_id."
        )
    sensors = pd.read_csv(
        sensors_csv,
        usecols=["sensor_id", "latitude", "longitude", "location_id", "location_name"],
    )
    if sensors["sensor_id"].duplicated().any():
        raise ValueError("Duplicate sensor_id found in sensors CSV.")
    return df.merge(sensors, on="sensor_id", how="left", validate="many_to_one")


def _wind_dir_to_bin(series_deg: pd.Series) -> pd.Series:
    deg = pd.to_numeric(series_deg, errors="coerce")
    # 24 directional bins, each 15 degrees: [0, 23]
    bin_idx = np.floor(((deg % 360) / 15.0)).astype("float64")
    bin_idx[(deg.isna())] = np.nan
    return pd.Series(bin_idx, index=series_deg.index)


def _create_feature_matrix(
    df: pd.DataFrame,
    times: pd.DatetimeIndex,
    station_ids: List[int],
) -> np.ndarray:
    t_size, n_size = len(times), len(station_ids)
    feature_count = 16
    arr = np.full((t_size, n_size, feature_count), np.nan, dtype=np.float32)

    index_cols = ["period_from_utc", "sensor_id"]
    cont_mapping: Dict[int, str] = {
        0: "value",                 # pm25 label
        6: "precipitation",         # rain
        7: "temperature_2m",        # temp
        8: "surface_pressure",      # press
        9: "relativehumidity_2m",   # humidity (continuous)
        10: "windspeed_10m",        # wind speed
    }
    for feat_idx, col_name in cont_mapping.items():
        pivot = (
            df[index_cols + [col_name]]
            .pivot(index="period_from_utc", columns="sensor_id", values=col_name)
            .reindex(index=times, columns=station_ids)
        )
        arr[:, :, feat_idx] = pivot.to_numpy(dtype=np.float32)

    # Discrete feature 11: wind direction bin [0..23] (NaN allowed)
    df_wind = df[index_cols + ["wind_dir_bin"]]
    pivot_wind = (
        df_wind.pivot(index="period_from_utc", columns="sensor_id", values="wind_dir_bin")
        .reindex(index=times, columns=station_ids)
    )
    arr[:, :, 11] = pivot_wind.to_numpy(dtype=np.float32)

    # Discrete feature 12: weather code. Unavailable in current crawl -> constant 0.
    arr[:, :, 12] = 0.0

    # Discrete features 13..15 from timestamp (shared by all stations at each hour)
    hour = times.hour.to_numpy(dtype=np.float32)[:, None]
    weekday = times.weekday.to_numpy(dtype=np.float32)[:, None]
    is_holiday = (times.weekday >= 5).astype(np.float32)[:, None]  # weekend proxy
    arr[:, :, 13] = np.repeat(hour, n_size, axis=1)
    arr[:, :, 14] = np.repeat(weekday, n_size, axis=1)
    arr[:, :, 15] = np.repeat(is_holiday, n_size, axis=1)

    return arr


def convert(
    merged_csv: Path,
    output_dir: Path,
    sensors_csv: Path | None,
    start_utc: str | None,
    end_utc: str | None,
    loc_file_name: str,
    air_file_name: str,
) -> None:
    required_cols = {
        "period_from_utc",
        "sensor_id",
        "value",
        "temperature_2m",
        "relativehumidity_2m",
        "surface_pressure",
        "windspeed_10m",
        "winddirection_10m",
        "precipitation",
    }

    df = pd.read_csv(merged_csv)
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns in merged csv: {sorted(missing)}")

    df = _ensure_coords(df, sensors_csv)
    if df.duplicated(subset=["period_from_utc", "sensor_id"]).any():
        # Keep deterministic behavior if duplicates exist.
        df = (
            df.groupby(["period_from_utc", "sensor_id"], as_index=False)
            .mean(numeric_only=True)
        )

    df["period_from_utc"] = pd.to_datetime(df["period_from_utc"], utc=True, errors="coerce")
    df = df.dropna(subset=["period_from_utc", "sensor_id"]).copy()
    df["sensor_id"] = pd.to_numeric(df["sensor_id"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["sensor_id"]).copy()
    df["sensor_id"] = df["sensor_id"].astype("int64")

    def _parse_utc(ts: str) -> pd.Timestamp:
        t = pd.Timestamp(ts)
        if t.tzinfo is None:
            return t.tz_localize("UTC")
        return t.tz_convert("UTC")

    if start_utc is None:
        start_ts = df["period_from_utc"].min()
    else:
        start_ts = _parse_utc(start_utc)
    if end_utc is None:
        end_ts = df["period_from_utc"].max()
    else:
        end_ts = _parse_utc(end_utc)

    times = pd.date_range(start=start_ts, end=end_ts, freq="h", tz="UTC")
    station_ids = sorted(df["sensor_id"].unique().tolist())

    # Build station coordinates in station_ids order
    station_coord = (
        df[["sensor_id", "longitude", "latitude"]]
        .dropna(subset=["longitude", "latitude"])
        .drop_duplicates(subset=["sensor_id"])
        .set_index("sensor_id")
        .reindex(station_ids)
    )
    if station_coord.isna().any().any():
        bad = station_coord[station_coord.isna().any(axis=1)].index.tolist()[:20]
        raise ValueError(f"Missing coordinates for sensor_id(s), e.g. {bad}")

    raw_coord = station_coord[["longitude", "latitude"]].to_numpy(dtype=np.float32)
    coord_norm = _normalize_zscore(raw_coord).astype(np.float32)

    # Build derived discrete features
    df["wind_dir_bin"] = _wind_dir_to_bin(df["winddirection_10m"])

    # Subset to time window before matrix conversion
    df = df[(df["period_from_utc"] >= start_ts) & (df["period_from_utc"] <= end_ts)].copy()

    air_data = _create_feature_matrix(df, times, station_ids)

    output_dir.mkdir(parents=True, exist_ok=True)
    loc_path = output_dir / loc_file_name
    air_path = output_dir / air_file_name
    meta_path = output_dir / "meta_th_dataset.json"

    pd.DataFrame(coord_norm, columns=["longitude_norm", "latitude_norm"]).to_csv(
        loc_path, index=False
    )
    np.save(air_path, air_data)

    meta = {
        "source_merged_csv": str(merged_csv),
        "time_start_utc": str(times.min()),
        "time_end_utc": str(times.max()),
        "num_hours": int(len(times)),
        "num_stations": int(len(station_ids)),
        "air_shape": list(air_data.shape),
        "feature_index": {
            "0_pm25_label": "value",
            "1_pm10": "missing_placeholder_nan",
            "2_no2": "missing_placeholder_nan",
            "3_co": "missing_placeholder_nan",
            "4_o3": "missing_placeholder_nan",
            "5_so2": "missing_placeholder_nan",
            "6_rain": "precipitation",
            "7_temp": "temperature_2m",
            "8_press": "surface_pressure",
            "9_relativehumidity": "relativehumidity_2m",
            "10_windspeed": "windspeed_10m",
            "11_wind_dir_discrete": "winddirection_10m_binned_24",
            "12_weather_discrete": "constant_0",
            "13_hour_discrete": "from_timestamp_utc",
            "14_weekday_discrete": "from_timestamp_utc_monday0",
            "15_is_holiday_discrete": "weekend_proxy_sat_sun",
        },
        "station_id_order_file": "station_ids.csv",
    }
    (output_dir / "station_ids.csv").write_text(
        "sensor_id\n" + "\n".join(map(str, station_ids)),
        encoding="utf-8",
    )
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    print("Saved files:")
    print(f"- {loc_path}")
    print(f"- {air_path}")
    print(f"- {output_dir / 'station_ids.csv'}")
    print(f"- {meta_path}")
    print(f"air_data shape: {air_data.shape}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert merged PM2.5 + meteo CSV into STFNN expected files."
    )
    parser.add_argument(
        "--merged_csv",
        type=Path,
        default=Path("data/merged_meteo_measurements/merged_all_meteo_measurements_with_coords.csv"),
        help="Merged CSV with PM2.5/meteo and coordinates.",
    )
    parser.add_argument(
        "--sensors_csv",
        type=Path,
        default=Path("legacy/data_metadata/pm25_sensors.csv"),
        help="Used only when merged CSV does not contain latitude/longitude.",
    )
    parser.add_argument(
        "--output_dir",
        type=Path,
        default=Path("data/stfnn_th"),
        help="Output directory for STFNN-ready files.",
    )
    parser.add_argument(
        "--start_utc",
        type=str,
        default=None,
        help="Optional start timestamp in UTC, e.g. 2025-04-30T00:00:00Z.",
    )
    parser.add_argument(
        "--end_utc",
        type=str,
        default=None,
        help="Optional end timestamp in UTC, e.g. 2026-04-30T23:00:00Z.",
    )
    parser.add_argument(
        "--loc_file_name",
        type=str,
        default="1085stat_loc_norm.csv",
        help="Output filename for normalized station coordinates.",
    )
    parser.add_argument(
        "--air_file_name",
        type=str,
        default="air_2018.npy",
        help="Output filename for STFNN air tensor.",
    )
    args = parser.parse_args()

    # Fallback to merged file without coords if the default with_coords path is missing.
    if not args.merged_csv.exists():
        fallback = Path("data/merged_meteo_measurements/merged_all_meteo_measurements.csv")
        if fallback.exists():
            args.merged_csv = fallback

    sensors_csv = args.sensors_csv if args.sensors_csv else None
    convert(
        merged_csv=args.merged_csv,
        output_dir=args.output_dir,
        sensors_csv=sensors_csv,
        start_utc=args.start_utc,
        end_utc=args.end_utc,
        loc_file_name=args.loc_file_name,
        air_file_name=args.air_file_name,
    )


if __name__ == "__main__":
    main()
