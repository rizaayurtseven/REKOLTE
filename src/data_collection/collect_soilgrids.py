from __future__ import annotations

import json
import time
from typing import Any

import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.append(str(Path(__file__).resolve().parents[1]))

from _pipeline_utils import ARCHIVE, DATA_INTERIM, DATA_RAW, print_dataset_report, read_csv, write_csv


INPUT_CITIES = DATA_RAW / "climate" / "city_coordinates_19.csv"
INPUT_PK_READY = DATA_INTERIM / "p_k_ready_values_v2.csv"
OUTPUT_SOILGRIDS = DATA_INTERIM / "soilgrids_19_city_soil_data_v2.csv"
OUTPUT_FINAL_SOIL = DATA_INTERIM / "final_soil_dataset_19_cities_v1.csv"
RAW_JSON_DIR = ARCHIVE / "soilgrids_raw_json"

SOILGRIDS_ENDPOINT = "https://rest.isric.org/soilgrids/v2.0/properties/query"
PROPERTIES = ["phh2o", "nitrogen", "soc", "cec", "clay", "sand", "silt"]
DEPTHS = ["0-5cm", "5-15cm", "15-30cm"]
DEPTH_WEIGHTS = {"0-5cm": 5, "5-15cm": 10, "15-30cm": 15}
FALLBACK_OFFSETS = [0.0, 0.05, -0.05, 0.10, -0.10, 0.15, -0.15, 0.20, -0.20]


def query_soilgrids(lat: float, lon: float) -> dict[str, Any]:
    params: list[tuple[str, str]] = [("lat", str(lat)), ("lon", str(lon)), ("value", "mean")]
    params += [("property", prop) for prop in PROPERTIES]
    params += [("depth", depth) for depth in DEPTHS]
    response = requests.get(SOILGRIDS_ENDPOINT, params=params, timeout=60)
    response.raise_for_status()
    return response.json()


def weighted_mean(values: dict[str, float | None]) -> float | None:
    total = 0.0
    weight_sum = 0.0
    for depth, value in values.items():
        if value is None:
            continue
        total += value * DEPTH_WEIGHTS[depth]
        weight_sum += DEPTH_WEIGHTS[depth]
    return total / weight_sum if weight_sum else None


def extract_values(payload: dict[str, Any]) -> dict[str, dict[str, float | None]]:
    out = {prop: {depth: None for depth in DEPTHS} for prop in PROPERTIES}
    for layer in payload.get("properties", {}).get("layers", []):
        prop = layer.get("name")
        if prop not in out:
            continue
        for depth_obj in layer.get("depths", []):
            label = str(depth_obj.get("label", "")).replace(" ", "").lower()
            mean_value = (depth_obj.get("values") or {}).get("mean")
            for depth in DEPTHS:
                if label == depth.lower():
                    out[prop][depth] = float(mean_value) if mean_value is not None else None
    return out


def candidate_coordinates(lat: float, lon: float):
    candidates = []
    for lat_offset in FALLBACK_OFFSETS:
        for lon_offset in FALLBACK_OFFSETS:
            candidates.append((lat + lat_offset, lon + lon_offset, lat_offset, lon_offset))
    return sorted(candidates, key=lambda item: (max(abs(item[2]), abs(item[3])), abs(item[2]) + abs(item[3])))


def valid_required_values(values: dict[str, dict[str, float | None]]) -> bool:
    return weighted_mean(values["phh2o"]) is not None and weighted_mean(values["nitrogen"]) is not None


def find_valid_point(city: str, lat: float, lon: float):
    last_payload: dict[str, Any] = {}
    last_values = {prop: {depth: None for depth in DEPTHS} for prop in PROPERTIES}
    for used_lat, used_lon, lat_offset, lon_offset in candidate_coordinates(lat, lon):
        try:
            payload = query_soilgrids(used_lat, used_lon)
            values = extract_values(payload)
            if valid_required_values(values):
                fallback_used = lat_offset != 0 or lon_offset != 0
                note = "original_coordinate_valid" if not fallback_used else f"fallback lat_offset={lat_offset:+.2f}, lon_offset={lon_offset:+.2f}"
                return payload, values, used_lat, used_lon, fallback_used, note
            last_payload, last_values = payload, values
            time.sleep(0.2)
        except Exception as exc:
            print(f"[UYARI] {city} SoilGrids sorgusu basarisiz: {exc}")
            time.sleep(0.2)
    return last_payload, last_values, lat, lon, True, "no_valid_point_found_in_fallback_radius"


