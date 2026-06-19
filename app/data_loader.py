from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Dict, Iterable, List

import pandas as pd


def load_shops_from_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"record_id": "string"})


def load_aggregate_from_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def load_shops_from_db(path: Path) -> pd.DataFrame:
    conn = sqlite3.connect(path)
    try:
        return pd.read_sql_query("SELECT * FROM shops", conn)
    finally:
        conn.close()


def load_metadata(path: Path) -> Dict[str, str]:
    conn = sqlite3.connect(path)
    try:
        rows = conn.execute("SELECT key, value FROM metadata").fetchall()
    finally:
        conn.close()
    return {key: value for key, value in rows}


def filter_shops(
    frame: pd.DataFrame,
    region: str = "",
    district: str = "",
    industry_keyword: str = "",
) -> pd.DataFrame:
    filtered = frame.copy()
    if region:
        filtered = filtered[filtered["region"] == region]
    if district:
        filtered = filtered[filtered["district"] == district]
    if industry_keyword:
        mask = filtered["industry_name"].fillna("").str.contains(industry_keyword, case=False, na=False)
        if "keywords" in filtered.columns:
            mask = mask | filtered["keywords"].fillna("").str.contains(industry_keyword, case=False, na=False)
        filtered = filtered[mask]
    return filtered


def dataset_summary(frame: pd.DataFrame) -> Dict[str, int]:
    return {
        "total_records": int(len(frame)),
        "region_count": int(frame["region"].nunique(dropna=True)),
        "district_count": int(frame["district"].nunique(dropna=True)),
        "industry_count": int(frame["industry_name"].nunique(dropna=True)),
    }


def competitor_count_by_district(frame: pd.DataFrame) -> pd.DataFrame:
    if "competitor_count" in frame.columns:
        grouped = (
            frame.groupby(["region", "district"], dropna=False)["competitor_count"]
            .sum()
            .reset_index()
            .sort_values(["competitor_count", "region", "district"], ascending=[False, True, True])
        )
        grouped["district_label"] = grouped["region"].fillna("未知") + " " + grouped["district"].fillna("未知")
        return grouped

    grouped = (
        frame.groupby(["region", "district"], dropna=False)
        .size()
        .reset_index(name="competitor_count")
        .sort_values(["competitor_count", "region", "district"], ascending=[False, True, True])
    )
    grouped["district_label"] = grouped["region"].fillna("未知") + " " + grouped["district"].fillna("未知")
    return grouped


def top_industries(frame: pd.DataFrame, limit: int = 15) -> pd.DataFrame:
    if "competitor_count" in frame.columns:
        return (
            frame.groupby("industry_name", dropna=False)["competitor_count"]
            .sum()
            .reset_index(name="count")
            .sort_values(["count", "industry_name"], ascending=[False, True])
            .head(limit)
        )

    return (
        frame.groupby("industry_name", dropna=False)
        .size()
        .reset_index(name="count")
        .sort_values(["count", "industry_name"], ascending=[False, True])
        .head(limit)
    )


def business_count_by_region(frame: pd.DataFrame) -> pd.DataFrame:
    if "competitor_count" in frame.columns:
        return (
            frame.groupby("region", dropna=False)["competitor_count"]
            .sum()
            .reset_index(name="count")
            .sort_values(["count", "region"], ascending=[False, True])
        )

    return (
        frame.groupby("region", dropna=False)
        .size()
        .reset_index(name="count")
        .sort_values(["count", "region"], ascending=[False, True])
    )


def capital_distribution(frame: pd.DataFrame, bins: int = 10) -> pd.DataFrame:
    capital = pd.to_numeric(frame["capital"], errors="coerce").dropna()
    if capital.empty:
        return pd.DataFrame(columns=["capital_range", "business_count"])

    distribution = pd.cut(capital, bins=bins, duplicates="drop").value_counts().sort_index()
    return pd.DataFrame(
        {
            "capital_range": distribution.index.map(str),
            "business_count": distribution.to_numpy(),
        }
    )
