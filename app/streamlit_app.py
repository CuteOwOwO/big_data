from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.charts import make_capital_distribution_chart, make_horizontal_bar_chart
from app.data_loader import (
    business_count_by_region,
    capital_distribution,
    competitor_count_by_district,
    filter_shops,
    load_aggregate_from_csv,
    load_metadata,
    load_shops_from_csv,
    load_shops_from_db,
    top_industries,
)
from app.scoring import build_site_selection_report, calculate_competition
from app.source_catalog import (
    AGGREGATE_CSV_PATH,
    CLEANED_CSV_PATH,
    SHOPS_SAMPLE_PATH,
    SQLITE_PATH,
)


def load_dataset() -> tuple[pd.DataFrame, pd.DataFrame, dict, str]:
    if SQLITE_PATH.exists():
        detail = load_shops_from_db(SQLITE_PATH)
        aggregate = (
            load_aggregate_from_csv(AGGREGATE_CSV_PATH)
            if AGGREGATE_CSV_PATH.exists()
            else detail
        )
        return detail, aggregate, load_metadata(SQLITE_PATH), "real-data"
    if CLEANED_CSV_PATH.exists():
        detail = load_shops_from_csv(CLEANED_CSV_PATH)
        aggregate = (
            load_aggregate_from_csv(AGGREGATE_CSV_PATH)
            if AGGREGATE_CSV_PATH.exists()
            else detail
        )
        return detail, aggregate, {}, "processed CSV"
    if SHOPS_SAMPLE_PATH.exists():
        detail = load_shops_from_csv(SHOPS_SAMPLE_PATH)
        aggregate = (
            detail.groupby(["region", "district", "industry_name"], dropna=False)
            .agg(
                competitor_count=("record_id", "size"),
                total_capital=("capital", "sum"),
                avg_capital=("capital", "mean"),
            )
            .reset_index()
        )
        return detail, aggregate, {"source_update_note": "sample mode"}, "sample"
    return pd.DataFrame(), pd.DataFrame(), {}, "missing"


def render_chart_or_message(fig, empty_message: str) -> None:
    if fig is None:
        st.info(empty_message)
        return
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


st.set_page_config(page_title="ShopRadar", page_icon="📍", layout="wide")
st.title("ShopRadar")
st.caption(
    "Competitor density intelligence for small-business site selection, "
    "based on Taiwan government business-registration data."
)

frame, aggregate_frame, metadata, data_mode = load_dataset()
if frame.empty or aggregate_frame.empty:
    st.error(
        "No processed dataset is available. Run the download, cleaning, "
        "and database scripts first."
    )
    st.stop()

summary = {
    "total_records": int(aggregate_frame["competitor_count"].sum())
    if "competitor_count" in aggregate_frame.columns
    else len(frame),
    "region_count": int(aggregate_frame["region"].nunique(dropna=True)),
    "district_count": int(aggregate_frame["district"].nunique(dropna=True)),
    "industry_count": int(aggregate_frame["industry_name"].nunique(dropna=True)),
}
regions = [""] + sorted(aggregate_frame["region"].dropna().unique().tolist())
districts = [""] + sorted(aggregate_frame["district"].dropna().unique().tolist())

with st.sidebar:
    st.header("Explore the market")
    selected_region = st.selectbox("Region", regions, format_func=lambda value: value or "All regions")
    available_districts = (
        [""]
        + sorted(
            aggregate_frame.loc[
                aggregate_frame["region"] == selected_region, "district"
            ]
            .dropna()
            .unique()
            .tolist()
        )
        if selected_region
        else districts
    )
    selected_district = st.selectbox(
        "District",
        available_districts,
        format_func=lambda value: value or "All districts",
    )
    industry_keyword = st.text_input(
        "Industry keyword",
        placeholder="咖啡 / 飲料 / 餐館 / 美容 / 資訊 / 設計",
    )
    top_n = st.slider("Categories shown", min_value=5, max_value=20, value=12, step=1)
    st.caption("Charts use full aggregate data whenever it is available.")

filtered = filter_shops(
    frame,
    region=selected_region,
    district=selected_district,
    industry_keyword=industry_keyword,
)
aggregate_filtered = filter_shops(
    aggregate_frame,
    region=selected_region,
    district=selected_district,
    industry_keyword=industry_keyword,
)

st.info(
    f"Data mode: {data_mode}. "
    f"Current filters match {len(filtered):,} detail records available for preview."
)

tab_summary, tab_score = st.tabs(
    ["Market Overview", "Competition Score Calculator"]
)

