from __future__ import annotations

from datetime import date

import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import DATA_INTERIM, DATA_RAW, print_dataset_report, read_csv, write_csv


INPUT_DATASET = DATA_INTERIM / "local_crop_yield_with_soil_climate_v1.csv"
INPUT_CITIES = DATA_RAW / "climate" / "city_coordinates_19.csv"
OUTPUT_DATASET = DATA_INTERIM / "local_crop_yield_with_soil_climate_filled_v2.csv"
OUTPUT_CLIMATE = DATA_INTERIM / "openmeteo_city_year_climate_v2.csv"
OUTPUT_REPORT = DATA_INTERIM / "openmeteo_fill_report_v2.csv"

OPEN_METEO_ENDPOINT = "https://archive-api.open-meteo.com/v1/archive"
CLIMATE_COLUMNS = ["temperature_avg", "rainfall_total", "humidity_avg"]


def fetch_city_year_weather(city: str, lat: float, lon: float, year: int) -> dict[str, object]:
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": date(year, 1, 1).isoformat(),
        "end_date": date(year, 12, 31).isoformat(),
        "daily": "temperature_2m_mean,relative_humidity_2m_mean,precipitation_sum",
        "timezone": "auto",
    }
    response = requests.get(OPEN_METEO_ENDPOINT, params=params, timeout=90)
    response.raise_for_status()
    daily = response.json().get("daily", {})

    temp = pd.to_numeric(pd.Series(daily.get("temperature_2m_mean", [])), errors="coerce")
    humidity = pd.to_numeric(pd.Series(daily.get("relative_humidity_2m_mean", [])), errors="coerce")
    rainfall = pd.to_numeric(pd.Series(daily.get("precipitation_sum", [])), errors="coerce")

    return {
        "city": city,
        "year": year,
        "temperature_avg": temp.mean(),
        "humidity_avg": humidity.mean(),
        "rainfall_total": rainfall.sum(),
        "climate_source": "Open-Meteo Historical Weather API",
    }


def load_or_fetch_climate(base: pd.DataFrame, cities: pd.DataFrame) -> pd.DataFrame:
    needed = base[["city", "year"]].drop_duplicates().copy()
    if OUTPUT_CLIMATE.exists():
        cached = read_csv(OUTPUT_CLIMATE)
        cached_keys = set(zip(cached["city"], cached["year"]))
        needed_keys = set(zip(needed["city"], needed["year"]))
        if needed_keys.issubset(cached_keys):
            print("[INFO] Open-Meteo cache dosyasi kullaniliyor.")
            return cached

    city_map = cities.set_index("city")[["lat", "lon"]].to_dict("index")
    rows = []
    errors = []
    for _, row in needed.sort_values(["city", "year"]).iterrows():
        city = row["city"]
        year = int(row["year"])
        if city not in city_map:
            errors.append({"city": city, "year": year, "error": "coordinate_missing"})
            continue
        try:
            print(f"[INFO] Open-Meteo: {city} {year}")
            rows.append(fetch_city_year_weather(city, float(city_map[city]["lat"]), float(city_map[city]["lon"]), year))
        except Exception as exc:
            errors.append({"city": city, "year": year, "error": str(exc)})

    if errors:
        error_path = DATA_INTERIM / "openmeteo_errors_v2.csv"
        write_csv(pd.DataFrame(errors), error_path)
        raise SystemExit(f"Open-Meteo bazi satirlar icin basarisiz oldu. Detay: {error_path.relative_to(DATA_INTERIM.parent.parent)}")

    climate = pd.DataFrame(rows)
    write_csv(climate, OUTPUT_CLIMATE)
    return climate


def main() -> None:
    base = read_csv(INPUT_DATASET)
    cities = read_csv(INPUT_CITIES)

    base["city"] = base["city"].astype(str).str.strip()
    cities["city"] = cities["city"].astype(str).str.strip()
    base["year"] = pd.to_numeric(base["year"], errors="coerce").astype("Int64")

    climate = load_or_fetch_climate(base, cities)
    climate["city"] = climate["city"].astype(str).str.strip()
    climate["year"] = pd.to_numeric(climate["year"], errors="coerce").astype("Int64")

    merged = base.merge(climate[["city", "year"] + CLIMATE_COLUMNS], on=["city", "year"], how="left", suffixes=("", "_openmeteo"))
    fill_counts = {}
    for col in CLIMATE_COLUMNS:
        open_col = f"{col}_openmeteo"
        before = merged[col].isna().sum() if col in merged.columns else len(merged)
        if col not in merged.columns:
            merged[col] = pd.NA
        merged[col] = merged[col].combine_first(merged[open_col])
        after = merged[col].isna().sum()
        fill_counts[col] = int(before - after)
        merged = merged.drop(columns=[open_col])

    report = pd.DataFrame(
        [
            {"metric": "temperature_avg_filled", "value": fill_counts["temperature_avg"]},
            {"metric": "humidity_avg_filled", "value": fill_counts["humidity_avg"]},
            {"metric": "rainfall_total_filled", "value": fill_counts["rainfall_total"]},
            {"metric": "temperature_avg_missing_after", "value": int(merged["temperature_avg"].isna().sum())},
            {"metric": "humidity_avg_missing_after", "value": int(merged["humidity_avg"].isna().sum())},
            {"metric": "rainfall_total_missing_after", "value": int(merged["rainfall_total"].isna().sum())},
        ]
    )

    write_csv(merged, OUTPUT_DATASET)
    write_csv(report, OUTPUT_REPORT)
    print_dataset_report(
        "Open-Meteo eksik iklim doldurma",
        merged,
        input_paths=[INPUT_DATASET, INPUT_CITIES],
        output_paths=[OUTPUT_DATASET, OUTPUT_CLIMATE, OUTPUT_REPORT],
    )


if __name__ == "__main__":
    main()




