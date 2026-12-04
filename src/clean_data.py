"""Clean the raw Netflix Movies & TV Shows dataset.

Usage (from the project root):
    python src/clean_data.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save charts to files, no window needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw" / "netflix_titles.csv"
CLEAN_PATH = ROOT / "data" / "cleaned" / "netflix_titles_cleaned.csv"
REPORTS_DIR = ROOT / "reports"

RATING_TO_AUDIENCE = {
    "G": "Kids", "TV-Y": "Kids", "TV-Y7": "Kids", "TV-Y7-FV": "Kids", "TV-G": "Kids",
    "PG": "Older Kids", "TV-PG": "Older Kids",
    "PG-13": "Teens", "TV-14": "Teens",
    "R": "Adults", "TV-MA": "Adults", "NC-17": "Adults",
}


def load_data(path: Path) -> pd.DataFrame:
    """Read the raw CSV."""
    return pd.read_csv(path)


def inspect(df: pd.DataFrame) -> None:
    """Print a quick data-quality overview."""
    print(f"Shape: {df.shape}")
    missing = df.isna().sum().to_frame("missing")
    missing["pct"] = (missing["missing"] / len(df) * 100).round(1)
    print("\nMissing values:")
    print(missing.sort_values("missing", ascending=False))
    print(f"\nFully duplicated rows: {df.duplicated().sum()}")
    print(f"Duplicated show_id: {df['show_id'].duplicated().sum()}")


def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates()
    print(f"Dropped {before - len(df)} duplicate rows")
    return df


def strip_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Hidden spaces break filtering and grouping."""
    for col in df.columns:
        if not pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].str.strip()
    return df


def fix_misplaced_duration(df: pd.DataFrame) -> pd.DataFrame:
    """Some rows have a value like '74 min' in the rating column. Move it to duration."""
    misplaced = df["rating"].str.contains("min", na=False)
    print(f"Fixed {misplaced.sum()} rows with duration in the rating column")
    df.loc[misplaced, "duration"] = df.loc[misplaced, "rating"]
    df.loc[misplaced, "rating"] = np.nan  # real rating is unknown
    return df


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    df["date_added"] = pd.to_datetime(df["date_added"], format="mixed", errors="coerce")
    df["year_added"] = df["date_added"].dt.year.astype("Int64")
    df["month_added"] = df["date_added"].dt.month_name()
    return df


def split_duration(df: pd.DataFrame) -> pd.DataFrame:
    """'90 min' -> 90 / 'min' ; '2 Seasons' -> 2 / 'season'."""
    parts = df["duration"].str.extract(r"(\d+)\s*([A-Za-z]+)")
    df["duration_value"] = pd.to_numeric(parts[0]).astype("Int64")
    df["duration_unit"] = parts[1].str.lower().str.replace(r"s$", "", regex=True)
    return df


def fill_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Fill text gaps with 'Unknown'. date_added is left empty on purpose (no invented dates)."""
    for col in ["director", "cast", "country", "rating"]:
        df[col] = df[col].fillna("Unknown")
    return df


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Simplify multi-value columns and group ratings."""
    df["primary_country"] = df["country"].str.split(",").str[0].str.strip()
    df["primary_genre"] = df["listed_in"].str.split(",").str[0].str.strip()
    df["n_genres"] = df["listed_in"].str.split(",").str.len()
    df["audience"] = df["rating"].map(RATING_TO_AUDIENCE).fillna("Unknown")
    return df


def validate(df: pd.DataFrame) -> None:
    """Fail loudly if the cleaned data breaks an expectation."""
    assert df["show_id"].is_unique, "show_id should be unique"
    assert df["type"].isin(["Movie", "TV Show"]).all(), "unexpected type value"
    assert not df["rating"].str.contains("min").any(), "duration still in rating"
    assert df["duration_value"].notna().all(), "some durations are missing"
    assert ((df["type"] == "Movie") == (df["duration_unit"] == "min")).all(), \
        "type and duration unit disagree"
    assert df["release_year"].between(1900, 2026).all(), "release_year out of range"
    print("All validation checks passed")


def save_summary(raw: pd.DataFrame, clean: pd.DataFrame) -> None:
    """Write a before/after report to reports/cleaning_summary.csv."""
    comparison = pd.DataFrame({
        "missing_before": raw.isna().sum(),
        "missing_after": clean[raw.columns].isna().sum(),
    })
    comparison["fixed"] = comparison["missing_before"] - comparison["missing_after"]
    comparison.to_csv(REPORTS_DIR / "cleaning_summary.csv")
    print(f"\nRows: {len(raw)} -> {len(clean)}")
    print(f"Columns: {raw.shape[1]} -> {clean.shape[1]}")
    print(comparison)


def save_charts(df: pd.DataFrame) -> None:
    """Two simple charts to show the cleaned data is usable."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))

    added = df.groupby(["year_added", "type"]).size().unstack(fill_value=0)
    added.plot(ax=axes[0], marker="o")
    axes[0].set_title("Titles added to Netflix per year")
    axes[0].set_xlabel("Year added")
    axes[0].set_ylabel("Number of titles")

    top = df.loc[df["primary_country"] != "Unknown", "primary_country"].value_counts().head(10)
    top.sort_values().plot.barh(ax=axes[1], color="#e50914")
    axes[1].set_title("Top 10 countries by number of titles")
    axes[1].set_xlabel("Number of titles")

    plt.tight_layout()
    fig.savefig(REPORTS_DIR / "overview.png", dpi=150)
    plt.close(fig)


def main() -> None:
    if not RAW_PATH.exists():
        raise SystemExit(f"Raw file not found: {RAW_PATH}\nDownload it from Kaggle and place it there.")

    raw = load_data(RAW_PATH)
    inspect(raw)

    df = raw.copy()  # clean a copy so the raw data stays untouched
    df = drop_duplicates(df)
    df = strip_whitespace(df)
    df = fix_misplaced_duration(df)
    df = parse_dates(df)
    df = split_duration(df)
    df = fill_missing(df)
    df = add_features(df)

    validate(df)
    save_summary(raw, df)
    save_charts(df)

    df.to_csv(CLEAN_PATH, index=False)
    print(f"\nSaved cleaned data to {CLEAN_PATH}")


if __name__ == "__main__":
    main()
