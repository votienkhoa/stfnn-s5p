from pathlib import Path
import pandas as pd


INPUT_DIR = Path("data/pm25_measurements_hourly")
OUTPUT_CSV = Path("data/pm25_measurements_all_hourly.csv")


def main():
    INPUT_DIR.mkdir(parents=True, exist_ok=True)

    sensor_files = sorted([p for p in INPUT_DIR.glob("sensor_*.csv") if p.is_file()])
    if not sensor_files:
        print("No sensor_*.csv files found in", INPUT_DIR)
        return 1

    first = True
    total = 0
    per_sensor = []

    for p in sensor_files:
        try:
            df = pd.read_csv(p)
        except Exception as e:
            print(f"Skipping {p.name}: read error: {e}")
            continue

        # Normalize datetime columns if present
        if "period_from_utc" in df.columns:
            df["period_from_utc"] = pd.to_datetime(df["period_from_utc"], utc=True, errors="coerce")
        if "period_to_utc" in df.columns:
            df["period_to_utc"] = pd.to_datetime(df["period_to_utc"], utc=True, errors="coerce")

        # Provide a canonical timestamp column
        if "period_from_utc" in df.columns:
            df["datetime_utc"] = df["period_from_utc"]
        elif "period_from" in df.columns:
            df["datetime_utc"] = pd.to_datetime(df["period_from"], utc=True, errors="coerce")

        # Append to output CSV in streaming fashion
        if first:
            df.to_csv(OUTPUT_CSV, index=False)
            first = False
        else:
            df.to_csv(OUTPUT_CSV, index=False, header=False, mode="a")

        total += len(df)
        per_sensor.append((p.name, len(df)))
        print(f"Appended {p.name}: {len(df)} rows")

    print(f"Wrote {total} total rows to {OUTPUT_CSV}")
    print("Sensor summary (first 20):")
    for name, cnt in per_sensor[:20]:
        print(f" - {name}: {cnt}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