with tab_summary:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Businesses represented", f"{summary['total_records']:,}")
    col2.metric("Regions", f"{summary['region_count']:,}")
    col3.metric("Districts", f"{summary['district_count']:,}")
    col4.metric("Industries", f"{summary['industry_count']:,}")
    st.caption(
        f"Official source update note: {metadata.get('source_update_note', 'not available')}."
    )

    st.divider()
    st.subheader("Competitor density by district")
    st.caption(
        "Which districts contain the largest number of businesses matching the selected filters?"
    )
    district_data = competitor_count_by_district(aggregate_filtered)
    district_fig = make_horizontal_bar_chart(
        district_data,
        x_col="competitor_count",
        y_col="district_label",
        title="Competitor count by district",
        x_label="Number of businesses",
        y_label="District",
        hover_value_label="Businesses",
        top_n=top_n,
    )
    render_chart_or_message(
        district_fig,
        "No data available for the selected filters.",
    )

    st.divider()
    st.subheader("Industry mix")
    st.caption(
        "Which industries are most concentrated in the selected region or district?"
    )
    industry_source = (
        aggregate_filtered
        if selected_region or selected_district or industry_keyword
        else aggregate_frame
    )
    industry_data = top_industries(industry_source, limit=top_n)
    industry_fig = make_horizontal_bar_chart(
        industry_data,
        x_col="count",
        y_col="industry_name",
        title="Top industries in selected area",
        x_label="Number of businesses",
        y_label="Industry",
        hover_value_label="Businesses",
        top_n=top_n,
        color="#2563EB",
    )
    render_chart_or_message(
        industry_fig,
        "No industry data is available for the selected filters.",
    )

    st.divider()
    st.subheader("Regional market size")
    st.caption(
        "How is the selected business activity distributed across Taiwan's regions?"
    )
    region_source = (
        aggregate_filtered if not aggregate_filtered.empty else aggregate_frame
    )
    region_data = business_count_by_region(region_source)
    region_fig = make_horizontal_bar_chart(
        region_data,
        x_col="count",
        y_col="region",
        title="Business count by region",
        x_label="Number of businesses",
        y_label="Region",
        hover_value_label="Businesses",
        top_n=top_n,
        color="#0E7490",
    )
    render_chart_or_message(
        region_fig,
        "No regional data is available for the selected filters.",
    )

    st.divider()
    st.subheader("Capital profile")
    st.caption(
        "How are registered capital amounts distributed among the matching detail records?"
    )
    if "capital" not in filtered.columns:
        st.warning("Capital data is not available in the current dataset.")
    else:
        capital_data = capital_distribution(filtered)
        capital_fig = make_capital_distribution_chart(capital_data)
        render_chart_or_message(
            capital_fig,
            "No capital data is available for the selected filters.",
        )

    with st.expander("View matching business records"):
        if filtered.empty:
            st.info("No data available for the selected filters.")
        else:
            st.dataframe(
                filtered.head(500),
                use_container_width=True,
                hide_index=True,
            )
            st.caption("The preview is limited to the first 500 matching detail records.")

with tab_score:
    st.subheader("Estimate local competitive pressure")
    st.caption(
        "The score compares matching business density across districts in the same region."
    )
    score_region = st.selectbox(
        "Target region",
        regions,
        key="score_region",
        format_func=lambda value: value or "All regions",
    )
    score_district_options = (
        [""]
        + sorted(
            aggregate_frame.loc[
                aggregate_frame["region"] == score_region, "district"
            ]
            .dropna()
            .unique()
            .tolist()
        )
        if score_region
        else districts
    )
    score_district = st.selectbox(
        "Target district",
        score_district_options,
        key="score_district",
        format_func=lambda value: value or "Select a district",
    )
    score_keyword = st.text_input(
        "Business type keyword",
        key="score_keyword",
        placeholder="咖啡",
    )

    if st.button("Calculate competition score", type="primary"):
        if not score_district or not score_keyword.strip():
            st.warning("Select a district and enter a business type keyword.")
        else:
            result = calculate_competition(
                aggregate_frame,
                score_region,
                score_district,
                score_keyword,
            )
            metric1, metric2, metric3 = st.columns(3)
            metric1.metric("Estimated competitors", f"{result.competitor_count:,}")
            metric2.metric("Competition score", f"{result.competition_score}/100")
            metric3.metric("Risk level", result.risk_level)
            st.write(result.explanation)

            report = build_site_selection_report(
                result,
                score_region,
                score_district,
                score_keyword,
            )
            st.subheader("Site Selection Report")
            st.code(report, language="markdown")
            st.download_button(
                "Download markdown report",
                data=report,
                file_name="site_selection_report.md",
                mime="text/markdown",
            )
