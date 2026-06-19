from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class CompetitionResult:
    competitor_count: int
    competition_score: int
    risk_level: str
    explanation: str
    district_rank: int
    district_count_in_region: int


def calculate_competition(
    frame: pd.DataFrame,
    target_region: str,
    target_district: str,
    business_keyword: str,
) -> CompetitionResult:
    if target_region:
        regional = frame[frame["region"] == target_region].copy()
    else:
        regional = frame.copy()

    if business_keyword:
        mask = regional["industry_name"].fillna("").str.contains(business_keyword, case=False, na=False)
        if "keywords" in regional.columns:
            mask = mask | regional["keywords"].fillna("").str.contains(business_keyword, case=False, na=False)
        regional = regional[mask]

    if "competitor_count" in regional.columns:
        district_counts = (
            regional.groupby("district", dropna=False)["competitor_count"]
            .sum()
            .reset_index()
            .sort_values(["competitor_count", "district"], ascending=[False, True])
        )
    else:
        district_counts = (
            regional.groupby("district", dropna=False)
            .size()
            .reset_index(name="competitor_count")
            .sort_values(["competitor_count", "district"], ascending=[False, True])
        )

    target_row = district_counts[district_counts["district"] == target_district]
    competitor_count = int(target_row["competitor_count"].iloc[0]) if not target_row.empty else 0

    if district_counts.empty:
        rank = 1
        district_total = 1
        percentile = 0.0
    else:
        district_total = int(len(district_counts))
        rank = int(district_counts.reset_index(drop=True).index[district_counts["district"] == target_district][0] + 1) if not target_row.empty else district_total
        max_competitors = int(district_counts["competitor_count"].max())
        percentile = competitor_count / max_competitors if max_competitors else 0.0

    rank_percentile = (district_total - rank + 1) / district_total
    score = min(100, round(percentile * 70 + rank_percentile * 30))

    if score >= 70:
        risk = "High"
    elif score >= 40:
        risk = "Medium"
    else:
        risk = "Low"

    explanation = (
        f"District `{target_district or '未指定'}` has {competitor_count} matching businesses for keyword "
        f"`{business_keyword or '全部產業'}` within `{target_region or '全部地區'}`. "
        f"Its density rank is {rank}/{district_total} among districts in the same region."
    )

    return CompetitionResult(
        competitor_count=competitor_count,
        competition_score=score,
        risk_level=risk,
        explanation=explanation,
        district_rank=rank,
        district_count_in_region=district_total,
    )


def build_site_selection_report(
    result: CompetitionResult,
    target_region: str,
    target_district: str,
    business_keyword: str,
) -> str:
    if result.risk_level == "High":
        recommendation = "Consider differentiating aggressively or evaluating adjacent districts before committing."
    elif result.risk_level == "Medium":
        recommendation = "The area is viable, but differentiation and pricing strategy matter."
    else:
        recommendation = "Competitive pressure looks relatively moderate in this MVP sample."

    return "\n".join(
        [
            "# Site Selection Report",
            "",
            f"- Selected area: {target_region} {target_district}",
            f"- Business type: {business_keyword}",
            f"- Competitor count: {result.competitor_count}",
            f"- Relative ranking among same-region districts: {result.district_rank}/{result.district_count_in_region}",
            f"- Competition score: {result.competition_score}",
            f"- Risk level: {result.risk_level}",
            f"- Recommendation: {recommendation}",
            "- Limitation warning: this MVP uses a row-limited extract from the official tax registry and rule-based keyword matching.",
        ]
    ) + "\n"
