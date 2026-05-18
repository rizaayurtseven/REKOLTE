from __future__ import annotations

import shutil
from pathlib import Path
from typing import Iterable

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
ARCHIVE = ROOT / "archive"


def require_file(path: Path, message: str | None = None) -> None:
    if not path.exists():
        default_message = f"{path.relative_to(ROOT)} bulunamadi. Lutfen gerekli dosyayi ilgili klasore koyun."
        raise SystemExit(message or default_message)


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def read_csv(path: Path, **kwargs) -> pd.DataFrame:
    require_file(path)
    return pd.read_csv(path, **kwargs)


def write_csv(df: pd.DataFrame, path: Path) -> None:
    ensure_parent(path)
    df.to_csv(path, index=False, encoding="utf-8-sig")


def copy_file(source: Path, target: Path) -> None:
    require_file(source)
    ensure_parent(target)
    shutil.copy2(source, target)


def first_existing_column(df: pd.DataFrame, names: Iterable[str]) -> str | None:
    for name in names:
        if name in df.columns:
            return name
    return None


def missing_summary(df: pd.DataFrame) -> pd.Series:
    return df.isna().sum().sort_values(ascending=False)


def print_dataset_report(
    title: str,
    df: pd.DataFrame,
    input_paths: Iterable[Path] | None = None,
    output_paths: Iterable[Path] | None = None,
) -> None:
    print()
    print(f"=== {title} ===")

    if input_paths:
        print("Okunan dosya(lar):")
        for path in input_paths:
            print(f"- {path.relative_to(ROOT)}")

    if output_paths:
        print("Yazilan dosya(lar):")
        for path in output_paths:
            print(f"- {path.relative_to(ROOT)}")

    print(f"Satir sayisi: {len(df)}")

    city_col = first_existing_column(df, ["city", "il", "province"])
    if city_col:
        print(f"Sehir sayisi: {df[city_col].nunique(dropna=True)}")

    crop_col = first_existing_column(df, ["crop", "crop_detail", "product", "urun"])
    if crop_col:
        print(f"Urun sayisi: {df[crop_col].nunique(dropna=True)}")

    if "year" in df.columns:
        print(f"Yil araligi: {df['year'].min()} - {df['year'].max()}")

    print("Eksik deger ozeti:")
    summary = missing_summary(df)
    if summary.empty:
        print("- Kolon yok")
    else:
        print(summary.to_string())