def row_from_values(city_row: pd.Series, values, used_lat: float, used_lon: float, fallback_used: bool, fallback_note: str) -> dict[str, object]:
    raw = {prop: weighted_mean(values[prop]) for prop in PROPERTIES}
    return {
        "city": city_row["city"],
        "requested_lat": city_row["lat"],
        "requested_lon": city_row["lon"],
        "used_lat": used_lat,
        "used_lon": used_lon,
        "coordinate_fallback_used": fallback_used,
        "coordinate_fallback_note": fallback_note,
        "N": raw["nitrogen"],
        "N_unit": "cg/kg",
        "N_g_kg": raw["nitrogen"] / 100 if raw["nitrogen"] is not None else None,
        "P": pd.NA,
        "P_unit": pd.NA,
        "K": pd.NA,
        "K_unit": pd.NA,
        "pH": raw["phh2o"] / 10 if raw["phh2o"] is not None else None,
        "pH_unit": "pH",
        "organic_carbon": raw["soc"],
        "organic_carbon_unit": "dg/kg",
        "organic_carbon_g_kg": raw["soc"] / 10 if raw["soc"] is not None else None,
        "cec": raw["cec"],
        "cec_unit": "mmol(c)/kg",
        "cec_cmolc_kg": raw["cec"] / 10 if raw["cec"] is not None else None,
        "clay": raw["clay"],
        "clay_unit": "g/kg",
        "clay_percent": raw["clay"] / 10 if raw["clay"] is not None else None,
        "sand": raw["sand"],
        "sand_unit": "g/kg",
        "sand_percent": raw["sand"] / 10 if raw["sand"] is not None else None,
        "silt": raw["silt"],
        "silt_unit": "g/kg",
        "silt_percent": raw["silt"] / 10 if raw["silt"] is not None else None,
        "soil_source": "ISRIC SoilGrids 250m v2.0",
        "soil_data_level": "city_coordinate_or_nearby_fallback_prediction",
        "soil_depth_cm": "0-30 weighted from 0-5, 5-15, 15-30",
        "soil_reference_note": "SoilGrids coordinate-based prediction. SoilGrids does not provide P or K.",
    }


def apply_ready_pk_values(soil_df: pd.DataFrame) -> pd.DataFrame:
    final = soil_df.copy()
    final["P_K_status"] = "missing_local_P_K_source"
    final["P_K_source_name"] = pd.NA
    final["P_K_source_url"] = pd.NA
    final["P_K_reference_note"] = "SoilGrids P/K saglamaz; yerel kaynak bekleniyor."
    final["P_K_value_type"] = "missing"

    if not INPUT_PK_READY.exists():
        print(f"[UYARI] {INPUT_PK_READY.relative_to(DATA_INTERIM.parent.parent)} bulunamadi; P/K hazir degerleri uygulanmadi.")
        return final

    ready = read_csv(INPUT_PK_READY)
    ready = ready.rename(
        columns={
            "value_type": "P_K_value_type",
            "source_name": "P_K_source_name",
            "source_url": "P_K_source_url",
            "note": "P_K_reference_note",
            "status": "P_K_status",
        }
    )
    ready["city"] = ready["city"].astype(str).str.strip()
    final["city"] = final["city"].astype(str).str.strip()

    update_cols = ["P", "P_unit", "K", "K_unit", "P_K_status", "P_K_source_name", "P_K_source_url", "P_K_reference_note", "P_K_value_type"]
    for _, row in ready.iterrows():
        mask = final["city"] == row["city"]
        for col in update_cols:
            if col in row and pd.notna(row[col]) and str(row[col]).strip():
                final.loc[mask, col] = row[col]
    return final


def main() -> None:
    cities = read_csv(INPUT_CITIES)
    RAW_JSON_DIR.mkdir(parents=True, exist_ok=True)

    rows = []
    for _, city_row in cities.iterrows():
        city = city_row["city"]
        lat = float(city_row["lat"])
        lon = float(city_row["lon"])
        print(f"[INFO] {city} sorgulaniyor...")
        payload, values, used_lat, used_lon, fallback_used, note = find_valid_point(city, lat, lon)
        (RAW_JSON_DIR / f"{city}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        rows.append(row_from_values(city_row, values, used_lat, used_lon, fallback_used, note))

    soil_df = pd.DataFrame(rows)
    final_soil = apply_ready_pk_values(soil_df)
    write_csv(soil_df, OUTPUT_SOILGRIDS)
    write_csv(final_soil, OUTPUT_FINAL_SOIL)

    print_dataset_report(
        "SoilGrids 19 sehir toprak verisi",
        final_soil,
        input_paths=[INPUT_CITIES, INPUT_PK_READY],
        output_paths=[OUTPUT_SOILGRIDS, OUTPUT_FINAL_SOIL],
    )


if __name__ == "__main__":
    main()




